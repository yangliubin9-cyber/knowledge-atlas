import { useState } from 'react';
import { Loader2, Trash2 } from 'lucide-react';

import type { Conversation } from '@/api/types';
import { ConfirmDialog } from '@/components/ConfirmDialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { formatRelativeTime } from '@/lib/utils';
import { cn } from '@/lib/utils';

interface HistoryPanelProps {
  conversations: Conversation[];
  isLoading: boolean;
  activeId: string | null;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
}

/** 「历史」抽屉面板：会话列表，hover 显删除（删除前 ConfirmDialog 二次确认） */
export function HistoryPanel({
  conversations,
  isLoading,
  activeId,
  onSelect,
  onDelete,
}: HistoryPanelProps): JSX.Element {
  const [pendingDelete, setPendingDelete] = useState<Conversation | null>(null);

  return (
    <div className="flex w-72 shrink-0 flex-col border-r border-border bg-card">
      <div className="flex h-14 shrink-0 items-center border-b border-border px-4">
        <h2 className="text-sm font-semibold">会话历史</h2>
      </div>
      <ScrollArea className="flex-1">
        <div className="space-y-1 p-2">
          {isLoading && (
            <div className="flex items-center justify-center py-8 text-muted-foreground">
              <Loader2 className="h-4 w-4 animate-spin" />
            </div>
          )}
          {!isLoading && conversations.length === 0 && (
            <p className="px-3 py-8 text-center text-xs text-muted-foreground">
              暂无历史会话
            </p>
          )}
          {conversations.map((c) => (
            <div
              key={c.id}
              className={cn(
                'group relative rounded-lg transition-soft',
                c.id === activeId ? 'bg-accent' : 'hover:bg-muted',
              )}
            >
              <button
                type="button"
                className="block w-full px-3 py-2 pr-9 text-left"
                onClick={() => onSelect(c.id)}
              >
                <p
                  className={cn(
                    'truncate text-sm',
                    c.id === activeId ? 'font-medium text-primary' : 'text-foreground',
                  )}
                >
                  {c.title ?? '未命名对话'}
                </p>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {formatRelativeTime(c.updated_at ?? c.created_at)}
                </p>
              </button>
              <button
                type="button"
                aria-label="删除会话"
                className="absolute right-2 top-1/2 -translate-y-1/2 rounded-md p-1.5 text-muted-foreground opacity-0 transition-soft hover:bg-destructive/10 hover:text-destructive focus-visible:opacity-100 group-hover:opacity-100"
                onClick={() => setPendingDelete(c)}
              >
                <Trash2 className="h-3.5 w-3.5" />
              </button>
            </div>
          ))}
        </div>
      </ScrollArea>
      <ConfirmDialog
        open={pendingDelete !== null}
        title="删除会话"
        description={`确定删除「${pendingDelete?.title ?? '未命名对话'}」吗？删除后不可恢复。`}
        confirmLabel="删除"
        destructive
        onOpenChange={(open) => {
          if (!open) {
            setPendingDelete(null);
          }
        }}
        onConfirm={() => {
          if (pendingDelete !== null) {
            onDelete(pendingDelete.id);
          }
          setPendingDelete(null);
        }}
      />
    </div>
  );
}
