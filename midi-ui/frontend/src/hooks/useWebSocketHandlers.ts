import { useEffect } from 'react'

export function useWebSocketHandlers(setters: {
  [module: string]: (value: any) => void
}) {
  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws")

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        const { module, value } = msg
        if (module in setters) {
          setters[module](value)
        }
      } catch (e) {
        console.error("WebSocket error:", e)
      }
    }

    return () => ws.close()
  }, [setters])
}