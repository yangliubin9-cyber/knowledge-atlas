import { createBrowserRouter } from 'react-router-dom';

import { AppShell } from '@/components/AppShell';
import { ChatPage } from '@/pages/ChatPage';
import { HomePage } from '@/pages/HomePage';
import { NotFoundPage, RouteErrorPage } from '@/pages/NotFoundPage';
import { ProvidersPage } from '@/pages/ProvidersPage';
import { SettingsPage } from '@/pages/SettingsPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell />,
    // 渲染 / 数据错误兜底：不再出现 React Router 默认英文错误页
    errorElement: <RouteErrorPage />,
    children: [
      { index: true, element: <HomePage /> },
      { path: 'chat', element: <ChatPage /> },
      { path: 'providers', element: <ProvidersPage /> },
      { path: 'settings', element: <SettingsPage /> },
      // 通配 404：未匹配路由在 AppShell 内容区渲染简洁提示页
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]);
