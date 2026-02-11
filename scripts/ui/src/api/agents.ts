import type { Agent, ListResponse } from './types'
import { apiGet, apiPost, apiPut, apiDelete } from './client'

interface AgentCreate {
  name: string
  description?: string
}

interface AgentUpdate {
  name?: string
  description?: string
  status?: string
}

export function listAgents(limit?: number, offset?: number): Promise<ListResponse<Agent>> {
  const params = new URLSearchParams()
  if (limit != null) params.set('limit', String(limit))
  if (offset != null) params.set('offset', String(offset))
  const query = params.toString() ? `?${params}` : ''
  return apiGet<ListResponse<Agent>>(`/agents${query}`)
}

export function getAgent(id: string): Promise<Agent> {
  return apiGet<Agent>(`/agents/${id}`)
}

export function createAgent(body: AgentCreate): Promise<Agent> {
  return apiPost<Agent, AgentCreate>('/agents', body)
}

export function updateAgent(id: string, body: AgentUpdate): Promise<Agent> {
  return apiPut<Agent, AgentUpdate>(`/agents/${id}`, body)
}

export function deleteAgent(id: string): Promise<Agent> {
  return apiDelete<Agent>(`/agents/${id}`)
}
