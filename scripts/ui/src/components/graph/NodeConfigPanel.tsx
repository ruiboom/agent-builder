import { useState, useEffect } from 'react'
import { Trash2 } from 'lucide-react'
import type { GraphNode } from '@/api/types'

interface NodeConfigPanelProps {
  node: GraphNode
  onSave: (id: string, data: { name: string; node_type: string; configuration: Record<string, unknown> }) => void
  onDelete: (id: string) => void
  onClose: () => void
}

export function NodeConfigPanel({ node, onSave, onDelete, onClose }: NodeConfigPanelProps) {
  const [name, setName] = useState(node.name)
  const [nodeType, setNodeType] = useState(node.node_type)
  const [configJson, setConfigJson] = useState(JSON.stringify(node.configuration || {}, null, 2))
  const [jsonError, setJsonError] = useState<string | null>(null)

  useEffect(() => {
    setName(node.name)
    setNodeType(node.node_type)
    setConfigJson(JSON.stringify(node.configuration || {}, null, 2))
    setJsonError(null)
  }, [node])

  const handleSave = () => {
    try {
      const config = JSON.parse(configJson)
      setJsonError(null)
      onSave(node.id, { name, node_type: nodeType, configuration: config })
    } catch {
      setJsonError('Invalid JSON')
    }
  }

  return (
    <div className="w-72 border-l border-[hsl(var(--border))] p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="font-semibold text-sm">Node Configuration</h3>
        <button onClick={onClose} className="text-xs text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]">Close</button>
      </div>

      <div>
        <label className="block text-xs font-medium mb-1">Name</label>
        <input type="text" value={name} onChange={(e) => setName(e.target.value)}
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm" />
      </div>

      <div>
        <label className="block text-xs font-medium mb-1">Type</label>
        <select value={nodeType} onChange={(e) => setNodeType(e.target.value)}
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
          <option value="entry">Entry</option>
          <option value="exit">Exit</option>
          <option value="entry_exit">Entry/Exit</option>
          <option value="processing">Processing</option>
        </select>
      </div>

      <div>
        <label className="block text-xs font-medium mb-1">Configuration (JSON)</label>
        <textarea value={configJson} onChange={(e) => setConfigJson(e.target.value)}
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm font-mono min-h-[100px]" />
        {jsonError && <p className="text-xs text-red-400 mt-1">{jsonError}</p>}
      </div>

      <div className="flex gap-2">
        <button onClick={handleSave}
          className="flex-1 px-3 py-1.5 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]">
          Save
        </button>
        <button onClick={() => onDelete(node.id)}
          className="px-3 py-1.5 text-sm rounded-md border border-red-500/30 text-red-400 hover:bg-red-500/10">
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    </div>
  )
}
