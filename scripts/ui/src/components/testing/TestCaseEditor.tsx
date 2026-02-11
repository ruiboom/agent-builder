import { useState } from 'react'
import { Plus } from 'lucide-react'
import { TurnEditor } from './TurnEditor'

interface Turn {
  user: string
  expected: string
  evaluators: string[]
}

interface TestCaseEditorProps {
  availableEvaluators: string[]
  onSubmit: (data: { name: string; turns: Turn[] }) => void
  onCancel: () => void
}

export function TestCaseEditor({ availableEvaluators, onSubmit, onCancel }: TestCaseEditorProps) {
  const [name, setName] = useState('')
  const [turns, setTurns] = useState<Turn[]>([{ user: '', expected: '', evaluators: [] }])

  const addTurn = () => setTurns([...turns, { user: '', expected: '', evaluators: [] }])
  const removeTurn = (i: number) => setTurns(turns.filter((_, idx) => idx !== i))
  const updateTurn = (i: number, data: Turn) => {
    const newTurns = [...turns]
    newTurns[i] = data
    setTurns(newTurns)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return
    onSubmit({ name: name.trim(), turns })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium mb-1">Test Case Name</label>
        <input type="text" value={name} onChange={(e) => setName(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm" required />
      </div>
      <div className="space-y-2">
        {turns.map((turn, i) => (
          <TurnEditor key={i} index={i} {...turn} availableEvaluators={availableEvaluators}
            onUpdate={(data) => updateTurn(i, data)} onDelete={() => removeTurn(i)} />
        ))}
      </div>
      <button type="button" onClick={addTurn}
        className="flex items-center gap-1 text-sm text-[hsl(var(--muted-foreground))] hover:text-[hsl(var(--foreground))]">
        <Plus className="h-4 w-4" /> Add Turn
      </button>
      <div className="flex gap-2 justify-end">
        <button type="button" onClick={onCancel} className="px-4 py-2 text-sm rounded-md border border-[hsl(var(--border))]">Cancel</button>
        <button type="submit" className="px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]">Create</button>
      </div>
    </form>
  )
}
