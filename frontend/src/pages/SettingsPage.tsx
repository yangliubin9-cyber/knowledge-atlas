import { useState } from 'react';
import { Loader2, Monitor, Moon, Sun, type LucideIcon } from 'lucide-react';

import { TOP_K_MAX, TOP_K_MIN, type AppSettings } from '@/api/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Skeleton } from '@/components/ui/skeleton';
import { useProviders } from '@/hooks/useProviders';
import { useAppSettings, useUpdateSettings } from '@/hooks/useSettings';
import { APP_VERSION, DISPLAY_NAME, PRODUCT_NAME } from '@/lib/config';
import { cn, getErrorMessage } from '@/lib/utils';
import { useThemeStore, type ThemeMode } from '@/stores/themeStore';

const THEME_OPTIONS: { mode: ThemeMode; label: string; icon: LucideIcon }[] = [
  { mode: 'light', label: '亮色', icon: Sun },
  { mode: 'dark', label: '暗色', icon: Moon },
  { mode: 'system', label: '跟随系统', icon: Monitor },
];

/**
 * 「跟随默认供应商」选项的哨兵值（Radix SelectItem 不允许空字符串 value）；
 * 选中后写入 null，后端会回退到供应商页星标（is_default）的供应商。
 */
const FOLLOW_DEFAULT_PROVIDER = '__follow_default_provider__';

/**
 * 模型与检索表单：本地只存用户改动（draft），渲染期与服务端数据合并派生；
 * top_k 越界等校验交给后端 422，错误经 getErrorMessage 统一展示。
 */
function ModelSettingsForm(): JSX.Element {
  const settingsQuery = useAppSettings();
  const updateSettings = useUpdateSettings();
  const providersQuery = useProviders();
  const [draft, setDraft] = useState<Partial<AppSettings>>({});
  const [saved, setSaved] = useState(false);

  if (settingsQuery.isError) {
    return (
      <div className="flex items-center justify-between rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3">
        <p className="text-sm text-destructive">设置加载失败</p>
        <Button variant="outline" size="sm" onClick={() => void settingsQuery.refetch()}>
          重试
        </Button>
      </div>
    );
  }
  if (settingsQuery.data === undefined) {
    return (
      <div className="space-y-3">
        <Skeleton className="h-9 w-full" />
        <Skeleton className="h-9 w-full" />
        <Skeleton className="h-9 w-full" />
      </div>
    );
  }

  const form = { ...settingsQuery.data, ...draft };
  const providers = providersQuery.data?.items ?? [];
  const chatProvider = providers.find((p) => p.id === form.default_provider_id);
  const embeddingProvider = providers.find((p) => p.id === form.embedding_provider_id);
  // 供应商页星标（is_default）的供应商：设置为空时后端对话会回退到它
  const starredProvider = providers.find((p) => p.is_default);
  const followPlaceholder =
    starredProvider !== undefined ? `跟随默认供应商（${starredProvider.name}）` : '未设置';

  const handleSave = (): void => {
    setSaved(false);
    updateSettings.mutate(draft, {
      onSuccess: () => {
        setDraft({});
        setSaved(true);
      },
    });
  };

  return (
    <>
      <div className="grid gap-1.5">
        <Label>默认对话供应商</Label>
        <Select
          value={form.default_provider_id ?? ''}
          onValueChange={(v) =>
            setDraft((d) => ({
              ...d,
              default_provider_id: v === FOLLOW_DEFAULT_PROVIDER ? null : v,
              default_model: null,
            }))
          }
        >
          <SelectTrigger>
            <SelectValue placeholder={followPlaceholder} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={FOLLOW_DEFAULT_PROVIDER}>跟随默认供应商</SelectItem>
            {providers.map((p) => (
              <SelectItem key={p.id} value={p.id}>
                {p.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <p className="text-xs text-muted-foreground">
          未指定时跟随供应商页星标的默认供应商。
        </p>
      </div>
      <div className="grid gap-1.5">
        <Label>默认对话模型</Label>
        <Select
          value={form.default_model ?? ''}
          onValueChange={(v) => setDraft((d) => ({ ...d, default_model: v }))}
          disabled={chatProvider === undefined || chatProvider.models.length === 0}
        >
          <SelectTrigger>
            <SelectValue placeholder={chatProvider === undefined ? '先选择供应商' : '选择模型'} />
          </SelectTrigger>
          <SelectContent>
            {(chatProvider?.models ?? []).map((m) => (
              <SelectItem key={m} value={m}>
                {m}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      <div className="grid gap-1.5">
        <Label>Embedding 供应商</Label>
        <Select
          value={form.embedding_provider_id ?? ''}
          onValueChange={(v) =>
            setDraft((d) => ({
              ...d,
              embedding_provider_id: v === FOLLOW_DEFAULT_PROVIDER ? null : v,
              embedding_model: null,
            }))
          }
        >
          <SelectTrigger>
            <SelectValue placeholder={followPlaceholder} />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={FOLLOW_DEFAULT_PROVIDER}>跟随默认供应商</SelectItem>
            {providers.map((p) => (
              <SelectItem key={p.id} value={p.id}>
                {p.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <p className="text-xs text-muted-foreground">
          未指定时跟随供应商页星标的默认供应商。
        </p>
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="s-embed-model">Embedding 模型</Label>
        <Input
          id="s-embed-model"
          value={form.embedding_model ?? ''}
          placeholder={embeddingProvider?.embedding_model ?? 'text-embedding-3-small'}
          onChange={(e) =>
            setDraft((d) => ({
              ...d,
              embedding_model: e.target.value !== '' ? e.target.value : null,
            }))
          }
        />
      </div>
      <div className="grid gap-1.5">
        <Label htmlFor="s-topk">检索 top_k</Label>
        <Input
          id="s-topk"
          type="number"
          min={TOP_K_MIN}
          max={TOP_K_MAX}
          value={form.retrieval_top_k ?? ''}
          onChange={(e) =>
            setDraft((d) => ({
              ...d,
              retrieval_top_k: e.target.value !== '' ? Number(e.target.value) : null,
            }))
          }
        />
        <p className="text-xs text-muted-foreground">
          问答时检索的知识片段数量（{TOP_K_MIN}-{TOP_K_MAX}）。
        </p>
      </div>
      <div className="flex items-center gap-3 pt-1">
        <Button onClick={handleSave} disabled={updateSettings.isPending}>
          {updateSettings.isPending && <Loader2 className="h-4 w-4 animate-spin" />}
          保存
        </Button>
        {saved && !updateSettings.isPending && <span className="text-sm text-success">已保存</span>}
        {updateSettings.isError && (
          <span className="text-sm text-destructive">
            保存失败：{getErrorMessage(updateSettings.error, '未知错误')}
          </span>
        )}
      </div>
    </>
  );
}

export function SettingsPage(): JSX.Element {
  const { mode, setMode } = useThemeStore();

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-2xl space-y-6 p-6 lg:p-8">
        <div>
          <h1 className="text-xl font-semibold">设置</h1>
          <p className="mt-1 text-sm text-muted-foreground">外观、默认模型与检索参数。</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>外观</CardTitle>
            <CardDescription>主题模式即时生效，偏好保存在本机。</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-2">
              {THEME_OPTIONS.map(({ mode: m, label, icon: Icon }) => (
                <button
                  key={m}
                  type="button"
                  className={cn(
                    'flex flex-col items-center gap-1.5 rounded-xl border px-3 py-4 text-sm transition-soft',
                    mode === m
                      ? 'border-primary bg-accent font-medium text-primary'
                      : 'border-border text-muted-foreground hover:bg-muted',
                  )}
                  onClick={() => setMode(m)}
                >
                  <Icon className="h-5 w-5" />
                  {label}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>模型与检索</CardTitle>
            <CardDescription>
              默认对话模型与 embedding 模型；未设置时跟随供应商页星标的默认供应商，对话页右上角可临时切换。
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <ModelSettingsForm />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>关于</CardTitle>
          </CardHeader>
          <CardContent className="space-y-1.5 text-sm">
            <p>
              <span className="text-muted-foreground">产品：</span>
              {DISPLAY_NAME}（{PRODUCT_NAME}）
            </p>
            <p>
              <span className="text-muted-foreground">版本：</span>v{APP_VERSION}
            </p>
            <p className="text-muted-foreground">
              LLM 维护的个人知识库（Karpathy LLM-Wiki 模式）：文档 ingest 入库 → wiki 页面整合 →
              基于知识库的对话问答与巡检。
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
