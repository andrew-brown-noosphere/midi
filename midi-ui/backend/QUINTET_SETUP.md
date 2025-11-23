# New Experimental Quintet Setup Guide

## 🎼 Module Integration Complete!

All new modules have been successfully integrated into your MIDI system:

### 📁 **New Files Created:**
- `modules/foundation_module.py` - Sparse harmonic bedrock
- `modules/groove_module.py` - Polyrhythmic base + overlay rhythms  
- `modules/melody_module.py` - Exotic scale melodies
- `modules/string_module.py` - Cello techniques (sul ponticello, harmonics, etc.)
- `modules/texture_module.py` - Ligeti-style atmospheric clusters
- `test_new_quintet.py` - Test script for the complete setup
- `test_imports.py` - Validation script

### 🎛️ **Enhanced Orchestrator:**
- Updated `orchestrator.py` with "Maestro" intelligence
- Evolves musical parameters (tension, density, complexity)
- Triggers structural changes every 45 seconds
- Provides UI control methods for real-time adjustments

---

## 🎵 **Quintet Configuration**

### Channel Assignments:
```
Channel 1:  Foundation Module  (Sparse harmonic bedrock)
Channel 5:  Melody Module      (Exotic scale phrases) 
Channel 6:  String Module      (Cello techniques)
Channel 8:  Groove Module      (Base rhythm - drums)
Channel 9:  Groove Module      (Overlay rhythm - synth)
Channel 10: Texture Module     (Atmospheric clusters)
```

### DAW Setup Recommendations:
```
Channel 1:  Load BASS/PAD sounds for deep harmonic foundation
Channel 5:  Load PIANO/RHODES for exotic melodic phrases
Channel 6:  Load CELLO/STRINGS for expressive string techniques
Channel 8:  Load DRUM KIT for rhythmic foundation
Channel 9:  Load SYNTH LEAD/PAD for polyrhythmic overlay
Channel 10: Load STRING PADS/CHOIR for atmospheric textures
```

---

## 🎛️ **UI Controls Ready**

The groove UI controls are ready to integrate. Key parameters:

### Polyrhythm Controls:
- **Phase Offset:** 0.0 - 1.0 (timing relationship between base and overlay)
- **Overlay Intensity:** 0.0 - 1.0 (how prominent the overlay rhythm is)
- **Metric Complexity:** 0.0 - 1.0 (how complex the patterns get)
- **BPM:** 60 - 180 (tempo control)

### Time Signature Selection:
- **Base Rhythm:** 4/4, 3/4, 5/4, 7/8
- **Overlay Rhythm:** 3/4, 4/4, 5/4, 2/4

### Global Controls (via Orchestrator):
- **Global Density:** 0.0 - 1.0 (overall activity level)
- **Harmonic Complexity:** 0.0 - 1.0 (harmonic sophistication)
- **Force Scale Change:** Choose from exotic scales
- **Force Technique Change:** Choose string techniques

---

## 🚀 **How to Run**

### Option 1: Test the New Quintet
```bash
cd /Users/andrewbrown/Sites/midi/midi-ui/backend
python test_new_quintet.py
```

### Option 2: Use with Enhanced Orchestrator
```python
from orchestrator import Orchestrator
import mido

# Create orchestrator with IAC port
outport = mido.open_output("IAC Driver Bus 1")
orchestrator = Orchestrator(outport)

# Start the intelligent maestro system
await orchestrator.start_playing()

# Control from UI
await orchestrator.set_global_density(0.7)
await orchestrator.update_groove_parameters(
    phase_offset=0.25,
    overlay_intensity=0.8,
    bpm=90
)
```

### Option 3: Validate Installation
```bash
cd /Users/andrewbrown/Sites/midi/midi-ui/backend
python test_imports.py
```

---

## 🎼 **Musical Intelligence Features**

### Event-Driven Communication:
- **Foundation** broadcasts harmonic context to all modules
- **Groove** provides rhythmic pulse information
- **Melody** responds to harmonic changes by choosing appropriate scales
- **Strings** adapts playing techniques based on melody activity
- **Texture** drifts cluster center toward current harmony

### Maestro Intelligence:
- **Tension Evolution:** Random walk creates natural musical flow
- **Structural Changes:** Automatic changes every 45 seconds
- **Density Management:** Global activity level that modules respond to
- **Harmonic Sophistication:** Complexity parameter affects all modules

### Real-Time Responsiveness:
- All parameters can be controlled via UI in real-time
- Modules intelligently respond to changes
- No rigid musical structures - flexible experimental approach

---

## 🎻 **String Techniques Available**

1. **Arco Normal:** Standard bowing
2. **Sul Ponticello:** Near bridge (harsh, metallic)
3. **Sul Tasto:** Over fingerboard (soft, ethereal)  
4. **Harmonics:** Natural harmonics (pure, bell-like)
5. **Tremolo:** Rapid bow movement
6. **Pizzicato:** Plucked strings

---

## 🎵 **Exotic Scales Available**

1. **Phrygian:** [0, 1, 3, 5, 7, 8, 10]
2. **Hungarian:** [0, 2, 3, 6, 7, 8, 11]
3. **Arabic:** [0, 1, 4, 5, 7, 8, 11]
4. **Whole Tone:** [0, 2, 4, 6, 8, 10]
5. **Altered:** [0, 1, 3, 4, 6, 8, 10]
6. **Double Harmonic:** [0, 1, 4, 5, 7, 8, 11]
7. **Prometheus:** [0, 2, 4, 6, 9, 10]

---

Your experimental music system is now ready with intelligent, responsive modules that create interesting sounds while maintaining musical awareness! 🎉
