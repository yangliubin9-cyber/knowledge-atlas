import React from 'react';
import ReactDOM from 'react-dom/client';
import { QueryClientProvider } from '@tanstack/react-query';
import { RouterProvider } from 'react-router-dom';

import { queryClient } from '@/api/queryClient';
import { router } from '@/router';
// 副作用导入：rehydrate 主题偏好并挂载 prefers-color-scheme 监听
import '@/stores/themeStore';
import './index.css';

const rootElement = document.getElementById('root');
if (rootElement === null) {
  throw new Error('找不到 #root 挂载点');
}

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>,
);
