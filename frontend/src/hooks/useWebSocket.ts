/**
 * WebSocket hook for real-time communication with Research Cell
 */

import { useState, useEffect, useCallback, useRef } from 'react'

export type MessageType =
  | 'system'
  | 'acknowledgment'
  | 'progress'
  | 'complete'
  | 'error'
  | 'pong'

export interface WSMessage {
  type: MessageType
  operative?: string
  message?: string
  phase?: string
  detail?: string
  percent?: number
  brief_id?: number
  job_id?: string
  session_id?: string
  classification?: string
  timestamp: string
}

export interface UseWebSocketOptions {
  onMessage?: (message: WSMessage) => void
  onConnect?: (sessionId: string) => void
  onDisconnect?: () => void
  onError?: (error: Event) => void
  autoReconnect?: boolean
  reconnectInterval?: number
  maxReconnectAttempts?: number
}

export interface UseWebSocketReturn {
  connected: boolean
  sessionId: string | null
  sendResearchRequest: (topic: string, classification: string) => void
  sendPing: () => void
  disconnect: () => void
  reconnect: () => void
}

const WS_URL = `ws://${window.location.hostname}:8000/ws/chat`

export function useWebSocket(options: UseWebSocketOptions = {}): UseWebSocketReturn {
  const {
    onMessage,
    onConnect,
    onDisconnect,
    onError,
    autoReconnect = true,
    reconnectInterval = 3000,
    maxReconnectAttempts = 5,
  } = options

  const [connected, setConnected] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectAttemptsRef = useRef(0)
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null)

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return
    }

    const ws = new WebSocket(WS_URL)

    ws.onopen = () => {
      setConnected(true)
      reconnectAttemptsRef.current = 0
    }

    ws.onmessage = (event) => {
      try {
        const message: WSMessage = JSON.parse(event.data)

        // Extract session ID from system message
        if (message.type === 'system' && message.session_id) {
          setSessionId(message.session_id)
          onConnect?.(message.session_id)
        }

        onMessage?.(message)
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }

    ws.onclose = () => {
      setConnected(false)
      setSessionId(null)
      onDisconnect?.()

      // Auto-reconnect logic
      if (autoReconnect && reconnectAttemptsRef.current < maxReconnectAttempts) {
        reconnectAttemptsRef.current++
        reconnectTimeoutRef.current = setTimeout(() => {
          connect()
        }, reconnectInterval * reconnectAttemptsRef.current)
      }
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      onError?.(error)
    }

    wsRef.current = ws
  }, [onMessage, onConnect, onDisconnect, onError, autoReconnect, reconnectInterval, maxReconnectAttempts])

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    reconnectAttemptsRef.current = maxReconnectAttempts // Prevent auto-reconnect
    wsRef.current?.close()
  }, [maxReconnectAttempts])

  const reconnect = useCallback(() => {
    reconnectAttemptsRef.current = 0
    disconnect()
    connect()
  }, [connect, disconnect])

  const sendResearchRequest = useCallback((topic: string, classification: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'research_request',
        topic,
        classification,
      }))
    } else {
      console.error('WebSocket not connected')
    }
  }, [])

  const sendPing = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'ping' }))
    }
  }, [])

  // Connect on mount
  useEffect(() => {
    connect()

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
      wsRef.current?.close()
    }
  }, [connect])

  // Heartbeat to keep connection alive
  useEffect(() => {
    if (!connected) return

    const interval = setInterval(() => {
      sendPing()
    }, 30000)

    return () => clearInterval(interval)
  }, [connected, sendPing])

  return {
    connected,
    sessionId,
    sendResearchRequest,
    sendPing,
    disconnect,
    reconnect,
  }
}
