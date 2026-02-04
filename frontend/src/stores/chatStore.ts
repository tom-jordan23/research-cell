/**
 * Zustand store for chat state management
 */

import { create } from 'zustand'

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  operative?: string
  phase?: string
  percent?: number
  timestamp: Date
}

export interface ActiveJob {
  jobId: string
  topic: string
  classification: string
  phase: string
  percent: number
  startedAt: Date
}

interface ChatState {
  // Connection state
  connected: boolean
  sessionId: string | null

  // Messages
  messages: ChatMessage[]

  // Active job tracking
  activeJob: ActiveJob | null
  isProcessing: boolean

  // Actions
  setConnected: (connected: boolean) => void
  setSessionId: (sessionId: string | null) => void
  addMessage: (message: Omit<ChatMessage, 'id' | 'timestamp'>) => void
  clearMessages: () => void
  setActiveJob: (job: ActiveJob | null) => void
  updateJobProgress: (phase: string, percent: number) => void
  setProcessing: (processing: boolean) => void
  completeJob: (briefId: number) => void
  failJob: (error: string) => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  // Initial state
  connected: false,
  sessionId: null,
  messages: [],
  activeJob: null,
  isProcessing: false,

  // Actions
  setConnected: (connected) => set({ connected }),

  setSessionId: (sessionId) => set({ sessionId }),

  addMessage: (message) =>
    set((state) => ({
      messages: [
        ...state.messages,
        {
          ...message,
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`,
          timestamp: new Date(),
        },
      ],
    })),

  clearMessages: () =>
    set({
      messages: [
        {
          id: 'welcome',
          role: 'system',
          content: 'Secure channel established. Research Cell standing by.',
          operative: 'HANDLER',
          timestamp: new Date(),
        },
      ],
    }),

  setActiveJob: (job) => set({ activeJob: job }),

  updateJobProgress: (phase, percent) =>
    set((state) => ({
      activeJob: state.activeJob
        ? { ...state.activeJob, phase, percent }
        : null,
    })),

  setProcessing: (processing) => set({ isProcessing: processing }),

  completeJob: (briefId) => {
    const { activeJob, addMessage } = get()
    if (activeJob) {
      addMessage({
        role: 'assistant',
        content: `Research complete.\n\nDossier ID: ${briefId}\nClassification: ${activeJob.classification.toUpperCase()}\n\nAccess your brief in the Archive.`,
        operative: 'HANDLER',
      })
    }
    set({ activeJob: null, isProcessing: false })
  },

  failJob: (error) => {
    const { addMessage } = get()
    addMessage({
      role: 'assistant',
      content: `Operation failed: ${error}\n\nPlease try again or contact your handler.`,
      operative: 'HANDLER',
    })
    set({ activeJob: null, isProcessing: false })
  },
}))
