import { useState } from 'react';
import { Loader2, Pencil, RefreshCw, Star, Trash2, Zap } from 'lucide-react';

import type { LlmProvider, ProviderTestResult } from '@/api/types';
import { ConfirmDialog } from '@/components/ConfirmDialog';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardFooter, CardHeader } from '@/components/ui/card';
import { Switch } from '@/components/ui/switch';
import {
  useDeleteProvider,
  useRefreshProviderModels,
  useTestProvider,
  useUpdateProvider,
} from '@/hooks/useProviders';
import { cn } from '@/lib/utils';

const MAX_MODEL_BADGES = 6;

interface ProviderCardProps {
  provider: LlmProvider;
  onEdit: (provider: LlmProvider) => void;
}

export function ProviderCard({ provider, onEdit }: ProviderCardProps): JSX.Element {
  const update = useUpdateProvider();
  const del = useDeleteProvider();
  const test = useTestProvider();
  const refresh = useRefreshProviderModels();
  const [testResult, setTestResult] = useState<ProviderTestResult | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);

  const visibleModels = provider.models.slice(0, MAX_MODEL_BADGES);
  const hiddenCount = provider.models.length - visibleModels.length;

  return (
    <Card className={cn(!provider.enabled && 'opacity-70')}>
      <CardHeader className="flex-row items-start justify-between space-y-0">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h3 className="truncate text-base font-semibold">{provider.name}</h3>
            {provider.is_default && (
              <Star className="h-4 w-4 shrink-0 fill-warning text-warning" aria-label="默认供应商" />
            )}
            <Badge variant="secondary">{provider.type}</Badge>
          </div>
          <p className="mt-1 truncate font-mono text-xs text-muted-foreground" title={provider.base_url}>
            {provider.base_url}
          </p>
          <p className="mt-0.5 font-mono text-xs text-muted-foreground">{provider.api_key_masked}</p>
        </div>
        <Switch
          checked={provider.enabled}
          disabled={update.isPending}
          onCheckedChange={(enabled) => update.mutate({ id: provider.id, patch: { enabled } })}
          aria-label="启用开关"
        />
      </CardHeader>
      <CardContent>
        <div className="flex flex-wrap gap-1.5">
          {provider.models.length === 0 && (
            <span className="text-xs text-muted-foreground">暂无模型，点击「刷新模型」获取</span>
          )}
          {visibleModels.map((model) => (
            <Badge key={model} variant={model === provider.default_model ? 'default' : 'outline'}>
              {model}
            </Badge>
          ))}
          {hiddenCount > 0 && <Badge variant="outline">+{hiddenCount}</Badge>}
        </div>
        {provider.embedding_model !== null && provider.embedding_model !== '' && (
          <p className="mt-2 text-xs text-muted-foreground">
            Embedding：<span className="font-mono">{provider.embedding_model}</span>
          </p>
        )}
        {testResult !== null && (
          <p
            className={cn(
              'mt-2 text-xs',
              testResult.ok ? 'text-success' : 'text-destructive',
            )}
          >
            {testResult.ok
              ? `连接正常，延迟 ${testResult.latency_ms ?? '-'} ms`
              : `测试失败：${testResult.error ?? '未知错误'}`}
          </p>
        )}
      </CardContent>
      <CardFooter className="gap-2">
        <Button
          variant="outline"
          size="sm"
          disabled={test.isPending}
          onClick={() => {
            setTestResult(null);
            test.mutate(provider.id, {
              onSuccess: (result) => setTestResult(result),
              onError: (err) =>
                setTestResult({
                  ok: false,
                  latency_ms: null,
                  error: err instanceof Error ? err.message : '请求失败',
                }),
            });
          }}
        >
          {test.isPending ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Zap className="h-3.5 w-3.5" />}
          测试
        </Button>
        <Button
          variant="outline"
          size="sm"
          disabled={refresh.isPending}
          onClick={() => refresh.mutate(provider.id)}
        >
          <RefreshCw className={cn('h-3.5 w-3.5', refresh.isPending && 'animate-spin')} />
          刷新模型
        </Button>
        <div className="flex-1" />
        <Button variant="ghost" size="icon-sm" title="编辑" onClick={() => onEdit(provider)}>
          <Pencil className="h-3.5 w-3.5" />
        </Button>
        <Button
          variant="ghost"
          size="icon-sm"
          title="删除"
          className="hover:bg-destructive/10 hover:text-destructive"
          onClick={() => setConfirmOpen(true)}
        >
          <Trash2 className="h-3.5 w-3.5" />
        </Button>
      </CardFooter>
      <ConfirmDialog
        open={confirmOpen}
        title="删除供应商"
        description={`确定删除「${provider.name}」吗？使用该供应商的对话将无法继续。`}
        confirmLabel="删除"
        destructive
        pending={del.isPending}
        onOpenChange={setConfirmOpen}
        onConfirm={() => {
          del.mutate(provider.id, { onSuccess: () => setConfirmOpen(false) });
        }}
      />
    </Card>
  );
}
