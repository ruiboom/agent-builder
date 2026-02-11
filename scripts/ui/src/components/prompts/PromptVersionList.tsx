import type { Prompt } from '@/api/types'
import { cn } from '@/lib/utils'

interface PromptVersionListProps {
  prompts: Prompt[]
  selectedId: string | null
  onSelect: (prompt: Prompt) => void
  onActivate: (id: string) => void
}

export function PromptVersionList({ prompts, selectedId, onSelect, onActivate }: PromptVersionListProps) {
  const grouped = prompts.reduce<Record<string, Prompt[]>>((acc, p) => {
    if (!acc[p.name]) acc[p.name] = []
    acc[p.name].push(p)
    return acc
  }, {})

  return (
    <div className="space-y-4">
      {Object.entries(grouped).map(([name, versions]) => (
        <div key={name}>
          <p className="text-xs font-medium text-[hsl(var(--muted-foreground))] uppercase tracking-wider mb-1">{name}</p>
          <div className="space-y-1">
            {versions.sort((a, b) => b.version - a.version).map((p) => (
              <div
                key={p.id}
                onClick={() => onSelect(p)}
                className={cn(
                  'flex items-center justify-between px-3 py-2 rounded-md text-sm cursor-pointer transition-colours',
                  'hover:bg-[hsl(var(--accent))]',
                  selectedId === p.id && 'bg-[hsl(var(--accent))]',
                  p.is_active && 'border-l-2 border-green-500'
                )}
              >
                <span>v{p.version}{p.is_active && ' (active)'}</span>
                {!p.is_active && (
                  <button
                    onClick={(e) => { e.stopPropagation(); onActivate(p.id) }}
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
        <p className="text-sm text-[hsl(var(--muted-foreground))]">No prompts yet.</p>
      )}
    </div>
  )
}
