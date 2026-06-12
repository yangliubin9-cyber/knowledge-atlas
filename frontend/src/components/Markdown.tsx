import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

import { cn } from '@/lib/utils';

interface MarkdownProps {
  content: string;
  className?: string;
  /**
   * wiki 内链点击回调：href 为相对 slug（如 `ingest-flow`、`./ingest-flow`）时
   * 阻止默认导航并回调；不传时保持原生链接行为（聊天气泡场景）。
   */
  onWikiLink?: (slug: string) => void;
}

/**
 * 提取 wiki 内链 slug：纯相对路径（不含协议、不以 / 或 # 开头）视为站内 wiki slug。
 * 返回 null 表示不是 wiki 内链（外链 / 锚点 / 绝对路径 / mailto 等）。
 */
function extractWikiSlug(href: string): string | null {
  if (href === '' || href.startsWith('/') || href.startsWith('#') || href.includes('://')) {
    return null;
  }
  // mailto: / tel: / data: 等协议链接
  if (/^[a-z][a-z0-9+.-]*:/i.test(href)) {
    return null;
  }
  const slug = href.replace(/^\.\//, '').split(/[?#]/)[0];
  return slug !== '' ? slug : null;
}

/** AI 回复 / wiki 阅读视图统一 markdown 渲染（GFM：表格、任务列表、删除线） */
export function Markdown({ content, className, onWikiLink }: MarkdownProps): JSX.Element {
  return (
    <div className={cn('markdown-body', className)}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          a: ({ href, title, children }) => {
            const url = href ?? '';
            const slug = onWikiLink !== undefined ? extractWikiSlug(url) : null;
            if (slug !== null && onWikiLink !== undefined) {
              return (
                <a
                  href={url}
                  title={title}
                  onClick={(event) => {
                    event.preventDefault();
                    onWikiLink(slug);
                  }}
                >
                  {children}
                </a>
              );
            }
            const isExternal = /^https?:\/\//i.test(url);
            if (isExternal) {
              return (
                <a href={url} title={title} target="_blank" rel="noopener noreferrer">
                  {children}
                </a>
              );
            }
            return (
              <a href={url} title={title}>
                {children}
              </a>
            );
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
