/** 后端 API 契约类型（与 backend Pydantic schema 一一对应） */

export interface ListResponse<T> {
  items: T[];
  total: number;
}

/* ---------- LLM 供应商 ---------- */

export type ProviderType = 'openai-compatible' | 'anthropic';

/** 创建/编辑入参类型：'auto' = 后端按 Base URL + API Key 自动探测实际类型 */
export type ProviderTypeInput = ProviderType | 'auto';

export interface LlmProvider {
  id: string;
  name: string;
  type: ProviderType;
  base_url: string;
  /** 仅 mask 形式（sk-...abcd），后端禁回明文 */
  api_key: string;
  models: string[];
  default_model: string | null;
  embedding_model: string | null;
  is_default: boolean;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface LlmProviderInput {
  name: string;
  type: ProviderTypeInput;
  base_url: string;
  /** 创建时必填；编辑时留空表示不修改 */
  api_key?: string;
  models: string[];
  default_model?: string | null;
  embedding_model?: string | null;
  is_default?: boolean;
  enabled?: boolean;
}

export interface ProviderTestResult {
  ok: boolean;
  latency_ms: number | null;
  error: string | null;
}

/* ---------- 文档（sources） ---------- */

export type SourceStatus = 'pending' | 'processing' | 'completed' | 'failed';

export interface Source {
  id: string;
  title: string;
  original_filename: string;
  mime_type: string;
  size_bytes: number;
  status: SourceStatus;
  error_message: string | null;
  summary: string | null;
  created_at: string;
}

/* ---------- 对话 ---------- */

export interface Citation {
  slug: string;
  title: string;
}

export type MessageRole = 'user' | 'assistant' | 'system';

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
  model: string | null;
  citations: Citation[];
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string | null;
  created_at: string;
  updated_at?: string;
}

export interface SendMessagePayload {
  content: string;
  provider_id?: string;
  model?: string;
  use_knowledge_base: boolean;
}

/** SSE 流事件（data 行 JSON） */
export type ChatStreamEvent =
  | { type: 'meta'; conversation_id: string; user_message_id: string }
  | { type: 'delta'; content: string }
  | { type: 'sources'; items: Citation[] }
  | { type: 'done'; message_id: string; conversation_title: string | null }
  | { type: 'error'; code: string; message: string };

/* ---------- Wiki ---------- */

export interface WikiPageSummary {
  slug: string;
  title: string;
  kind: string;
  updated_at?: string;
}

export interface WikiPage extends WikiPageSummary {
  content: string;
}

/** POST /v1/wiki/lint 固定返回：报告已存为 slug 对应的 wiki 页 */
export interface WikiLintResult {
  slug: string;
  title: string;
  report: string;
}

/* ---------- 统计与设置 ---------- */

export interface Stats {
  sources: number;
  wiki_pages: number;
  conversations: number;
  providers: number;
}

/** 检索 top_k 合法范围（与后端 AppSettingsPatch 的 ge/le 约束一致） */
export const TOP_K_MIN = 1;
export const TOP_K_MAX = 50;

export interface AppSettings {
  default_provider_id: string | null;
  default_model: string | null;
  embedding_provider_id: string | null;
  embedding_model: string | null;
  retrieval_top_k: number | null;
  /** 只读：允许上传的扩展名（不含点，如 ["pdf","txt","md","docx"]） */
  upload_allowed_extensions: string[];
  /** 只读：单文件上传大小上限（MB） */
  upload_max_size_mb: number;
  updated_at: string;
}
