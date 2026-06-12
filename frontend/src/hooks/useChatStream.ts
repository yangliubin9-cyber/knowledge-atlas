import { useCallback, useEffect, useRef, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';

import { ApiError } from '@/api/client';
import { createConversation, streamChatMessage } from '@/api/conversations';
import { queryKeys } from '@/api/queryKeys';
import type { Citation } from '@/api/types';

export interface StreamingState {
  /** 已累积的 AI 回复（流式中） */
  content: string;
  citations: Citation[];
  isStreaming: boolean;
  error: string | null;
  /** 流式期间乐观展示的用户消息（消息列表尚未 refetch） */
  pendingUserMessage: string | null;
}

const INITIAL_STATE: StreamingState = {
  content: '',
  citations: [],
  isStreaming: false,
  error: null,
  pendingUserMessage: null,
};

export interface SendOptions {
  providerId?: string;
  model?: string;
  useKnowledgeBase: boolean;
}

interface UseChatStreamOptions {
  conversationId: string | null;
  onConversationCreated: (id: string) => void;
}

/**
 * 对话流式发送：
 * 1. 无会话时先 POST /conversations 创建
 * 2. POST /conversations/{id}/messages 消费 SSE（delta 增量、sources 引用、done 收尾）
 * 3. done 后 invalidate 消息列表，refetch 完成再清空流式态（避免消息闪烁）
 */
export function useChatStream({ conversationId, onConversationCreated }: UseChatStreamOptions) {
  const qc = useQueryClient();
  const [streaming, setStreaming] = useState<StreamingState>(INITIAL_STATE);
  const abortRef = useRef<AbortController | null>(null);
  const busyRef = useRef(false);

  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  const send = useCallback(
    async (content: string, options: SendOptions): Promise<void> => {
      const trimmed = content.trim();
      if (trimmed === '' || busyRef.current) {
        return;
      }
      busyRef.current = true;
      setStreaming({
        content: '',
        citations: [],
        isStreaming: true,
        error: null,
        pendingUserMessage: trimmed,
      });

      let targetId = conversationId;
      let doneReceived = false;
      let streamError: string | null = null;
      try {
        if (targetId === null) {
          const conversation = await createConversation();
          targetId = conversation.id;
          onConversationCreated(conversation.id);
          void qc.invalidateQueries({ queryKey: queryKeys.conversations.list() });
        }
        const controller = new AbortController();
        abortRef.current = controller;
        const finalId = targetId;
        await streamChatMessage(
          finalId,
          {
            content: trimmed,
            ...(options.providerId !== undefined ? { provider_id: options.providerId } : {}),
            ...(options.model !== undefined ? { model: options.model } : {}),
            use_knowledge_base: options.useKnowledgeBase,
          },
          {
            signal: controller.signal,
            onEvent: (event) => {
              switch (event.type) {
                case 'meta':
                  break;
                case 'delta':
                  setStreaming((s) => ({ ...s, content: s.content + event.content }));
                  break;
                case 'sources':
                  setStreaming((s) => ({ ...s, citations: event.items }));
                  break;
                case 'done':
                  doneReceived = true;
                  break;
                case 'error':
                  streamError = event.message;
                  break;
              }
            },
          },
        );
        if (doneReceived) {
          await qc.invalidateQueries({ queryKey: queryKeys.conversations.messages(finalId) });
          void qc.invalidateQueries({ queryKey: queryKeys.conversations.list() });
          void qc.invalidateQueries({ queryKey: queryKeys.stats.all });
        }
      } catch (err) {
        if (err instanceof DOMException && err.name === 'AbortError') {
          streamError = null;
        } else if (err instanceof ApiError) {
          streamError = err.message;
        } else {
          streamError = '发送失败，请检查后端服务后重试';
        }
      } finally {
        abortRef.current = null;
        busyRef.current = false;
        const finalError = streamError;
        setStreaming((s) => ({
          content: '',
          citations: [],
          isStreaming: false,
          error: finalError,
          // 出错时保留乐观用户消息会造成困惑，统一清空，错误条幅单独展示
          pendingUserMessage: null,
          ...(finalError !== null ? { content: s.content } : {}),
        }));
      }
    },
    [conversationId, onConversationCreated, qc],
  );

  const stop = useCallback((): void => {
    abortRef.current?.abort();
  }, []);

  const clearError = useCallback((): void => {
    setStreaming((s) => ({ ...s, error: null, content: '' }));
  }, []);

  return { streaming, send, stop, clearError };
}
