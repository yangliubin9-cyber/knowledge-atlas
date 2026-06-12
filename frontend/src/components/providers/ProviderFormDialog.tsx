import { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';

import type { LlmProvider, LlmProviderInput, ProviderType } from '@/api/types';
import { Button } from '@/components/ui/button';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Switch } from '@/components/ui/switch';
import { Textarea } from '@/components/ui/textarea';
import { useCreateProvider, useUpdateProvider } from '@/hooks/useProviders';
import { getErrorMessage } from '@/lib/utils';

interface FormState {
  name: string;
  type: ProviderType;
  baseUrl: string;
  apiKey: string;
  modelsText: string;
  defaultModel: string;
  embeddingModel: string;
  isDefault: boolean;
}

const EMPTY_FORM: FormState = {
  name: '',
  type: 'openai-compatible',
  baseUrl: '',
  apiKey: '',
  modelsText: '',
  defaultModel: '',
  embeddingModel: '',
  isDefault: false,
};

function parseModels(text: string): string[] {
  return Array.from(
    new Set(
      text
        .split(/[,，\n]/)
        .map((s) => s.trim())
        .filter((s) => s !== ''),
    ),
  );
}

interface ProviderFormDialogProps {
  open: boolean;
  /** null = 新建；非 null = 编辑 */
  provider: LlmProvider | null;
  onOpenChange: (open: boolean) => void;
}

export function ProviderFormDialog({
  open,
  provider,
  onOpenChange,
}: ProviderFormDialogProps): JSX.Element {
  const create = useCreateProvider();
  const update = useUpdateProvider();
  const [form, setForm] = useState<FormState>(EMPTY_FORM);
  const [error, setError] = useState<string | null>(null);

  const isEdit = provider !== null;
  const pending = create.isPending || update.isPending;

  useEffect(() => {
    if (!open) {
      return;
    }
    setError(null);
    if (provider !== null) {
      setForm({
        name: provider.name,
        type: provider.type,
        baseUrl: provider.base_url,
        apiKey: '',
        modelsText: provider.models.join(', '),
        defaultModel: provider.default_model ?? '',
        embeddingModel: provider.embedding_model ?? '',
        isDefault: provider.is_default,
      });
    } else {
      setForm(EMPTY_FORM);
    }
  }, [open, provider]);

  const models = parseModels(form.modelsText);

  const handleSubmit = (): void => {
    setError(null);
    if (form.name.trim() === '') {
      setError('请填写供应商名称');
      return;
    }
    if (form.baseUrl.trim() === '') {
      setError('请填写 Base URL');
      return;
    }
    if (!isEdit && form.apiKey.trim() === '') {
      setError('请填写 API Key');
      return;
    }
    const payload: LlmProviderInput = {
      name: form.name.trim(),
      type: form.type,
      base_url: form.baseUrl.trim(),
      models,
      default_model: form.defaultModel !== '' ? form.defaultModel : null,
      embedding_model: form.embeddingModel.trim() !== '' ? form.embeddingModel.trim() : null,
      is_default: form.isDefault,
    };
    if (form.apiKey.trim() !== '') {
      payload.api_key = form.apiKey.trim();
    }
    const onError = (err: unknown): void => {
      setError(getErrorMessage(err, '保存失败'));
    };
    const onSuccess = (): void => onOpenChange(false);
    if (isEdit) {
      update.mutate({ id: provider.id, patch: payload }, { onSuccess, onError });
    } else {
      create.mutate(payload, { onSuccess, onError });
    }
  };

  return (
    <Dialog open={open} onOpenChange={(o) => !pending && onOpenChange(o)}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>{isEdit ? '编辑供应商' : '添加供应商'}</DialogTitle>
          <DialogDescription>
            配置 LLM API 接入信息，API Key 将在后端加密存储。
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          <div className="grid gap-1.5">
            <Label htmlFor="p-name">名称</Label>
            <Input
              id="p-name"
              value={form.name}
              placeholder="如 OpenRouter / 本地 Ollama"
              onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            />
          </div>
          <div className="grid gap-1.5">
            <Label>类型</Label>
            <Select
              value={form.type}
              onValueChange={(v) => setForm((f) => ({ ...f, type: v as ProviderType }))}
            >
              <SelectTrigger>
                <SelectValue placeholder="选择类型" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="openai-compatible">openai-compatible</SelectItem>
                <SelectItem value="anthropic">anthropic</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="p-url">Base URL</Label>
            <Input
              id="p-url"
              value={form.baseUrl}
              placeholder="https://api.example.com/v1"
              onChange={(e) => setForm((f) => ({ ...f, baseUrl: e.target.value }))}
            />
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="p-key">API Key</Label>
            <Input
              id="p-key"
              type="password"
              value={form.apiKey}
              placeholder={isEdit ? '留空表示不修改' : 'sk-…'}
              autoComplete="off"
              onChange={(e) => setForm((f) => ({ ...f, apiKey: e.target.value }))}
            />
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="p-models">模型列表</Label>
            <Textarea
              id="p-models"
              value={form.modelsText}
              placeholder="逗号或换行分隔，也可保存后用「刷新模型」自动获取"
              className="min-h-[60px]"
              onChange={(e) => setForm((f) => ({ ...f, modelsText: e.target.value }))}
            />
          </div>
          <div className="grid gap-1.5">
            <Label>默认对话模型</Label>
            <Select
              value={form.defaultModel}
              onValueChange={(v) => setForm((f) => ({ ...f, defaultModel: v }))}
              disabled={models.length === 0}
            >
              <SelectTrigger>
                <SelectValue placeholder={models.length === 0 ? '先填写模型列表' : '选择模型'} />
              </SelectTrigger>
              <SelectContent>
                {models.map((m) => (
                  <SelectItem key={m} value={m}>
                    {m}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="p-embed">Embedding 模型（可选）</Label>
            <Input
              id="p-embed"
              value={form.embeddingModel}
              placeholder="text-embedding-3-small"
              onChange={(e) => setForm((f) => ({ ...f, embeddingModel: e.target.value }))}
            />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-border px-3 py-2.5">
            <Label htmlFor="p-default" className="cursor-pointer font-normal">
              设为默认供应商
            </Label>
            <Switch
              id="p-default"
              checked={form.isDefault}
              onCheckedChange={(v) => setForm((f) => ({ ...f, isDefault: v }))}
            />
          </div>
          {error !== null && <p className="text-sm text-destructive">{error}</p>}
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)} disabled={pending}>
            取消
          </Button>
          <Button onClick={handleSubmit} disabled={pending}>
            {pending && <Loader2 className="h-4 w-4 animate-spin" />}
            {isEdit ? '保存' : '添加'}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
