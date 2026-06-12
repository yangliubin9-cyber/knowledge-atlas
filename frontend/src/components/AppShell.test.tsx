import { render, screen } from '@testing-library/react';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { describe, expect, it } from 'vitest';

import { AppShell } from './AppShell';

function renderShell(): void {
  const router = createMemoryRouter([
    {
      path: '/',
      element: <AppShell />,
      children: [{ index: true, element: <div>内容区占位</div> }],
    },
  ]);
  render(<RouterProvider router={router} />);
}

describe('AppShell', () => {
  it('渲染品牌区与四个导航项', () => {
    renderShell();
    expect(screen.getByText('Atlas')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /首页/ })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /对话/ })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /供应商/ })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /设置/ })).toBeInTheDocument();
  });

  it('渲染静态账户区与子路由出口', () => {
    renderShell();
    expect(screen.getByText('admin')).toBeInTheDocument();
    expect(screen.getByText('个人账户')).toBeInTheDocument();
    expect(screen.getByText('内容区占位')).toBeInTheDocument();
  });
});
