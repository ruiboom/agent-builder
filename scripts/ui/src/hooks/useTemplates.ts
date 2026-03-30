import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as templatesApi from '@/api/templates'

export function useTemplates() {
  return useQuery({
    queryKey: ['templates'],
    queryFn: () => templatesApi.listTemplates(),
  })
}

export function useTemplate(id: string | undefined) {
  return useQuery({
    queryKey: ['templates', id],
    queryFn: () => templatesApi.getTemplate(id!),
    enabled: !!id,
  })
}

export function useApplyTemplate(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (templateId: string) => templatesApi.applyTemplate(graphId, templateId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nodes', graphId] })
      queryClient.invalidateQueries({ queryKey: ['edges', graphId] })
    },
  })
}
