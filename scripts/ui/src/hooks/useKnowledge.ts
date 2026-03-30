import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as knowledgeApi from '@/api/knowledge'

export function useKnowledgeBases(agentId: string | undefined) {
  return useQuery({
    queryKey: ['knowledge-bases', agentId],
    queryFn: () => knowledgeApi.listKnowledgeBases(agentId!),
    enabled: !!agentId,
  })
}

export function useCreateKnowledgeBase(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (name: string) =>
      knowledgeApi.createKnowledgeBase({ name, agent_id: agentId }),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['knowledge-bases', agentId] }) },
  })
}

export function useDocuments(kbId: string | undefined) {
  return useQuery({
    queryKey: ['documents', kbId],
    queryFn: () => knowledgeApi.listDocuments(kbId!),
    enabled: !!kbId,
    refetchInterval: (query) => {
      const items = query.state.data?.items
      if (items?.some((d) => d.status === 'pending' || d.status === 'processing')) return 3000
      return false
    },
  })
}

export function useUploadDocument(kbId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ file, autoIngest }: { file: File; autoIngest?: boolean }) =>
      knowledgeApi.uploadDocument(kbId, file, autoIngest),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['documents', kbId] }) },
  })
}

export function useIngestDocument(kbId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: knowledgeApi.ingestDocument,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['documents', kbId] }) },
  })
}
