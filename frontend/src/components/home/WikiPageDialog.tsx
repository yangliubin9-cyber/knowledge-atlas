import { Loader2 } from 'lucide-react';

import { ApiError } from '@/api/client';
import { Markdown } from '@/components/Markdown';
import { Badge } from '@/components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { useWikiPage } from '@/hooks/useWiki';

interface WikiPageDialogProps {
  /** null = 关闭 */
  slug: string | null;
  /** 关闭（null）或弹层内点击 wiki 内链时切换 slug */
  onSlugChange: (slug: string | null) => void;
}

/**
 * wiki 阅读弹层：markdown 渲染 + 页内 wiki 内链原地切换；
 * slug 不存在（404）时弹层内展示轻提示，不跳路由。
 */
export function WikiPageDialog({ slug, onSlugChange }: WikiPageDialogProps): JSX.Element {
  const pageQuery = useWikiPage(slug);
  const notFound = pageQuery.error instanceof ApiError && pageQuery.error.status === 404;

  return (
    <Dialog open={slug !== null} onOpenChange={(open) => !open && onSlugChange(null)}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            {pageQuery.data !== undefined
              ? pageQuery.data.title
              : pageQuery.isError
                ? notFound
                  ? '页面不存在'
                  : '页面加载失败'
                : '加载中…'}
            {pageQuery.data !== undefined && (
              <Badge variant="default">{pageQuery.data.kind}</Badge>
            )}
          </DialogTitle>
        </DialogHeader>
        <ScrollArea className="max-h-[60vh] pr-3">
          {pageQuery.isLoading && (
            <div className="flex items-center justify-center py-10 text-muted-foreground">
              <Loader2 className="h-5 w-5 animate-spin" />
            </div>
          )}
          {notFound && (
            <p className="py-6 text-center text-sm text-muted-foreground">
              页面不存在：{slug}
            </p>
          )}
          {pageQuery.isError && !notFound && (
            <p className="py-6 text-center text-sm text-destructive">页面加载失败</p>
          )}
          {pageQuery.data !== undefined && (
            <Markdown
              content={pageQuery.data.content}
              onWikiLink={(next) => onSlugChange(next)}
            />
          )}
        </ScrollArea>
      </DialogContent>
    </Dialog>
  );
}
