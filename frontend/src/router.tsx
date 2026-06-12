import { createBrowserRouter } from 'react-router-dom';

import { AppShell } from '@/components/AppShell';
import { ChatPage } from '@/pages/ChatPage';
import { HomePage } from '@/pages/HomePage';
import { ProvidersPage } from '@/pages/ProvidersPage';
import { SettingsPage } from '@/pages/SettingsPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell />,
    children: [
      { index: true, element: <HomePage /> },
      { path: 'chat', element: <ChatPage /> },
      { path: 'providers', element: <ProvidersPage /> },
      { path: 'settings', element: <SettingsPage /> },
    ],
  },
]);
