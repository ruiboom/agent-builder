import { Plus, Trash2 } from 'lucide-react'
import type { TestSet } from '@/api/types'
import { cn } from '@/lib/utils'

interface TestSetListProps {
  testSets: TestSet[]
  selectedId: string | null
  onSelect: (ts: TestSet) => void
  onCreate: () => void
  onDelete: (id: string) => void
}

export function TestSetList({ testSets, selectedId, onSelect, onCreate, onDelete }: TestSetListProps) {
  return (
    <div>
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-sm">Test Sets</h3>
        <button onClick={onCreate} className="p-1 rounded hover:bg-[hsl(var(--accent))]"><Plus className="h-4 w-4" /></button>
      </div>
      <div className="space-y-1">
        {testSets.map((ts) => (
          <div key={ts.id} onClick={() => onSelect(ts)}
            className={cn('flex items-center justify-between px-3 py-2 rounded-md text-sm cursor-pointer hover:bg-[hsl(var(--accent))]', selectedId === ts.id && 'bg-[hsl(var(--accent))]')}>
            <span>{ts.name}</span>
            <button onClick={(e) => { e.stopPropagation(); onDelete(ts.id) }}
              className="p-0.5 rounded hover:bg-red-500/20 text-red-400"><Trash2 className="h-3 w-3" /></button>
          </div>
        ))}
        {testSets.length === 0 && <p className="text-sm text-[hsl(var(--muted-foreground))]">No test sets.</p>}
      </div>
    </div>
  )
}
