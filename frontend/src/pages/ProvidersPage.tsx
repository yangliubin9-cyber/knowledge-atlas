import { useState } from 'react';
import { Plus } from 'lucide-react';

import type { LlmProvider } from '@/api/types';
import { ProviderCard } from '@/components/providers/ProviderCard';
import { ProviderFormDialog } from '@/components/providers/ProviderFormDialog';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { useProviders } from '@/hooks/useProviders';

export function ProvidersPage(): JSX.Element {
  const providersQuery = useProviders();
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editing, setEditing] = useState<LlmProvider | null>(null);

  const providers = providersQuery.data?.items ?? [];

  const openCreate = (): void => {
    setEditing(null);
    setDialogOpen(true);
  };

  const openEdit = (provider: LlmProvider): void => {
    setEditing(provider);
    setDialogOpen(true);
  };

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-5xl space-y-6 p-6 lg:p-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold">供应商</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              管理 LLM API 接入（OpenAI 兼容 / Anthropic），对话与 embedding 走这里配置的服务。
            </p>
          </div>
          <Button onClick={openCreate}>
            <Plus className="h-4 w-4" />
            添加供应商
          </Button>
        </div>

        {providersQuery.isLoading && (
          <div className="grid gap-4 md:grid-cols-2">
            <Skeleton className="h-52 w-full" />
            <Skeleton className="h-52 w-full" />
          </div>
        )}
        {providersQuery.isError && (
          <div className="flex items-center justify-between rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
            <p className="text-sm text-destructive">供应商列表加载失败</p>
            <Button variant="outline" size="sm" onClick={() => void providersQuery.refetch()}>
              重试
            </Button>
          </div>
        )}
        {!providersQuery.isLoading && !providersQuery.isError && providers.length === 0 && (
          <div className="rounded-xl border border-dashed border-border py-16 text-center">
            <p className="text-sm text-muted-foreground">
              还没有供应商，点击右上角「添加供应商」接入第一个 LLM 服务。
            </p>
          </div>
        )}
        <div className="grid gap-4 md:grid-cols-2">
          {providers.map((provider) => (
            <ProviderCard key={provider.id} provider={provider} onEdit={openEdit} />
          ))}
        </div>
      </div>

      <ProviderFormDialog open={dialogOpen} provider={editing} onOpenChange={setDialogOpen} />
    </div>
  );
}
