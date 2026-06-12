"""跨模块共享常量。"""

# ---- 统一错误码（UPPER_SNAKE_CASE，<DOMAIN>_<REASON>）----
VALIDATION_ERROR = "VALIDATION_ERROR"
INTERNAL_ERROR = "INTERNAL_ERROR"
NOT_FOUND = "NOT_FOUND"
METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
HTTP_ERROR = "HTTP_ERROR"

PROVIDER_NOT_FOUND = "PROVIDER_NOT_FOUND"
PROVIDER_TEST_FAILED = "PROVIDER_TEST_FAILED"
PROVIDER_TYPE_DETECT_FAILED = "PROVIDER_TYPE_DETECT_FAILED"
SOURCE_NOT_FOUND = "SOURCE_NOT_FOUND"
INGEST_FAILED = "INGEST_FAILED"  # 错误码注册表成员（当前无代码直接抛出，保留备用）
CHAT_NO_PROVIDER = "CHAT_NO_PROVIDER"
CONVERSATION_NOT_FOUND = "CONVERSATION_NOT_FOUND"
WIKI_PAGE_NOT_FOUND = "WIKI_PAGE_NOT_FOUND"

# ---- 文档源状态 ----
SOURCE_STATUS_PENDING = "pending"
SOURCE_STATUS_PROCESSING = "processing"
SOURCE_STATUS_COMPLETED = "completed"
SOURCE_STATUS_FAILED = "failed"

# ---- Wiki ----
WIKI_KINDS = ("overview", "entity", "concept", "source-summary")
OVERVIEW_SLUG = "index"
LINT_REPORT_SLUG = "lint-report"
# 系统维护页（总览/巡检报告）：LLM 生成页不得占用，检索引用时排除
SYSTEM_WIKI_SLUGS = frozenset({OVERVIEW_SLUG, LINT_REPORT_SLUG})

# ---- LLM 供应商类型 ----
PROVIDER_TYPE_OPENAI_COMPATIBLE = "openai-compatible"
PROVIDER_TYPE_ANTHROPIC = "anthropic"
# 创建/更新入参哨兵值：由后端自动探测实际类型（库内 type 永远是具体类型）
PROVIDER_TYPE_AUTO = "auto"

# ---- ingest 分块 ----
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
# 单个 source 的最大分块数（chunk 向量点 ID 由 uuid5(source_id:index) 确定性派生，
# 删除 source 时按 0..MAX 范围反推 ID 清理向量库）
MAX_CHUNKS_PER_SOURCE = 1024
EMBED_BATCH_SIZE = 32
# embedding 批次最大并发数
EMBED_MAX_CONCURRENCY = 4
# uuid5 命名空间前缀——持久化契约禁改（已入库向量点 ID 由它派生，改了将无法反推清理）
VECTOR_POINT_ID_NAMESPACE = "knowledge-atlas"

# ---- 向量库 ----
VECTOR_CHUNKS_COLLECTION_SUFFIX = "chunks"

# ---- 会话 ----
DEFAULT_CONVERSATION_TITLE = "新对话"
CHAT_HISTORY_LIMIT = 20

# ---- 上下文预算（LLM 提示词/引用片段截断长度，单位：字符） ----
CONTEXT_SNIPPET_MAX_CHARS = 1500       # 检索片段 / 降级 wiki 正文节选
OVERVIEW_MAX_CHARS = 2000              # chat 检索附带的总览页节选
WIKI_GEN_OVERVIEW_MAX_CHARS = 1500     # ingest wiki 生成提示词中的总览页节选
WIKI_GEN_DOC_MAX_CHARS = 8000          # ingest wiki 生成提示词中的新文档节选
FALLBACK_SUMMARY_MAX_CHARS = 500       # LLM 不可用时的兜底摘要长度
LINT_PAGE_SUMMARY_MAX_CHARS = 300      # wiki 巡检提示词中每页正文节选
TITLE_SOURCE_MAX_CHARS = 500           # 会话标题生成提示词中的用户消息节选
TITLE_MAX_CHARS = 50                   # 会话标题最大长度
TITLE_FALLBACK_MAX_CHARS = 30          # 标题生成失败时的截断兜底长度

# ---- 外部调用 ----
LLM_TIMEOUT_SECONDS = 60.0
LLM_CONNECT_TIMEOUT_SECONDS = 10.0
READY_CHECK_TIMEOUT_SECONDS = 3.0
# 供应商类型自动探测单次请求超时
PROVIDER_DETECT_TIMEOUT_SECONDS = 10.0

# ---- 单行设置表主键 ----
APP_SETTINGS_SINGLETON_ID = "singleton"
