import type { TestSet, TestCase, TestRun, TestResult, ComparisonResult, ListResponse, EvaluatorInfo } from './types'
import { apiGet, apiPost, apiPut, apiDelete } from './client'

export function listTestSets(agentId: string): Promise<ListResponse<TestSet>> {
  return apiGet<ListResponse<TestSet>>(`/test-sets?agent_id=${agentId}`)
}

export function createTestSet(body: { name: string; description?: string; agent_id: string }): Promise<TestSet> {
  return apiPost<TestSet>('/test-sets', body)
}

export function deleteTestSet(id: string): Promise<TestSet> {
  return apiDelete<TestSet>(`/test-sets/${id}`)
}

export function listTestCases(testSetId: string): Promise<ListResponse<TestCase>> {
  return apiGet<ListResponse<TestCase>>(`/test-cases?test_set_id=${testSetId}`)
}

export function createTestCase(body: { test_set_id: string; name: string; turns: Array<{ user: string; expected: string; evaluators: string[] }> }): Promise<TestCase> {
  return apiPost<TestCase>('/test-cases', body)
}

export function updateTestCase(id: string, body: { name?: string; turns?: Array<{ user: string; expected: string; evaluators: string[] }> }): Promise<TestCase> {
  return apiPut<TestCase>(`/test-cases/${id}`, body)
}

export function deleteTestCase(id: string): Promise<TestCase> {
  return apiDelete<TestCase>(`/test-cases/${id}`)
}

export function listTestRuns(testSetId: string): Promise<ListResponse<TestRun>> {
  return apiGet<ListResponse<TestRun>>(`/test-runs?test_set_id=${testSetId}`)
}

export function createTestRun(body: { test_set_id: string; agent_id: string; evaluator_names?: string[] }): Promise<TestRun> {
  return apiPost<TestRun>('/test-runs', body)
}

export function getTestRun(id: string): Promise<TestRun> {
  return apiGet<TestRun>(`/test-runs/${id}`)
}

export function listTestResults(runId: string): Promise<ListResponse<TestResult>> {
  return apiGet<ListResponse<TestResult>>(`/test-results?test_run_id=${runId}`)
}

export function compareRuns(body: { baseline_run_id: string; current_run_id: string; threshold?: number }): Promise<ComparisonResult> {
  return apiPost<ComparisonResult>('/test-runs/compare', body)
}

export function listEvaluators(): Promise<ListResponse<EvaluatorInfo>> {
  return apiGet<ListResponse<EvaluatorInfo>>('/evaluators')
}
