import { useMutation, useQuery } from '@tanstack/react-query';

import { queryKeys } from '@/api/queryKeys';
import { getWikiPage, listWikiPages, runWikiLint } from '@/api/wiki';

export function useWikiPages(kind?: string) {
  return useQuery({
    queryKey: queryKeys.wiki.list(kind),
    queryFn: () => listWikiPages(kind),
  });
}

/** slug 为 null 时不发请求（弹层未打开） */
export function useWikiPage(slug: string | null) {
  return useQuery({
    queryKey: queryKeys.wiki.detail(slug ?? ''),
    queryFn: () => getWikiPage(slug ?? ''),
    enabled: slug !== null && slug !== '',
  });
}

export function useWikiLint() {
  return useMutation({
    mutationFn: () => runWikiLint(),
  });
}
