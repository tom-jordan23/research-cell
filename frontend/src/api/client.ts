/**
 * API Client for Research Cell Command Center
 */

const API_BASE = '/api'

// ═══════════════════════════════════════════════════════════════════════════
// Types
// ═══════════════════════════════════════════════════════════════════════════

export interface Brief {
  id: number
  title: string
  classification: 'flash' | 'priority' | 'deep-cover'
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

export interface SearchResult {
  query: string
  results: Brief[]
  total: number
  search_type: 'fts5' | 'basic'
}

// ═══════════════════════════════════════════════════════════════════════════
// API Functions
// ═══════════════════════════════════════════════════════════════════════════

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
    throw new Error(error.detail || `HTTP ${response.status}`)
  }

  return response.json()
}

// Briefs
export async function listBriefs(params?: {
  topic_id?: number
  classification?: string
  skip?: number
  limit?: number
}): Promise<Brief[]> {
  const searchParams = new URLSearchParams()
  if (params?.topic_id) searchParams.set('topic_id', params.topic_id.toString())
  if (params?.classification) searchParams.set('classification', params.classification)
  if (params?.skip) searchParams.set('skip', params.skip.toString())
  if (params?.limit) searchParams.set('limit', params.limit.toString())

  const query = searchParams.toString()
  return fetchJson<Brief[]>(`${API_BASE}/briefs${query ? `?${query}` : ''}`)
}

export async function getBrief(briefId: number): Promise<Brief> {
  return fetchJson<Brief>(`${API_BASE}/briefs/${briefId}`)
}

export async function getBriefSources(briefId: number): Promise<{ brief_id: number; sources: Source[] }> {
  return fetchJson(`${API_BASE}/briefs/${briefId}/sources`)
}

export async function getBriefVerification(briefId: number): Promise<{ brief_id: number; verification: Verification }> {
  return fetchJson(`${API_BASE}/briefs/${briefId}/verification`)
}

// Topics
export async function listTopics(): Promise<Topic[]> {
  return fetchJson<Topic[]>(`${API_BASE}/topics`)
}

export async function getTopicBriefs(topicId: number): Promise<Brief[]> {
  return fetchJson<Brief[]>(`${API_BASE}/topics/${topicId}/briefs`)
}

// Search
export async function searchBriefs(query: string, params?: {
  classification?: string
  limit?: number
}): Promise<SearchResult> {
  const searchParams = new URLSearchParams({ q: query })
  if (params?.classification) searchParams.set('classification', params.classification)
  if (params?.limit) searchParams.set('limit', params.limit.toString())

  return fetchJson<SearchResult>(`${API_BASE}/search?${searchParams}`)
}

// Export
export function getPdfUrl(briefId: number): string {
  return `${API_BASE}/export/pdf/${briefId}`
}

export function getHtmlUrl(briefId: number): string {
  return `${API_BASE}/export/html/${briefId}`
}

// Research
export interface ResearchRequest {
  topic: string
  classification: 'flash' | 'priority' | 'deep-cover'
}

export interface ResearchResponse {
  job_id: string
  topic: string
  classification: string
  status: string
  message: string
}

export interface JobStatus {
  job_id: string
  topic: string
  classification: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  progress: number
  current_phase: string
  started_at: string
  completed_at: string | null
  brief_id: number | null
  error: string | null
}

export async function initiateResearch(request: ResearchRequest): Promise<ResearchResponse> {
  return fetchJson<ResearchResponse>(`${API_BASE}/research`, {
    method: 'POST',
    body: JSON.stringify(request),
  })
}

export async function getJobStatus(jobId: string): Promise<JobStatus> {
  return fetchJson<JobStatus>(`${API_BASE}/research/${jobId}/status`)
}

export async function listJobs(): Promise<JobStatus[]> {
  return fetchJson<JobStatus[]>(`${API_BASE}/research`)
}

export async function cancelJob(jobId: string): Promise<void> {
  await fetchJson(`${API_BASE}/research/${jobId}`, {
    method: 'DELETE',
  })
}
