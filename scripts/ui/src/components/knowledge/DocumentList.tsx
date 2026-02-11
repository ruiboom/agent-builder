import { Play } from 'lucide-react'
import type { Document } from '@/api/types'
import { cn } from '@/lib/utils'

const statusStyles: Record<string, string> = {
  pending: 'bg-yellow-500/20 text-yellow-400',
  processing: 'bg-blue-500/20 text-blue-400',
  ready: 'bg-green-500/20 text-green-400',
  failed: 'bg-red-500/20 text-red-400',
}

interface DocumentListProps {
  documents: Document[]
  onIngest: (docId: string) => void
}

export function DocumentList({ documents, onIngest }: DocumentListProps) {
  if (documents.length === 0) {
    return <p className="text-sm text-[hsl(var(--muted-foreground))]">No documents uploaded yet.</p>
  }

  return (
    <table className="w-full">
      <thead>
        <tr className="border-b border-[hsl(var(--border))]">
          <th className="text-left py-2 px-3 text-xs font-medium text-[hsl(var(--muted-foreground))]">Name</th>
          <th className="text-left py-2 px-3 text-xs font-medium text-[hsl(var(--muted-foreground))]">Status</th>
          <th className="text-left py-2 px-3 text-xs font-medium text-[hsl(var(--muted-foreground))]">Created</th>
          <th className="text-right py-2 px-3 text-xs font-medium text-[hsl(var(--muted-foreground))]">Actions</th>
        </tr>
      </thead>
      <tbody>
        {documents.map((doc) => (
          <tr key={doc.id} className="border-b border-[hsl(var(--border))]">
            <td className="py-2 px-3 text-sm">{doc.name}</td>
            <td className="py-2 px-3">
              <span className={cn('inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium', statusStyles[doc.status] || '')}>
                {doc.status === 'processing' && <span className="mr-1 animate-spin">&#9696;</span>}
                {doc.status}
              </span>
            </td>
            <td className="py-2 px-3 text-sm text-[hsl(var(--muted-foreground))]">{new Date(doc.created_at).toLocaleDateString()}</td>
            <td className="py-2 px-3 text-right">
              {doc.status === 'pending' && (
                <button onClick={() => onIngest(doc.id)}
                  className="p-1 rounded hover:bg-[hsl(var(--accent))] text-sm" title="Ingest">
                  <Play className="h-4 w-4" />
                </button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
