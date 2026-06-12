import { describe, expect, it } from 'vitest';

import { createSseParser } from './sse';

describe('createSseParser', () => {
  it('解析单行完整 data 事件', () => {
    const parser = createSseParser();
    expect(parser.feed('data: {"type":"delta","content":"你好"}\n')).toEqual([
      '{"type":"delta","content":"你好"}',
    ]);
  });

  it('跨 chunk 切分的行能正确拼接', () => {
    const parser = createSseParser();
    expect(parser.feed('data: {"type":"de')).toEqual([]);
    expect(parser.feed('lta","content":"a"}\ndata: {"x":1}\n')).toEqual([
      '{"type":"delta","content":"a"}',
      '{"x":1}',
    ]);
  });

  it('忽略空行 / 注释行 / 非 data 字段', () => {
    const parser = createSseParser();
    expect(parser.feed('\n: keep-alive\nevent: message\ndata: {"a":1}\n\n')).toEqual([
      '{"a":1}',
    ]);
  });

  it('兼容 CRLF 行尾', () => {
    const parser = createSseParser();
    expect(parser.feed('data: {"a":1}\r\ndata: {"b":2}\r\n')).toEqual(['{"a":1}', '{"b":2}']);
  });

  it('flush 冲出末尾未换行的 data 行', () => {
    const parser = createSseParser();
    expect(parser.feed('data: {"done":true}')).toEqual([]);
    expect(parser.flush()).toEqual(['{"done":true}']);
    // flush 后缓冲区清空
    expect(parser.flush()).toEqual([]);
  });
});
