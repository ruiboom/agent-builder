import type { PythonFunction, ListResponse } from './types'
import { apiGet, apiPost } from './client'

export function listPythonFunctions(agentId: string): Promise<ListResponse<PythonFunction>> {
  return apiGet<ListResponse<PythonFunction>>(`/python-functions?agent_id=${agentId}`)
}

export function getPythonFunction(id: string): Promise<PythonFunction> {
  return apiGet<PythonFunction>(`/python-functions/${id}`)
}

export function createPythonFunction(body: {
  agent_id: string
  name: string
  code: string
  description?: string
}): Promise<PythonFunction> {
  return apiPost<PythonFunction>('/python-functions', body)
}

export function activatePythonFunction(id: string): Promise<PythonFunction> {
  return apiPost<PythonFunction>(`/python-functions/${id}/activate`)
}

export function rollbackPythonFunction(body: {
  agent_id: string
  name: string
  version: number
}): Promise<PythonFunction> {
  return apiPost<PythonFunction>('/python-functions/rollback', body)
}

export function validatePythonFunction(code: string): Promise<{ is_valid: boolean; errors: string[] }> {
  return apiPost<{ is_valid: boolean; errors: string[] }>('/python-functions/validate', { code })
}
