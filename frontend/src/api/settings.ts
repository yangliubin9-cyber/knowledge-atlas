import { apiFetch } from './client';
import type { AppSettings } from './types';

export function getSettings(): Promise<AppSettings> {
  return apiFetch<AppSettings>('/v1/settings');
}

export function updateSettings(patch: Partial<AppSettings>): Promise<AppSettings> {
  return apiFetch<AppSettings>('/v1/settings', {
    method: 'PATCH',
    body: JSON.stringify(patch),
  });
}
