# Experimental Music System - Complete Design Document

## 🎼 System Overview

This is an experimental MIDI music system built with Python backend and web UI, designed for real-time polyrhythmic and textural music generation. The system uses an intelligent event-driven architecture where modules act as musical "performers" that listen and respond to each other, while an orchestrator "maestro" shapes the overall musical flow.

---

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI        │◄──►│   Backend       │◄──►│   MIDI Out      │
│   Controls      │    │   Orchestrator  │    │   (IAC Driver)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   Event Bus     │
                       │   (Pub/Sub)     │
                       └─────────────────┘
                              │
                              ▼
        ┌─────────┬─────────┬─────────┬─────────┬─────────┐
        │Foundation│ Groove  │ Melody  │ Strings │ Texture │
        │ Module  │ Module  │ Module  │ Module  │ Module  │
        └─────────┴─────────┴─────────┴─────────┴─────────┘
```

### File Structure
```
backend/
├── modules/
│   ├── base_module.py           # Base class for all modules
│   ├── foundation_module.py     # Harmonic bedrock
│   ├── groove_module.py         # Polyrhythmic system
│   ├── melody_module.py         # Exotic scale melodies
│   ├── string_module.py         # Cello techniques
│   └── texture_module.py        # Atmospheric clusters
├── orchestrator.py              # Enhanced with "Maestro" intelligence
├── event_bus.py                 # Pub/sub communication system
├── test_new_quintet.py         # Test script for complete system
└── QUINTET_SETUP.md            # Setup guide
```

---

## 🎵 Musical Modules

### 1. Foundation Module (Channel 1)
**Role:** Sparse harmonic bedrock that sets context for all other modules

**Character:** Very sparse bass notes/chords every 15-45 seconds

**Musical Intelligence:**
- Generates simple but effective chord progressions
- Broadcasts harmonic context to all other modules
- Responds to density and complexity controls from UI

**MIDI Output:** Bass/pad sounds on Channel 1

### 2. Groove Module (Channels 8 & 9)
**Role:** Polyrhythmic foundation with metric overlays

**Character:** Two-channel rhythm system with configurable time signatures

**Key Features:**
- **Base Rhythm** (Channel 8): Usually 4/4, drums/percussion
- **Overlay Rhythm** (Channel 9): Usually 3/4, synth/melodic
- **Phase Offset:** Controls timing relationship between base and overlay
- **Overlay Intensity:** How prominent the overlay rhythm is
- **Metric Complexity:** How intricate the patterns become

**UI Controls:**
- Phase offset slider (0.0 - 1.0)
- Overlay intensity slider (0.0 - 1.0)
- Metric complexity slider (0.0 - 1.0)
- BPM control (60 - 180)
- Time signature selectors for both channels
- Volume controls for both channels

**MIDI Output:** 
- Channel 8: Drum kit sounds
- Channel 9: Synth lead/pad sounds

### 3. Melody Module (Channel 5)
**Role:** Primary melodic voice using exotic scales

**Character:** Sparse phrases that respond to harmonic context

**Musical Intelligence:**
- Uses exotic scales: Phrygian, Hungarian, Arabic, Whole Tone, etc.
- Responds to harmonic context from Foundation Module
- Changes scales based on harmonic complexity
- Creates sparse, contemplative phrases with long silences

**Available Scales:**
- Phrygian, Locrian, Hungarian Minor
- Arabic, Whole Tone, Altered Scale
- Double Harmonic, Prometheus, Neapolitan

**MIDI Output:** Piano/Rhodes sounds on Channel 5

### 4. String Module (Channel 6)
**Role:** Textural/melodic complement using cello techniques

**Character:** Expressive string textures that respond to musical context

**String Techniques:**
- **Arco Normal:** Standard bowing
- **Sul Ponticello:** Near bridge (harsh, metallic)
- **Sul Tasto:** Over fingerboard (soft, ethereal)
- **Harmonics:** Natural harmonics (pure, bell-like)
- **Tremolo:** Rapid bow movement
- **Pizzicato:** Plucked strings

**Musical Intelligence:**
- Chooses techniques based on melody activity level
- Responds to harmonic context
- More textural when melody is active, more melodic when melody is quiet

**MIDI Output:** Cello/string sounds on Channel 6

### 5. Texture Module (Channel 10)
**Role:** Atmospheric background using Ligeti-style clusters

**Character:** Slowly evolving cluster textures

**Musical Intelligence:**
- Maintains 4-12 simultaneous voices in clusters
- Cluster center drifts toward current harmony
- Periodic silence periods (15-40 seconds)
- Evolves density with wave motion

**MIDI Output:** String pads/choir sounds on Channel 10

---

## 🎛️ Orchestrator "Maestro" Intelligence

### Musical Parameters
The orchestrator maintains global musical state:

- **Musical Tension** (0.0 - 1.0): Overall energy level
- **Density Level** (0.0 - 1.0): How active modules are
- **Harmonic Complexity** (0.0 - 1.0): How sophisticated harmonies are

### Automatic Evolution
- Parameters evolve via random walk every 5 seconds
- Structural changes triggered every 45 seconds
- Types of changes: density shifts, harmonic shifts, technique changes, scale changes, silence periods

### UI Control Methods
```python
# Available for UI integration:
await orchestrator.set_global_density(0.7)
await orchestrator.set_harmonic_complexity(0.5)
await orchestrator.update_groove_parameters(
    phase_offset=0.25,
    overlay_intensity=0.8,
    bpm=90,
    base_meter=[4, 4],
    overlay_meter=[3, 4]
)
await orchestrator.force_scale_change("hungarian")
await orchestrator.force_technique_change("sul_ponticello")
```

---

## 🔄 Event-Driven Communication

### Event Types

**From Foundation Module:**
```json
{
  "type": "harmonic_context",
  "source": "Foundation",
  "chord": [36, 40, 43],
  "root": 36,
  "duration": 25.3,
  "complexity": 0.3
}
```

**From Groove Module:**
```json
{
  "type": "rhythmic_pulse",
  "source": "Groove", 
  "base_beat": 0,
  "overlay_beat": 1,
  "base_meter": [4, 4],
  "overlay_meter": [3, 4],
  "intensity": 0.8,
  "bpm": 80
}
```

**From UI/Maestro:**
```json
{
  "type": "density_change",
  "density": 0.7,
  "source": "ui"
}
```

### How Modules Respond
- **Melody** → Changes scale choice based on harmonic complexity
- **Strings** → Selects techniques based on melody activity
- **Texture** → Drifts cluster center toward harmony root
- **All Modules** → Adjust activity level based on density changes

---

## 🎮 UI Requirements

### Main Control Panel
1. **Global Controls**
   - Master density slider (0-100%)
   - Harmonic complexity slider (0-100%)
   - Master start/stop button

2. **Groove Controls** (Primary Focus)
   - Phase offset slider with visual feedback
   - Overlay intensity slider
   - Metric complexity slider
   - BPM control (60-180)
   - Time signature dropdowns for base and overlay
   - Volume sliders for both channels
   - Real-time polyrhythm visualizer

3. **Module Controls**
   - Scale selector for melody module
   - Technique selector for string module
   - Individual module enable/disable toggles

4. **Visual Feedback**
   - Real-time beat visualization showing base vs overlay rhythms
   - Current parameter values display
   - Module activity indicators
   - Musical state display (tension, density, complexity)

### Groove Visualizer Design
The existing HTML/CSS/JS groove controls provide:
- Real-time beat markers for base and overlay rhythms
- Phase relationship visualization
- Interactive sliders with immediate feedback
- Time signature selection interface
- Polyrhythm complexity display

---

## 🚀 Implementation Notes

### Backend API Endpoints Needed
```python
# WebSocket or HTTP endpoints for UI communication:
POST /api/groove/update          # Update groove parameters
POST /api/global/density         # Set global density
POST /api/global/complexity      # Set harmonic complexity  
POST /api/melody/scale          # Force scale change
POST /api/strings/technique     # Force technique change
GET  /api/status                # Get current system state
WebSocket /ws/events            # Real-time event stream
```

### Real-Time Communication
- WebSocket connection for real-time parameter updates
- JSON message format for all communications
- Event stream from backend to UI for visual feedback
- Immediate parameter updates (no lag in musical response)

### DAW Integration
- Uses IAC Driver (Mac) or loopMIDI (Windows)
- Requires 6 channels configured in DAW:
  - Channel 1: Bass/pad (Foundation)
  - Channel 5: Piano/Rhodes (Melody)
  - Channel 6: Cello/strings (String techniques)
  - Channel 8: Drum kit (Groove base)
  - Channel 9: Synth lead/pad (Groove overlay)
  - Channel 10: String pads/choir (Texture)

---

## 🎯 Core Design Principles

1. **Musical Awareness:** Modules understand their role and relationships
2. **No Rigid Structure:** Flexible, experimental approach without fixed patterns
3. **Event-Driven Intelligence:** Modules listen and respond to each other
4. **UI Control:** Orchestrator shapes musical flow via real-time parameters
5. **Polyrhythmic Focus:** Groove module provides sophisticated rhythmic overlays
6. **Textural Emphasis:** String techniques and atmospheric clusters over traditional melodies

This system creates experimental, evolving music that feels alive and responsive while providing the user with meaningful real-time control over the musical flow.
