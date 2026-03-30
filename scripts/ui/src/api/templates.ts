import type { TemplateMetadata, TemplateDetail, ApplyTemplateResponse } from './types'
import { apiGet, apiPost } from './client'

export function listTemplates(): Promise<TemplateMetadata[]> {
  return apiGet<TemplateMetadata[]>('/templates')
}

export function getTemplate(id: string): Promise<TemplateDetail> {
  return apiGet<TemplateDetail>(`/templates/${id}`)
}

export function applyTemplate(graphId: string, templateId: string): Promise<ApplyTemplateResponse> {
  return apiPost<ApplyTemplateResponse>(`/graphs/${graphId}/apply-template`, { template_id: templateId })
}
