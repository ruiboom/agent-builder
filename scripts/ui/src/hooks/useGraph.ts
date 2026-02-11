import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as graphsApi from '@/api/graphs'

export function useGraph(id: string | undefined) {
  return useQuery({
    queryKey: ['graphs', id],
    queryFn: () => graphsApi.getGraph(id!),
    enabled: !!id,
  })
}

export function useNodes(graphId: string | undefined) {
  return useQuery({
    queryKey: ['nodes', graphId],
    queryFn: () => graphsApi.listNodes(graphId!),
    enabled: !!graphId,
  })
}

export function useEdges(graphId: string | undefined) {
  return useQuery({
    queryKey: ['edges', graphId],
    queryFn: () => graphsApi.listEdges(graphId!),
    enabled: !!graphId,
  })
}

export function useCreateGraph() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: graphsApi.createGraph,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['graphs'] }) },
  })
}

export function useCreateNode(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (body: Parameters<typeof graphsApi.createNode>[1]) => graphsApi.createNode(graphId, body),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['nodes', graphId] }) },
  })
}

export function useUpdateNode(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, ...body }: { id: string } & Parameters<typeof graphsApi.updateNode>[1]) => graphsApi.updateNode(id, body),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['nodes', graphId] }) },
  })
}

export function useDeleteNode(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: graphsApi.deleteNode,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['nodes', graphId] }) },
  })
}

export function useCreateEdge(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (body: Parameters<typeof graphsApi.createEdge>[1]) => graphsApi.createEdge(graphId, body),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['edges', graphId] }) },
  })
}

export function useDeleteEdge(graphId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: graphsApi.deleteEdge,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['edges', graphId] }) },
  })
}

export function useValidateGraph() {
  return useMutation({ mutationFn: graphsApi.validateGraph })
}

export function useCompileGraph() {
  return useMutation({ mutationFn: graphsApi.compileGraph })
}
