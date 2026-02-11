import { Trash2 } from 'lucide-react'

interface TurnEditorProps {
  index: number
  user: string
  expected: string
  evaluators: string[]
  availableEvaluators: string[]
  onUpdate: (data: { user: string; expected: string; evaluators: string[] }) => void
  onDelete: () => void
}

export function TurnEditor({ index, user, expected, evaluators, availableEvaluators, onUpdate, onDelete }: TurnEditorProps) {
  return (
    <div className="border border-[hsl(var(--border))] rounded-md p-3 space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-[hsl(var(--muted-foreground))]">Turn {index + 1}</span>
        <button onClick={onDelete} className="p-0.5 rounded hover:bg-red-500/20 text-red-400"><Trash2 className="h-3 w-3" /></button>
      </div>
      <div>
        <label className="block text-xs mb-1">User message</label>
        <textarea value={user} onChange={(e) => onUpdate({ user: e.target.value, expected, evaluators })}
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm min-h-[50px]" />
      </div>
      <div>
        <label className="block text-xs mb-1">Expected response</label>
        <textarea value={expected} onChange={(e) => onUpdate({ user, expected: e.target.value, evaluators })}
          className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm min-h-[50px]" />
      </div>
      <div>
        <label className="block text-xs mb-1">Evaluators</label>
        <div className="flex flex-wrap gap-1">
          {availableEvaluators.map((ev) => (
            <label key={ev} className="inline-flex items-center gap-1 text-xs">
              <input type="checkbox" checked={evaluators.includes(ev)}
                onChange={(e) => {
                  const newEvals = e.target.checked ? [...evaluators, ev] : evaluators.filter((x) => x !== ev)
                  onUpdate({ user, expected, evaluators: newEvals })
                }} />
              {ev}
            </label>
          ))}
        </div>
      </div>
    </div>
  )
}
