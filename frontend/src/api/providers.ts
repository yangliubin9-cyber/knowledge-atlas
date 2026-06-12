import { apiFetch } from './client';
import type {
  ListResponse,
  LlmProvider,
  LlmProviderInput,
  ProviderTestResult,
} from './types';

export function listProviders(): Promise<ListResponse<LlmProvider>> {
  return apiFetch<ListResponse<LlmProvider>>('/v1/llm-providers');
}

export function createProvider(input: LlmProviderInput): Promise<LlmProvider> {
  return apiFetch<LlmProvider>('/v1/llm-providers', {
    method: 'POST',
    body: JSON.stringify(input),
  });
}

export function updateProvider(id: string, patch: Partial<LlmProviderInput>): Promise<LlmProvider> {
  return apiFetch<LlmProvider>(`/v1/llm-providers/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: JSON.stringify(patch),
  });
}

export function deleteProvider(id: string): Promise<void> {
  return apiFetch<void>(`/v1/llm-providers/${encodeURIComponent(id)}`, { method: 'DELETE' });
}

export function testProvider(id: string): Promise<ProviderTestResult> {
  return apiFetch<ProviderTestResult>(`/v1/llm-providers/${encodeURIComponent(id)}/test`, {
    method: 'POST',
  });
}

export function refreshProviderModels(id: string): Promise<LlmProvider> {
  return apiFetch<LlmProvider>(`/v1/llm-providers/${encodeURIComponent(id)}/models/refresh`, {
    method: 'POST',
  });
}
