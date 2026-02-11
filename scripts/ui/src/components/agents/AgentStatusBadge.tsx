import { cn } from '@/lib/utils'

const statusStyles: Record<string, string> = {
  draft: 'bg-yellow-500/20 text-yellow-400',
  active: 'bg-green-500/20 text-green-400',
  archived: 'bg-gray-500/20 text-gray-400',
}

export function AgentStatusBadge({ status }: { status: string }) {
  return (
    <span className={cn(
      'inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium',
      statusStyles[status] || 'bg-gray-500/20 text-gray-400'
    )}>
      {status}
    </span>
  )
}
