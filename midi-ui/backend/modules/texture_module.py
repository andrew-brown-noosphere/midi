#!/usr/bin/env python3
"""
Texture Module - Atmospheric Clusters
Creates Ligeti-style atmospheric background textures
"""

import asyncio
import random
import mido
import time
from modules.base_module import BaseModule

class TextureModule(BaseModule):
    def __init__(self, outport, channel, name="Texture", event_bus=None):
        super().__init__(outport, channel, name, event_bus)
        
        # Role: Atmospheric background with Ligeti-style clusters
        self.role = "atmosphere"
        self.character = "cluster_texture"
        
        # Cluster parameters
        self.active_voices = {}  # note -> {'start_time': t, 'velocity': v}
        self.target_voice_count = 4  # Sparse by default
        self.max_voices = 12
        self.cluster_center = 60  # Middle C
        self.cluster_spread = 7  # Semitones
        
        # Evolution parameters
        self.morph_rate = 0.03  # How often voices change
        self.drift_rate = 0.01  # How fast cluster center drifts
        self.density_wave_phase = 0.0
        self.density_wave_rate = 0.005
        
        # Responsiveness
        self.harmonic_responsiveness = 0.7
        self.silence_probability = 0.25
        self.silence_duration = (15.0, 40.0)
        
        # Voice management
        self.voice_sustain_time = (10.0, 30.0)  # How long voices last
        self.evolution_cycle = 3.0  # How often to evolve cluster
        
        print(f"✨ {self.name}: Initialized atmospheric texture cluster")

    async def start(self):
        """Main generation loop"""
        self.running = True
        print(f"☁️ {self.name}: Starting atmospheric clusters...")
        
        while self.running:
            try:
                # Check for silence periods
                if random.random() < self.silence_probability:
                    await self.clear_all_voices()
                    silence_time = random.uniform(*self.silence_duration)
                    print(f"✨ {self.name}: Silence for {silence_time:.1f}s")
                    await asyncio.sleep(silence_time)
                    continue
                
                # Evolve cluster parameters
                self.evolve_cluster()
                
                # Manage voice count
                await self.manage_voice_count()
                
                # Release old voices
                await self.release_old_voices()
                
                # Sleep for evolution cycle
                await asyncio.sleep(self.evolution_cycle)
                
            except Exception as e:
                print(f"❌ {self.name}: Error in texture loop - {e}")
                await asyncio.sleep(1.0)
    
    def evolve_cluster(self):
        """Slowly evolve cluster parameters"""
        # Drift cluster center
        if random.random() < self.drift_rate:
            drift = random.choice([-1, 0, 1])
            self.cluster_center += drift
            self.cluster_center = max(36, min(84, self.cluster_center))
        
        # Evolve density with wave motion
        self.density_wave_phase += self.density_wave_rate
        density_wave = (math.sin(self.density_wave_phase) + 1) * 0.5  # 0-1
        
        # Adjust target voice count based on density wave
        base_count = 4
        wave_variation = int(density_wave * 6)  # 0-6 additional voices
        self.target_voice_count = base_count + wave_variation
        self.target_voice_count = min(self.max_voices, self.target_voice_count)
    
    async def manage_voice_count(self):
        """Add or remove voices to reach target count"""
        current_count = len(self.active_voices)
        
        if current_count < self.target_voice_count:
            # Add voices
            voices_to_add = min(2, self.target_voice_count - current_count)
            for _ in range(voices_to_add):
                note = self.generate_cluster_note()
                if note not in self.active_voices:
                    await self.add_voice(note)
        
        elif current_count > self.target_voice_count:
            # Remove voices
            voices_to_remove = min(2, current_count - self.target_voice_count)
            notes_to_remove = random.sample(list(self.active_voices.keys()), voices_to_remove)
            for note in notes_to_remove:
                await self.remove_voice(note)
    
    def generate_cluster_note(self):
        """Generate note within cluster spread"""
        # Use both chromatic and diatonic clusters
        if random.random() < 0.6:
            # Chromatic cluster (every semitone)
            offset = random.randint(-self.cluster_spread, self.cluster_spread)
        else:
            # Diatonic cluster (white keys only)
            white_key_offsets = [-7, -5, -4, -2, 0, 2, 4, 5, 7]
            offset = random.choice(white_key_offsets)
        
        note = self.cluster_center + offset
        return max(24, min(96, note))  # Keep in valid MIDI range
    
    async def add_voice(self, note):
        """Add a new voice to the cluster"""
        velocity = random.randint(25, 55)  # Soft dynamics for atmosphere
        sustain_time = random.uniform(*self.voice_sustain_time)
        
        # Store voice info
        self.active_voices[note] = {
            'start_time': time.time(),
            'velocity': velocity,
            'sustain_time': sustain_time
        }
        
        # Play note
        await self.send_midi_message(mido.Message('note_on',
            channel=self.channel, note=note, velocity=velocity))
        
        print(f"☁️ {self.name}: Added voice {note} (vel={velocity}) - {len(self.active_voices)} voices active")
    
    async def remove_voice(self, note):
        """Remove a voice from the cluster"""
        if note in self.active_voices:
            await self.send_midi_message(mido.Message('note_off', 
                channel=self.channel, note=note, velocity=0))
            
            del self.active_voices[note]
            print(f"☁️ {self.name}: Removed voice {note} - {len(self.active_voices)} voices active")
    
    async def release_old_voices(self):
        """Release voices that have been playing too long"""
        current_time = time.time()
        notes_to_release = []
        
        for note, voice_info in self.active_voices.items():
            if current_time - voice_info['start_time'] > voice_info['sustain_time']:
                notes_to_release.append(note)
        
        for note in notes_to_release:
            await self.remove_voice(note)
    
    async def clear_all_voices(self):
        """Clear all active voices (for silence periods)"""
        notes_to_clear = list(self.active_voices.keys())
        for note in notes_to_clear:
            await self.remove_voice(note)
    
    async def send_midi_message(self, message):
        """Send MIDI message via outport"""
        if self.outport:
            self.outport.send(message)
            await asyncio.sleep(0.001)
    
    async def handle_event(self, event):
        """Handle events from other modules"""
        if event.get('type') == 'harmonic_context':
            # Respond to harmonic changes by adjusting cluster center
            if self.harmonic_responsiveness > 0:
                new_root = event.get('root', self.cluster_center)
                # Gradually move cluster center toward harmony
                if abs(new_root - self.cluster_center) > 2:
                    direction = 1 if new_root > self.cluster_center else -1
                    self.cluster_center += direction * random.randint(1, 3)
                    self.cluster_center = max(36, min(84, self.cluster_center))
                    print(f"🎼 {self.name}: Cluster center drifting toward {new_root}")
        
        elif event.get('type') == 'density_change':
            # Adjust target voice count based on overall density
            density = event.get('density', 0.5)
            self.target_voice_count = int(2 + density * 8)  # 2-10 voices
            self.target_voice_count = min(self.max_voices, self.target_voice_count)
            print(f"🎛️ {self.name}: Density updated - target voices: {self.target_voice_count}")
        
        elif event.get('type') == 'silence_change':
            # Adjust silence probability
            self.silence_probability = max(0.0, min(0.5, event.get('silence', self.silence_probability)))
            print(f"🎛️ {self.name}: Silence probability updated to {self.silence_probability:.2f}")
        
        elif event.get('type') == 'complexity_change':
            # Adjust cluster spread based on harmonic complexity
            complexity = event.get('complexity', 0.5)
            self.cluster_spread = int(4 + complexity * 8)  # 4-12 semitone spread
            print(f"🎛️ {self.name}: Cluster spread updated to {self.cluster_spread} semitones")

# Add math import for density wave
import math
