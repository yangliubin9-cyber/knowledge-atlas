import { describe, expect, it } from 'vitest';

import { parseChatStreamEvent } from './conversations';

describe('parseChatStreamEvent', () => {
  it('解析 meta / delta / sources / done / error 五类事件', () => {
    expect(
      parseChatStreamEvent('{"type":"meta","conversation_id":"c1","user_message_id":"m1"}'),
    ).toEqual({ type: 'meta', conversation_id: 'c1', user_message_id: 'm1' });

    expect(parseChatStreamEvent('{"type":"delta","content":"abc"}')).toEqual({
      type: 'delta',
      content: 'abc',
    });

    expect(
      parseChatStreamEvent('{"type":"sources","items":[{"slug":"s1","title":"页一"}]}'),
    ).toEqual({ type: 'sources', items: [{ slug: 's1', title: '页一' }] });

    expect(
      parseChatStreamEvent('{"type":"done","message_id":"m2","conversation_title":"标题"}'),
    ).toEqual({ type: 'done', message_id: 'm2', conversation_title: '标题' });

    expect(parseChatStreamEvent('{"type":"error","code":"x","message":"出错了"}')).toEqual({
      type: 'error',
      code: 'x',
      message: '出错了',
    });
  });

  it('非法 JSON / 未知 type / 字段缺失返回 null', () => {
    expect(parseChatStreamEvent('not-json')).toBeNull();
    expect(parseChatStreamEvent('{"type":"unknown"}')).toBeNull();
    expect(parseChatStreamEvent('{"type":"delta"}')).toBeNull();
    expect(parseChatStreamEvent('{"type":"meta","conversation_id":1}')).toBeNull();
    expect(parseChatStreamEvent('null')).toBeNull();
  });

  it('sources 中非法 citation 条目被过滤', () => {
    expect(
      parseChatStreamEvent(
        '{"type":"sources","items":[{"slug":"ok","title":"T"},{"slug":1},"x"]}',
      ),
    ).toEqual({ type: 'sources', items: [{ slug: 'ok', title: 'T' }] });
  });
});
