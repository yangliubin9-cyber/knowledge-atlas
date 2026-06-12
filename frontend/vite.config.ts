import { fileURLToPath, URL } from 'node:url';

import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

// 端口约定（knowledge-atlas 端口段 17000-17009）：
//   frontend dev server = 17000，backend = 17001
// 生产环境同源 /api 由 nginx 反代，详见 nginx/default.conf.template
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 17000,
    proxy: {
      '/api': {
        target: 'http://localhost:17001',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    target: 'es2020',
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
    css: false,
  },
});
