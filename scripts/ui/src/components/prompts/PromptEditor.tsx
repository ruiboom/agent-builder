import { useState } from 'react'

interface PromptEditorProps {
  initialName?: string
  initialContent?: string
  initialVariables?: string[]
  onSubmit: (data: { name: string; content: string; variables: string[] }) => void
  onCancel: () => void
  isNew?: boolean
}

export function PromptEditor({ initialName = '', initialContent = '', initialVariables = [], onSubmit, onCancel, isNew = true }: PromptEditorProps) {
  const [name, setName] = useState(initialName)
  const [content, setContent] = useState(initialContent)
  const [variableInput, setVariableInput] = useState('')
  const [variables, setVariables] = useState<string[]>(initialVariables)

  const addVariable = () => {
    const v = variableInput.trim()
    if (v && !variables.includes(v)) {
      setVariables([...variables, v])
      setVariableInput('')
    }
  }

  const removeVariable = (v: string) => {
    setVariables(variables.filter((x) => x !== v))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim() || !content.trim()) return
    onSubmit({ name: name.trim(), content, variables })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium mb-1">Name</label>
        <input type="text" value={name} onChange={(e) => setName(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm"
          readOnly={!isNew} placeholder="Prompt name" required />
      </div>
      <div>
        <label className="block text-sm font-medium mb-1">Content (Jinja2)</label>
        <textarea value={content} onChange={(e) => setContent(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm font-mono min-h-[200px]"
          placeholder="You are a {{role}} who..." required />
      </div>
      <div>
        <label className="block text-sm font-medium mb-1">Variables</label>
        <div className="flex gap-2 mb-2">
          <input type="text" value={variableInput} onChange={(e) => setVariableInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); addVariable() } }}
            className="flex-1 px-3 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm"
            placeholder="Variable name" />
          <button type="button" onClick={addVariable}
            className="px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">Add</button>
        </div>
        <div className="flex flex-wrap gap-1">
          {variables.map((v) => (
            <span key={v} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs bg-[hsl(var(--secondary))] text-[hsl(var(--secondary-foreground))]">
              {v}
              <button type="button" onClick={() => removeVariable(v)} className="hover:text-red-400">&times;</button>
            </span>
          ))}
        </div>
      </div>
      <div className="flex gap-2 justify-end">
        <button type="button" onClick={onCancel} className="px-4 py-2 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">Cancel</button>
        <button type="submit" className="px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]">
          {isNew ? 'Create Version' : 'Save'}
        </button>
      </div>
    </form>
  )
}
