import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  createProvider,
  deleteProvider,
  listProviders,
  refreshProviderModels,
  testProvider,
  updateProvider,
} from '@/api/providers';
import { queryKeys } from '@/api/queryKeys';
import type { LlmProviderInput } from '@/api/types';

export function useProviders() {
  return useQuery({
    queryKey: queryKeys.providers.list(),
    queryFn: listProviders,
  });
}

export function useCreateProvider() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: LlmProviderInput) => createProvider(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.providers.all }),
  });
}

export function useUpdateProvider() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Partial<LlmProviderInput> }) =>
      updateProvider(id, patch),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.providers.all }),
  });
}

export function useDeleteProvider() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteProvider(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.providers.all }),
  });
}

export function useTestProvider() {
  return useMutation({
    mutationFn: (id: string) => testProvider(id),
  });
}

export function useRefreshProviderModels() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => refreshProviderModels(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.providers.all }),
  });
}
