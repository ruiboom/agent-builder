import { Outlet, useParams } from 'react-router-dom'
import { useAgent } from '@/hooks/useAgents'

export function AgentDetailLayout() {
  const { agentId } = useParams()
  const { data: agent, isLoading } = useAgent(agentId!)

  if (isLoading) {
    return (
      <div className="p-6">
        <div className="animate-pulse h-6 w-48 bg-[hsl(var(--muted))] rounded" />
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      <div className="px-6 py-3 border-b border-[hsl(var(--border))] flex items-center justify-between">
        <h2 className="text-lg font-semibold">{agent?.name || 'Agent'}</h2>
        <span className="text-xs text-[hsl(var(--muted-foreground))]">{agentId}</span>
      </div>
      <div className="flex-1 overflow-auto">
        <Outlet />
      </div>
    </div>
  )
}
