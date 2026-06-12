const SUGGESTIONS = [
  '帮我制定一个三个月的英语学习计划',
  '我今天学到的内容，帮我整理成笔记',
  '用简单的话解释一个我不懂的概念',
];

interface EmptyStateProps {
  onPick: (content: string) => void;
}

/** 空会话居中欢迎区：logo + 标题 + 三个胶囊建议（对照 a.png） */
export function EmptyState({ onPick }: EmptyStateProps): JSX.Element {
  return (
    <div className="flex h-full flex-col items-center justify-center px-4">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary text-2xl font-semibold text-primary-foreground">
        A
      </div>
      <h2 className="mt-5 text-xl font-semibold">开始新对话</h2>
      <p className="mt-2 text-sm text-muted-foreground">问点什么，或从下面的建议开始。</p>
      <div className="mt-6 flex flex-col items-center gap-2.5">
        {SUGGESTIONS.map((text) => (
          <button
            key={text}
            type="button"
            className="rounded-full border border-border bg-card px-4 py-2 text-sm text-foreground shadow-sm transition-soft hover:border-primary/40 hover:bg-accent"
            onClick={() => onPick(text)}
          >
            {text}
          </button>
        ))}
      </div>
    </div>
  );
}
