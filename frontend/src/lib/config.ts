/**
 * 运行时配置（铁律七：禁硬编码 URL）。
 * - dev：Vite proxy 把 /api 代理到 http://localhost:17001
 * - 生产：同源 /api 由 nginx 反代到后端
 * - 私有化覆盖：部署方可在 index.html 注入 window.__APP_CONFIG__
 */
export interface AppRuntimeConfig {
  apiBaseUrl?: string;
}

declare global {
  interface Window {
    __APP_CONFIG__?: AppRuntimeConfig;
  }
}

const DEFAULT_API_BASE_URL = '/api';

export function getApiBaseUrl(): string {
  if (typeof window !== 'undefined') {
    const override = window.__APP_CONFIG__?.apiBaseUrl;
    if (override !== undefined && override.trim() !== '') {
      return override.replace(/\/+$/, '');
    }
  }
  return DEFAULT_API_BASE_URL;
}

export const APP_VERSION = '0.1.0';
export const PRODUCT_NAME = 'knowledge-atlas';
export const DISPLAY_NAME = 'Atlas';
