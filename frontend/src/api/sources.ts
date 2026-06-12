import { apiFetch } from './client';
import type { ListResponse, Source } from './types';

export function listSources(): Promise<ListResponse<Source>> {
  return apiFetch<ListResponse<Source>>('/v1/sources');
}

export function uploadSource(file: File): Promise<Source> {
  const form = new FormData();
  form.append('file', file);
  return apiFetch<Source>('/v1/sources', { method: 'POST', body: form });
}

export function deleteSource(id: string): Promise<void> {
  return apiFetch<void>(`/v1/sources/${encodeURIComponent(id)}`, { method: 'DELETE' });
}

export function reingestSource(id: string): Promise<Source> {
  return apiFetch<Source>(`/v1/sources/${encodeURIComponent(id)}/reingest`, { method: 'POST' });
}
