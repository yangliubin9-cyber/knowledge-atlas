import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { queryKeys } from '@/api/queryKeys';
import { getSettings, updateSettings } from '@/api/settings';
import type { AppSettings } from '@/api/types';

export function useAppSettings() {
  return useQuery({
    queryKey: queryKeys.settings.all,
    queryFn: getSettings,
  });
}

export function useUpdateSettings() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (patch: Partial<AppSettings>) => updateSettings(patch),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.settings.all, data);
    },
  });
}
