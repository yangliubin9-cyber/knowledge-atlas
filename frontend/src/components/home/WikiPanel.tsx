import { useMemo, useState } from 'react';
import { BookOpen, Loader2 } from 'lucide-react';

import type { WikiPageSummary } from '@/api/types';
import { Markdown } from '@/components/Markdown';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Skeleton } from '@/components/ui/skeleton';
import { useWikiPage, useWikiPages } from '@/hooks/useWiki';
import { formatRelativeTime } from '@/lib/utils';

function groupByKind(items: WikiPageSummary[]): Map<string, WikiPageSummary[]> {
  const groups = new Map<string, WikiPageSummary[]>();
  for (const item of items) {
    const kind = item.kind !== '' ? item.kind : 'other';
    const list = groups.get(kind);
    if (list === undefined) {
      groups.set(kind, [item]);
    } else {
      list.push(item);
    }
  }
  return groups;
}

/** wiki 页面列表（按 kind 分组）+ 点击弹层 markdown 阅读视图 */
export function WikiPanel(): JSX.Element {
  const pagesQuery = useWikiPages();
  const [activeSlug, setActiveSlug] = useState<string | null>(null);
  const pageQuery = useWikiPage(activeSlug);

  const items = pagesQuery.data?.items ?? [];
  const groups = useMemo(() => groupByKind(pagesQuery.data?.items ?? []), [pagesQuery.data]);

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>Wiki 页面</CardTitle>
        <span className="text-xs text-muted-foreground">
          共 {pagesQuery.data?.total ?? 0} 页
        </span>
      </CardHeader>
      <CardContent className="space-y-5">
        {pagesQuery.isLoading && (
          <div className="space-y-2">
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-full" />
            <Skeleton className="h-8 w-2/3" />
          </div>
        )}
        {pagesQuery.isError && (
          <div className="flex items-center justify-between rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
            <p className="text-sm text-destructive">Wiki 列表加载失败</p>
            <Button variant="outline" size="sm" onClick={() => void pagesQuery.refetch()}>
              重试
            </Button>
          </div>
        )}
        {!pagesQuery.isLoading && !pagesQuery.isError && items.length === 0 && (
          <p className="py-2 text-center text-sm text-muted-foreground">
            暂无 wiki 页面，上传文档入库后将自动生成。
          </p>
        )}
        {Array.from(groups.entries()).map(([kind, pages]) => (
          <div key={kind}>
            <div className="mb-2 flex items-center gap-2">
              <Badge variant="default">{kind}</Badge>
              <span className="text-xs text-muted-foreground">{pages.length} 页</span>
            </div>
            <div className="grid gap-1.5 sm:grid-cols-2">
              {pages.map((page) => (
                <button
                  key={page.slug}
                  type="button"
                  className="flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-2 text-left transition-soft hover:border-primary/40 hover:bg-accent"
                  onClick={() => setActiveSlug(page.slug)}
                >
                  <BookOpen className="h-3.5 w-3.5 shrink-0 text-primary" />
                  <span className="min-w-0 flex-1 truncate text-sm">{page.title}</span>
                  {page.updated_at !== undefined && (
                    <span className="shrink-0 text-xs text-muted-foreground">
                      {formatRelativeTime(page.updated_at)}
                    </span>
                  )}
                </button>
              ))}
            </div>
          </div>
        ))}
      </CardContent>

      <Dialog open={activeSlug !== null} onOpenChange={(open) => !open && setActiveSlug(null)}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              {pageQuery.data?.title ?? '加载中…'}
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
            {pageQuery.isError && (
              <p className="py-6 text-center text-sm text-destructive">页面加载失败</p>
            )}
            {pageQuery.data !== undefined && <Markdown content={pageQuery.data.content} />}
          </ScrollArea>
        </DialogContent>
      </Dialog>
    </Card>
  );
}
