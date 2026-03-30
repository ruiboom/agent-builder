import type { Graph, GraphNode, GraphEdge, ValidationResult, ListResponse } from './types'
import { apiGet, apiPost, apiPut, apiDelete } from './client'

export function getGraph(id: string): Promise<Graph> {
  return apiGet<Graph>(`/graphs/${id}`)
}

export function createGraph(body: { name: string; agent_id: string }): Promise<Graph> {
  return apiPost<Graph>('/graphs', body)
}

export function validateGraph(id: string): Promise<ValidationResult> {
  return apiPost<ValidationResult>(`/graphs/${id}/validate`)
}

export function compileGraph(id: string): Promise<{ status: string }> {
  return apiPost<{ status: string }>(`/graphs/${id}/compile`)
}

export async function listNodes(graphId: string): Promise<ListResponse<GraphNode>> {
  const items = await apiGet<GraphNode[]>(`/graphs/${graphId}/nodes`)
  return { items, total: items.length }
}

export function createNode(graphId: string, body: { name: string; node_type: string; position_x?: number; position_y?: number; configuration?: Record<string, unknown> }): Promise<GraphNode> {
  return apiPost<GraphNode>(`/graphs/${graphId}/nodes`, body)
}

export function updateNode(id: string, body: Partial<{ name: string; node_type: string; position_x: number; position_y: number; configuration: Record<string, unknown> }>): Promise<GraphNode> {
  return apiPut<GraphNode>(`/nodes/${id}`, body)
}

export function deleteNode(id: string): Promise<GraphNode> {
  return apiDelete<GraphNode>(`/nodes/${id}`)
}

export async function listEdges(graphId: string): Promise<ListResponse<GraphEdge>> {
  const items = await apiGet<GraphEdge[]>(`/graphs/${graphId}/edges`)
  return { items, total: items.length }
}

export function createEdge(graphId: string, body: { source_node_id: string; target_node_id: string; edge_type?: string; condition?: string }): Promise<GraphEdge> {
  return apiPost<GraphEdge>(`/graphs/${graphId}/edges`, body)
}

export function deleteEdge(id: string): Promise<GraphEdge> {
  return apiDelete<GraphEdge>(`/edges/${id}`)
}
