import { useState } from 'react'
import { useValidatePythonFunction } from '@/hooks/usePythonFunctions'

interface FunctionEditorProps {
  initialName?: string
  initialCode?: string
  initialDescription?: string
  onSubmit: (data: { name: string; code: string; description?: string }) => void
  onCancel: () => void
  isNew?: boolean
}

const PLACEHOLDER_CODE = `def run(state):
    """Process the agent state.

    Args:
        state: dict with 'messages' (list of {role, content}) and 'current_response' (str)

    Returns:
        Modified state dict with 'messages' and 'current_response' keys.
    """
    messages = state["messages"]
    # Your logic here
    return state
`

export function FunctionEditor({ initialName = '', initialCode = '', initialDescription = '', onSubmit, onCancel, isNew = true }: FunctionEditorProps) {
  const [name, setName] = useState(initialName)
  const [code, setCode] = useState(initialCode || PLACEHOLDER_CODE)
  const [description, setDescription] = useState(initialDescription)
  const validate = useValidatePythonFunction()

  const handleValidate = () => {
    validate.mutate(code)
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim() || !code.trim()) return
    onSubmit({ name: name.trim(), code, description: description.trim() || undefined })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium mb-1">Name</label>
        <input type="text" value={name} onChange={(e) => setName(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm"
          readOnly={!isNew} placeholder="Function name" required />
      </div>
      <div>
        <label className="block text-sm font-medium mb-1">Description (optional)</label>
        <input type="text" value={description} onChange={(e) => setDescription(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm"
          placeholder="What does this function do?" />
      </div>
      <div>
        <div className="flex items-center justify-between mb-1">
          <label className="block text-sm font-medium">Code (Python)</label>
          <button type="button" onClick={handleValidate}
            className="text-xs px-2 py-1 rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">
            Validate
          </button>
        </div>
        <textarea value={code} onChange={(e) => setCode(e.target.value)}
          className="w-full px-3 py-2 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm font-mono min-h-[300px]"
          placeholder={PLACEHOLDER_CODE} required />
        {validate.data && (
          <div className={`mt-2 text-xs ${validate.data.is_valid ? 'text-green-400' : 'text-red-400'}`}>
            {validate.data.is_valid ? 'Valid' : validate.data.errors.join(', ')}
          </div>
        )}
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
