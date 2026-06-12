import { useQuery } from '@tanstack/react-query';

import { queryKeys } from '@/api/queryKeys';
import { getStats } from '@/api/stats';

export function useStats() {
  return useQuery({
    queryKey: queryKeys.stats.all,
    queryFn: getStats,
  });
}
