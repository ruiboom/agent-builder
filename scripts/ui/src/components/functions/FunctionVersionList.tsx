import type { PythonFunction } from '@/api/types'
import { cn } from '@/lib/utils'

interface FunctionVersionListProps {
  functions: PythonFunction[]
  selectedId: string | null
  onSelect: (fn: PythonFunction) => void
  onActivate: (id: string) => void
}

export function FunctionVersionList({ functions, selectedId, onSelect, onActivate }: FunctionVersionListProps) {
  const grouped = functions.reduce<Record<string, PythonFunction[]>>((acc, f) => {
    if (!acc[f.name]) acc[f.name] = []
    acc[f.name].push(f)
    return acc
  }, {})

  return (
    <div className="space-y-4">
      {Object.entries(grouped).map(([name, versions]) => (
        <div key={name}>
          <p className="text-xs font-medium text-[hsl(var(--muted-foreground))] uppercase tracking-wider mb-1">{name}</p>
          <div className="space-y-1">
            {versions.sort((a, b) => b.version - a.version).map((f) => (
              <div
                key={f.id}
                onClick={() => onSelect(f)}
                className={cn(
                  'flex items-center justify-between px-3 py-2 rounded-md text-sm cursor-pointer transition-colours',
                  'hover:bg-[hsl(var(--accent))]',
                  selectedId === f.id && 'bg-[hsl(var(--accent))]',
                  f.is_active && 'border-l-2 border-green-500'
                )}
              >
                <span>v{f.version}{f.is_active && ' (active)'}</span>
                {!f.is_active && (
                  <button
                    onClick={(e) => { e.stopPropagation(); onActivate(f.id) }}
                    className="text-xs text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]"
                  >
                    Activate
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      ))}
      {Object.keys(grouped).length === 0 && (
        <p className="text-sm text-[hsl(var(--muted-foreground))]">No functions yet.</p>
      )}
    </div>
  )
}
