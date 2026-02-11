import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as promptsApi from '@/api/prompts'

export function usePrompts(agentId: string) {
  return useQuery({
    queryKey: ['prompts', agentId],
    queryFn: () => promptsApi.listPrompts(agentId),
    enabled: !!agentId,
  })
}

export function useCreatePrompt(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: promptsApi.createPrompt,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['prompts', agentId] }) },
  })
}

export function useActivatePrompt(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: promptsApi.activatePrompt,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['prompts', agentId] }) },
  })
}

export function useRollbackPrompt(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: promptsApi.rollbackPrompt,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['prompts', agentId] }) },
  })
}

export function useRenderPrompt() {
  return useMutation({
    mutationFn: ({ id, variables }: { id: string; variables: Record<string, string> }) =>
      promptsApi.renderPrompt(id, variables),
  })
}
