import { BookOpen, Boxes, FileText, MessageSquare, type LucideIcon } from 'lucide-react';

import { Card } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { useStats } from '@/hooks/useStats';

interface StatItem {
  key: 'sources' | 'wiki_pages' | 'conversations' | 'providers';
  label: string;
  icon: LucideIcon;
}

const ITEMS: StatItem[] = [
  { key: 'sources', label: '文档数', icon: FileText },
  { key: 'wiki_pages', label: 'Wiki 页数', icon: BookOpen },
  { key: 'conversations', label: '对话数', icon: MessageSquare },
  { key: 'providers', label: '供应商数', icon: Boxes },
];

export function StatsCards(): JSX.Element {
  const { data, isLoading, isError } = useStats();

  return (
    <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {ITEMS.map(({ key, label, icon: Icon }) => (
        <Card key={key} className="flex items-center gap-4 p-5">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent">
            <Icon className="h-5 w-5 text-primary" />
          </div>
          <div className="min-w-0">
            <p className="text-xs text-muted-foreground">{label}</p>
            {isLoading ? (
              <Skeleton className="mt-1 h-7 w-12" />
            ) : (
              <p className="text-2xl font-semibold tabular-nums">
                {isError ? '-' : (data?.[key] ?? 0)}
              </p>
            )}
          </div>
        </Card>
      ))}
    </div>
  );
}
