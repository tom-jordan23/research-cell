/**
 * React Query hooks for briefs data fetching
 */

import { useQuery } from '@tanstack/react-query'
import {
  listBriefs,
  getBrief,
  listTopics,
  searchBriefs,
  type Brief,
  type Topic,
  type SearchResult,
} from '../api/client'

// ═══════════════════════════════════════════════════════════════════════════
// Query Keys
// ═══════════════════════════════════════════════════════════════════════════

export const briefKeys = {
  all: ['briefs'] as const,
  lists: () => [...briefKeys.all, 'list'] as const,
  list: (filters: Record<string, unknown>) => [...briefKeys.lists(), filters] as const,
  details: () => [...briefKeys.all, 'detail'] as const,
  detail: (id: number) => [...briefKeys.details(), id] as const,
}

export const topicKeys = {
  all: ['topics'] as const,
  list: () => [...topicKeys.all, 'list'] as const,
}

export const searchKeys = {
  all: ['search'] as const,
  query: (q: string, filters?: Record<string, unknown>) => [...searchKeys.all, q, filters] as const,
}

// ═══════════════════════════════════════════════════════════════════════════
// Hooks
// ═══════════════════════════════════════════════════════════════════════════

export function useBriefs(params?: {
  topic_id?: number
  classification?: string
  skip?: number
  limit?: number
}) {
  return useQuery<Brief[], Error>({
    queryKey: briefKeys.list(params || {}),
    queryFn: () => listBriefs(params),
  })
}

export function useBrief(briefId: number | undefined) {
  return useQuery<Brief, Error>({
    queryKey: briefKeys.detail(briefId!),
    queryFn: () => getBrief(briefId!),
    enabled: !!briefId,
  })
}

export function useTopics() {
  return useQuery<Topic[], Error>({
    queryKey: topicKeys.list(),
    queryFn: listTopics,
  })
}

export function useSearch(query: string, params?: {
  classification?: string
  limit?: number
}) {
  return useQuery<SearchResult, Error>({
    queryKey: searchKeys.query(query, params),
    queryFn: () => searchBriefs(query, params),
    enabled: query.length >= 2,
  })
}
