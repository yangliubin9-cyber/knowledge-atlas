import { useRef, useState } from 'react';
import {
  CheckCircle2,
  FileUp,
  Loader2,
  RefreshCw,
  Trash2,
  Upload,
  XCircle,
} from 'lucide-react';

import type { Source, SourceStatus } from '@/api/types';
import { ConfirmDialog } from '@/components/ConfirmDialog';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { useAppSettings } from '@/hooks/useSettings';
import { useDeleteSource, useReingestSource, useSources, useUploadSource } from '@/hooks/useSources';
import { cn, formatBytes, formatRelativeTime, getErrorMessage } from '@/lib/utils';

/** 设置接口未返回白名单时的兜底（与后端默认配置一致，不含点） */
const DEFAULT_ALLOWED_EXTENSIONS = ['pdf', 'txt', 'md', 'docx'];

function isAccepted(file: File, allowedExtensions: string[]): boolean {
  const name = file.name.toLowerCase();
  return allowedExtensions.some((ext) => name.endsWith(`.${ext}`));
}

function StatusBadge({ status }: { status: SourceStatus }): JSX.Element {
  switch (status) {
    case 'pending':
      return (
        <Badge variant="secondary">
          <Loader2 className="h-3 w-3 animate-spin" />
          等待处理
        </Badge>
      );
    case 'processing':
      return (
        <Badge variant="secondary">
          <Loader2 className="h-3 w-3 animate-spin" />
          入库中
        </Badge>
      );
    case 'completed':
      return (
        <Badge variant="success">
          <CheckCircle2 className="h-3 w-3" />
          已完成
        </Badge>
      );
    case 'failed':
      return (
        <Badge variant="destructive">
          <XCircle className="h-3 w-3" />
          失败
        </Badge>
      );
  }
}

function SourceRow({ source }: { source: Source }): JSX.Element {
  const reingest = useReingestSource();
  const del = useDeleteSource();
  const [confirmOpen, setConfirmOpen] = useState(false);

  return (
    <div className="flex items-start gap-3 rounded-lg border border-border bg-card px-4 py-3">
      <FileUp className="mt-0.5 h-4 w-4 shrink-0 text-muted-foreground" />
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-2">
          <p className="truncate text-sm font-medium">{source.title || source.original_filename}</p>
          <StatusBadge status={source.status} />
        </div>
        <p className="mt-0.5 text-xs text-muted-foreground">
          {source.original_filename} · {formatBytes(source.size_bytes)} ·{' '}
          {formatRelativeTime(source.created_at)}
        </p>
        {source.status === 'failed' && source.error_message !== null && (
          <p className="mt-1 text-xs text-destructive">{source.error_message}</p>
        )}
        {source.summary !== null && source.summary !== '' && (
          <p className="mt-1 line-clamp-2 text-xs text-muted-foreground">{source.summary}</p>
        )}
      </div>
      <div className="flex shrink-0 items-center gap-1">
        {(source.status === 'completed' || source.status === 'failed') && (
          <Button
            variant="ghost"
            size="icon-sm"
            title="重新入库"
            disabled={reingest.isPending}
            onClick={() => reingest.mutate(source.id)}
          >
            <RefreshCw className={cn('h-3.5 w-3.5', reingest.isPending && 'animate-spin')} />
          </Button>
        )}
        <Button
          variant="ghost"
          size="icon-sm"
          title="删除文档"
          className="hover:bg-destructive/10 hover:text-destructive"
          onClick={() => setConfirmOpen(true)}
        >
          <Trash2 className="h-3.5 w-3.5" />
        </Button>
      </div>
      <ConfirmDialog
        open={confirmOpen}
        title="删除文档"
        description={`确定删除「${source.title || source.original_filename}」吗？相关 wiki 内容可能需要重新巡检。`}
        confirmLabel="删除"
        destructive
        pending={del.isPending}
        onOpenChange={setConfirmOpen}
        onConfirm={() => {
          del.mutate(source.id, { onSuccess: () => setConfirmOpen(false) });
        }}
      />
    </div>
  );
}

/** 上传文档（按钮 + 拖拽区）+ 文档列表（状态轮询） */
export function SourcePanel(): JSX.Element {
  const sourcesQuery = useSources();
  const settingsQuery = useAppSettings();
  const upload = useUploadSource();
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  // 白名单单一来源：GET /settings 的 upload_allowed_extensions；未返回时兜底默认值
  const configuredExtensions = settingsQuery.data?.upload_allowed_extensions ?? [];
  const allowedExtensions =
    configuredExtensions.length > 0 ? configuredExtensions : DEFAULT_ALLOWED_EXTENSIONS;

  const handleFiles = (files: FileList | File[]): void => {
    setUploadError(null);
    for (const file of Array.from(files)) {
      if (!isAccepted(file, allowedExtensions)) {
        setUploadError(
          `不支持的文件类型：${file.name}（仅支持 ${allowedExtensions.join(' / ')}）`,
        );
        continue;
      }
      upload.mutate(file, {
        onError: (err) => {
          setUploadError(getErrorMessage(err, '上传失败'));
        },
      });
    }
  };

  const sources = sourcesQuery.data?.items ?? [];

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>文档</CardTitle>
        <Button size="sm" onClick={() => inputRef.current?.click()} disabled={upload.isPending}>
          {upload.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : <Upload className="h-4 w-4" />}
          上传文档
        </Button>
      </CardHeader>
      <CardContent className="space-y-3">
        <input
          ref={inputRef}
          type="file"
          name="file"
          aria-label="选择上传文件"
          multiple
          accept={allowedExtensions.map((ext) => `.${ext}`).join(',')}
          className="hidden"
          onChange={(e) => {
            if (e.target.files !== null) {
              handleFiles(e.target.files);
            }
            e.target.value = '';
          }}
        />
        <button
          type="button"
          className={cn(
            'flex w-full flex-col items-center justify-center gap-1.5 rounded-xl border-2 border-dashed px-4 py-8 transition-soft',
            dragOver
              ? 'border-primary bg-accent'
              : 'border-border bg-background hover:border-primary/40 hover:bg-muted/60',
          )}
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleFiles(e.dataTransfer.files);
          }}
        >
          <Upload className="h-5 w-5 text-muted-foreground" />
          <p className="text-sm text-foreground">拖拽文件到此处，或点击选择</p>
          <p className="text-xs text-muted-foreground">
            支持 {allowedExtensions.map((ext) => ext.toUpperCase()).join(' / ')}
          </p>
        </button>
        {uploadError !== null && <p className="text-xs text-destructive">{uploadError}</p>}

        {sourcesQuery.isLoading && (
          <div className="space-y-2">
            <Skeleton className="h-16 w-full" />
            <Skeleton className="h-16 w-full" />
          </div>
        )}
        {sourcesQuery.isError && (
          <div className="flex items-center justify-between rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
            <p className="text-sm text-destructive">文档列表加载失败</p>
            <Button variant="outline" size="sm" onClick={() => void sourcesQuery.refetch()}>
              重试
            </Button>
          </div>
        )}
        {!sourcesQuery.isLoading && !sourcesQuery.isError && sources.length === 0 && (
          <p className="py-2 text-center text-sm text-muted-foreground">
            还没有文档，上传第一份资料开始构建知识库。
          </p>
        )}
        <div className="space-y-2">
          {sources.map((source) => (
            <SourceRow key={source.id} source={source} />
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
