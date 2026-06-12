import { useEffect, useRef } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { queryKeys } from '@/api/queryKeys';
import { deleteSource, listSources, reingestSource, uploadSource } from '@/api/sources';
import type { SourceStatus } from '@/api/types';

function isActive(status: SourceStatus): boolean {
  return status === 'pending' || status === 'processing';
}

function isSettled(status: SourceStatus): boolean {
  return status === 'completed' || status === 'failed';
}

/**
 * 文档列表；存在 pending/processing 的条目时每 3s 轮询一次状态。
 * 检测到任一 source 从 pending/processing 跃迁到 completed/failed 时，
 * 失效 wiki 列表与统计（入库完成会新增/更新 wiki 页面与统计数）；
 * 仅状态跃迁时触发，避免每次轮询都无脑 invalidate。
 */
export function useSources() {
  const qc = useQueryClient();
  const query = useQuery({
    queryKey: queryKeys.sources.list(),
    queryFn: listSources,
    refetchInterval: (q) => {
      const items = q.state.data?.items;
      const hasActive = items?.some((s) => isActive(s.status));
      return hasActive === true ? 3_000 : false;
    },
  });

  const items = query.data?.items;
  const prevStatusesRef = useRef<Map<string, SourceStatus> | null>(null);
  useEffect(() => {
    if (items === undefined) {
      return;
    }
    const prev = prevStatusesRef.current;
    const next = new Map<string, SourceStatus>();
    for (const s of items) {
      next.set(s.id, s.status);
    }
    prevStatusesRef.current = next;
    if (prev === null) {
      return;
    }
    const hasTransition = items.some((s) => {
      const before = prev.get(s.id);
      return before !== undefined && isActive(before) && isSettled(s.status);
    });
    if (hasTransition) {
      void qc.invalidateQueries({ queryKey: queryKeys.wiki.all });
      void qc.invalidateQueries({ queryKey: queryKeys.stats.all });
    }
  }, [items, qc]);

  return query;
}

export function useUploadSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => uploadSource(file),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: queryKeys.sources.all });
      void qc.invalidateQueries({ queryKey: queryKeys.stats.all });
    },
  });
}

export function useDeleteSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteSource(id),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: queryKeys.sources.all });
      void qc.invalidateQueries({ queryKey: queryKeys.stats.all });
    },
  });
}

export function useReingestSource() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => reingestSource(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.sources.all }),
  });
}
