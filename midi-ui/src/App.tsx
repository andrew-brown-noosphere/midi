import { useEffect, useRef, useState } from 'react'
import './App.css'
import GrooveControls from './components/GrooveControls'

export default function App() {
  const [currentView, setCurrentView] = useState<'tracks' | 'groove'>('groove')
  const [tempo, setTempo] = useState(90)
  const [playing, setPlaying] = useState(false)
  const [trackStatus, setTrackStatus] = useState<boolean[]>(Array(16).fill(true))
  const [trackModules, setTrackModules] = useState<string[]>(Array(16).fill('Rhythm'))
  const [availableModules, setAvailableModules] = useState<string[]>([])

  const socket = useRef<WebSocket | null>(null)

  useEffect(() => {
    fetch('http://localhost:8000/modules')
      .then(res => res.json())
      .then(data => setAvailableModules(data.modules || []))
      .catch(err => console.error('Failed to fetch modules:', err))
  }, [])

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws')
    socket.current = ws

    ws.onopen = () => console.log('✅ WebSocket connected')

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.tempo !== undefined) setTempo(data.tempo)
      if (data.playing !== undefined) setPlaying(data.playing)
      if (data.trackStatus) setTrackStatus(prev => ({ ...prev, ...data.trackStatus }))
      if (data.trackModules) setTrackModules(data.trackModules)
    }

    ws.onclose = () => console.log('❌ WebSocket disconnected')
    ws.onerror = (error) => console.error('WebSocket error:', error)

    return () => ws.close()
  }, [])

  const send = (data: object) => {
    if (socket.current?.readyState === WebSocket.OPEN) {
      socket.current.send(JSON.stringify(data))
    }
  }

  const toggleTrack = (index: number) => {
    const newStatus = [...trackStatus]
    newStatus[index] = !newStatus[index]
    setTrackStatus(newStatus)
    send({ action: 'toggle_track', track: index, enabled: newStatus[index] })
  }

  const changeTempo = (value: number) => {
    setTempo(value)
    send({ action: 'set_tempo', tempo: value })
  }

  const setModuleForTrack = (track: number, module: string) => {
    const updatedModules = [...trackModules]
    updatedModules[track] = module
    setTrackModules(updatedModules)
    send({ action: 'set_track_module', track, module })
  }

  const handleStart = () => {
    send({ action: 'start' })
  }

  const handleStop = () => {
    send({ action: 'stop' })
  }

  // Render groove controls view
  if (currentView === 'groove') {
    return (
      <div>
        {/* Navigation */}
        <div className="fixed top-4 left-4 z-50">
          <button
            onClick={() => setCurrentView('tracks')}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all"
          >
            Switch to Track View
          </button>
        </div>
        <GrooveControls />
      </div>
    )
  }

  // Render original track interface
  return (
    <main className="app-container">
      {/* Navigation */}
      <div className="fixed top-4 right-4 z-50">
        <button
          onClick={() => setCurrentView('groove')}
          className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-all"
        >
          Switch to Groove Controls
        </button>
      </div>

      <div className="space-y-4 max-w-4xl mx-auto p-6">
        <h1 className="text-3xl font-bold text-center mb-6">🎛️ AI MIDI Generator</h1>

        {/* Control Panel */}
        <section className="bg-gray-100 p-4 rounded-lg">
          <div className="flex items-center justify-center gap-4 mb-4">
            <button
              onClick={handleStart}
              disabled={playing}
              className="px-6 py-2 bg-green-500 text-white rounded disabled:bg-gray-400"
            >
              ▶️ Start
            </button>
            <button
              onClick={handleStop}
              disabled={!playing}
              className="px-6 py-2 bg-red-500 text-white rounded disabled:bg-gray-400"
            >
              ⏹️ Stop
            </button>
            <span className="text-lg">
              {playing ? '🔴 Playing' : '⏸️ Stopped'}
            </span>
          </div>

          <div className="flex items-center justify-center gap-4">
            <label className="flex items-center gap-2">
              <span className="font-medium">Tempo:</span>
              <input
                type="range"
                min="60"
                max="180"
                value={tempo}
                onChange={(e) => changeTempo(Number(e.target.value))}
                className="w-32"
              />
              <span className="w-12 text-center">{tempo}</span>
            </label>
          </div>
        </section>

        {/* Tracks */}
        <section>
          <h2 className="text-xl font-semibold mb-4">Tracks</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {Array.from({ length: 16 }, (_, i) => (
              <div
                key={i}
                className={`p-4 border rounded-lg ${
                  trackStatus[i] ? 'bg-green-50 border-green-300' : 'bg-gray-50 border-gray-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium">Track {i + 1}</span>
                  <button
                    onClick={() => toggleTrack(i)}
                    className={`px-3 py-1 rounded text-sm ${
                      trackStatus[i]
                        ? 'bg-green-500 text-white'
                        : 'bg-gray-400 text-white'
                    }`}
                  >
                    {trackStatus[i] ? 'ON' : 'OFF'}
                  </button>
                </div>
                
                <select
                  value={trackModules[i]}
                  onChange={(e) => setModuleForTrack(i, e.target.value)}
                  className="w-full p-2 border rounded"
                  disabled={!trackStatus[i]}
                >
                  {availableModules.map((module) => (
                    <option key={module} value={module}>
                      {module}
                    </option>
                  ))}
                </select>
                
                <div className="mt-2 text-sm text-gray-600">
                  Channel: {i + 1}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Status */}
        <section className="bg-gray-100 p-4 rounded-lg">
          <h3 className="font-medium mb-2">Status</h3>
          <div className="text-sm text-gray-700">
            <p>Available Modules: {availableModules.join(', ')}</p>
            <p>Active Tracks: {trackStatus.filter(Boolean).length}/16</p>
            <p>WebSocket: {socket.current?.readyState === WebSocket.OPEN ? '✅ Connected' : '❌ Disconnected'}</p>
          </div>
        </section>
      </div>
    </main>
  )
}