# How to Start the Experimental Music System UI

## 🚀 Quick Start

```bash
# 1. Navigate to your project directory
cd /Users/andrewbrown/Sites/midi/midi-ui

# 2. Install dependencies (first time only)
npm install lucide-react
npm install -D tailwindcss postcss autoprefixer

# 3. Start the development server
npm run dev

# 4. Open your browser to:
# http://localhost:5173
```

## 🎛️ What You'll See

The app now has **two interfaces** that you can switch between:

### 1. **Groove Controls** (Default view)
- **Polyrhythmic Visualization**: Real-time beat markers showing base vs overlay rhythms
- **Phase Offset Control**: Adjust timing relationship between rhythms
- **Overlay Intensity**: Control prominence of overlay rhythm
- **Metric Complexity**: Adjust pattern intricacy
- **Time Signatures**: Select different meters for base and overlay
- **Global Controls**: Density and harmonic complexity
- **Module Controls**: Scale and string technique selection

### 2. **Track Interface** (Original)
- 16-track MIDI interface
- Module assignment per track
- WebSocket connection to backend
- Traditional start/stop controls

## 🔄 Switching Views

Use the **"Switch to..."** buttons in the top corners to toggle between:
- **Groove Controls**: Advanced polyrhythmic interface
- **Track View**: Traditional 16-track interface

## 🎯 Key Features

- **Real-time visualization** of polyrhythmic relationships
- **Touch-friendly sliders** for live performance
- **Color-coded controls** (blue=base, orange=overlay, green=global, purple=modules)
- **Live parameter feedback** with percentage displays
- **System status indicators** showing module states

## 🔧 Backend Integration

The UI is ready to connect to your Python backend. The API calls are commented out but ready to uncomment when your backend endpoints are available:

```typescript
// Ready to connect:
// await fetch('/api/groove/update', { ... })
// await fetch('/api/global/density', { ... })
// await fetch('/api/melody/scale', { ... })
```

## 🎵 Usage

1. **Start with Groove Controls** to experiment with polyrhythmic relationships
2. **Adjust phase offset** to hear how base and overlay rhythms interact
3. **Change time signatures** to create complex metric relationships
4. **Use global controls** to shape overall musical density
5. **Switch to Track View** for detailed module management

The interface provides immediate visual feedback for all parameter changes, making it easy to understand and control the complex polyrhythmic relationships in your experimental music system!
