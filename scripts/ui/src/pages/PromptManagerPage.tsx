import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { usePrompts, useCreatePrompt, useActivatePrompt, useRenderPrompt } from '@/hooks/usePrompts'
import { PromptVersionList } from '@/components/prompts/PromptVersionList'
import { PromptEditor } from '@/components/prompts/PromptEditor'
import { PromptPreview } from '@/components/prompts/PromptPreview'
import type { Prompt } from '@/api/types'

export function PromptManagerPage() {
  const { agentId } = useParams()
  const { data } = usePrompts(agentId!)
  const createPrompt = useCreatePrompt(agentId!)
  const activatePrompt = useActivatePrompt(agentId!)
  const renderPrompt = useRenderPrompt()
  const [selected, setSelected] = useState<Prompt | null>(null)
  const [showCreate, setShowCreate] = useState(false)
  const [rendered, setRendered] = useState<string | null>(null)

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
        <PromptVersionList
          prompts={data?.items || []}
          selectedId={selected?.id || null}
          onSelect={(p) => { setSelected(p); setShowCreate(false); setRendered(null) }}
          onActivate={(id) => activatePrompt.mutate(id)}
        />
      </div>

      <div className="flex-1 p-6 overflow-auto">
        {showCreate && (
          <>
            <h2 className="text-lg font-semibold mb-4">New Prompt Version</h2>
            <PromptEditor
              isNew
              onSubmit={(formData) => {
                createPrompt.mutate({ agent_id: agentId!, ...formData }, {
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
            <p className="text-sm text-[hsl(var(--muted-foreground))] mb-4">
              Version {selected.version} {selected.is_active ? '(active)' : ''}
            </p>
            <div className="p-4 rounded-md bg-[hsl(var(--muted))] mb-6">
              <pre className="text-sm font-mono whitespace-pre-wrap">{selected.content}</pre>
            </div>
            <PromptPreview
              variables={selected.variables}
              rendered={rendered}
              onRender={(variables) => {
                renderPrompt.mutate({ id: selected.id, variables }, {
                  onSuccess: (data) => setRendered(data.rendered),
                })
              }}
            />
          </>
        )}

        {!showCreate && !selected && (
          <div className="flex items-center justify-center h-full text-[hsl(var(--muted-foreground))]">
            Select a prompt or create a new one
          </div>
        )}
      </div>
    </div>
  )
}
