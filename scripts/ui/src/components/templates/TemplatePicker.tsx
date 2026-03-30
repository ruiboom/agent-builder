import { MessageSquare, BookOpen, Layers, GitFork, File } from 'lucide-react'
import { useTemplates } from '@/hooks/useTemplates'
import type { TemplateMetadata } from '@/api/types'

const CATEGORY_ICONS: Record<string, typeof MessageSquare> = {
  basic: MessageSquare,
  retrieval: BookOpen,
  pipeline: Layers,
  routing: GitFork,
}

const CATEGORY_COLOURS: Record<string, string> = {
  basic: 'border-blue-500/30 text-blue-400',
  retrieval: 'border-purple-500/30 text-purple-400',
  pipeline: 'border-amber-500/30 text-amber-400',
  routing: 'border-green-500/30 text-green-400',
}

interface TemplatePickerProps {
  onSelect: (templateId: string | null) => void
  selectedId?: string | null
}

export function TemplatePicker({ onSelect, selectedId }: TemplatePickerProps) {
  const { data: templates, isLoading } = useTemplates()

  if (isLoading) {
    return (
      <div className="grid grid-cols-2 gap-3">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 animate-pulse bg-[hsl(var(--muted))] rounded-lg" />
        ))}
      </div>
    )
  }

  return (
    <div className="grid grid-cols-2 gap-3">
      <TemplateCard
        id={null}
        name="Blank"
        description="Start with an empty graph and build from scratch."
        category="blank"
        isSelected={selectedId === null}
        onSelect={() => onSelect(null)}
      />
      {(templates || []).map((t) => (
        <TemplateCard
          key={t.id}
          id={t.id}
          name={t.name}
          description={t.description}
          category={t.category}
          isSelected={selectedId === t.id}
          onSelect={() => onSelect(t.id)}
        />
      ))}
    </div>
  )
}

function TemplateCard({
  id,
  name,
  description,
  category,
  isSelected,
  onSelect,
}: {
  id: string | null
  name: string
  description: string
  category: string
  isSelected: boolean
  onSelect: () => void
}) {
  const Icon = (id === null ? File : CATEGORY_ICONS[category]) || File
  const colour = id === null ? 'border-gray-500/30 text-gray-400' : (CATEGORY_COLOURS[category] || 'border-gray-500/30 text-gray-400')
  const ring = isSelected ? 'ring-2 ring-[hsl(var(--ring))]' : ''

  return (
    <button
      type="button"
      onClick={onSelect}
      className={`flex flex-col items-start gap-2 p-3 rounded-lg border ${colour} bg-[hsl(var(--card))] hover:opacity-90 transition-opacity text-left ${ring}`}
    >
      <div className="flex items-center gap-2">
        <Icon className="h-4 w-4 shrink-0" />
        <span className="text-sm font-medium text-[hsl(var(--foreground))]">{name}</span>
      </div>
      <p className="text-xs text-[hsl(var(--muted-foreground))] line-clamp-2">{description}</p>
      {id !== null && (
        <span className="text-[10px] uppercase tracking-wider text-[hsl(var(--muted-foreground))] bg-[hsl(var(--muted))] px-1.5 py-0.5 rounded">
          {category}
        </span>
      )}
    </button>
  )
}
