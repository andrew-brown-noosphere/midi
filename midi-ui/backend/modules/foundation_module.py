#!/usr/bin/env python3
"""
Foundation Module - Harmonic Bedrock
Provides sparse harmonic foundation that sets context for other modules
"""

import asyncio
import random
import mido
from modules.base_module import BaseModule

class FoundationModule(BaseModule):
    def __init__(self, outport, channel, name="Foundation", event_bus=None):
        super().__init__(outport, channel, name, event_bus)
        
        # Role: Sparse harmonic foundation
        self.role = "foundation"
        self.character = "sparse_harmonic"
        
        # Harmonic parameters
        self.root_note = 36  # Low C
        self.current_chord = [36, 40, 43]  # C major triad
        self.chord_duration = (15.0, 45.0)  # Very long chords
        self.silence_duration = (8.0, 25.0)  # Silence between chords
        
        # Responsiveness
        self.density_factor = 0.2  # Very sparse by default
        self.harmonic_complexity = 0.3  # Simple harmonies
        
        print(f"✨ {self.name}: Initialized as harmonic foundation")

    async def start(self):
        """Main generation loop"""
        self.running = True
        print(f"🎵 {self.name}: Starting harmonic foundation...")
        
        while self.running:
            try:
                # Check if we should play or rest
                if random.random() < self.density_factor:
                    # Generate and broadcast harmonic event
                    chord = self.generate_harmonic_context()
                    duration = random.uniform(*self.chord_duration)
                    
                    print(f"🎼 {self.name}: New harmony - {chord} for {duration:.1f}s")
                    
                    # Broadcast to other modules
                    if self.event_bus:
                        await self.event_bus.publish({
                            'type': 'harmonic_context',
                            'source': self.name,
                            'chord': chord,
                            'root': chord[0],
                            'duration': duration,
                            'complexity': self.harmonic_complexity
                        })
                    
                    # Play the chord
                    await self.play_chord(chord, duration)
                    
                else:
                    # Silence period
                    silence = random.uniform(*self.silence_duration)
                    print(f"🔇 {self.name}: Silence for {silence:.1f}s")
                    await asyncio.sleep(silence)
                    
            except Exception as e:
                print(f"❌ {self.name}: Error in generation loop - {e}")
                await asyncio.sleep(1.0)
    
    def generate_harmonic_context(self):
        """Generate simple but effective harmonic progressions"""
        intervals = [
            [0, 4, 7],      # Major triad
            [0, 3, 7],      # Minor triad  
            [0, 4, 7, 10],  # Major 7th
            [0, 3, 6, 10],  # Minor 7th
            [0, 5, 7],      # Sus4
            [0, 4, 8],      # Augmented
            [0, 3, 6],      # Diminished
        ]
        
        # Sometimes shift root note
        if random.random() < 0.3:
            self.root_note += random.choice([-2, -1, 1, 2, 3, 4, 5])
            self.root_note = max(24, min(48, self.root_note))  # Keep in bass range
        
        interval = random.choice(intervals)
        return [self.root_note + i for i in interval]
    
    async def play_chord(self, chord, duration):
        """Play a chord for specified duration"""
        velocity = random.randint(40, 70)  # Soft dynamics
        
        # Play chord onset
        for note in chord:
            await self.send_midi_message(mido.Message('note_on', 
                channel=self.channel, note=note, velocity=velocity))
            await asyncio.sleep(0.02)  # Slight stagger
        
        # Sustain
        await asyncio.sleep(duration)
        
        # Release chord
        for note in chord:
            await self.send_midi_message(mido.Message('note_off', 
                channel=self.channel, note=note, velocity=0))
    
    async def send_midi_message(self, message):
        """Send MIDI message via outport"""
        if self.outport:
            self.outport.send(message)
            await asyncio.sleep(0.001)  # Small delay to prevent flooding
    
    async def handle_event(self, event):
        """Handle events from other modules"""
        if event.get('type') == 'density_change':
            self.density_factor = max(0.1, min(1.0, event.get('density', self.density_factor)))
            print(f"🎛️ {self.name}: Density updated to {self.density_factor:.2f}")
        
        elif event.get('type') == 'complexity_change':
            self.harmonic_complexity = max(0.0, min(1.0, event.get('complexity', self.harmonic_complexity)))
            print(f"🎛️ {self.name}: Complexity updated to {self.harmonic_complexity:.2f}")
