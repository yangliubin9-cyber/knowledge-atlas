import { useRef, useState } from 'react';
import { Send } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Switch } from '@/components/ui/switch';

interface ChatInputProps {
  disabled: boolean;
  useKnowledgeBase: boolean;
  onToggleKnowledgeBase: (value: boolean) => void;
  onSend: (content: string) => void;
}

const MAX_TEXTAREA_HEIGHT = 160;

export function ChatInput({
  disabled,
  useKnowledgeBase,
  onToggleKnowledgeBase,
  onSend,
}: ChatInputProps): JSX.Element {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  const submit = (): void => {
    const trimmed = value.trim();
    if (trimmed === '' || disabled) {
      return;
    }
    onSend(trimmed);
    setValue('');
    const el = textareaRef.current;
    if (el !== null) {
      el.style.height = 'auto';
    }
  };

  const handleInput = (): void => {
    const el = textareaRef.current;
    if (el !== null) {
      el.style.height = 'auto';
      el.style.height = `${Math.min(el.scrollHeight, MAX_TEXTAREA_HEIGHT)}px`;
    }
  };

  return (
    <div className="mx-auto w-full max-w-3xl">
      <div className="mb-2 flex items-center gap-2 px-1">
        <Switch
          id="kb-switch"
          checked={useKnowledgeBase}
          onCheckedChange={onToggleKnowledgeBase}
          aria-label="知识库开关"
        />
        <label htmlFor="kb-switch" className="cursor-pointer text-xs text-muted-foreground">
          知识库（基于已入库文档回答并附引用）
        </label>
      </div>
      <div className="flex items-end gap-3">
        <div className="flex-1 rounded-xl border border-input bg-card px-4 py-3 shadow-sm transition-soft focus-within:ring-2 focus-within:ring-ring">
          <textarea
            ref={textareaRef}
            name="message"
            aria-label="消息输入"
            rows={1}
            value={value}
            disabled={disabled}
            placeholder="输入消息，Enter 发送，Shift+Enter 换行"
            className="block max-h-40 w-full resize-none bg-transparent text-sm text-foreground outline-none placeholder:text-muted-foreground disabled:opacity-60"
            onChange={(e) => setValue(e.target.value)}
            onInput={handleInput}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault();
                submit();
              }
            }}
          />
        </div>
        <Button
          size="icon"
          className="h-11 w-11 shrink-0 rounded-xl"
          disabled={disabled || value.trim() === ''}
          onClick={submit}
          aria-label="发送"
        >
          <Send className="h-[18px] w-[18px]" />
        </Button>
      </div>
    </div>
  );
}
