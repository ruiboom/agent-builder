import { useState } from 'react'
import type { TestRun, ComparisonResult } from '@/api/types'
import { cn } from '@/lib/utils'

interface RunComparisonViewProps {
  runs: TestRun[]
  onCompare: (baselineId: string, currentId: string, threshold: number) => void
  result: ComparisonResult | null
}

export function RunComparisonView({ runs, onCompare, result }: RunComparisonViewProps) {
  const [baselineId, setBaselineId] = useState('')
  const [currentId, setCurrentId] = useState('')
  const [threshold, setThreshold] = useState(0.1)

  const completedRuns = runs.filter((r) => r.status === 'completed')

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-xs font-medium mb-1">Baseline Run</label>
          <select value={baselineId} onChange={(e) => setBaselineId(e.target.value)}
            className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
            <option value="">Select...</option>
            {completedRuns.map((r) => (
              <option key={r.id} value={r.id}>{new Date(r.created_at).toLocaleString()}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium mb-1">Current Run</label>
          <select value={currentId} onChange={(e) => setCurrentId(e.target.value)}
            className="w-full px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm">
            <option value="">Select...</option>
            {completedRuns.map((r) => (
              <option key={r.id} value={r.id}>{new Date(r.created_at).toLocaleString()}</option>
            ))}
          </select>
        </div>
      </div>
      <div className="flex items-end gap-4">
        <div>
          <label className="block text-xs font-medium mb-1">Threshold</label>
          <input type="number" value={threshold} step={0.01} min={0} max={1} onChange={(e) => setThreshold(Number(e.target.value))}
            className="w-24 px-2 py-1.5 rounded-md border border-[hsl(var(--input))] bg-transparent text-sm" />
        </div>
        <button onClick={() => baselineId && currentId && onCompare(baselineId, currentId, threshold)}
          disabled={!baselineId || !currentId}
          className="px-4 py-1.5 text-sm rounded-md bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))] disabled:opacity-50">
          Compare
        </button>
      </div>

      {result && (
        <div className="space-y-2">
          <p className="text-sm font-medium">
            Regressions: <span className={result.total_regressions > 0 ? 'text-red-400' : 'text-green-400'}>{result.total_regressions}</span>
          </p>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[hsl(var(--border))]">
                <th className="text-left py-1 text-xs">Case</th>
                <th className="text-left py-1 text-xs">Evaluator</th>
                <th className="text-right py-1 text-xs">Diff</th>
                <th className="text-right py-1 text-xs">Regression</th>
              </tr>
            </thead>
            <tbody>
              {result.cases.map((c) =>
                Object.entries(c.score_diffs).map(([evaluator, diff]) => (
                  <tr key={`${c.test_case_id}-${evaluator}`} className="border-b border-[hsl(var(--border))]">
                    <td className="py-1">{c.test_case_id.slice(0, 8)}...</td>
                    <td className="py-1">{evaluator}</td>
                    <td className={cn('py-1 text-right', diff > 0 ? 'text-green-400' : diff < 0 ? 'text-red-400' : '')}>{(diff * 100).toFixed(1)}%</td>
                    <td className="py-1 text-right">{c.regressions.includes(evaluator) ? '\u26A0' : '\u2014'}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
