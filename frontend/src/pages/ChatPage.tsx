import { useEffect, useRef, useState } from 'react';
import { AlertCircle, Menu, SquarePen, X } from 'lucide-react';

import { ChatInput } from '@/components/chat/ChatInput';
import { EmptyState } from '@/components/chat/EmptyState';
import { HistoryPanel } from '@/components/chat/HistoryPanel';
import { AssistantBubble, UserBubble } from '@/components/chat/MessageBubble';
import { ModelSelector, type ModelChoice } from '@/components/chat/ModelSelector';
import { Button } from '@/components/ui/button';
import { useConversations, useDeleteConversation, useMessages } from '@/hooks/useConversations';
import { useChatStream } from '@/hooks/useChatStream';

export function ChatPage(): JSX.Element {
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [useKnowledgeBase, setUseKnowledgeBase] = useState(true);
  const [modelChoice, setModelChoice] = useState<ModelChoice | null>(null);
  const scrollRef = useRef<HTMLDivElement | null>(null);

  const conversationsQuery = useConversations();
  const messagesQuery = useMessages(conversationId);
  const deleteConversation = useDeleteConversation();
  const { streaming, send, clearError } = useChatStream({
    conversationId,
    onConversationCreated: setConversationId,
  });

  const conversations = conversationsQuery.data?.items ?? [];
  const messages = messagesQuery.data?.items ?? [];
  const activeConversation = conversations.find((c) => c.id === conversationId);
  const title = conversationId === null ? '新对话' : (activeConversation?.title ?? '对话');

  const showEmpty =
    conversationId === null &&
    messages.length === 0 &&
    !streaming.isStreaming &&
    streaming.pendingUserMessage === null;

  // 乐观用户气泡去重：refetch 已包含同内容的最后一条用户消息时不再重复展示
  const lastMessage = messages[messages.length - 1];
  const showPendingUser =
    streaming.pendingUserMessage !== null &&
    !(lastMessage !== undefined &&
      lastMessage.role === 'user' &&
      lastMessage.content === streaming.pendingUserMessage);

  useEffect(() => {
    const el = scrollRef.current;
    if (el !== null) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages.length, streaming.content, streaming.pendingUserMessage]);

  const handleSend = (content: string): void => {
    void send(content, {
      ...(modelChoice !== null
        ? { providerId: modelChoice.providerId, model: modelChoice.model }
        : {}),
      useKnowledgeBase,
    });
  };

  const handleDeleteConversation = (id: string): void => {
    deleteConversation.mutate(id, {
      onSuccess: () => {
        if (id === conversationId) {
          setConversationId(null);
        }
      },
    });
  };

  return (
    <div className="flex h-full bg-card">
      {historyOpen && (
        <HistoryPanel
          conversations={conversations}
          isLoading={conversationsQuery.isLoading}
          activeId={conversationId}
          onSelect={setConversationId}
          onDelete={handleDeleteConversation}
        />
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-14 shrink-0 items-center justify-between border-b border-border px-4">
          <div className="flex min-w-0 items-center gap-3">
            <Button variant="outline" size="sm" onClick={() => setHistoryOpen((v) => !v)}>
              <Menu className="h-4 w-4" />
              历史
            </Button>
            <h1 className="truncate text-sm font-semibold">{title}</h1>
            <Button
              variant="ghost"
              size="icon-sm"
              title="新建对话"
              onClick={() => setConversationId(null)}
            >
              <SquarePen className="h-4 w-4" />
            </Button>
          </div>
          <ModelSelector value={modelChoice} onChange={setModelChoice} />
        </header>

        <div ref={scrollRef} className="min-h-0 flex-1 overflow-y-auto">
          {showEmpty ? (
            <EmptyState onPick={handleSend} />
          ) : (
            <div className="mx-auto max-w-3xl space-y-4 px-4 py-6">
              {messagesQuery.isError && (
                <div className="flex items-center justify-between rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
                  <p className="text-sm text-destructive">消息加载失败</p>
                  <Button variant="outline" size="sm" onClick={() => void messagesQuery.refetch()}>
                    重试
                  </Button>
                </div>
              )}
              {messages.map((message) =>
                message.role === 'user' ? (
                  <UserBubble key={message.id} content={message.content} />
                ) : (
                  <AssistantBubble
                    key={message.id}
                    content={message.content}
                    citations={message.citations}
                  />
                ),
              )}
              {showPendingUser && streaming.pendingUserMessage !== null && (
                <UserBubble content={streaming.pendingUserMessage} />
              )}
              {streaming.isStreaming && (
                <AssistantBubble
                  content={streaming.content}
                  citations={streaming.citations}
                  streaming
                />
              )}
              {streaming.error !== null && (
                <div className="flex items-start gap-2 rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
                  <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
                  <p className="flex-1 text-sm text-destructive">{streaming.error}</p>
                  <button
                    type="button"
                    aria-label="关闭错误提示"
                    className="rounded p-0.5 text-destructive transition-soft hover:bg-destructive/10"
                    onClick={clearError}
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="shrink-0 px-4 pb-5 pt-2">
          <ChatInput
            disabled={streaming.isStreaming}
            useKnowledgeBase={useKnowledgeBase}
            onToggleKnowledgeBase={setUseKnowledgeBase}
            onSend={handleSend}
          />
        </div>
      </div>
    </div>
  );
}
