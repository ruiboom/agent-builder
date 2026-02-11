import { Play } from 'lucide-react'
import type { TestRun } from '@/api/types'
import { cn } from '@/lib/utils'

const statusStyles: Record<string, string> = {
  pending: 'bg-gray-500/20 text-gray-400',
  running: 'bg-blue-500/20 text-blue-400',
  completed: 'bg-green-500/20 text-green-400',
  failed: 'bg-red-500/20 text-red-400',
}

interface TestRunPanelProps {
  runs: TestRun[]
  selectedRunId: string | null
  onRun: () => void
  onSelectRun: (runId: string) => void
  isRunning?: boolean
}

export function TestRunPanel({ runs, selectedRunId, onRun, onSelectRun, isRunning }: TestRunPanelProps) {
  return (
    <div className="space-y-4">
      <button onClick={onRun} disabled={isRunning}
        className="flex items-center gap-1 px-3 py-1.5 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] disabled:opacity-50 w-full justify-center">
        <Play className="h-4 w-4" /> {isRunning ? 'Running...' : 'Run Tests'}
      </button>
      <div className="space-y-1">
        <p className="text-xs font-medium text-[hsl(var(--muted-foreground))] uppercase">Run History</p>
        {runs.map((run) => (
          <div key={run.id} onClick={() => onSelectRun(run.id)}
            className={cn('flex items-center justify-between px-3 py-2 rounded-md text-sm cursor-pointer hover:bg-[hsl(var(--accent))]', selectedRunId === run.id && 'bg-[hsl(var(--accent))]')}>
            <span className="text-xs">{new Date(run.created_at).toLocaleString()}</span>
            <span className={cn('px-2 py-0.5 rounded-full text-xs', statusStyles[run.status])}>{run.status}</span>
          </div>
        ))}
        {runs.length === 0 && <p className="text-xs text-[hsl(var(--muted-foreground))]">No runs yet.</p>}
      </div>
    </div>
  )
}
