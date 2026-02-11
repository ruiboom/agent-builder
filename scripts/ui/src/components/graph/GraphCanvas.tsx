import { useCallback, useRef } from 'react'
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  BackgroundVariant,
} from '@xyflow/react'
import type { Connection, NodeMouseHandler, Edge as FlowEdge } from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { CustomNode } from './CustomNode'
import type { GraphNode, GraphEdge } from '@/api/types'

const nodeTypes = { custom: CustomNode }

interface GraphCanvasProps {
  nodes: GraphNode[]
  edges: GraphEdge[]
  onNodeDragStop: (id: string, x: number, y: number) => void
  onConnect: (sourceId: string, targetId: string) => void
  onNodeClick: (id: string) => void
  onNodeDelete: (id: string) => void
  onEdgeDelete: (id: string) => void
  onDrop: (nodeType: string, x: number, y: number) => void
}

export function GraphCanvas({
  nodes: apiNodes,
  edges: apiEdges,
  onNodeDragStop,
  onConnect,
  onNodeClick,
  onNodeDelete,
  onEdgeDelete,
  onDrop,
}: GraphCanvasProps) {
  const reactFlowWrapper = useRef<HTMLDivElement>(null)

  const flowNodes = apiNodes.map((n) => ({
    id: n.id,
    type: 'custom',
    position: { x: n.position_x || 0, y: n.position_y || 0 },
    data: { label: n.name, nodeType: n.node_type },
  }))

  const flowEdges = apiEdges.map((e) => ({
    id: e.id,
    source: e.source_node_id,
    target: e.target_node_id,
    label: e.edge_type === 'conditional' ? e.condition || 'condition' : undefined,
    type: 'smoothstep',
  }))

  const [rfNodes, setNodes, onNodesChange] = useNodesState(flowNodes)
  const [rfEdges, setEdges, onEdgesChange] = useEdgesState(flowEdges)

  // Sync when apiNodes/apiEdges change
  if (JSON.stringify(flowNodes.map(n => n.id).sort()) !== JSON.stringify(rfNodes.map(n => n.id).sort())) {
    setNodes(flowNodes)
  }
  if (JSON.stringify(flowEdges.map(e => e.id).sort()) !== JSON.stringify(rfEdges.map(e => e.id).sort())) {
    setEdges(flowEdges)
  }

  const handleConnect = useCallback((params: Connection) => {
    setEdges((eds) => addEdge(params, eds))
    if (params.source && params.target) {
      onConnect(params.source, params.target)
    }
  }, [setEdges, onConnect])

  const handleNodeClick: NodeMouseHandler = useCallback((_event, node) => {
    onNodeClick(node.id)
  }, [onNodeClick])

  const handleNodeDragStop: NodeMouseHandler = useCallback((_event, node) => {
    onNodeDragStop(node.id, node.position.x, node.position.y)
  }, [onNodeDragStop])

  const handleNodesDelete = useCallback((deleted: Array<{ id: string }>) => {
    deleted.forEach((node) => onNodeDelete(node.id))
  }, [onNodeDelete])

  const handleEdgesDelete = useCallback((deleted: FlowEdge[]) => {
    deleted.forEach((edge) => onEdgeDelete(edge.id))
  }, [onEdgeDelete])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'move'
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    const nodeType = e.dataTransfer.getData('application/node-type')
    if (!nodeType || !reactFlowWrapper.current) return
    const bounds = reactFlowWrapper.current.getBoundingClientRect()
    const x = e.clientX - bounds.left
    const y = e.clientY - bounds.top
    onDrop(nodeType, x, y)
  }, [onDrop])

  return (
    <div ref={reactFlowWrapper} className="flex-1 h-full" onDragOver={handleDragOver} onDrop={handleDrop}>
      <ReactFlow
        nodes={rfNodes}
        edges={rfEdges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={handleConnect}
        onNodeClick={handleNodeClick}
        onNodeDragStop={handleNodeDragStop}
        onNodesDelete={handleNodesDelete}
        onEdgesDelete={handleEdgesDelete}
        nodeTypes={nodeTypes}
        fitView
        className="bg-[hsl(var(--background))]"
      >
        <Controls />
        <MiniMap />
        <Background variant={BackgroundVariant.Dots} gap={16} size={1} />
      </ReactFlow>
    </div>
  )
}
