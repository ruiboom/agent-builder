import { Link, useParams, useLocation } from 'react-router-dom'
import { Bot, GitBranch, MessageSquare, FileText, Code2, Database, FlaskConical, ChevronLeft, ChevronRight } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useUIStore } from '@/stores/ui'

const agentTabs = [
  { path: 'graph', label: 'Graph', icon: GitBranch },
  { path: 'prompts', label: 'Prompts', icon: FileText },
  { path: 'functions', label: 'Functions', icon: Code2 },
  { path: 'knowledge', label: 'Knowledge', icon: Database },
  { path: 'tests', label: 'Tests', icon: FlaskConical },
  { path: 'chat', label: 'Chat', icon: MessageSquare },
]

export function Sidebar() {
  const { agentId } = useParams()
  const location = useLocation()
  const { sidebarOpen, setSidebarOpen } = useUIStore()

  return (
    <aside className={cn(
      'flex flex-col border-r border-[hsl(var(--border))] bg-[hsl(var(--card))] transition-all duration-200',
      sidebarOpen ? 'w-56' : 'w-14'
    )}>
      <div className="flex items-center justify-between p-4 border-b border-[hsl(var(--border))]">
        {sidebarOpen && (
          <Link to="/agents" className="flex items-center gap-2 text-lg font-semibold">
            <Bot className="h-5 w-5" />
            Agent Builder
          </Link>
        )}
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="p-1 rounded hover:bg-[hsl(var(--accent))]"
        >
          {sidebarOpen ? <ChevronLeft className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
        </button>
      </div>

      <nav className="flex-1 p-2">
        <Link
          to="/agents"
          className={cn(
            'flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-colours',
            'hover:bg-[hsl(var(--accent))]',
            !agentId && location.pathname === '/agents' && 'bg-[hsl(var(--accent))]'
          )}
        >
          <Bot className="h-4 w-4" />
          {sidebarOpen && 'Agents'}
        </Link>

        {agentId && (
          <div className="mt-4 space-y-1">
            {sidebarOpen && (
              <p className="px-3 text-xs font-medium text-[hsl(var(--muted-foreground))] uppercase tracking-wider mb-2">
                Agent
              </p>
            )}
            {agentTabs.map((tab) => {
              const isActive = location.pathname.includes(`/${tab.path}`)
              return (
                <Link
                  key={tab.path}
                  to={`/agents/${agentId}/${tab.path}`}
                  className={cn(
                    'flex items-center gap-2 px-3 py-2 rounded-md text-sm transition-colours',
                    'hover:bg-[hsl(var(--accent))]',
                    isActive && 'bg-[hsl(var(--accent))] font-medium'
                  )}
                >
                  <tab.icon className="h-4 w-4" />
                  {sidebarOpen && tab.label}
                </Link>
              )
            })}
          </div>
        )}
      </nav>
    </aside>
  )
}
