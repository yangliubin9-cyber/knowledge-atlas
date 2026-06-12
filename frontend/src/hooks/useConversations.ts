import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { deleteConversation, listConversations, listMessages } from '@/api/conversations';
import { queryKeys } from '@/api/queryKeys';

export function useConversations() {
  return useQuery({
    queryKey: queryKeys.conversations.list(),
    queryFn: listConversations,
  });
}

/** conversationId 为 null 表示"新对话"（尚未落库），不发请求 */
export function useMessages(conversationId: string | null) {
  return useQuery({
    queryKey: queryKeys.conversations.messages(conversationId ?? ''),
    queryFn: () => listMessages(conversationId ?? ''),
    enabled: conversationId !== null && conversationId !== '',
  });
}

export function useDeleteConversation() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => deleteConversation(id),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: queryKeys.conversations.all });
      void qc.invalidateQueries({ queryKey: queryKeys.stats.all });
    },
  });
}
