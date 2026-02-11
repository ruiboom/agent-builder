import { useNavigate } from 'react-router-dom'
import { Pencil, Trash2 } from 'lucide-react'
import type { Agent } from '@/api/types'
import { AgentStatusBadge } from './AgentStatusBadge'

interface AgentTableProps {
  agents: Agent[]
  onEdit: (agent: Agent) => void
  onDelete: (agent: Agent) => void
}

export function AgentTable({ agents, onEdit, onDelete }: AgentTableProps) {
  const navigate = useNavigate()

  if (agents.length === 0) {
    return (
      <div className="text-center py-12 text-[hsl(var(--muted-foreground))]">
        No agents yet. Create one to get started.
      </div>
    )
  }

  return (
    <table className="w-full">
      <thead>
        <tr className="border-b border-[hsl(var(--border))]">
          <th className="text-left py-3 px-4 text-sm font-medium text-[hsl(var(--muted-foreground))]">Name</th>
          <th className="text-left py-3 px-4 text-sm font-medium text-[hsl(var(--muted-foreground))]">Status</th>
          <th className="text-left py-3 px-4 text-sm font-medium text-[hsl(var(--muted-foreground))]">Created</th>
          <th className="text-right py-3 px-4 text-sm font-medium text-[hsl(var(--muted-foreground))]">Actions</th>
        </tr>
      </thead>
      <tbody>
        {agents.map((agent) => (
          <tr
            key={agent.id}
            className="border-b border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))] cursor-pointer transition-colours"
            onClick={() => navigate(`/agents/${agent.id}/graph`)}
          >
            <td className="py-3 px-4 text-sm font-medium">{agent.name}</td>
            <td className="py-3 px-4"><AgentStatusBadge status={agent.status} /></td>
            <td className="py-3 px-4 text-sm text-[hsl(var(--muted-foreground))]">
              {new Date(agent.created_at).toLocaleDateString()}
            </td>
            <td className="py-3 px-4 text-right">
              <button
                onClick={(e) => { e.stopPropagation(); onEdit(agent) }}
                className="p-1 rounded hover:bg-[hsl(var(--accent))] mr-1"
              >
                <Pencil className="h-4 w-4" />
              </button>
              <button
                onClick={(e) => { e.stopPropagation(); onDelete(agent) }}
                className="p-1 rounded hover:bg-red-500/20 text-red-400"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
