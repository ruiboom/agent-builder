import { useState } from 'react'
import { Plus } from 'lucide-react'
import { useAgents, useCreateAgent, useUpdateAgent, useDeleteAgent } from '@/hooks/useAgents'
import { AgentTable } from '@/components/agents/AgentTable'
import { AgentForm } from '@/components/agents/AgentForm'
import { TemplatePicker } from '@/components/templates/TemplatePicker'
import type { Agent } from '@/api/types'

type CreateStep = 'template' | 'form'

export function AgentListPage() {
  const { data, isLoading } = useAgents()
  const createAgent = useCreateAgent()
  const updateAgent = useUpdateAgent()
  const deleteAgent = useDeleteAgent()
  const [createStep, setCreateStep] = useState<CreateStep | null>(null)
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)
  const [editAgent, setEditAgent] = useState<Agent | null>(null)
  const [deleteTarget, setDeleteTarget] = useState<Agent | null>(null)

  const handleNewAgent = () => {
    setSelectedTemplate(null)
    setCreateStep('template')
  }

  const handleTemplateNext = () => {
    setCreateStep('form')
  }

  const handleCreateCancel = () => {
    setCreateStep(null)
    setSelectedTemplate(null)
  }

  const handleCreateSubmit = (formData: { name: string; description: string }) => {
    createAgent.mutate(
      { ...formData, templateId: selectedTemplate ?? undefined },
      { onSuccess: () => handleCreateCancel() },
    )
  }

  if (isLoading) {
    return (
      <div className="p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-48 bg-[hsl(var(--muted))] rounded" />
          <div className="h-64 bg-[hsl(var(--muted))] rounded" />
        </div>
      </div>
    )
  }

  return (
    <div className="p-6 max-w-4xl">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Agents</h1>
        <button
          onClick={handleNewAgent}
          className="flex items-center gap-2 px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] hover:opacity-90"
        >
          <Plus className="h-4 w-4" />
          New Agent
        </button>
      </div>

      {createStep === 'template' && (
        <div className="mb-6 p-4 border border-[hsl(var(--border))] rounded-lg">
          <h2 className="text-lg font-semibold mb-1">Choose a Template</h2>
          <p className="text-sm text-[hsl(var(--muted-foreground))] mb-4">
            Pick a preset graph structure or start blank.
          </p>
          <TemplatePicker onSelect={setSelectedTemplate} selectedId={selectedTemplate} />
          <div className="flex gap-2 justify-end mt-4">
            <button
              type="button"
              onClick={handleCreateCancel}
              className="px-4 py-2 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={handleTemplateNext}
              className="px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] hover:opacity-90"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {createStep === 'form' && (
        <div className="mb-6 p-4 border border-[hsl(var(--border))] rounded-lg">
          <div className="flex items-center gap-2 mb-3">
            <h2 className="text-lg font-semibold">Create Agent</h2>
            {selectedTemplate && (
              <span className="text-xs bg-[hsl(var(--muted))] text-[hsl(var(--muted-foreground))] px-2 py-0.5 rounded">
                {selectedTemplate}
              </span>
            )}
          </div>
          <AgentForm
            onSubmit={handleCreateSubmit}
            onCancel={handleCreateCancel}
          />
        </div>
      )}

      {editAgent && (
        <div className="mb-6 p-4 border border-[hsl(var(--border))] rounded-lg">
          <h2 className="text-lg font-semibold mb-3">Edit Agent</h2>
          <AgentForm
            initialName={editAgent.name}
            initialDescription={editAgent.description || ''}
            submitLabel="Save"
            onSubmit={(formData) => {
              updateAgent.mutate({ id: editAgent.id, ...formData }, { onSuccess: () => setEditAgent(null) })
            }}
            onCancel={() => setEditAgent(null)}
          />
        </div>
      )}

      {deleteTarget && (
        <div className="mb-6 p-4 border border-red-500/30 rounded-lg bg-red-500/5">
          <p className="text-sm mb-3">Are you sure you want to delete <strong>{deleteTarget.name}</strong>?</p>
          <div className="flex gap-2 justify-end">
            <button
              onClick={() => setDeleteTarget(null)}
              className="px-4 py-2 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]"
            >
              Cancel
            </button>
            <button
              onClick={() => {
                deleteAgent.mutate(deleteTarget.id, { onSuccess: () => setDeleteTarget(null) })
              }}
              className="px-4 py-2 text-sm rounded-md bg-red-600 text-white hover:bg-red-700"
            >
              Delete
            </button>
          </div>
        </div>
      )}

      <AgentTable
        agents={data?.items || []}
        onEdit={setEditAgent}
        onDelete={setDeleteTarget}
      />
    </div>
  )
}
