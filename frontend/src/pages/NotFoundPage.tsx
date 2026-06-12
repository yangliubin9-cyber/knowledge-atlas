import { Compass } from 'lucide-react';
import { isRouteErrorResponse, Link, useRouteError } from 'react-router-dom';

import { Button } from '@/components/ui/button';

function ErrorShell({ title, description }: { title: string; description: string }): JSX.Element {
  return (
    <div className="flex h-full min-h-[60vh] flex-col items-center justify-center gap-4 bg-background p-8">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-accent">
        <Compass className="h-7 w-7 text-primary" aria-hidden="true" />
      </div>
      <div className="text-center">
        <h1 className="text-lg font-semibold">{title}</h1>
        <p className="mt-1 text-sm text-muted-foreground">{description}</p>
      </div>
      <Button asChild>
        <Link to="/">返回首页</Link>
      </Button>
    </div>
  );
}

/** 通配 404 页：未匹配的站内路由在 AppShell 内容区渲染 */
export function NotFoundPage(): JSX.Element {
  return <ErrorShell title="页面不存在" description="你访问的地址不存在或已被移除。" />;
}

/** 路由错误兜底（替代 React Router 默认英文错误页） */
export function RouteErrorPage(): JSX.Element {
  const error = useRouteError();
  if (isRouteErrorResponse(error) && error.status === 404) {
    return <ErrorShell title="页面不存在" description="你访问的地址不存在或已被移除。" />;
  }
  return <ErrorShell title="页面出错了" description="加载页面时发生意外错误，请返回首页重试。" />;
}
