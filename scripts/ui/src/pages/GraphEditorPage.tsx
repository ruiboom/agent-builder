import { useState, useCallback } from 'react'
import { useParams } from 'react-router-dom'
import { CheckCircle, Play } from 'lucide-react'
import { useNodes, useEdges, useCreateNode, useUpdateNode, useDeleteNode, useCreateEdge, useDeleteEdge, useValidateGraph, useCompileGraph } from '@/hooks/useGraph'
import { GraphCanvas } from '@/components/graph/GraphCanvas'
import { NodePalette } from '@/components/graph/NodePalette'
import { NodeConfigPanel } from '@/components/graph/NodeConfigPanel'
import { useUIStore } from '@/stores/ui'
import type { ValidationResult } from '@/api/types'

export function GraphEditorPage() {
  const { agentId } = useParams()
  // For now, use agentId as graphId — in real usage, agent has a graph relationship
  const graphId = agentId || ''
  const { data: nodesData } = useNodes(graphId)
  const { data: edgesData } = useEdges(graphId)
  const createNode = useCreateNode(graphId)
  const updateNode = useUpdateNode(graphId)
  const deleteNode = useDeleteNode(graphId)
  const createEdge = useCreateEdge(graphId)
  const deleteEdge = useDeleteEdge(graphId)
  const validateGraph = useValidateGraph()
  const compileGraph = useCompileGraph()
  const { selectedNodeId, setSelectedNodeId } = useUIStore()
  const [validation, setValidation] = useState<ValidationResult | null>(null)
  const [message, setMessage] = useState<string | null>(null)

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
        setMessage(result.is_valid ? 'Graph is valid' : `${result.errors.length} validation error(s)`)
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

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center gap-2 px-4 py-2 border-b border-[hsl(var(--border))]">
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
        {selectedNode && (
          <NodeConfigPanel
            node={selectedNode}
            onSave={(id, data) => updateNode.mutate({ id, ...data })}
            onDelete={(id) => { deleteNode.mutate(id); setSelectedNodeId(null) }}
            onClose={() => setSelectedNodeId(null)}
          />
        )}
      </div>
    </div>
  )
}
