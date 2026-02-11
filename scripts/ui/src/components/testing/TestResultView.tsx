import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import type { TestResult } from '@/api/types'
import { cn } from '@/lib/utils'

interface TestResultViewProps {
  results: TestResult[]
}

export function TestResultView({ results }: TestResultViewProps) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set())

  const toggle = (id: string) => {
    const next = new Set(expanded)
    if (next.has(id)) next.delete(id)
    else next.add(id)
    setExpanded(next)
  }

  if (results.length === 0) return <p className="text-sm text-[hsl(var(--muted-foreground))]">No results.</p>

  const passed = results.filter((r) => r.status === 'passed').length

  return (
    <div className="space-y-2">
      <div className="text-sm">
        <span className="text-green-400">{passed} passed</span>{' / '}
        <span className="text-red-400">{results.length - passed} failed</span>{' / '}
        <span>{results.length} total</span>
      </div>
      {results.map((r) => (
        <div key={r.id} className="border border-[hsl(var(--border))] rounded-md">
          <div onClick={() => toggle(r.id)}
            className="flex items-center gap-2 px-3 py-2 cursor-pointer hover:bg-[hsl(var(--accent))]">
            {expanded.has(r.id) ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
            <span className={cn('text-xs px-2 py-0.5 rounded-full', r.status === 'passed' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400')}>
              {r.status}
            </span>
            <span className="text-sm">{r.test_case_id.slice(0, 8)}...</span>
            <div className="ml-auto flex gap-2">
              {Object.entries(r.scores).map(([k, v]) => (
                <span key={k} className={cn('text-xs', v >= 0.8 ? 'text-green-400' : v >= 0.5 ? 'text-yellow-400' : 'text-red-400')}>
                  {k}: {(v * 100).toFixed(0)}%
                </span>
              ))}
            </div>
          </div>
          {expanded.has(r.id) && (
            <div className="px-3 py-2 border-t border-[hsl(var(--border))] space-y-2">
              {r.transcript.map((t, i) => (
                <div key={i} className={cn('text-sm px-3 py-1 rounded', t.role === 'user' ? 'bg-[hsl(var(--primary))]/10' : 'bg-[hsl(var(--muted))]')}>
                  <span className="text-xs font-medium text-[hsl(var(--muted-foreground))]">{t.role}:</span>{' '}
                  {t.content}
                  {t.expected && <div className="text-xs text-[hsl(var(--muted-foreground))] mt-0.5">Expected: {t.expected}</div>}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
