import { useState } from 'react'

interface PromptPreviewProps {
  variables: string[]
  onRender: (variables: Record<string, string>) => void
  rendered: string | null
}

export function PromptPreview({ variables, onRender, rendered }: PromptPreviewProps) {
  const [values, setValues] = useState<Record<string, string>>({})

  return (
    <div className="space-y-4">
      <h3 className="text-sm font-semibold">Preview</h3>
      {variables.length > 0 && (
        <div className="space-y-2">
          {variables.map((v) => (
            <div key={v}>
              <label className="block text-xs font-medium mb-1">{v}</label>
              <input type="text" value={values[v] || ''} onChange={(e) => setValues({ ...values, [v]: e.target.value })}
                className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm"
                placeholder={`Value for ${v}`} />
            </div>
          ))}
        </div>
      )}
      <button onClick={() => onRender(values)}
        className="px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">
        Render
      </button>
      {rendered && (
        <div className="p-3 rounded-md bg-[hsl(var(--muted))] text-sm font-mono whitespace-pre-wrap">
          {rendered}
        </div>
      )}
    </div>
  )
}
