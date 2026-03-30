import { useState, useCallback } from 'react'
import { useParams } from 'react-router-dom'
import { CheckCircle, Play, LayoutTemplate } from 'lucide-react'
import { useAgentGraph } from '@/hooks/useAgents'
import { useNodes, useEdges, useCreateNode, useUpdateNode, useDeleteNode, useCreateEdge, useDeleteEdge, useValidateGraph, useCompileGraph } from '@/hooks/useGraph'
import { useApplyTemplate } from '@/hooks/useTemplates'
import { GraphCanvas } from '@/components/graph/GraphCanvas'
import { NodePalette } from '@/components/graph/NodePalette'
import { NodeConfigPanel } from '@/components/graph/NodeConfigPanel'
import { TemplatePicker } from '@/components/templates/TemplatePicker'
import { TemplateDetailModal } from '@/components/templates/TemplateDetailModal'
import { useUIStore } from '@/stores/ui'
import type { ValidationResult } from '@/api/types'

export function GraphEditorPage() {
  const { agentId } = useParams()
  const { data: graph, isLoading: graphLoading } = useAgentGraph(agentId)
  const graphId = graph?.id || ''
  const { data: nodesData } = useNodes(graphId || undefined)
  const { data: edgesData } = useEdges(graphId || undefined)
  const createNode = useCreateNode(graphId)
  const updateNode = useUpdateNode(graphId)
  const deleteNode = useDeleteNode(graphId)
  const createEdge = useCreateEdge(graphId)
  const deleteEdge = useDeleteEdge(graphId)
  const validateGraph = useValidateGraph()
  const compileGraph = useCompileGraph()
  const applyTemplate = useApplyTemplate(graphId)
  const { selectedNodeId, setSelectedNodeId } = useUIStore()
  const [validation, setValidation] = useState<ValidationResult | null>(null)
  const [message, setMessage] = useState<string | null>(null)
  const [showTemplatePicker, setShowTemplatePicker] = useState(false)
  const [previewTemplateId, setPreviewTemplateId] = useState<string | null>(null)
  const [confirmApply, setConfirmApply] = useState<string | null>(null)

  const nodes = nodesData?.items || []
  const edges = edgesData?.items || []
  const selectedNode = nodes.find((n) => n.id === selectedNodeId) || null

  const handleDrop = useCallback((nodeType: string, x: number, y: number) => {
    createNode.mutate({
      name: `${nodeType} node`,
      node_type: nodeType,
      position_x: x,
      position_y: y,
    })
  }, [createNode])

  const handleNodeDragStop = useCallback((id: string, x: number, y: number) => {
    updateNode.mutate({ id, position_x: x, position_y: y })
  }, [updateNode])

  const handleConnect = useCallback((sourceId: string, targetId: string) => {
    createEdge.mutate({ source_node_id: sourceId, target_node_id: targetId, edge_type: 'unconditional' })
  }, [createEdge])

  const handleValidate = () => {
    validateGraph.mutate(graphId, {
      onSuccess: (result) => {
        setValidation(result)
        setMessage(result.is_valid
          ? 'Graph is valid'
          : `${result.errors.length} validation error(s): ${result.errors.map(e => e.message).join('; ')}`)
      },
      onError: () => setMessage('Validation failed'),
    })
  }

  const handleCompile = () => {
    compileGraph.mutate(graphId, {
      onSuccess: () => setMessage('Graph compiled successfully'),
      onError: () => setMessage('Compilation failed'),
    })
  }

  const handleTemplateSelect = (templateId: string | null) => {
    if (templateId === null) {
      setShowTemplatePicker(false)
      return
    }
    setPreviewTemplateId(templateId)
  }

  const handleApplyTemplate = (templateId: string) => {
    setPreviewTemplateId(null)
    if (nodes.length > 0) {
      setConfirmApply(templateId)
    } else {
      doApply(templateId)
    }
  }

  const doApply = (templateId: string) => {
    applyTemplate.mutate(templateId, {
      onSuccess: () => {
        setMessage('Template applied')
        setShowTemplatePicker(false)
        setConfirmApply(null)
      },
      onError: () => setMessage('Failed to apply template'),
    })
  }

  if (graphLoading) {
    return (
      <div className="flex items-center justify-center h-full text-sm text-[hsl(var(--muted-foreground))]">
        Loading graph...
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center gap-2 px-4 py-2 border-b border-[hsl(var(--border))]">
        <button onClick={() => setShowTemplatePicker(!showTemplatePicker)}
          className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">
          <LayoutTemplate className="h-4 w-4" /> Templates
        </button>
        <button onClick={handleValidate}
          className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">
          <CheckCircle className="h-4 w-4" /> Validate
        </button>
        <button onClick={handleCompile}
          className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]">
          <Play className="h-4 w-4" /> Compile
        </button>
        {message && (
          <span className={`text-sm ml-2 ${validation && !validation.is_valid ? 'text-red-400' : 'text-green-400'}`}>
            {message}
          </span>
        )}
      </div>

      {showTemplatePicker && (
        <div className="px-4 py-3 border-b border-[hsl(var(--border))] bg-[hsl(var(--card))]">
          <div className="flex items-center justify-between mb-2">
            <p className="text-sm font-medium">Apply a template to this graph</p>
            <button
              onClick={() => setShowTemplatePicker(false)}
              className="text-xs text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]"
            >
              Close
            </button>
          </div>
          <TemplatePicker onSelect={handleTemplateSelect} />
        </div>
      )}

      {confirmApply && (
        <div className="px-4 py-3 border-b border-amber-500/30 bg-amber-500/5">
          <p className="text-sm mb-2">
            This will replace the current graph ({nodes.length} nodes, {edges.length} edges). Continue?
          </p>
          <div className="flex gap-2 justify-end">
            <button
              onClick={() => setConfirmApply(null)}
              className="px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]"
            >
              Cancel
            </button>
            <button
              onClick={() => doApply(confirmApply)}
              className="px-3 py-1.5 text-sm rounded-md bg-amber-600 text-white hover:bg-amber-700"
            >
              Replace Graph
            </button>
          </div>
        </div>
      )}

      <div className="flex-1 flex overflow-hidden">
        <NodePalette />
        <GraphCanvas
          nodes={nodes}
          edges={edges}
          onNodeDragStop={handleNodeDragStop}
          onConnect={handleConnect}
          onNodeClick={setSelectedNodeId}
          onNodeDelete={(id) => deleteNode.mutate(id)}
          onEdgeDelete={(id) => deleteEdge.mutate(id)}
          onDrop={handleDrop}
        />
        {selectedNode && agentId && (
          <NodeConfigPanel
            node={selectedNode}
            agentId={agentId}
            onSave={(id, data) => updateNode.mutate({ id, ...data })}
            onDelete={(id) => { deleteNode.mutate(id); setSelectedNodeId(null) }}
            onClose={() => setSelectedNodeId(null)}
          />
        )}
      </div>

      {previewTemplateId && (
        <TemplateDetailModal
          templateId={previewTemplateId}
          onApply={handleApplyTemplate}
          onClose={() => setPreviewTemplateId(null)}
        />
      )}
    </div>
  )
}
