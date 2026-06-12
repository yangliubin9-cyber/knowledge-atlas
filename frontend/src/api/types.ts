/** 后端 API 契约类型（与 backend Pydantic schema 一一对应） */

export interface ListResponse<T> {
  items: T[];
  total: number;
}

/* ---------- LLM 供应商 ---------- */

export type ProviderType = 'openai-compatible' | 'anthropic';

export interface LlmProvider {
  id: string;
  name: string;
  type: ProviderType;
  base_url: string;
  api_key_masked: string;
  models: string[];
  default_model: string | null;
  embedding_model: string | null;
  is_default: boolean;
  enabled: boolean;
  created_at: string;
}

export interface LlmProviderInput {
  name: string;
  type: ProviderType;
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

export interface WikiLintIssue {
  severity?: string;
  page_slug?: string;
  message: string;
}

export interface WikiLintResult {
  report?: string;
  issues?: WikiLintIssue[];
}

/* ---------- 统计与设置 ---------- */

export interface Stats {
  sources: number;
  wiki_pages: number;
  conversations: number;
  providers: number;
}

export interface AppSettings {
  chat_provider_id: string | null;
  chat_model: string | null;
  embedding_provider_id: string | null;
  embedding_model: string | null;
  retrieval_top_k: number;
}
