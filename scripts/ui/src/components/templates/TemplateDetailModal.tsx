import { X } from 'lucide-react'
import { useTemplate } from '@/hooks/useTemplates'

interface TemplateDetailModalProps {
  templateId: string
  onApply: (templateId: string) => void
  onClose: () => void
}

export function TemplateDetailModal({ templateId, onApply, onClose }: TemplateDetailModalProps) {
  const { data: template, isLoading } = useTemplate(templateId)

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="bg-[hsl(var(--card))] border border-[hsl(var(--border))] rounded-lg shadow-lg w-full max-w-lg mx-4 max-h-[80vh] flex flex-col">
        <div className="flex items-center justify-between px-4 py-3 border-b border-[hsl(var(--border))]">
          <h2 className="text-lg font-semibold">
            {isLoading ? 'Loading...' : template?.name}
          </h2>
          <button onClick={onClose} className="p-1 rounded hover:bg-[hsl(var(--accent))]">
            <X className="h-4 w-4" />
          </button>
        </div>

        {isLoading ? (
          <div className="p-4 space-y-3 animate-pulse">
            <div className="h-4 bg-[hsl(var(--muted))] rounded w-3/4" />
            <div className="h-4 bg-[hsl(var(--muted))] rounded w-1/2" />
          </div>
        ) : template ? (
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            <p className="text-sm text-[hsl(var(--muted-foreground))]">{template.description}</p>

            <div>
              <h3 className="text-sm font-medium mb-2">Nodes ({template.nodes.length})</h3>
              <div className="space-y-1">
                {template.nodes.map((n, i) => (
                  <div key={i} className="flex items-center gap-2 text-xs text-[hsl(var(--muted-foreground))]">
                    <span className="w-2 h-2 rounded-full bg-current shrink-0" />
                    <span className="font-medium text-[hsl(var(--foreground))]">{n.name}</span>
                    <span className="text-[hsl(var(--muted-foreground))]">({n.node_type})</span>
                  </div>
                ))}
              </div>
            </div>

            {template.edges.length > 0 && (
              <div>
                <h3 className="text-sm font-medium mb-2">Edges ({template.edges.length})</h3>
                <div className="space-y-1">
                  {template.edges.map((e, i) => (
                    <div key={i} className="text-xs text-[hsl(var(--muted-foreground))]">
                      {e.source_node_name} &rarr; {e.target_node_name}
                      {e.edge_type === 'conditional' && (
                        <span className="ml-1 text-amber-400">({e.condition})</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div>
              <h3 className="text-sm font-medium mb-2">Setup Guidance</h3>
              <p className="text-xs text-[hsl(var(--muted-foreground))] whitespace-pre-line">
                {template.setup_guidance}
              </p>
            </div>
          </div>
        ) : null}

        <div className="flex gap-2 justify-end px-4 py-3 border-t border-[hsl(var(--border))]">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]"
          >
            Cancel
          </button>
          <button
            onClick={() => onApply(templateId)}
            disabled={isLoading}
            className="px-4 py-2 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] hover:opacity-90 disabled:opacity-50"
          >
            Use Template
          </button>
        </div>
      </div>
    </div>
  )
}
