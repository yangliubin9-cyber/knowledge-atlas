/**
 * TanStack Query queryKey 工厂（集中管理，禁止散写字符串数组）。
 */
export const queryKeys = {
  providers: {
    all: ['providers'] as const,
    list: () => [...queryKeys.providers.all, 'list'] as const,
    detail: (id: string) => [...queryKeys.providers.all, 'detail', id] as const,
  },
  conversations: {
    all: ['conversations'] as const,
    list: () => [...queryKeys.conversations.all, 'list'] as const,
    detail: (id: string) => [...queryKeys.conversations.all, 'detail', id] as const,
    messages: (id: string) => [...queryKeys.conversations.all, 'messages', id] as const,
  },
  sources: {
    all: ['sources'] as const,
    list: () => [...queryKeys.sources.all, 'list'] as const,
  },
  wiki: {
    all: ['wiki'] as const,
    list: (kind?: string) => [...queryKeys.wiki.all, 'list', kind ?? 'all'] as const,
    detail: (slug: string) => [...queryKeys.wiki.all, 'detail', slug] as const,
  },
  stats: {
    all: ['stats'] as const,
  },
  settings: {
    all: ['settings'] as const,
  },
};
