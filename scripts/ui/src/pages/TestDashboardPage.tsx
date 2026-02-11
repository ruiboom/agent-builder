import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useTestSets, useCreateTestSet, useTestCases, useCreateTestCase, useTestRuns, useCreateTestRun, useTestResults, useCompareRuns, useEvaluators } from '@/hooks/useTesting'
import { TestSetList } from '@/components/testing/TestSetList'
import { TestCaseEditor } from '@/components/testing/TestCaseEditor'
import { TestRunPanel } from '@/components/testing/TestRunPanel'
import { TestResultView } from '@/components/testing/TestResultView'
import { RunComparisonView } from '@/components/testing/RunComparisonView'
import type { TestSet, ComparisonResult } from '@/api/types'

type TabId = 'cases' | 'results' | 'compare'

export function TestDashboardPage() {
  const { agentId } = useParams()
  const { data: testSetsData } = useTestSets(agentId!)
  const createTestSet = useCreateTestSet(agentId!)
  const { data: evaluatorsData } = useEvaluators()
  const [selectedSet, setSelectedSet] = useState<TestSet | null>(null)
  const [tab, setTab] = useState<TabId>('cases')
  const [showCreateCase, setShowCreateCase] = useState(false)
  const [selectedRunId, setSelectedRunId] = useState<string | null>(null)
  const [comparisonResult, setComparisonResult] = useState<ComparisonResult | null>(null)

  const { data: casesData } = useTestCases(selectedSet?.id)
  const createTestCase = useCreateTestCase(selectedSet?.id || '')
  const { data: runsData } = useTestRuns(selectedSet?.id)
  const createTestRun = useCreateTestRun(selectedSet?.id || '')
  const { data: resultsData } = useTestResults(selectedRunId || undefined)
  const compareRuns = useCompareRuns()

  const evaluatorNames = evaluatorsData?.items.map((e) => e.name) || ['exact_match', 'contains']
  const tabs: { id: TabId; label: string }[] = [
    { id: 'cases', label: 'Test Cases' },
    { id: 'results', label: 'Results' },
    { id: 'compare', label: 'Compare' },
  ]

  return (
    <div className="flex h-full">
      <div className="w-56 border-r border-[hsl(var(--border))] p-4 overflow-auto space-y-4">
        <TestSetList
          testSets={testSetsData?.items || []}
          selectedId={selectedSet?.id || null}
          onSelect={(ts) => { setSelectedSet(ts); setSelectedRunId(null) }}
          onCreate={() => {
            const name = prompt('Test set name:')
            if (name) createTestSet.mutate({ name, agent_id: agentId! })
          }}
          onDelete={() => {}}
        />
        {selectedSet && (
          <TestRunPanel
            runs={runsData?.items || []}
            selectedRunId={selectedRunId}
            onRun={() => createTestRun.mutate({ test_set_id: selectedSet.id, agent_id: agentId! })}
            onSelectRun={setSelectedRunId}
            isRunning={createTestRun.isPending}
          />
        )}
      </div>

      <div className="flex-1 overflow-auto">
        {selectedSet && (
          <>
            <div className="flex border-b border-[hsl(var(--border))]">
              {tabs.map((t) => (
                <button key={t.id} onClick={() => setTab(t.id)}
                  className={`px-4 py-2 text-sm border-b-2 ${tab === t.id ? 'border-[hsl(var(--primary))] font-medium' : 'border-transparent text-[hsl(var(--muted-foreground))]'}`}>
                  {t.label}
                </button>
              ))}
            </div>

            <div className="p-4">
              {tab === 'cases' && (
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold">Cases ({casesData?.total || 0})</h3>
                    <button onClick={() => setShowCreateCase(true)}
                      className="px-3 py-1.5 text-sm rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))]">New Case</button>
                  </div>
                  {showCreateCase && (
                    <TestCaseEditor availableEvaluators={evaluatorNames}
                      onSubmit={(data) => {
                        createTestCase.mutate({ test_set_id: selectedSet.id, ...data }, { onSuccess: () => setShowCreateCase(false) })
                      }}
                      onCancel={() => setShowCreateCase(false)} />
                  )}
                  {casesData?.items.map((tc) => (
                    <div key={tc.id} className="border border-[hsl(var(--border))] rounded-md p-3">
                      <p className="text-sm font-medium">{tc.name}</p>
                      <p className="text-xs text-[hsl(var(--muted-foreground))]">{tc.turns.length} turn(s)</p>
                    </div>
                  ))}
                </div>
              )}

              {tab === 'results' && (
                <TestResultView results={resultsData?.items || []} />
              )}

              {tab === 'compare' && (
                <RunComparisonView
                  runs={runsData?.items || []}
                  result={comparisonResult}
                  onCompare={(baselineId, currentId, threshold) => {
                    compareRuns.mutate({ baseline_run_id: baselineId, current_run_id: currentId, threshold }, {
                      onSuccess: (data) => setComparisonResult(data),
                    })
                  }}
                />
              )}
            </div>
          </>
        )}

        {!selectedSet && (
          <div className="flex items-center justify-center h-full text-[hsl(var(--muted-foreground))]">
            Select a test set to get started
          </div>
        )}
      </div>
    </div>
  )
}
