import { getApiBaseUrl } from '@/lib/config';
import { createSseParser } from '@/lib/sse';

/** 后端统一错误结构：{ error: { code, message, request_id } } */
export interface ApiErrorPayload {
  code: string;
  message: string;
  request_id?: string;
}

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly requestId: string | undefined;

  constructor(status: number, payload: ApiErrorPayload) {
    super(payload.message);
    this.name = 'ApiError';
    this.code = payload.code;
    this.status = status;
    this.requestId = payload.request_id;
  }
}

function newRequestId(): string {
  return crypto.randomUUID();
}

async function toApiError(res: Response): Promise<ApiError> {
  let payload: ApiErrorPayload = {
    code: 'http_error',
    message: `请求失败（HTTP ${res.status}）`,
  };
  try {
    const body = (await res.json()) as unknown;
    if (body !== null && typeof body === 'object' && 'error' in body) {
      const err = (body as { error: unknown }).error;
      if (err !== null && typeof err === 'object') {
        const e = err as Partial<ApiErrorPayload>;
        payload = {
          code: typeof e.code === 'string' ? e.code : 'http_error',
          message: typeof e.message === 'string' ? e.message : payload.message,
          request_id: typeof e.request_id === 'string' ? e.request_id : undefined,
        };
      }
    }
  } catch {
    // 响应体非 JSON（如网关 502 页面），保留默认错误
  }
  return new ApiError(res.status, payload);
}

/**
 * fetch 封装：注入 X-Request-Id、错误归一化为 ApiError。
 * body 为 FormData 时不设置 Content-Type（浏览器自动带 boundary）。
 */
export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set('X-Request-Id', newRequestId());
  if (
    init.body !== undefined &&
    init.body !== null &&
    !(init.body instanceof FormData) &&
    !headers.has('Content-Type')
  ) {
    headers.set('Content-Type', 'application/json');
  }
  const res = await fetch(`${getApiBaseUrl()}${path}`, { ...init, headers });
  if (!res.ok) {
    throw await toApiError(res);
  }
  if (res.status === 204) {
    return undefined as T;
  }
  const text = await res.text();
  if (text === '') {
    return undefined as T;
  }
  return JSON.parse(text) as T;
}

export interface StreamOptions {
  signal?: AbortSignal;
  /** 每个完整 SSE data 行的 JSON 字符串 */
  onData: (data: string) => void;
}

/**
 * SSE 流式 POST：fetch + ReadableStream，逐行解析 `data: <json>`。
 */
export async function apiStream(path: string, body: unknown, options: StreamOptions): Promise<void> {
  const headers = new Headers();
  headers.set('X-Request-Id', newRequestId());
  headers.set('Content-Type', 'application/json');
  headers.set('Accept', 'text/event-stream');

  const res = await fetch(`${getApiBaseUrl()}${path}`, {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
    signal: options.signal ?? null,
  });
  if (!res.ok) {
    throw await toApiError(res);
  }
  if (res.body === null) {
    throw new ApiError(0, { code: 'stream_unavailable', message: '当前环境不支持流式响应' });
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  const parser = createSseParser();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) {
      break;
    }
    for (const data of parser.feed(decoder.decode(value, { stream: true }))) {
      options.onData(data);
    }
  }
  for (const data of parser.flush()) {
    options.onData(data);
  }
}
