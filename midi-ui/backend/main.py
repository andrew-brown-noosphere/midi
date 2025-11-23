import json
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
import mido

from orchestrator import Orchestrator
from websocket_manager import WebSocketManager

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PORT_NAME_PART = "IAC to Logic Man 2"
output_name = next((name for name in mido.get_output_names() if PORT_NAME_PART in name), None)
if not output_name:
    raise RuntimeError(f"IAC output port containing '{PORT_NAME_PART}' not found")
outport = mido.open_output(output_name)

ws_manager = WebSocketManager()
orchestrator = Orchestrator(outport)

# ============================================================================
# PYDANTIC MODELS FOR API REQUESTS
# ============================================================================

class GrooveUpdateRequest(BaseModel):
    phase_offset: float = None
    overlay_intensity: float = None
    metric_complexity: float = None
    bpm: int = None
    base_meter: List[int] = None
    overlay_meter: List[int] = None
    base_volume: int = None
    overlay_volume: int = None

class GlobalParameterRequest(BaseModel):
    density: float = None
    complexity: float = None

class ScaleChangeRequest(BaseModel):
    scale: str

class TechniqueChangeRequest(BaseModel):
    technique: str

# ============================================================================
# ORIGINAL ENDPOINTS
# ============================================================================

@app.get("/modules")
async def get_modules():
    return {"modules": [name for name, _ in orchestrator.module_classes]}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data_str = await websocket.receive_text()
            data = json.loads(data_str)
            action = data.get("action")

            if action == "start":
                await orchestrator.start_playing()
                await ws_manager.broadcast({
                    "playing": True,
                    "trackStatus": {i: t.enabled for i, t in enumerate(orchestrator.tracks)},
                    "trackModules": [t.module_name for t in orchestrator.tracks],
                })

            elif action == "stop":
                await orchestrator.stop_playing()
                await ws_manager.broadcast({"playing": False})

            elif action == "toggle_track":
                track_num = data.get("track")
                enabled = data.get("enabled", True)
                if 0 <= track_num < len(orchestrator.tracks):
                    track = orchestrator.tracks[track_num]
                    track.enabled = enabled
                    if not enabled and track_num in orchestrator.midi_tasks:
                        orchestrator.midi_tasks[track_num].cancel()
                        del orchestrator.midi_tasks[track_num]
                    elif enabled and (track_num not in orchestrator.midi_tasks or orchestrator.midi_tasks[track_num].done()):
                        orchestrator.midi_tasks[track_num] = asyncio.create_task(orchestrator.run_track(track_num))

                    status = {i: t.enabled for i, t in enumerate(orchestrator.tracks)}
                    await ws_manager.broadcast({"trackStatus": status})

            elif action == "set_track_module":
                track_num = data.get("track")
                module_name = data.get("module")
                if 0 <= track_num < len(orchestrator.tracks):
                    for name, cls in orchestrator.module_classes:
                        if name == module_name:
                            orchestrator.tracks[track_num].set_module(module_name, cls, orchestrator.event_bus)
                            break
                    # Restart if enabled
                    if orchestrator.tracks[track_num].enabled:
                        if track_num in orchestrator.midi_tasks:
                            orchestrator.midi_tasks[track_num].cancel()
                        orchestrator.midi_tasks[track_num] = asyncio.create_task(orchestrator.run_track(track_num))

                    await ws_manager.broadcast({
                        "trackModules": [t.module_name for t in orchestrator.tracks]
                    })

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

# ============================================================================
# NEW GROOVE CONTROLS API ENDPOINTS
# ============================================================================

@app.post("/api/groove/update")
async def update_groove_parameters(request: GrooveUpdateRequest):
    """Update groove module parameters"""
    try:
        # Filter out None values
        params = {k: v for k, v in request.dict().items() if v is not None}
        
        if not params:
            raise HTTPException(status_code=400, detail="No parameters provided")
        
        # Validate parameter ranges
        if 'phase_offset' in params and not (0.0 <= params['phase_offset'] <= 1.0):
            raise HTTPException(status_code=400, detail="phase_offset must be between 0.0 and 1.0")
        if 'overlay_intensity' in params and not (0.0 <= params['overlay_intensity'] <= 1.0):
            raise HTTPException(status_code=400, detail="overlay_intensity must be between 0.0 and 1.0")
        if 'metric_complexity' in params and not (0.0 <= params['metric_complexity'] <= 1.0):
            raise HTTPException(status_code=400, detail="metric_complexity must be between 0.0 and 1.0")
        if 'bpm' in params and not (60 <= params['bpm'] <= 180):
            raise HTTPException(status_code=400, detail="bpm must be between 60 and 180")
        if 'base_volume' in params and not (0 <= params['base_volume'] <= 127):
            raise HTTPException(status_code=400, detail="base_volume must be between 0 and 127")
        if 'overlay_volume' in params and not (0 <= params['overlay_volume'] <= 127):
            raise HTTPException(status_code=400, detail="overlay_volume must be between 0 and 127")
        
        # Send to orchestrator
        await orchestrator.update_groove_parameters(**params)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "groove_update",
            "data": params
        })
        
        return {"status": "success", "updated_parameters": params}
        
    except Exception as e:
        print(f"Error updating groove parameters: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/global/density")
async def set_global_density(request: GlobalParameterRequest):
    """Set global density level"""
    try:
        if request.density is None:
            raise HTTPException(status_code=400, detail="density parameter is required")
        
        if not (0.0 <= request.density <= 1.0):
            raise HTTPException(status_code=400, detail="density must be between 0.0 and 1.0")
        
        await orchestrator.set_global_density(request.density)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "global_density",
            "density": request.density
        })
        
        return {"status": "success", "density": request.density}
        
    except Exception as e:
        print(f"Error setting global density: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/global/complexity")
async def set_harmonic_complexity(request: GlobalParameterRequest):
    """Set harmonic complexity level"""
    try:
        if request.complexity is None:
            raise HTTPException(status_code=400, detail="complexity parameter is required")
        
        if not (0.0 <= request.complexity <= 1.0):
            raise HTTPException(status_code=400, detail="complexity must be between 0.0 and 1.0")
        
        await orchestrator.set_harmonic_complexity(request.complexity)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "harmonic_complexity",
            "complexity": request.complexity
        })
        
        return {"status": "success", "complexity": request.complexity}
        
    except Exception as e:
        print(f"Error setting harmonic complexity: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/melody/scale")
async def change_melody_scale(request: ScaleChangeRequest):
    """Change melody module scale"""
    try:
        valid_scales = [
            'phrygian', 'hungarian', 'arabic', 'whole_tone', 'altered',
            'locrian', 'double_harmonic', 'prometheus', 'neapolitan'
        ]
        
        if request.scale not in valid_scales:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid scale. Must be one of: {', '.join(valid_scales)}"
            )
        
        await orchestrator.force_scale_change(request.scale)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "scale_change",
            "scale": request.scale
        })
        
        return {"status": "success", "scale": request.scale}
        
    except Exception as e:
        print(f"Error changing melody scale: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/strings/technique")
async def change_string_technique(request: TechniqueChangeRequest):
    """Change string module technique"""
    try:
        valid_techniques = [
            'arco_normal', 'sul_ponticello', 'sul_tasto', 
            'harmonics', 'tremolo', 'pizzicato'
        ]
        
        if request.technique not in valid_techniques:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid technique. Must be one of: {', '.join(valid_techniques)}"
            )
        
        await orchestrator.force_technique_change(request.technique)
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "type": "technique_change",
            "technique": request.technique
        })
        
        return {"status": "success", "technique": request.technique}
        
    except Exception as e:
        print(f"Error changing string technique: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/control/start")
async def start_system():
    """Start the experimental music system"""
    try:
        await orchestrator.start_playing()
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "playing": True,
            "trackStatus": {i: t.enabled for i, t in enumerate(orchestrator.tracks)},
            "trackModules": [t.module_name for t in orchestrator.tracks],
        })
        
        return {"status": "started", "playing": True}
        
    except Exception as e:
        print(f"Error starting system: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/control/stop")
async def stop_system():
    """Stop the experimental music system"""
    try:
        await orchestrator.stop_playing()
        
        # Broadcast to WebSocket clients
        await ws_manager.broadcast({
            "playing": False
        })
        
        return {"status": "stopped", "playing": False}
        
    except Exception as e:
        print(f"Error stopping system: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/status")
async def get_system_status():
    """Get current system status"""
    try:
        return {
            "playing": orchestrator.running,
            "musical_tension": orchestrator.musical_tension,
            "density_level": orchestrator.density_level,
            "harmonic_complexity": orchestrator.harmonic_complexity,
            "active_tracks": sum(1 for track in orchestrator.tracks if track.enabled),
            "total_tracks": len(orchestrator.tracks),
            "available_modules": [name for name, _ in orchestrator.module_classes]
        }
        
    except Exception as e:
        print(f"Error getting system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Experimental Music System API is running"}

# ============================================================================
# STARTUP MESSAGE
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    print("🎵 Starting Experimental Music System Backend...")
    print(f"🎛️ Available modules: {[name for name, _ in orchestrator.module_classes]}")
    print("🚀 Backend ready for groove controls!")
    uvicorn.run(app, host="0.0.0.0", port=8000)
