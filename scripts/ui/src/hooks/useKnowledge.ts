import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as knowledgeApi from '@/api/knowledge'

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
