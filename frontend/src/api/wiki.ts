import { apiFetch } from './client';
import type { ListResponse, WikiLintResult, WikiPage, WikiPageSummary } from './types';

export function listWikiPages(kind?: string): Promise<ListResponse<WikiPageSummary>> {
  const qs = kind !== undefined && kind !== '' ? `?kind=${encodeURIComponent(kind)}` : '';
  return apiFetch<ListResponse<WikiPageSummary>>(`/v1/wiki-pages${qs}`);
}

export function getWikiPage(slug: string): Promise<WikiPage> {
  return apiFetch<WikiPage>(`/v1/wiki-pages/${encodeURIComponent(slug)}`);
}

export function runWikiLint(): Promise<WikiLintResult> {
  return apiFetch<WikiLintResult>('/v1/wiki/lint', { method: 'POST' });
}
