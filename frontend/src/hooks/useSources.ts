import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { queryKeys } from '@/api/queryKeys';
import { deleteSource, listSources, reingestSource, uploadSource } from '@/api/sources';

/**
 * 文档列表；存在 pending/processing 的条目时每 3s 轮询一次状态。
 */
export function useSources() {
  return useQuery({
    queryKey: queryKeys.sources.list(),
    queryFn: listSources,
    refetchInterval: (query) => {
      const items = query.state.data?.items;
      const hasActive = items?.some(
        (s) => s.status === 'pending' || s.status === 'processing',
      );
      return hasActive === true ? 3_000 : false;
    },
  });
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
