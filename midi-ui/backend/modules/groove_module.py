#!/usr/bin/env python3
"""
Groove Module - Polyrhythmic Foundation
Provides rhythmic foundation with metric overlays (e.g., 3/4 over 4/4)
Uses two channels: one for drums, one for synth
"""

import asyncio
import random
import mido
import time
from modules.base_module import BaseModule

class GrooveModule(BaseModule):
    def __init__(self, outport, channel, name="Groove", event_bus=None):
        super().__init__(outport, channel, name, event_bus)
        
        # Role: Rhythmic foundation with polyrhythmic overlays
        self.role = "rhythm"
        self.character = "polyrhythmic"
        
        # Two channels: base (drums) and overlay (synth)
        self.base_channel = channel      # Usually 8 (drums)
        self.overlay_channel = channel + 1  # Usually 9 (synth)
        
        # Time signatures (numerator, denominator)
        self.base_meter = [4, 4]
        self.overlay_meter = [3, 4]
        
        # Polyrhythm parameters (UI controllable)
        self.phase_offset = 0.0      # 0.0 - 1.0
        self.overlay_intensity = 0.5  # How prominent overlay is
        self.metric_complexity = 0.3  # How complex patterns get
        
        # Timing
        self.bpm = 80
        self.beat_duration = 60.0 / self.bpm
        self.start_time = None
        
        # Volume controls
        self.base_volume = 80
        self.overlay_volume = 60
        
        print(f"✨ {self.name}: Initialized polyrhythmic groove ({self.base_meter[0]}/{self.base_meter[1]} + {self.overlay_meter[0]}/{self.overlay_meter[1]})")

    async def start(self):
        """Main generation loop"""
        self.running = True
        self.start_time = time.time()
        print(f"🥁 {self.name}: Starting polyrhythmic groove at {self.bpm} BPM...")
        
        while self.running:
            try:
                current_time = time.time() - self.start_time
                
                # Calculate beat positions
                beat_position = current_time / self.beat_duration
                base_beat = int(beat_position) % self.base_meter[0]
                
                # Apply phase offset to overlay rhythm
                offset_beat_position = beat_position + (self.phase_offset * self.base_meter[0])
                overlay_beat = int(offset_beat_position) % self.overlay_meter[0]
                
                # Broadcast rhythmic context
                if self.event_bus and int(beat_position * 4) % 4 == 0:  # Every quarter note
                    await self.event_bus.publish({
                        'type': 'rhythmic_pulse',
                        'source': self.name,
                        'base_beat': base_beat,
                        'overlay_beat': overlay_beat,
                        'base_meter': self.base_meter,
                        'overlay_meter': self.overlay_meter,
                        'intensity': self.overlay_intensity,
                        'bpm': self.bpm
                    })
                
                # Check for base rhythm triggers
                if self.should_trigger_base(base_beat, beat_position):
                    await self.play_base_hit(base_beat)
                
                # Check for overlay rhythm triggers
                if self.should_trigger_overlay(overlay_beat, offset_beat_position):
                    await self.play_overlay_hit(overlay_beat)
                
                # Sleep for 16th note resolution
                await asyncio.sleep(self.beat_duration / 4)
                
            except Exception as e:
                print(f"❌ {self.name}: Error in groove loop - {e}")
                await asyncio.sleep(0.1)
    
    def should_trigger_base(self, beat, beat_position):
        """Determine if base rhythm should trigger"""
        # Check if we're close to a beat (within 16th note tolerance)
        beat_fraction = beat_position % 1
        if beat_fraction > 0.1:  # Not close enough to beat
            return False
        
        # Base patterns based on meter
        if self.base_meter == [4, 4]:
            # Kick on 1 and 3, with complexity variations
            strong_beats = [0, 2]
            if beat in strong_beats:
                return True
            elif self.metric_complexity > 0.5 and beat == 1:  # Add beat 2
                return random.random() < self.metric_complexity
                
        elif self.base_meter == [3, 4]:
            # Kick on 1, with possible beat 2
            if beat == 0:
                return True
            elif beat == 1 and self.metric_complexity > 0.4:
                return random.random() < (self.metric_complexity * 0.5)
                
        elif self.base_meter == [5, 4]:
            # Kick on 1 and 3
            return beat in [0, 2]
            
        elif self.base_meter == [7, 8]:
            # Kick on 1 and 4
            return beat in [0, 3]
        
        return beat == 0  # Default: downbeat only
    
    def should_trigger_overlay(self, beat, beat_position):
        """Determine if overlay rhythm should trigger"""
        # Check intensity - sometimes skip overlay entirely
        if random.random() > self.overlay_intensity:
            return False
        
        # Check if we're close to a beat
        beat_fraction = beat_position % 1
        if beat_fraction > 0.1:
            return False
        
        # Overlay patterns
        if self.overlay_meter == [3, 4]:
            # More frequent hits in 3/4
            if beat == 0:
                return True
            elif beat == 1 and self.overlay_intensity > 0.6:
                return random.random() < self.overlay_intensity
                
        elif self.overlay_meter == [5, 4]:
            # Syncopated pattern in 5/4
            return beat in [0, 2, 3]
            
        elif self.overlay_meter == [2, 4]:
            # Simple pattern in 2/4
            return beat == 0
        
        return beat == 0
    
    async def play_base_hit(self, beat):
        """Play base rhythm hit (drums)"""
        # Choose drum sound based on beat
        if beat == 0:
            note = 36  # Kick drum
            velocity = int(self.base_volume * 1.2)  # Stronger downbeat
        elif beat % 2 == 0:
            note = 36  # Kick drum
            velocity = self.base_volume
        else:
            note = 38  # Snare drum
            velocity = int(self.base_volume * 0.8)
        
        velocity = max(1, min(127, velocity))
        
        await self.send_midi_message(mido.Message('note_on', 
            channel=self.base_channel, note=note, velocity=velocity))
        await asyncio.sleep(0.1)
        await self.send_midi_message(mido.Message('note_off', 
            channel=self.base_channel, note=note, velocity=0))
    
    async def play_overlay_hit(self, beat):
        """Play overlay rhythm hit (synth)"""
        # Choose synth note based on beat and complexity
        base_note = 60 + (beat * 2)  # Simple melodic pattern
        if self.metric_complexity > 0.5:
            base_note += random.choice([-3, 0, 3, 5])  # Add variations
        
        velocity = int(self.overlay_volume * self.overlay_intensity)
        velocity = max(1, min(127, velocity))
        
        await self.send_midi_message(mido.Message('note_on', 
            channel=self.overlay_channel, note=base_note, velocity=velocity))
        await asyncio.sleep(0.2)
        await self.send_midi_message(mido.Message('note_off', 
            channel=self.overlay_channel, note=base_note, velocity=0))
    
    async def send_midi_message(self, message):
        """Send MIDI message via outport"""
        if self.outport:
            self.outport.send(message)
            await asyncio.sleep(0.001)
    
    async def handle_event(self, event):
        """Handle UI and module events"""
        if event.get('type') == 'groove_update':
            # Update from UI controls
            data = event.get('data', {})
            
            if 'phase_offset' in data:
                self.phase_offset = max(0.0, min(1.0, data['phase_offset']))
                print(f"🎛️ {self.name}: Phase offset updated to {self.phase_offset:.2f}")
            
            if 'overlay_intensity' in data:
                self.overlay_intensity = max(0.0, min(1.0, data['overlay_intensity']))
                print(f"🎛️ {self.name}: Overlay intensity updated to {self.overlay_intensity:.2f}")
            
            if 'metric_complexity' in data:
                self.metric_complexity = max(0.0, min(1.0, data['metric_complexity']))
                print(f"🎛️ {self.name}: Metric complexity updated to {self.metric_complexity:.2f}")
            
            if 'bpm' in data:
                old_bpm = self.bpm
                self.bpm = max(60, min(180, int(data['bpm'])))
                self.beat_duration = 60.0 / self.bpm
                print(f"🎛️ {self.name}: BPM updated from {old_bpm} to {self.bpm}")
            
            if 'base_meter' in data:
                self.base_meter = data['base_meter']
                print(f"🎛️ {self.name}: Base meter updated to {self.base_meter[0]}/{self.base_meter[1]}")
            
            if 'overlay_meter' in data:
                self.overlay_meter = data['overlay_meter']
                print(f"🎛️ {self.name}: Overlay meter updated to {self.overlay_meter[0]}/{self.overlay_meter[1]}")
    
    def update_parameters(self, **kwargs):
        """Direct parameter update method for UI integration"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
                print(f"🎛️ {self.name}: {key} updated to {value}")
