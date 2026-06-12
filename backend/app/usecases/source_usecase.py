"""文档源管理 usecase：上传校验、对象存储落盘、删除清理、reingest。"""
from __future__ import annotations

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import Settings
from app.core.errors import AppError
from app.models import Source
from app.repositories.source_repo import SourceRepository
from app.repositories.wiki_repo import WikiRepository
from app.services.object_storage.base import ObjectStorageAdapter
from app.usecases.ingest_usecase import IngestUsecase


class SourceUsecase:
    def __init__(self, session: AsyncSession, settings: Settings, storage: ObjectStorageAdapter):
        self._session = session
        self._settings = settings
        self._storage = storage
        self._repo = SourceRepository(session)

    async def _get_or_404(self, source_id: str) -> Source:
        source = await self._repo.get(source_id)
        if source is None:
            raise AppError(constants.SOURCE_NOT_FOUND, f"source not found: {source_id}",
                           status.HTTP_404_NOT_FOUND)
        return source

    async def list(self) -> tuple[list[Source], int]:
        items = await self._repo.list()
        return items, len(items)

    async def get(self, source_id: str) -> Source:
        return await self._get_or_404(source_id)

    async def create_from_upload(
        self, filename: str, data: bytes, mime_type: str | None, title: str | None
    ) -> Source:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        allowed = self._settings.upload_allowed_extensions
        if ext not in allowed:
            raise AppError(
                constants.VALIDATION_ERROR,
                f"file extension .{ext} not allowed (allowed: {', '.join(allowed)})",
                status.HTTP_400_BAD_REQUEST,
                {"allowed_extensions": allowed},
            )
        if len(data) > self._settings.upload_max_size_bytes:
            raise AppError(
                constants.VALIDATION_ERROR,
                f"file too large ({len(data)} bytes > {self._settings.UPLOAD_MAX_SIZE_MB} MB)",
                status.HTTP_400_BAD_REQUEST,
                {"max_size_mb": self._settings.UPLOAD_MAX_SIZE_MB},
            )
        if not data:
            raise AppError(constants.VALIDATION_ERROR, "empty file", status.HTTP_400_BAD_REQUEST)

        source = await self._repo.create(
            title=title or filename,
            original_filename=filename,
            object_key="",
            mime_type=mime_type,
            size_bytes=len(data),
            status=constants.SOURCE_STATUS_PENDING,
        )
        object_key = f"sources/{source.id}/{filename}"
        await self._storage.put_object(object_key, data, content_type=mime_type)
        await self._repo.update(source, object_key=object_key)
        await self._session.commit()
        return source

    async def delete(self, source_id: str, ingest: IngestUsecase) -> None:
        source = await self._get_or_404(source_id)
        # 1) 向量清理（best-effort，确定性 ID 反推）
        await ingest.delete_vectors(source_id)
        # 2) 对象存储清理（best-effort）
        try:
            if source.object_key:
                await self._storage.delete_object(source.object_key)
        except Exception:
            pass
        # 3) wiki 页解除关联：source-summary 专属页删除，其余仅移除 source_id
        wiki_repo = WikiRepository(self._session)
        for page in await wiki_repo.list_by_source_id(source_id):
            ids = [sid for sid in (page.source_ids or []) if sid != source_id]
            page.source_ids = ids
            if not ids and page.kind == "source-summary":
                await wiki_repo.delete(page)
        # 4) 删除记录
        await self._repo.delete(source)
        await self._session.commit()

    async def mark_pending(self, source_id: str) -> Source:
        """reingest 前置：校验存在并置回 pending。"""
        source = await self._get_or_404(source_id)
        await self._repo.update(source, status=constants.SOURCE_STATUS_PENDING, error_message=None)
        await self._session.commit()
        return source
