import type { KnowledgeBase, Document, ListResponse } from './types'
import { apiGet, apiPost, apiUpload } from './client'

export function listKnowledgeBases(agentId: string): Promise<ListResponse<KnowledgeBase>> {
  return apiGet<ListResponse<KnowledgeBase>>(`/knowledge-bases?agent_id=${agentId}`)
}

export function createKnowledgeBase(body: { name: string; agent_id: string }): Promise<KnowledgeBase> {
  return apiPost<KnowledgeBase>('/knowledge-bases', body)
}

export function getKnowledgeBase(id: string): Promise<KnowledgeBase> {
  return apiGet<KnowledgeBase>(`/knowledge-bases/${id}`)
}

export function listDocuments(kbId: string): Promise<ListResponse<Document>> {
  return apiGet<ListResponse<Document>>(`/knowledge-bases/${kbId}/documents`)
}

export function uploadDocument(kbId: string, file: File, autoIngest?: boolean): Promise<Document> {
  const params = autoIngest ? { auto_ingest: 'true' } : undefined
  return apiUpload<Document>(`/knowledge-bases/${kbId}/documents/upload`, file, params)
}

export function ingestDocument(docId: string): Promise<{ status: string }> {
  return apiPost<{ status: string }>(`/documents/${docId}/ingest`)
}
