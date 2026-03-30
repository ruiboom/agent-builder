import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { AppLayout } from '@/components/layout/AppLayout'
import { AgentListPage } from '@/pages/AgentListPage'
import { AgentDetailLayout } from '@/pages/AgentDetailLayout'
import { GraphEditorPage } from '@/pages/GraphEditorPage'
import { PromptManagerPage } from '@/pages/PromptManagerPage'
import { KnowledgeManagerPage } from '@/pages/KnowledgeManagerPage'
import { TestDashboardPage } from '@/pages/TestDashboardPage'
import { ChatInterfacePage } from '@/pages/ChatInterfacePage'
import { FunctionManagerPage } from '@/pages/FunctionManagerPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      refetchOnWindowFocus: true,
    },
  },
})

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<Navigate to="/agents" replace />} />
            <Route path="/agents" element={<AgentListPage />} />
            <Route path="/agents/:agentId" element={<AgentDetailLayout />}>
              <Route index element={<Navigate to="graph" replace />} />
              <Route path="graph" element={<GraphEditorPage />} />
              <Route path="prompts" element={<PromptManagerPage />} />
              <Route path="functions" element={<FunctionManagerPage />} />
              <Route path="knowledge" element={<KnowledgeManagerPage />} />
              <Route path="tests" element={<TestDashboardPage />} />
              <Route path="chat" element={<ChatInterfacePage />} />
            </Route>
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
