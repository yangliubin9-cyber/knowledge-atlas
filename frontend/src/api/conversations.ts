import { apiFetch, apiStream } from './client';
import type {
  ChatStreamEvent,
  Citation,
  Conversation,
  ListResponse,
  Message,
  SendMessagePayload,
} from './types';

export function listConversations(): Promise<ListResponse<Conversation>> {
  return apiFetch<ListResponse<Conversation>>('/v1/conversations');
}

export function createConversation(): Promise<Conversation> {
  return apiFetch<Conversation>('/v1/conversations', {
    method: 'POST',
    body: JSON.stringify({}),
  });
}

export function deleteConversation(id: string): Promise<void> {
  return apiFetch<void>(`/v1/conversations/${encodeURIComponent(id)}`, { method: 'DELETE' });
}

export function listMessages(conversationId: string): Promise<ListResponse<Message>> {
  return apiFetch<ListResponse<Message>>(
    `/v1/conversations/${encodeURIComponent(conversationId)}/messages`,
  );
}

function isCitation(value: unknown): value is Citation {
  return (
    value !== null &&
    typeof value === 'object' &&
    typeof (value as Citation).slug === 'string' &&
    typeof (value as Citation).title === 'string'
  );
}

/**
 * 解析单行 SSE data 负载为类型化的流事件；非法负载返回 null（忽略）。
 */
export function parseChatStreamEvent(data: string): ChatStreamEvent | null {
  let raw: unknown;
  try {
    raw = JSON.parse(data);
  } catch {
    return null;
  }
  if (raw === null || typeof raw !== 'object' || !('type' in raw)) {
    return null;
  }
  const evt = raw as Record<string, unknown>;
  switch (evt.type) {
    case 'meta':
      if (typeof evt.conversation_id === 'string' && typeof evt.user_message_id === 'string') {
        return {
          type: 'meta',
          conversation_id: evt.conversation_id,
          user_message_id: evt.user_message_id,
        };
      }
      return null;
    case 'delta':
      return typeof evt.content === 'string' ? { type: 'delta', content: evt.content } : null;
    case 'sources':
      return Array.isArray(evt.items)
        ? { type: 'sources', items: evt.items.filter(isCitation) }
        : null;
    case 'done':
      return {
        type: 'done',
        message_id: typeof evt.message_id === 'string' ? evt.message_id : '',
        conversation_title:
          typeof evt.conversation_title === 'string' ? evt.conversation_title : null,
      };
    case 'error':
      return {
        type: 'error',
        code: typeof evt.code === 'string' ? evt.code : 'unknown',
        message: typeof evt.message === 'string' ? evt.message : '流式响应出错',
      };
    default:
      return null;
  }
}

export interface ChatStreamHandlers {
  signal?: AbortSignal;
  onEvent: (event: ChatStreamEvent) => void;
}

/**
 * 发送消息并消费 SSE 流（POST /v1/conversations/{id}/messages）。
 */
export function streamChatMessage(
  conversationId: string,
  payload: SendMessagePayload,
  handlers: ChatStreamHandlers,
): Promise<void> {
  return apiStream(
    `/v1/conversations/${encodeURIComponent(conversationId)}/messages`,
    payload,
    {
      signal: handlers.signal,
      onData: (data) => {
        const event = parseChatStreamEvent(data);
        if (event !== null) {
          handlers.onEvent(event);
        }
      },
    },
  );
}
