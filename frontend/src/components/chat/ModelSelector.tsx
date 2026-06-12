import { Fragment } from 'react';
import { Check, ChevronDown } from 'lucide-react';

import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useProviders } from '@/hooks/useProviders';

export interface ModelChoice {
  providerId: string;
  model: string;
}

interface ModelSelectorProps {
  value: ModelChoice | null;
  onChange: (value: ModelChoice | null) => void;
}

/** 右上角模型选择器：按启用的供应商分组列出 models */
export function ModelSelector({ value, onChange }: ModelSelectorProps): JSX.Element {
  const { data } = useProviders();
  const providers = (data?.items ?? []).filter((p) => p.enabled);
  const defaultProvider = providers.find((p) => p.is_default) ?? providers[0];

  const label =
    value !== null
      ? value.model
      : defaultProvider !== undefined
        ? (defaultProvider.default_model ?? defaultProvider.models[0] ?? defaultProvider.name)
        : '默认模型';

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="outline" size="sm" className="max-w-[240px] gap-1.5 font-normal">
          <span className="truncate">{label}</span>
          <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="max-h-96 w-64 overflow-y-auto">
        <DropdownMenuItem onSelect={() => onChange(null)}>
          <span className="flex-1">默认（跟随设置）</span>
          {value === null && <Check className="h-4 w-4 text-primary" />}
        </DropdownMenuItem>
        {providers.map((provider) => (
          <Fragment key={provider.id}>
            <DropdownMenuSeparator />
            <DropdownMenuLabel>{provider.name}</DropdownMenuLabel>
            {provider.models.length === 0 && (
              <DropdownMenuItem disabled>暂无模型</DropdownMenuItem>
            )}
            {provider.models.map((model) => {
              const selected = value?.providerId === provider.id && value.model === model;
              return (
                <DropdownMenuItem
                  key={model}
                  onSelect={() => onChange({ providerId: provider.id, model })}
                >
                  <span className="flex-1 truncate">{model}</span>
                  {selected && <Check className="h-4 w-4 shrink-0 text-primary" />}
                </DropdownMenuItem>
              );
            })}
          </Fragment>
        ))}
        {providers.length === 0 && (
          <DropdownMenuItem disabled>暂无可用供应商，请先到「供应商」页添加</DropdownMenuItem>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
