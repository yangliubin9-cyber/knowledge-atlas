import { describe, expect, it } from 'vitest';

import { queryKeys } from './queryKeys';

describe('queryKeys 工厂', () => {
  it('list key 以 all 为前缀（便于按域 invalidate）', () => {
    expect(queryKeys.providers.list()).toEqual(['providers', 'list']);
    expect(queryKeys.providers.list().slice(0, 1)).toEqual([...queryKeys.providers.all]);
    expect(queryKeys.conversations.list()).toEqual(['conversations', 'list']);
    expect(queryKeys.sources.list()).toEqual(['sources', 'list']);
  });

  it('detail / messages key 携带 id 且互不相同', () => {
    expect(queryKeys.providers.detail('p1')).toEqual(['providers', 'detail', 'p1']);
    expect(queryKeys.conversations.messages('c1')).toEqual(['conversations', 'messages', 'c1']);
    expect(queryKeys.conversations.messages('c1')).not.toEqual(
      queryKeys.conversations.messages('c2'),
    );
  });

  it('wiki list 按 kind 区分缓存，未传 kind 用 all', () => {
    expect(queryKeys.wiki.list()).toEqual(['wiki', 'list', 'all']);
    expect(queryKeys.wiki.list('concept')).toEqual(['wiki', 'list', 'concept']);
    expect(queryKeys.wiki.detail('llm-wiki')).toEqual(['wiki', 'detail', 'llm-wiki']);
  });

  it('stats / settings 为稳定常量 key', () => {
    expect(queryKeys.stats.all).toEqual(['stats']);
    expect(queryKeys.settings.all).toEqual(['settings']);
  });
});
