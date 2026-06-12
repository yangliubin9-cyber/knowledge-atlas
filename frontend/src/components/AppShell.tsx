import { Boxes, Home, MessageSquare, Settings, type LucideIcon } from 'lucide-react';
import { NavLink, Outlet } from 'react-router-dom';

import { DISPLAY_NAME } from '@/lib/config';
import { cn } from '@/lib/utils';

interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
}

const NAV_ITEMS: NavItem[] = [
  { to: '/', label: '首页', icon: Home },
  { to: '/chat', label: '对话', icon: MessageSquare },
  { to: '/providers', label: '供应商', icon: Boxes },
  { to: '/settings', label: '设置', icon: Settings },
];

/**
 * 应用骨架：左侧 240px 白色边栏（logo + 导航 + 账户区）+ 右侧内容区。
 * 对照设计稿 a.png（Atlas 风格）。
 */
export function AppShell(): JSX.Element {
  return (
    <div className="flex h-full">
      <aside className="flex w-60 shrink-0 flex-col border-r border-border bg-card">
        <div className="flex items-center gap-2.5 px-5 py-5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-lg font-semibold text-primary-foreground">
            A
          </div>
          <span className="text-lg font-semibold tracking-tight">{DISPLAY_NAME}</span>
        </div>
        <nav className="flex flex-1 flex-col gap-1 px-3 pt-1" aria-label="主导航">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-soft',
                  isActive
                    ? 'bg-accent font-medium text-primary'
                    : 'text-muted-foreground hover:bg-muted hover:text-foreground',
                )
              }
            >
              <Icon className="h-[18px] w-[18px]" aria-hidden="true" />
              {label}
            </NavLink>
          ))}
        </nav>
        {/* 静态账户区（单用户应用，无登录体系） */}
        <div className="border-t border-border px-5 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-sm font-semibold text-primary-foreground">
              A
            </div>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium">admin</p>
              <p className="truncate text-xs text-muted-foreground">个人账户</p>
            </div>
          </div>
        </div>
      </aside>
      <main className="min-w-0 flex-1 overflow-hidden">
        <Outlet />
      </main>
    </div>
  );
}
