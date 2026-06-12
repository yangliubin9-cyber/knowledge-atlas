/**
 * SSE（Server-Sent Events）文本流增量解析。
 * 后端约定：每个事件一行 `data: <json>`，事件之间可有空行。
 * 纯函数实现（不依赖 React / fetch），便于单测。
 */
export interface SseParser {
  /** 喂入一段文本流，返回本次解析出的所有完整 data 负载 */
  feed(chunk: string): string[];
  /** 流结束时调用，冲出缓冲区里最后一个未换行的 data 行 */
  flush(): string[];
}

function extractData(line: string): string | null {
  const normalized = line.endsWith('\r') ? line.slice(0, -1) : line;
  if (!normalized.startsWith('data:')) {
    return null;
  }
  const payload = normalized.slice('data:'.length).trimStart();
  return payload === '' ? null : payload;
}

export function createSseParser(): SseParser {
  let buffer = '';

  return {
    feed(chunk: string): string[] {
      buffer += chunk;
      const lines = buffer.split('\n');
      buffer = lines.pop() ?? '';
      const out: string[] = [];
      for (const line of lines) {
        const data = extractData(line);
        if (data !== null) {
          out.push(data);
        }
      }
      return out;
    },
    flush(): string[] {
      const data = extractData(buffer);
      buffer = '';
      return data === null ? [] : [data];
    },
  };
}
