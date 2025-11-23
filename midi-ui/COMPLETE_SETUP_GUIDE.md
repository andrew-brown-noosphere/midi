# 🎵 Experimental Music System - Complete Setup Guide

## 🚀 Quick Start (Automated)

The easiest way to run the complete system:

```bash
cd /Users/andrewbrown/Sites/midi/midi-ui

# Make the startup script executable
chmod +x start.sh

# Run everything at once
./start.sh
```

This will:
- Install all dependencies automatically
- Start the Python backend on port 8000
- Start the React frontend on port 5173
- Open the groove controls interface

## 🎛️ Manual Setup (If needed)

### Backend Setup
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python main.py
```

### Frontend Setup
```bash
# Install dependencies
npm install lucide-react
npm install -D tailwindcss postcss autoprefixer

# Start development server
npm run dev
```

## 🎯 Access Points

Once running, you can access:

- **🎛️ Groove Controls UI**: http://localhost:5173
- **🔌 Backend API**: http://localhost:8000
- **📚 API Documentation**: http://localhost:8000/docs
- **⚡ System Status**: http://localhost:8000/api/status

## 🎵 How to Use

### 1. Start the System
- Click the green "Start" button in the UI
- The backend will initialize all 5 intelligent modules
- Real-time polyrhythm visualization will begin

### 2. Experiment with Groove Controls
- **Phase Offset**: Adjust timing between base and overlay rhythms
- **Overlay Intensity**: Control how prominent the overlay rhythm is
- **Metric Complexity**: Make patterns more intricate
- **BPM**: Control overall tempo (60-180)
- **Time Signatures**: Set different meters for base and overlay

### 3. Shape the Music
- **Global Density**: Control overall musical activity level
- **Harmonic Complexity**: Adjust sophistication of harmonies
- **Scale Selection**: Choose exotic scales for melody module
- **String Techniques**: Select cello techniques for texture

### 4. Watch the System Respond
- Modules intelligently respond to each other
- The "Maestro" orchestrator shapes musical flow
- Parameters evolve automatically for musical development
- Real-time feedback shows system status

## 🔧 API Endpoints Available

The backend now provides all the endpoints needed:

- `POST /api/groove/update` - Update polyrhythm parameters
- `POST /api/global/density` - Set global density level
- `POST /api/global/complexity` - Set harmonic complexity
- `POST /api/melody/scale` - Change melody scale
- `POST /api/strings/technique` - Change string technique
- `POST /api/control/start` - Start the system
- `POST /api/control/stop` - Stop the system
- `GET /api/status` - Get current system status

## 🎼 DAW Setup Required

Make sure you have:
1. **IAC Driver** (Mac) or **loopMIDI** (Windows) configured
2. **DAW** (Logic, Ableton, etc.) receiving on these channels:
   - Channel 1: Bass/pad sounds (Foundation Module)
   - Channel 5: Piano/Rhodes (Melody Module)  
   - Channel 6: Cello/strings (String Module)
   - Channel 8: Drum kit (Groove Base)
   - Channel 9: Synth lead/pad (Groove Overlay)
   - Channel 10: String pads/choir (Texture Module)

## 🚨 Troubleshooting

### Backend Won't Start
- Check that IAC Driver port is available
- Ensure Python virtual environment is activated
- Install missing dependencies: `pip install -r requirements.txt`

### Frontend Won't Connect
- Verify backend is running on port 8000
- Check browser console for errors
- Ensure CORS is properly configured

### No MIDI Output
- Verify IAC Driver or loopMIDI is configured
- Check that your DAW is receiving MIDI on the correct channels
- Test with a simple MIDI monitor application

## 🎶 Ready to Create!

Your experimental music system is now fully connected:
- **Intelligent modules** respond to musical context
- **Real-time UI controls** for polyrhythmic experimentation  
- **WebSocket communication** for immediate parameter updates
- **Orchestrator "Maestro"** for automatic musical development

Start experimenting with the polyrhythmic relationships and watch your intelligent musical system come alive! 🎵✨
