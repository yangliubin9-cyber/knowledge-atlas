import { memo } from 'react';

import type { Citation } from '@/api/types';
import { Markdown } from '@/components/Markdown';
import { Badge } from '@/components/ui/badge';

/** memo：SSE 流式期间每个 delta 只重渲染流式中的气泡，历史消息不重渲染 */
export const UserBubble = memo(function UserBubble({
  content,
}: {
  content: string;
}): JSX.Element {
  return (
    <div className="flex justify-end">
      <div className="max-w-[75%] whitespace-pre-wrap rounded-2xl rounded-br-md bg-accent px-4 py-2.5 text-sm leading-relaxed text-foreground">
        {content}
      </div>
    </div>
  );
});

function CitationList({ citations }: { citations: Citation[] }): JSX.Element {
  return (
    <div className="mt-3 flex flex-wrap items-center gap-1.5 border-t border-border pt-3">
      <span className="text-xs text-muted-foreground">引用：</span>
      {citations.map((c) => (
        <Badge key={c.slug} variant="default" title={c.slug}>
          {c.title}
        </Badge>
      ))}
    </div>
  );
}

interface AssistantBubbleProps {
  content: string;
  citations: Citation[];
  /** 流式中：末尾显示闪烁光标 */
  streaming?: boolean;
}

export const AssistantBubble = memo(function AssistantBubble({
  content,
  citations,
  streaming = false,
}: AssistantBubbleProps): JSX.Element {
  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] rounded-2xl rounded-bl-md border border-border bg-card px-4 py-3 shadow-sm">
        {content === '' && streaming ? (
          <p className="text-sm text-muted-foreground">正在思考…</p>
        ) : (
          <Markdown content={content} />
        )}
        {streaming && content !== '' && (
          <span
            className="ml-0.5 inline-block h-4 w-[2px] translate-y-0.5 animate-caret bg-primary"
            aria-hidden="true"
          />
        )}
        {citations.length > 0 && <CitationList citations={citations} />}
      </div>
    </div>
  );
});
