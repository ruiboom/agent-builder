import type { ChatSession, ChatMessage, ChatMessageResponse } from './types'
import { apiPost, apiGet, apiDelete } from './client'

export function createSession(agentId: string): Promise<ChatSession> {
  return apiPost<ChatSession>('/chat/sessions', { agent_id: agentId })
}

export function sendMessage(sessionId: string, content: string): Promise<ChatMessageResponse> {
  return apiPost<ChatMessageResponse>(`/chat/sessions/${sessionId}/messages`, { message: content })
}

export function getHistory(sessionId: string): Promise<{ messages: ChatMessage[] }> {
  return apiGet<{ messages: ChatMessage[] }>(`/chat/sessions/${sessionId}/history`)
}

export function deleteSession(sessionId: string): Promise<{ status: string }> {
  return apiDelete<{ status: string }>(`/chat/sessions/${sessionId}`)
}

export function resetSession(sessionId: string): Promise<{ status: string }> {
  return apiPost<{ status: string }>(`/chat/sessions/${sessionId}/reset`)
}
