import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as pythonFunctionsApi from '@/api/pythonFunctions'

export function usePythonFunctions(agentId: string) {
  return useQuery({
    queryKey: ['pythonFunctions', agentId],
    queryFn: () => pythonFunctionsApi.listPythonFunctions(agentId),
    enabled: !!agentId,
  })
}

export function useCreatePythonFunction(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: pythonFunctionsApi.createPythonFunction,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['pythonFunctions', agentId] }) },
  })
}

export function useActivatePythonFunction(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: pythonFunctionsApi.activatePythonFunction,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['pythonFunctions', agentId] }) },
  })
}

export function useRollbackPythonFunction(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: pythonFunctionsApi.rollbackPythonFunction,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['pythonFunctions', agentId] }) },
  })
}

export function useValidatePythonFunction() {
  return useMutation({
    mutationFn: (code: string) => pythonFunctionsApi.validatePythonFunction(code),
  })
}
