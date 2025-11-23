#!/usr/bin/env python3
"""
Enhanced Orchestrator with Musical Intelligence
Acts as the "maestro" to shape musical flow and cross-module relationships
"""

import os
import importlib
import inspect
import asyncio
import time
import random
from modules.base_module import BaseModule
from event_bus import EventBus

MODULES_DIR = "./modules"

def prettify_name(name: str) -> str:
    return name.replace("_module", "").capitalize()

def load_module_classes():
    module_classes = []
    for filename in os.listdir(MODULES_DIR):
        if filename.endswith(".py") and filename != "base_module.py":
            mod_name = filename[:-3]
            try:
                module = importlib.import_module(f"modules.{mod_name}")
                for _, obj in inspect.getmembers(module, inspect.isclass):
                    if issubclass(obj, BaseModule) and obj is not BaseModule:
                        display_name = prettify_name(mod_name)
                        module_classes.append((display_name, obj))
            except ImportError as e:
                print(f"Warning: Could not import {mod_name}: {e}")
    return module_classes

class Track:
    def __init__(self, outport, channel, module_name, module_cls, event_bus=None):
        self.channel = channel
        self.outport = outport
        self.module_name = module_name
        self.module_cls = module_cls
        self.instance = module_cls(outport, channel, name=module_name, event_bus=event_bus)
        self.enabled = True

    def set_module(self, module_name, module_cls, event_bus=None):
        if self.instance.running:
            self.instance.stop()
        self.module_name = module_name
        self.module_cls = module_cls
        self.instance = module_cls(self.outport, self.channel, name=module_name, event_bus=event_bus)

class Orchestrator:
    def __init__(self, outport):
        self.module_classes = load_module_classes()
        self.tracks = []
        self.midi_tasks = {}
        self.event_bus = EventBus()  # Shared event bus
        self.default_module_name, self.default_module_cls = self.module_classes[0] if self.module_classes else ("Foundation", None)
        
        # Musical intelligence parameters
        self.musical_tension = 0.3  # Current musical tension level
        self.density_level = 0.4   # Current density level
        self.harmonic_complexity = 0.3  # Current harmonic complexity
        self.last_structure_change = time.time()
        self.structure_change_interval = 45.0  # Change musical structure every 45s
        
        # Maestro state
        self.running = False
        self.maestro_task = None

        # Initialize tracks
        for i in range(16):
            track = Track(outport, i, self.default_module_name, self.default_module_cls, self.event_bus)
            self.tracks.append(track)

        print(f"Orchestrator initialized with {len(self.module_classes)} module types")
        print(f"Available modules: {[name for name, _ in self.module_classes]}")

    async def run_track(self, track_num):
        await self.tracks[track_num].instance.start()

    async def start_playing(self):
        """Start all enabled tracks and the maestro"""
        for i, track in enumerate(self.tracks):
            if track.enabled and (i not in self.midi_tasks or self.midi_tasks[i].done()):
                self.midi_tasks[i] = asyncio.create_task(self.run_track(i))
        
        # Start the maestro
        self.running = True
        self.maestro_task = asyncio.create_task(self.maestro_loop())

    async def stop_playing(self):
        """Stop all tracks and the maestro"""
        # Stop maestro
        self.running = False
        if self.maestro_task:
            self.maestro_task.cancel()
        
        # Stop all track tasks
        for task in self.midi_tasks.values():
            task.cancel()
        self.midi_tasks.clear()
        
        # Stop all track instances
        for track in self.tracks:
            track.instance.stop()

    async def maestro_loop(self):
        """The maestro's main intelligence loop"""
        print("🎼 Maestro: Starting musical direction...")
        
        while self.running:
            try:
                current_time = time.time()
                
                # Evolve musical parameters
                await self.evolve_musical_parameters()
                
                # Check for structural changes
                if current_time - self.last_structure_change > self.structure_change_interval:
                    await self.trigger_structural_change()
                    self.last_structure_change = current_time
                
                # Broadcast current musical state
                await self.broadcast_musical_state()
                
                # Sleep for a while
                await asyncio.sleep(5.0)
                
            except Exception as e:
                print(f"❌ Maestro: Error in intelligence loop - {e}")
                await asyncio.sleep(1.0)

    async def evolve_musical_parameters(self):
        """Slowly evolve global musical parameters"""
        # Tension evolution (random walk)
        tension_change = random.uniform(-0.05, 0.05)
        self.musical_tension = max(0.0, min(1.0, self.musical_tension + tension_change))
        
        # Density follows tension with some lag
        density_target = self.musical_tension * 0.8 + 0.2  # 0.2 to 1.0
        density_change = (density_target - self.density_level) * 0.1
        self.density_level = max(0.1, min(1.0, self.density_level + density_change))
        
        # Harmonic complexity correlates with tension
        complexity_target = self.musical_tension * 0.6 + 0.2  # 0.2 to 0.8
        complexity_change = (complexity_target - self.harmonic_complexity) * 0.05
        self.harmonic_complexity = max(0.0, min(1.0, self.harmonic_complexity + complexity_change))

    async def trigger_structural_change(self):
        """Trigger a significant musical structural change"""
        change_types = [
            "density_shift",
            "harmonic_shift", 
            "technique_change",
            "scale_change",
            "silence_period"
        ]
        
        change_type = random.choice(change_types)
        print(f"🎼 Maestro: Triggering {change_type}")
        
        if change_type == "density_shift":
            # Dramatic density change
            new_density = random.choice([0.2, 0.8])  # Either sparse or dense
            await self.event_bus.publish({
                'type': 'density_change',
                'density': new_density,
                'source': 'maestro'
            })
            self.density_level = new_density
            
        elif change_type == "harmonic_shift":
            # Change harmonic complexity
            new_complexity = random.choice([0.1, 0.7])
            await self.event_bus.publish({
                'type': 'complexity_change',
                'complexity': new_complexity,
                'source': 'maestro'
            })
            self.harmonic_complexity = new_complexity
            
        elif change_type == "technique_change":
            # Change string techniques
            techniques = ["sul_ponticello", "harmonics", "tremolo", "pizzicato", "arco_normal"]
            technique = random.choice(techniques)
            await self.event_bus.publish({
                'type': 'technique_change',
                'technique': technique,
                'source': 'maestro'
            })
            
        elif change_type == "scale_change":
            # Change melody scale
            scales = ["phrygian", "hungarian", "arabic", "whole_tone", "altered"]
            scale = random.choice(scales)
            await self.event_bus.publish({
                'type': 'scale_change',
                'scale': scale,
                'source': 'maestro'
            })
            
        elif change_type == "silence_period":
            # Trigger silence in some modules
            await self.event_bus.publish({
                'type': 'silence_change',
                'silence': 0.8,  # High silence probability
                'source': 'maestro'
            })
            
            # Return to normal after a while
            await asyncio.sleep(10.0)
            await self.event_bus.publish({
                'type': 'silence_change',
                'silence': 0.25,  # Normal silence probability
                'source': 'maestro'
            })

    async def broadcast_musical_state(self):
        """Broadcast current musical state to all modules"""
        await self.event_bus.publish({
            'type': 'musical_state',
            'tension': self.musical_tension,
            'density': self.density_level,
            'complexity': self.harmonic_complexity,
            'source': 'maestro'
        })

    # UI Control Methods
    async def set_global_density(self, density):
        """Set global density level (0.0 - 1.0)"""
        self.density_level = max(0.0, min(1.0, density))
        await self.event_bus.publish({
            'type': 'density_change',
            'density': self.density_level,
            'source': 'ui'
        })
        print(f"🎛️ Maestro: Global density set to {self.density_level:.2f}")

    async def set_harmonic_complexity(self, complexity):
        """Set harmonic complexity level (0.0 - 1.0)"""
        self.harmonic_complexity = max(0.0, min(1.0, complexity))
        await self.event_bus.publish({
            'type': 'complexity_change',
            'complexity': self.harmonic_complexity,
            'source': 'ui'
        })
        print(f"🎛️ Maestro: Harmonic complexity set to {self.harmonic_complexity:.2f}")

    async def update_groove_parameters(self, **params):
        """Update groove module parameters"""
        await self.event_bus.publish({
            'type': 'groove_update',
            'data': params,
            'source': 'ui'
        })
        print(f"🎛️ Maestro: Groove parameters updated: {params}")

    async def force_scale_change(self, scale_name):
        """Force melody module to change scale"""
        await self.event_bus.publish({
            'type': 'scale_change',
            'scale': scale_name,
            'source': 'ui'
        })
        print(f"🎛️ Maestro: Scale changed to {scale_name}")

    async def force_technique_change(self, technique):
        """Force string module to change technique"""
        await self.event_bus.publish({
            'type': 'technique_change',
            'technique': technique,
            'source': 'ui'
        })
        print(f"🎛️ Maestro: String technique changed to {technique}")
