import { useEffect, useRef, useState } from 'react'
import axios from 'axios'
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

  // Setup WebSocket and handlers
  useEffect(() => {
    socket.current = new WebSocket('ws://localhost:8000/ws')

    socket.current.onopen = () => {
      console.log('✅ WebSocket connected')
    }

    socket.current.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if ('tempo' in data) setTempo(data.tempo)
      if ('playing' in data) setPlaying(data.playing)
      if ('trackStatus' in data) {
        const statusArray = Array(16).fill(false)
        for (const [i, val] of Object.entries(data.trackStatus)) {
          statusArray[parseInt(i)] = val as boolean
        }
        setTrackStatus(statusArray)
      }
      if ('trackModules' in data) {
        setTrackModules(data.trackModules)
      }
    }

    socket.current.onclose = () => {
      console.log('❌ WebSocket disconnected')
    }

    // Fetch available modules from backend
    axios.get('http://localhost:8000/modules').then(res => {
      setAvailableModules(res.data.modules)
    })

    return () => {
      socket.current?.close()
    }
  }, [])

  const sendMessage = (msg: object) => {
    if (socket.current?.readyState === WebSocket.OPEN) {
      socket.current.send(JSON.stringify(msg))
    }
  }

  const start = () => {
    sendMessage({ action: 'start' })
  }

  const stop = () => {
    sendMessage({ action: 'stop' })
  }

  const handleTempoChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newTempo = Number(e.target.value)
    setTempo(newTempo)
    sendMessage({ action: 'set_tempo', tempo: newTempo })
  }

  const toggleTrack = (index: number) => {
    const newStatus = [...trackStatus]
    newStatus[index] = !newStatus[index]
    setTrackStatus(newStatus)
    sendMessage({ action: 'toggle_track', track: index, enabled: newStatus[index] })
  }

  const changeTrackModule = (index: number, moduleName: string) => {
    const newTrackModules = [...trackModules]
    newTrackModules[index] = moduleName
    setTrackModules(newTrackModules)
    sendMessage({ action: 'set_track_module', track: index, module: moduleName })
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

      <div className="space-y-4">
        <h1 className="text-xl font-bold text-center">AI MIDI Generator 🎛️</h1>

        <section className="settings-panel">
          <h2 className="font-semibold mb-2">Current Settings</h2>
          <p><strong>Tempo:</strong> {tempo} BPM</p>
        </section>

        <section>
          <label className="block mb-1">Tempo: {tempo} BPM</label>
          <input
            type="range"
            min={40}
            max={180}
            value={tempo}
            onChange={handleTempoChange}
            className="w-full"
          />
        </section>

        <section className="flex space-x-4">
          <button onClick={start} disabled={playing} className="btn start-btn">
            Start
          </button>
          <button onClick={stop} disabled={!playing} className="btn stop-btn">
            Stop
          </button>
        </section>

        <section>
          <h2 className="font-semibold mb-2">Tracks</h2>
          <div className="track-grid">
            {[...Array(16)].map((_, i) => (
              <div key={i} className="track-row">
                <button
                  onClick={() => toggleTrack(i)}
                  className={`track-btn ${trackStatus[i] ? 'enabled' : ''}`}
                >
                  Track {i + 1} {trackStatus[i] ? 'ON' : 'OFF'}
                </button>
                <div>
                  <label htmlFor={`module-select-${i}`} className="block text-sm font-medium mb-1">
                    Module
                  </label>
                  <select
                    id={`module-select-${i}`}
                    value={trackModules[i]}
                    onChange={e => changeTrackModule(i, e.target.value)}
                    className="module-select"
                  >
                    {availableModules.map((mod) => (
                      <option key={mod} value={mod}>{mod}</option>
                    ))}
                  </select>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  )
}