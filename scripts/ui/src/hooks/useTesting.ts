import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import * as testingApi from '@/api/testing'

export function useTestSets(agentId: string) {
  return useQuery({
    queryKey: ['test-sets', agentId],
    queryFn: () => testingApi.listTestSets(agentId),
    enabled: !!agentId,
  })
}

export function useCreateTestSet(agentId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: testingApi.createTestSet,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['test-sets', agentId] }) },
  })
}

export function useTestCases(testSetId: string | undefined) {
  return useQuery({
    queryKey: ['test-cases', testSetId],
    queryFn: () => testingApi.listTestCases(testSetId!),
    enabled: !!testSetId,
  })
}

export function useCreateTestCase(testSetId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: testingApi.createTestCase,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['test-cases', testSetId] }) },
  })
}

export function useTestRuns(testSetId: string | undefined) {
  return useQuery({
    queryKey: ['test-runs', testSetId],
    queryFn: () => testingApi.listTestRuns(testSetId!),
    enabled: !!testSetId,
  })
}

export function useCreateTestRun(testSetId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: testingApi.createTestRun,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['test-runs', testSetId] }) },
  })
}

export function useTestRun(runId: string | undefined) {
  return useQuery({
    queryKey: ['test-run', runId],
    queryFn: () => testingApi.getTestRun(runId!),
    enabled: !!runId,
    refetchInterval: (query) => {
      const status = query.state.data?.status
      if (status === 'pending' || status === 'running') return 2000
      return false
    },
  })
}

export function useTestResults(runId: string | undefined) {
  return useQuery({
    queryKey: ['test-results', runId],
    queryFn: () => testingApi.listTestResults(runId!),
    enabled: !!runId,
  })
}

export function useCompareRuns() {
  return useMutation({ mutationFn: testingApi.compareRuns })
}

export function useEvaluators() {
  return useQuery({
    queryKey: ['evaluators'],
    queryFn: testingApi.listEvaluators,
  })
}
