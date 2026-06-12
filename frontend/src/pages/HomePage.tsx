import { useState } from 'react';
import { Loader2, ScanSearch } from 'lucide-react';

import { Markdown } from '@/components/Markdown';
import { StatsCards } from '@/components/home/StatsCards';
import { SourcePanel } from '@/components/home/SourcePanel';
import { WikiPageDialog } from '@/components/home/WikiPageDialog';
import { WikiPanel } from '@/components/home/WikiPanel';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { useWikiLint } from '@/hooks/useWiki';
import { getErrorMessage } from '@/lib/utils';

/** 首页：知识库总览（统计卡 + 文档上传/列表 + wiki 列表 + 知识巡检） */
export function HomePage(): JSX.Element {
  const lint = useWikiLint();
  const [lintOpen, setLintOpen] = useState(false);
  const [wikiSlug, setWikiSlug] = useState<string | null>(null);

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-6xl space-y-6 p-6 lg:p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold">知识库总览</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              上传资料入库，由 LLM 整合为 wiki 页面，对话时引用。
            </p>
          </div>
          <Button
            variant="outline"
            disabled={lint.isPending}
            onClick={() => {
              lint.mutate(undefined, { onSuccess: () => setLintOpen(true) });
            }}
          >
            {lint.isPending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <ScanSearch className="h-4 w-4" />
            )}
            知识巡检
          </Button>
        </div>

        {lint.isError && (
          <p className="text-sm text-destructive">
            巡检失败：{getErrorMessage(lint.error, '未知错误')}
          </p>
        )}

        <StatsCards />
        <SourcePanel />
        <WikiPanel />
      </div>

      <Dialog open={lintOpen} onOpenChange={setLintOpen}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>知识巡检报告</DialogTitle>
          </DialogHeader>
          <ScrollArea className="max-h-[60vh] pr-3">
            {lint.data !== undefined && (
              <Markdown content={lint.data.report} onWikiLink={setWikiSlug} />
            )}
          </ScrollArea>
        </DialogContent>
      </Dialog>

      {/* 巡检报告内 wiki 内链点击后在此弹层中阅读对应页面 */}
      <WikiPageDialog slug={wikiSlug} onSlugChange={setWikiSlug} />
    </div>
  );
}
