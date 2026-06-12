"""ingest usecase：文件字节 -> 抽文本 -> LLM 提炼 wiki -> 分块 embedding 入向量库。

LLM-Wiki 模式：原始资料 -> wiki 页面（slug=index 总览页自动维护）。
任何异常 -> source.status=failed + error_message。
"""
from __future__ import annotations

import io
import json
import re
import uuid

import structlog

from app import constants
from app.core.config import Settings
from app.repositories.source_repo import SourceRepository
from app.repositories.wiki_repo import WikiRepository
from app.services.object_storage.base import ObjectStorageAdapter
from app.services.vector_db.base import VectorDBAdapter, VectorPoint
from app.usecases.llm_support import resolve_chat, resolve_embedding

logger = structlog.get_logger("ingest")


# ---------- 纯函数：抽文本 / 分块 / 解析 ----------

def _decode_text(data: bytes) -> str:
    # utf-8-sig 剥掉 Windows 记事本/PowerShell 写入的 BOM；GBK 兜底兼容中文 Windows 旧文本
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            return data.decode("gbk")
        except UnicodeDecodeError:
            return data.decode("utf-8", errors="replace")


def extract_text(filename: str, data: bytes) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext in {"txt", "md"}:
        return _decode_text(data)
    if ext == "pdf":
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages)
    if ext == "docx":
        from docx import Document

        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    # 兜底按文本处理
    return _decode_text(data)


def chunk_text(text: str, size: int = constants.CHUNK_SIZE, overlap: int = constants.CHUNK_OVERLAP) -> list[str]:
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    step = max(1, size - overlap)
    for start in range(0, len(text), step):
        chunk = text[start:start + size]
        if chunk.strip():
            chunks.append(chunk)
        if start + size >= len(text):
            break
    return chunks[: constants.MAX_CHUNKS_PER_SOURCE]


def chunk_point_id(source_id: str, index: int) -> str:
    """chunk 向量点 ID 确定性派生（uuid5），删除 source 时可反推清理。"""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"knowledge-atlas:{source_id}:{index}"))


def slugify(value: str, fallback_prefix: str = "page") -> str:
    slug = re.sub(r"[^a-z0-9一-鿿]+", "-", value.strip().lower()).strip("-")
    if not slug:
        slug = f"{fallback_prefix}-{uuid.uuid4().hex[:8]}"
    return slug[:200]


def parse_llm_json(raw: str):
    """从 LLM 输出中提取 JSON（容忍 markdown 代码围栏）。"""
    cleaned = raw.strip()
    fence = re.search(r"```(?:json)?\s*(.+?)```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1).strip()
    start_candidates = [i for i in (cleaned.find("{"), cleaned.find("[")) if i >= 0]
    if start_candidates:
        cleaned = cleaned[min(start_candidates):]
    return json.loads(cleaned)


WIKI_GEN_PROMPT = """你是个人知识库（LLM-Wiki）的维护者。请阅读下面的新文档，并维护 wiki。

现有 wiki 页面（slug | kind | title）：
{existing_pages}

现有总览页（节选）：
{overview}

新文档《{title}》内容（节选）：
{document}

请输出严格 JSON（不要任何额外文字），结构：
{{
  "summary": "新文档的摘要（200 字以内，中文）",
  "pages": [
    {{"slug": "kebab-case-slug", "title": "页面标题", "kind": "entity|concept|source-summary", "content": "markdown 正文，可引用其他页 [标题](slug)"}}
  ]
}}

要求：
- 提炼文档中的核心概念/实体为独立 wiki 页；与现有页面主题重合时复用相同 slug（内容做合并改写）。
- 必须包含一张 kind=source-summary 的页面概括本文档。
- pages 不超过 6 个；kind 只能取 entity/concept/source-summary。
"""


class IngestUsecase:
    def __init__(
        self,
        session_factory,
        settings: Settings,
        storage: ObjectStorageAdapter,
        vector_db: VectorDBAdapter,
    ):
        self._session_factory = session_factory
        self._settings = settings
        self._storage = storage
        self._vector_db = vector_db

    async def run(self, source_id: str) -> None:
        log = logger.bind(source_id=source_id)
        try:
            await self._run_inner(source_id, log)
        except Exception as exc:
            log.exception("ingest_failed")
            try:
                async with self._session_factory() as session:
                    repo = SourceRepository(session)
                    source = await repo.get(source_id)
                    if source is not None:
                        await repo.update(
                            source,
                            status=constants.SOURCE_STATUS_FAILED,
                            error_message=str(exc)[:1000],
                        )
                        await session.commit()
            except Exception:
                log.exception("ingest_mark_failed_error")

    async def _run_inner(self, source_id: str, log) -> None:
        # 1) 标记 processing，取出元信息
        async with self._session_factory() as session:
            repo = SourceRepository(session)
            source = await repo.get(source_id)
            if source is None:
                log.warning("ingest_source_missing")
                return
            await repo.update(source, status=constants.SOURCE_STATUS_PROCESSING, error_message=None)
            await session.commit()
            object_key, filename, title = source.object_key, source.original_filename, source.title

        # 2) 取文件并抽文本
        data = await self._storage.get_object(object_key)
        text = extract_text(filename, data)
        if not text.strip():
            raise RuntimeError("no extractable text in document")

        # 3) LLM 提炼 wiki（不可用/失败则降级）
        async with self._session_factory() as session:
            wiki_repo = WikiRepository(session)
            summary, pages = await self._generate_wiki(session, title, text, log)
            if summary is None:
                summary = text[:500]
            if not pages:
                pages = [
                    {
                        "slug": f"source-{source_id[:8]}",
                        "title": title,
                        "kind": "source-summary",
                        "content": f"# {title}\n\n{summary}",
                    }
                ]
            for page in pages:
                kind = page.get("kind") if page.get("kind") in constants.WIKI_KINDS else "concept"
                slug = slugify(str(page.get("slug") or page.get("title") or ""))
                if slug in {constants.OVERVIEW_SLUG, constants.LINT_REPORT_SLUG}:
                    continue
                await wiki_repo.upsert(
                    slug=slug,
                    title=str(page.get("title") or slug),
                    kind=kind,
                    content=str(page.get("content") or ""),
                    source_id=source_id,
                )
            await self._rebuild_overview(wiki_repo)

            src_repo = SourceRepository(session)
            source = await src_repo.get(source_id)
            if source is not None:
                await src_repo.update(source, summary=summary)
            await session.commit()

        # 4) 分块 + embedding 入向量库（未配置 embedding 则跳过）
        chunks = chunk_text(text)
        async with self._session_factory() as session:
            emb = await resolve_embedding(session, self._settings)
        if emb and chunks:
            client, emb_model = emb
            vectors: list[list[float]] = []
            for i in range(0, len(chunks), constants.EMBED_BATCH_SIZE):
                vectors.extend(await client.embed(chunks[i:i + constants.EMBED_BATCH_SIZE], emb_model))
            dim = len(vectors[0]) if vectors else self._settings.EMBEDDING_DIM
            collection = self._settings.vector_chunks_collection
            await self._vector_db.ensure_collection(collection, dim, self._settings.VECTOR_DISTANCE_METRIC)
            # 清理旧向量（reingest 场景），再写入
            await self.delete_vectors(source_id)
            points = [
                VectorPoint(
                    id=chunk_point_id(source_id, i),
                    vector=vec,
                    payload={"source_id": source_id, "chunk_index": i, "text": chunks[i], "title": title},
                )
                for i, vec in enumerate(vectors)
            ]
            await self._vector_db.upsert(collection, points)
            log.info("ingest_vectors_upserted", chunks=len(points), dim=dim)
        else:
            log.info("ingest_no_embedding", chunks=len(chunks))

        # 5) 完成
        async with self._session_factory() as session:
            repo = SourceRepository(session)
            source = await repo.get(source_id)
            if source is not None:
                await repo.update(source, status=constants.SOURCE_STATUS_COMPLETED, error_message=None)
                await session.commit()
        log.info("ingest_completed")

    async def _generate_wiki(self, session, title: str, text: str, log) -> tuple[str | None, list[dict]]:
        """有可用 LLM 时提炼 summary + wiki 页；失败降级返回 (None, [])。"""
        try:
            _, client, model = await resolve_chat(session, self._settings)
        except Exception:
            log.info("ingest_no_llm_available")
            return None, []
        try:
            wiki_repo = WikiRepository(session)
            existing = await wiki_repo.list()
            existing_lines = "\n".join(
                f"- {p.slug} | {p.kind} | {p.title}"
                for p in existing
                if p.slug not in {constants.OVERVIEW_SLUG, constants.LINT_REPORT_SLUG}
            ) or "（暂无）"
            overview = await wiki_repo.get_by_slug(constants.OVERVIEW_SLUG)
            prompt = WIKI_GEN_PROMPT.format(
                existing_pages=existing_lines,
                overview=(overview.content[:1500] if overview else "（暂无）"),
                title=title,
                document=text[:8000],
            )
            raw = await client.chat([{"role": "user", "content": prompt}], model)
            parsed = parse_llm_json(raw)
            if isinstance(parsed, list):
                return None, [p for p in parsed if isinstance(p, dict)]
            summary = parsed.get("summary")
            pages = [p for p in (parsed.get("pages") or []) if isinstance(p, dict)]
            return (str(summary) if summary else None), pages
        except Exception as exc:
            log.warning("ingest_llm_degraded", error=str(exc)[:200])
            return None, []

    async def _rebuild_overview(self, wiki_repo: WikiRepository) -> None:
        """重建 slug=index 的总览页（确定性生成，不依赖 LLM）。"""
        pages = await wiki_repo.list()
        groups: dict[str, list] = {}
        for page in pages:
            if page.slug in {constants.OVERVIEW_SLUG, constants.LINT_REPORT_SLUG}:
                continue
            groups.setdefault(page.kind, []).append(page)
        kind_names = {"entity": "实体", "concept": "概念", "source-summary": "文档摘要", "overview": "总览"}
        lines = ["# 知识库总览", "", "本页由系统自动维护，汇总全部 wiki 页面。", ""]
        for kind in ("concept", "entity", "source-summary"):
            if kind not in groups:
                continue
            lines.append(f"## {kind_names.get(kind, kind)}")
            for page in sorted(groups[kind], key=lambda p: p.slug):
                lines.append(f"- [{page.title}]({page.slug})")
            lines.append("")
        await wiki_repo.upsert(
            slug=constants.OVERVIEW_SLUG,
            title="知识库总览",
            kind="overview",
            content="\n".join(lines),
        )

    async def delete_vectors(self, source_id: str) -> None:
        """按确定性 ID 清理某 source 的全部 chunk 向量（best-effort）。"""
        collection = self._settings.vector_chunks_collection
        ids = [chunk_point_id(source_id, i) for i in range(constants.MAX_CHUNKS_PER_SOURCE)]
        try:
            await self._vector_db.delete(collection, ids)
        except Exception as exc:
            logger.warning("delete_vectors_failed", source_id=source_id, error=str(exc)[:200])
