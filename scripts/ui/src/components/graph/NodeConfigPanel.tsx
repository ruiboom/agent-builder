import { useState, useEffect } from 'react'
import { Trash2 } from 'lucide-react'
import { usePrompts } from '@/hooks/usePrompts'
import { usePythonFunctions } from '@/hooks/usePythonFunctions'
import type { GraphNode } from '@/api/types'

interface NodeConfigPanelProps {
  node: GraphNode
  agentId: string
  onSave: (id: string, data: { name: string; node_type: string; configuration: Record<string, unknown> }) => void
  onDelete: (id: string) => void
  onClose: () => void
}

export function NodeConfigPanel({ node, agentId, onSave, onDelete, onClose }: NodeConfigPanelProps) {
  const [name, setName] = useState(node.name)
  const [nodeType, setNodeType] = useState(node.node_type)
  const [executionMode, setExecutionMode] = useState<string>(
    (node.configuration?.execution_mode as string) || 'prompt'
  )
  const [promptId, setPromptId] = useState<string>((node.configuration?.prompt_id as string) || '')
  const [pythonFunctionId, setPythonFunctionId] = useState<string>(
    (node.configuration?.python_function_id as string) || ''
  )
  const [extraConfig, setExtraConfig] = useState(() => {
    const { prompt_id, python_function_id, execution_mode, ...rest } = (node.configuration || {}) as Record<string, unknown>
    return Object.keys(rest).length > 0 ? JSON.stringify(rest, null, 2) : ''
  })
  const [jsonError, setJsonError] = useState<string | null>(null)
  const { data: promptsData } = usePrompts(agentId)
  const { data: functionsData } = usePythonFunctions(agentId)

  const prompts = promptsData?.items || []
  const activePrompts = prompts.filter((p) => p.is_active)
  const functions = functionsData?.items || []
  const activeFunctions = functions.filter((f) => f.is_active)
  const isProcessing = nodeType === 'processing'

  useEffect(() => {
    setName(node.name)
    setNodeType(node.node_type)
    setExecutionMode((node.configuration?.execution_mode as string) || 'prompt')
    setPromptId((node.configuration?.prompt_id as string) || '')
    setPythonFunctionId((node.configuration?.python_function_id as string) || '')
    const { prompt_id, python_function_id, execution_mode, ...rest } = (node.configuration || {}) as Record<string, unknown>
    setExtraConfig(Object.keys(rest).length > 0 ? JSON.stringify(rest, null, 2) : '')
    setJsonError(null)
  }, [node])

  const handleSave = () => {
    let config: Record<string, unknown> = {}

    if (extraConfig.trim()) {
      try {
        config = JSON.parse(extraConfig)
        setJsonError(null)
      } catch {
        setJsonError('Invalid JSON')
        return
      }
    }

    if (isProcessing) {
      config.execution_mode = executionMode
      if (executionMode === 'prompt' && promptId) {
        config.prompt_id = promptId
      } else if (executionMode === 'python_function' && pythonFunctionId) {
        config.python_function_id = pythonFunctionId
      }
    }

    onSave(node.id, { name, node_type: nodeType, configuration: config })
  }

  return (
    <div className="w-72 border-l border-[hsl(var(--border))] p-4 space-y-4 overflow-y-auto">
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

      {isProcessing && (
        <>
          <div>
            <label className="block text-xs font-medium mb-1">Execution Mode</label>
            <select value={executionMode} onChange={(e) => setExecutionMode(e.target.value)}
              className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
              <option value="prompt">Prompt (LLM)</option>
              <option value="python_function">Python Function</option>
            </select>
          </div>

          {executionMode === 'prompt' && (
            <div>
              <label className="block text-xs font-medium mb-1">Prompt</label>
              <select value={promptId} onChange={(e) => setPromptId(e.target.value)}
                className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
                <option value="">None</option>
                {activePrompts.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} (v{p.version})
                  </option>
                ))}
              </select>
              {activePrompts.length === 0 && (
                <p className="text-xs text-[hsl(var(--muted-foreground))] mt-1">
                  No prompts yet — create one in the Prompts tab.
                </p>
              )}
            </div>
          )}

          {executionMode === 'python_function' && (
            <div>
              <label className="block text-xs font-medium mb-1">Python Function</label>
              <select value={pythonFunctionId} onChange={(e) => setPythonFunctionId(e.target.value)}
                className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
                <option value="">None</option>
                {activeFunctions.map((f) => (
                  <option key={f.id} value={f.id}>
                    {f.name} (v{f.version})
                  </option>
                ))}
              </select>
              {activeFunctions.length === 0 && (
                <p className="text-xs text-[hsl(var(--muted-foreground))] mt-1">
                  No functions yet — create one in the Functions tab.
                </p>
              )}
            </div>
          )}
        </>
      )}

      <div>
        <label className="block text-xs font-medium mb-1">
          {isProcessing ? 'Extra Configuration (JSON)' : 'Configuration (JSON)'}
        </label>
        <textarea value={extraConfig} onChange={(e) => setExtraConfig(e.target.value)}
          placeholder="{}"
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm font-mono min-h-[80px]" />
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
