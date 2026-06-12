import { useState } from 'react';
import { Loader2, ScanSearch } from 'lucide-react';

import type { WikiLintResult } from '@/api/types';
import { Markdown } from '@/components/Markdown';
import { StatsCards } from '@/components/home/StatsCards';
import { SourcePanel } from '@/components/home/SourcePanel';
import { WikiPanel } from '@/components/home/WikiPanel';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { ScrollArea } from '@/components/ui/scroll-area';
import { useWikiLint } from '@/hooks/useWiki';

function severityVariant(severity?: string): 'destructive' | 'warning' | 'secondary' {
  if (severity === 'error' || severity === 'high') {
    return 'destructive';
  }
  if (severity === 'warning' || severity === 'medium') {
    return 'warning';
  }
  return 'secondary';
}

function LintReport({ result }: { result: WikiLintResult }): JSX.Element {
  const issues = result.issues ?? [];
  const hasReport = result.report !== undefined && result.report !== '';
  if (!hasReport && issues.length === 0) {
    return <p className="text-sm text-muted-foreground">巡检完成，未发现问题。</p>;
  }
  return (
    <div className="space-y-4">
      {hasReport && <Markdown content={result.report ?? ''} />}
      {issues.length > 0 && (
        <div className="space-y-2">
          {issues.map((issue, index) => (
            <div
              key={`${issue.page_slug ?? 'global'}-${index}`}
              className="flex items-start gap-2 rounded-lg border border-border px-3 py-2"
            >
              <Badge variant={severityVariant(issue.severity)}>{issue.severity ?? 'info'}</Badge>
              <div className="min-w-0 flex-1">
                {issue.page_slug !== undefined && (
                  <p className="font-mono text-xs text-muted-foreground">{issue.page_slug}</p>
                )}
                <p className="text-sm">{issue.message}</p>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/** 首页：知识库总览（统计卡 + 文档上传/列表 + wiki 列表 + 知识巡检） */
export function HomePage(): JSX.Element {
  const lint = useWikiLint();
  const [lintOpen, setLintOpen] = useState(false);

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
            巡检失败：{lint.error instanceof Error ? lint.error.message : '未知错误'}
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
            {lint.data !== undefined && <LintReport result={lint.data} />}
          </ScrollArea>
        </DialogContent>
      </Dialog>
    </div>
  );
}
