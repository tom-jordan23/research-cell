/**
 * Shared TypeScript types for Research Cell
 */

export type Classification = 'flash' | 'priority' | 'deep-cover'

export interface Brief {
  id: number
  title: string
  classification: Classification
  topic_id: number | null
  status: string
  created_at: string
  updated_at?: string
  excerpt?: string
  content?: string
  sources?: Source[]
  verification?: Verification
}

export interface Source {
  title: string
  type: string
  url?: string
  scope?: string
  utility?: string
  caveats?: string
}

export interface Verification {
  status: string
  claims_checked: number
  claims_verified: number
  claims_unverified: number
  verifier_notes?: string
}

export interface Topic {
  id: number
  name: string
  parent_id: number | null
  brief_count: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  operative?: string
  timestamp: Date
}

export interface ResearchRequest {
  topic: string
  classification: Classification
}

export interface ProgressUpdate {
  type: 'progress'
  operative: string
  phase: string
  detail: string
  percent: number
  timestamp: string
}
