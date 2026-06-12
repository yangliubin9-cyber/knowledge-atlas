import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

import { cn } from '@/lib/utils';

interface MarkdownProps {
  content: string;
  className?: string;
}

/** AI 回复 / wiki 阅读视图统一 markdown 渲染（GFM：表格、任务列表、删除线） */
export function Markdown({ content, className }: MarkdownProps): JSX.Element {
  return (
    <div className={cn('markdown-body', className)}>
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
    </div>
  );
}
