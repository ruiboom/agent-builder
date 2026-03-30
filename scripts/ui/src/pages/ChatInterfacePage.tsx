import { useEffect, useRef } from 'react'
import { useParams } from 'react-router-dom'
import { RotateCcw } from 'lucide-react'
import { useCreateSession, useSendMessage, useChatHistory, useResetSession } from '@/hooks/useChat'
import { MessageList } from '@/components/chat/MessageList'
import { MessageInput } from '@/components/chat/MessageInput'
import { useUIStore } from '@/stores/ui'

export function ChatInterfacePage() {
  const { agentId } = useParams()
  const chatSessionId = useUIStore((s) => s.chatSessionId)
  const setChatSessionId = useUIStore((s) => s.setChatSessionId)
  const createSession = useCreateSession()
  const sendMessage = useSendMessage(chatSessionId)
  const { data: history } = useChatHistory(chatSessionId)
  const resetSession = useResetSession()
  const sessionCreatedForAgent = useRef<string | null>(null)

  useEffect(() => {
    if (agentId && agentId !== sessionCreatedForAgent.current) {
      setChatSessionId(null)
      sessionCreatedForAgent.current = agentId
      createSession.mutate(agentId)
    }
  }, [agentId]) // eslint-disable-line react-hooks/exhaustive-deps

  const sessionError = createSession.isError
    ? String(createSession.error?.message || 'Session creation failed')
    : null

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-4 py-2 border-b border-[hsl(var(--border))]">
        <div className="text-sm text-[hsl(var(--muted-foreground))]">
          {sessionError
            ? <span className="text-red-500">Error: {sessionError}</span>
            : <>Session: {chatSessionId ? chatSessionId.slice(0, 8) + '...' : 'Creating...'}</>
          }
        </div>
        <button onClick={() => chatSessionId && resetSession.mutate(chatSessionId)}
          disabled={!chatSessionId}
          className="flex items-center gap-1 px-2 py-1 text-xs rounded-md border border-[hsl(var(--border))] hover:bg-[hsl(var(--accent))] disabled:opacity-50">
          <RotateCcw className="h-3 w-3" /> Reset
        </button>
      </div>
      <MessageList messages={history?.messages || []} isLoading={sendMessage.isPending} />
      <MessageInput
        onSend={(content) => sendMessage.mutate(content)}
        disabled={!chatSessionId || sendMessage.isPending}
      />
    </div>
  )
}
