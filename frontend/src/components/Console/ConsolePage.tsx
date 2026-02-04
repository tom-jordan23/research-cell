import { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useWebSocket, type WSMessage } from '../../hooks/useWebSocket'
import { useChatStore } from '../../stores/chatStore'

const PHASE_NAMES: Record<string, string> = {
  initialized: 'Initializing',
  intake: 'INTAKE scoping request',
  research: 'SCOUT gathering intelligence',
  synthesis: 'ANALYST synthesizing findings',
  verification: 'VERIFIER checking claims',
  curation: 'ARCHIVIST curating sources',
  editing: 'REDACTOR preparing brief',
  qa: 'SENTINEL quality review',
  complete: 'Operation complete',
  error: 'Operation failed',
}

function ConsolePage() {
  const navigate = useNavigate()
  const [input, setInput] = useState('')
  const [classification, setClassification] = useState<'flash' | 'priority' | 'deep-cover'>('flash')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Zustand store
  const {
    connected,
    messages,
    activeJob,
    isProcessing,
    addMessage,
    setConnected,
    setSessionId,
    setActiveJob,
    updateJobProgress,
    setProcessing,
    completeJob,
    failJob,
  } = useChatStore()

  // WebSocket message handler
  const handleMessage = useCallback((msg: WSMessage) => {
    switch (msg.type) {
      case 'system':
        // Welcome message already added by store initialization
        break

      case 'acknowledgment':
        addMessage({
          role: 'assistant',
          content: `Research request received.\n\nTopic: "${msg.message?.replace('Research request received: ', '')}"\nClassification: ${msg.classification?.toUpperCase()}\nJob ID: ${msg.job_id || 'pending'}\n\nDispatching operatives...`,
          operative: msg.operative,
        })
        if (msg.job_id) {
          setActiveJob({
            jobId: msg.job_id,
            topic: msg.message?.replace('Research request received: ', '') || '',
            classification: msg.classification || 'flash',
            phase: 'initialized',
            percent: 0,
            startedAt: new Date(),
          })
        }
        break

      case 'progress':
        updateJobProgress(msg.phase || '', msg.percent || 0)
        break

      case 'complete':
        if (msg.brief_id) {
          completeJob(msg.brief_id)
        }
        break

      case 'error':
        failJob(msg.message || 'Unknown error')
        break

      case 'pong':
        // Heartbeat response, no action needed
        break
    }
  }, [addMessage, setActiveJob, updateJobProgress, completeJob, failJob])

  // Initialize WebSocket
  const { sendResearchRequest } = useWebSocket({
    onMessage: handleMessage,
    onConnect: (sessionId) => {
      setConnected(true)
      setSessionId(sessionId)
      addMessage({
        role: 'system',
        content: 'Secure channel established. Research Cell standing by.',
        operative: 'HANDLER',
      })
    },
    onDisconnect: () => {
      setConnected(false)
      setSessionId(null)
    },
  })

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isProcessing || !connected) return

    const topic = input.trim()

    // Add user message
    addMessage({
      role: 'user',
      content: topic,
    })
    setInput('')
    setProcessing(true)

    // Send via WebSocket
    sendResearchRequest(topic, classification)
  }

  const getProgressBar = () => {
    if (!activeJob || !isProcessing) return null

    const phaseName = PHASE_NAMES[activeJob.phase] || activeJob.phase

    return (
      <div className="border-t border-cell-accent/30 p-4 bg-cell-dark/50">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm text-cell-accent">{phaseName}</span>
          <span className="text-xs text-gray-500">{activeJob.percent}%</span>
        </div>
        <div className="w-full bg-gray-800 rounded-full h-2">
          <div
            className="bg-cell-accent h-2 rounded-full transition-all duration-300"
            style={{ width: `${activeJob.percent}%` }}
          />
        </div>
      </div>
    )
  }

  const getConnectionStatus = () => {
    if (connected) {
      return (
        <span className="flex items-center gap-1 text-xs text-green-500">
          <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          CONNECTED
        </span>
      )
    }
    return (
      <span className="flex items-center gap-1 text-xs text-red-500">
        <span className="w-2 h-2 bg-red-500 rounded-full" />
        DISCONNECTED
      </span>
    )
  }

  return (
    <div className="h-[calc(100vh-200px)] flex flex-col terminal-border">
      {/* Header */}
      <div className="terminal-header">
        <div className="flex items-center gap-3">
          <span className="text-cell-accent font-bold">CONSOLE</span>
          <span className="text-gray-500 text-sm">Direct communication with Cell operatives</span>
          {getConnectionStatus()}
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-gray-500">Classification:</span>
          <select
            value={classification}
            onChange={(e) => setClassification(e.target.value as typeof classification)}
            className="bg-cell-dark border border-cell-accent/30 rounded px-2 py-1 text-xs"
            disabled={isProcessing}
          >
            <option value="flash">FLASH (5-10 min)</option>
            <option value="priority">PRIORITY (20-30 min)</option>
            <option value="deep-cover">DEEP COVER (60+ min)</option>
          </select>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`${msg.role === 'user' ? 'text-right' : ''}`}
          >
            <div
              className={`inline-block max-w-[80%] p-3 rounded ${
                msg.role === 'user'
                  ? 'bg-cell-accent/10 border border-cell-accent/30'
                  : 'bg-cell-dark border border-gray-800'
              }`}
            >
              {msg.operative && (
                <div className="text-xs text-cell-accent mb-1 font-bold">
                  [{msg.operative}]
                </div>
              )}
              <div className="whitespace-pre-wrap">{msg.content}</div>
              <div className="text-xs text-gray-600 mt-2">
                {msg.timestamp.toLocaleTimeString()}
              </div>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Progress bar */}
      {getProgressBar()}

      {/* Input */}
      <form onSubmit={handleSubmit} className="border-t border-cell-accent/30 p-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              !connected
                ? 'Connecting to Command Center...'
                : isProcessing
                ? 'Operation in progress...'
                : 'Enter research request...'
            }
            className="flex-1 input-field"
            disabled={isProcessing || !connected}
          />
          <button
            type="submit"
            className={`btn-primary ${(isProcessing || !connected) ? 'opacity-50 cursor-not-allowed' : ''}`}
            disabled={isProcessing || !connected}
          >
            {isProcessing ? 'PROCESSING' : 'TRANSMIT'}
          </button>
        </div>
        <div className="mt-2 text-xs text-gray-600">
          {!connected
            ? 'Establishing secure channel...'
            : isProcessing
            ? 'Research operation in progress. Please standby.'
            : 'Type your research topic and press TRANSMIT to initiate operation.'}
        </div>
      </form>
    </div>
  )
}

export default ConsolePage
