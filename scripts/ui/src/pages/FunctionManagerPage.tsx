import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { usePythonFunctions, useCreatePythonFunction, useActivatePythonFunction, useValidatePythonFunction } from '@/hooks/usePythonFunctions'
import { FunctionVersionList } from '@/components/functions/FunctionVersionList'
import { FunctionEditor } from '@/components/functions/FunctionEditor'
import type { PythonFunction } from '@/api/types'

export function FunctionManagerPage() {
  const { agentId } = useParams()
  const { data } = usePythonFunctions(agentId!)
  const createFn = useCreatePythonFunction(agentId!)
  const activateFn = useActivatePythonFunction(agentId!)
  const validateFn = useValidatePythonFunction()
  const [selected, setSelected] = useState<PythonFunction | null>(null)
  const [showCreate, setShowCreate] = useState(false)

  return (
    <div className="flex h-full">
      <div className="w-64 border-r border-[hsl(var(--border))] p-4 overflow-auto">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-sm">Versions</h3>
          <button onClick={() => { setShowCreate(true); setSelected(null) }}
            className="p-1 rounded hover:bg-[hsl(var(--accent))]">
            <Plus className="h-4 w-4" />
          </button>
        </div>
        <FunctionVersionList
          functions={data?.items || []}
          selectedId={selected?.id || null}
          onSelect={(f) => { setSelected(f); setShowCreate(false) }}
          onActivate={(id) => activateFn.mutate(id)}
        />
      </div>

      <div className="flex-1 p-6 overflow-auto">
        {showCreate && (
          <>
            <h2 className="text-lg font-semibold mb-4">New Function Version</h2>
            <FunctionEditor
              isNew
              onSubmit={(formData) => {
                createFn.mutate({ agent_id: agentId!, ...formData }, {
                  onSuccess: () => setShowCreate(false),
                })
              }}
              onCancel={() => setShowCreate(false)}
            />
          </>
        )}

        {selected && !showCreate && (
          <>
            <h2 className="text-lg font-semibold mb-1">{selected.name}</h2>
            <p className="text-sm text-[hsl(var(--muted-foreground))] mb-1">
              Version {selected.version} {selected.is_active ? '(active)' : ''}
            </p>
            {selected.description && (
              <p className="text-sm text-[hsl(var(--muted-foreground))] mb-4">{selected.description}</p>
            )}
            <div className="p-4 rounded-md bg-[hsl(var(--muted))] mb-4">
              <pre className="text-sm font-mono whitespace-pre-wrap">{selected.code}</pre>
            </div>
            <button
              onClick={() => validateFn.mutate(selected.code)}
              className="text-xs px-3 py-1.5 rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]"
            >
              Validate Syntax
            </button>
            {validateFn.data && (
              <p className={`mt-2 text-xs ${validateFn.data.is_valid ? 'text-green-400' : 'text-red-400'}`}>
                {validateFn.data.is_valid ? 'Valid' : validateFn.data.errors.join(', ')}
              </p>
            )}
          </>
        )}

        {!showCreate && !selected && (
          <div className="flex items-center justify-center h-full text-[hsl(var(--muted-foreground))]">
            Select a function or create a new one
          </div>
        )}
      </div>
    </div>
  )
}
