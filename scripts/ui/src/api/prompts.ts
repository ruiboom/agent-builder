import type { Prompt, ListResponse } from './types'
import { apiGet, apiPost } from './client'

export function listPrompts(agentId: string): Promise<ListResponse<Prompt>> {
  return apiGet<ListResponse<Prompt>>(`/prompts?agent_id=${agentId}`)
}

export function getPrompt(id: string): Promise<Prompt> {
  return apiGet<Prompt>(`/prompts/${id}`)
}

export function createPrompt(body: { agent_id: string; name: string; content: string; variables: string[] }): Promise<Prompt> {
  return apiPost<Prompt>('/prompts', body)
}

export function activatePrompt(id: string): Promise<Prompt> {
  return apiPost<Prompt>(`/prompts/${id}/activate`)
}

export function rollbackPrompt(body: { agent_id: string; name: string; version: number }): Promise<Prompt> {
  return apiPost<Prompt>('/prompts/rollback', body)
}

export function renderPrompt(id: string, variables: Record<string, string>): Promise<{ rendered: string }> {
  return apiPost<{ rendered: string }>(`/prompts/${id}/render`, { variables })
}
