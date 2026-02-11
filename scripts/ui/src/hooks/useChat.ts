import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import * as chatApi from '@/api/chat'
import { useUIStore } from '@/stores/ui'

export function useCreateSession() {
  const setChatSessionId = useUIStore((s) => s.setChatSessionId)
  return useMutation({
    mutationFn: chatApi.createSession,
    onSuccess: (data) => { setChatSessionId(data.session_id) },
  })
}

export function useSendMessage(sessionId: string | null) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (content: string) => chatApi.sendMessage(sessionId!, content),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['chat-history', sessionId] }) },
  })
}

export function useChatHistory(sessionId: string | null) {
  return useQuery({
    queryKey: ['chat-history', sessionId],
    queryFn: () => chatApi.getHistory(sessionId!),
    enabled: !!sessionId,
  })
}

export function useResetSession() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: chatApi.resetSession,
    onSuccess: (_data, sessionId) => {
      queryClient.invalidateQueries({ queryKey: ['chat-history', sessionId] })
    },
  })
}
