import { useMutation, useQuery } from '@tanstack/react-query';

import { ApiError } from '@/api/client';
import { queryKeys } from '@/api/queryKeys';
import { getWikiPage, listWikiPages, runWikiLint } from '@/api/wiki';

export function useWikiPages(kind?: string) {
  return useQuery({
    queryKey: queryKeys.wiki.list(kind),
    queryFn: () => listWikiPages(kind),
  });
}

/** slug 为 null 时不发请求（弹层未打开）；404（slug 不存在）不重试，直接展示轻提示 */
export function useWikiPage(slug: string | null) {
  return useQuery({
    queryKey: queryKeys.wiki.detail(slug ?? ''),
    queryFn: () => getWikiPage(slug ?? ''),
    enabled: slug !== null && slug !== '',
    retry: (failureCount, error) => {
      if (error instanceof ApiError && error.status === 404) {
        return false;
      }
      return failureCount < 1;
    },
  });
}

export function useWikiLint() {
  return useMutation({
    mutationFn: () => runWikiLint(),
  });
}
