# UI Development - Quick Start Guide

## 🎯 Next Steps for UI Development

This document provides everything needed to build the UI for the experimental music system.

### 🎛️ Priority 1: Groove Controls

The groove module is the heart of the polyrhythmic system. Build these controls first:

**File Location:** `/frontend/components/GrooveControls.jsx` (or similar)

**Required Controls:**
1. **Phase Offset Slider** (0.0 - 1.0)
   - Controls timing relationship between base and overlay rhythms
   - API: `POST /api/groove/update { "phase_offset": 0.25 }`

2. **Overlay Intensity Slider** (0.0 - 1.0) 
   - How prominent the overlay rhythm is
   - API: `POST /api/groove/update { "overlay_intensity": 0.8 }`

3. **Metric Complexity Slider** (0.0 - 1.0)
   - How intricate the patterns become
   - API: `POST /api/groove/update { "metric_complexity": 0.6 }`

4. **BPM Control** (60 - 180)
   - Tempo control
   - API: `POST /api/groove/update { "bpm": 90 }`

5. **Time Signature Selectors**
   - Base rhythm: 4/4, 3/4, 5/4, 7/8
   - Overlay rhythm: 3/4, 4/4, 5/4, 2/4
   - API: `POST /api/groove/update { "base_meter": [4,4], "overlay_meter": [3,4] }`

6. **Volume Controls**
   - Separate volume for base and overlay channels
   - API: `POST /api/groove/update { "base_volume": 80, "overlay_volume": 60 }`

**Visual Component:**
- Real-time polyrhythm visualizer showing beat relationships
- Reference the existing HTML/CSS/JS groove controls in artifacts

### 🎼 Priority 2: Global Controls

**Required Controls:**
1. **Global Density** (0-100%)
   - API: `POST /api/global/density { "density": 0.7 }`

2. **Harmonic Complexity** (0-100%)
   - API: `POST /api/global/complexity { "complexity": 0.5 }`

3. **Master Start/Stop**
   - API: `POST /api/control/start` and `POST /api/control/stop`

### 🎵 Priority 3: Module Controls

**Scale Selector (Melody Module):**
- Dropdown with: Phrygian, Hungarian, Arabic, Whole Tone, Altered, etc.
- API: `POST /api/melody/scale { "scale": "hungarian" }`

**Technique Selector (String Module):**
- Dropdown with: Arco Normal, Sul Ponticello, Sul Tasto, Harmonics, Tremolo, Pizzicato
- API: `POST /api/strings/technique { "technique": "sul_ponticello" }`

### 📡 Backend API Endpoints to Implement

```python
# In your backend, add these endpoints:

@app.route('/api/groove/update', methods=['POST'])
async def update_groove():
    params = request.json
    await orchestrator.update_groove_parameters(**params)
    return {"status": "success"}

@app.route('/api/global/density', methods=['POST']) 
async def set_density():
    density = request.json['density']
    await orchestrator.set_global_density(density)
    return {"status": "success"}

@app.route('/api/global/complexity', methods=['POST'])
async def set_complexity():
    complexity = request.json['complexity'] 
    await orchestrator.set_harmonic_complexity(complexity)
    return {"status": "success"}

@app.route('/api/melody/scale', methods=['POST'])
async def change_scale():
    scale = request.json['scale']
    await orchestrator.force_scale_change(scale)
    return {"status": "success"}

@app.route('/api/strings/technique', methods=['POST'])
async def change_technique():
    technique = request.json['technique']
    await orchestrator.force_technique_change(technique)
    return {"status": "success"}

@app.route('/api/control/start', methods=['POST'])
async def start_system():
    await orchestrator.start_playing()
    return {"status": "started"}

@app.route('/api/control/stop', methods=['POST'])
async def stop_system():
    await orchestrator.stop_playing() 
    return {"status": "stopped"}

# WebSocket for real-time updates
@socketio.on('connect')
def handle_connect():
    # Send current system state
    pass

@socketio.on('parameter_update')  
def handle_parameter_update(data):
    # Handle real-time parameter changes
    pass
```

### 🎨 UI Framework Recommendations

**React/Next.js Setup:**
```jsx
// Example groove controls component structure
export default function GrooveControls() {
  const [phaseOffset, setPhaseOffset] = useState(0.0);
  const [overlayIntensity, setOverlayIntensity] = useState(0.5);
  const [metricComplexity, setMetricComplexity] = useState(0.3);
  const [bpm, setBpm] = useState(80);
  
  const updateGroove = async (params) => {
    await fetch('/api/groove/update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(params)
    });
  };
  
  return (
    <div className="groove-controls">
      {/* Slider components */}
      {/* Visualizer component */}
    </div>
  );
}
```

### 🔧 Development Order

1. **Setup basic React/Next.js app** with API communication
2. **Build groove controls** with sliders and visualizer
3. **Add global controls** (density, complexity, start/stop)
4. **Implement module selectors** (scale, technique)
5. **Add real-time WebSocket** for live parameter updates
6. **Style with modern UI framework** (Tailwind, etc.)
7. **Add visual feedback** (activity indicators, beat visualizers)

### 🎯 Key Technical Requirements

- **Real-time responsiveness:** Parameter changes should affect music immediately
- **Visual feedback:** Show current values and system state
- **Polyrhythm visualization:** Beat markers showing base vs overlay timing
- **Mobile responsive:** Works on tablets for live performance
- **WebSocket integration:** Live updates from backend to UI

### 📱 Mobile-First Design

Consider touch-friendly controls for live performance:
- Large slider targets
- Clear visual feedback
- One-handed operation capability
- Landscape orientation support

---

All the backend infrastructure is complete and ready. The modules are intelligent and responsive. Now the UI just needs to provide the interface to control this experimental music system!

Start with the groove controls - they're the most unique and interesting part of the system. 🎵✨
