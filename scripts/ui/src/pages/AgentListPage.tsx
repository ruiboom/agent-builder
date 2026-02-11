import { useState } from 'react'
import { Plus } from 'lucide-react'
import { useAgents, useCreateAgent, useUpdateAgent, useDeleteAgent } from '@/hooks/useAgents'
import { AgentTable } from '@/components/agents/AgentTable'
import { AgentForm } from '@/components/agents/AgentForm'
import type { Agent } from '@/api/types'

export function AgentListPage() {
  const { data, isLoading } = useAgents()
  const createAgent = useCreateAgent()
  const updateAgent = useUpdateAgent()
  const deleteAgent = useDeleteAgent()
  const [showCreate, setShowCreate] = useState(false)
  const [editAgent, setEditAgent] = useState<Agent | null>(null)
  const [deleteTarget, setDeleteTarget] = useState<Agent | null>(null)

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
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-2 px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] hover:opacity-90"
        >
          <Plus className="h-4 w-4" />
          New Agent
        </button>
      </div>

      {showCreate && (
        <div className="mb-6 p-4 border border-[hsl(var(--border))] rounded-lg">
          <h2 className="text-lg font-semibold mb-3">Create Agent</h2>
          <AgentForm
            onSubmit={(formData) => {
              createAgent.mutate(formData, { onSuccess: () => setShowCreate(false) })
            }}
            onCancel={() => setShowCreate(false)}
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
