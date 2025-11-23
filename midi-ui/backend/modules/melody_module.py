#!/usr/bin/env python3
"""
Melody Module - Primary Melodic Voice
Plays exotic scale melodies that respond to harmonic context
"""

import asyncio
import random
import mido
from modules.base_module import BaseModule

class MelodyModule(BaseModule):
    def __init__(self, outport, channel, name="Melody", event_bus=None):
        super().__init__(outport, channel, name, event_bus)
        
        # Role: Primary melodic voice with exotic scales
        self.role = "melody"
        self.character = "exotic_sparse"
        
        # Musical parameters
        self.current_scale_name = "phrygian"
        self.current_scale = self.get_exotic_scale(self.current_scale_name)
        self.root_note = 60  # Middle C
        self.phrase_length = (3, 7)
        self.note_duration = (2.0, 8.0)
        self.phrase_gap = (10.0, 25.0)
        
        # Responsiveness
        self.harmonic_awareness = True
        self.rhythmic_awareness = False  # Can sync to groove if desired
        self.density_factor = 0.4
        self.chord_tone_probability = 0.3  # How often to use chord tones
        
        # Current musical context (from other modules)
        self.current_harmony = [60, 64, 67]  # Default C major
        self.current_rhythm_info = None
        
        # Expression parameters
        self.base_velocity = 45
        self.velocity_variation = 20
        
        print(f"✨ {self.name}: Initialized with {self.current_scale_name} scale")

    async def start(self):
        """Main generation loop"""
        self.running = True
        print(f"🎹 {self.name}: Starting melodic phrases in {self.current_scale_name} scale...")
        
        while self.running:
            try:
                # Check for rest periods
                if random.random() > self.density_factor:
                    rest_time = random.uniform(8.0, 20.0)
                    print(f"🔇 {self.name}: Rest for {rest_time:.1f}s")
                    await asyncio.sleep(rest_time)
                    continue
                
                # Generate melodic phrase
                phrase_len = random.randint(*self.phrase_length)
                print(f"🎵 {self.name}: New {phrase_len}-note phrase in {self.current_scale_name}")
                
                for i in range(phrase_len):
                    # Choose note from current scale, influenced by harmony
                    note = self.choose_melodic_note()
                    duration = random.uniform(*self.note_duration)
                    velocity = self.base_velocity + random.randint(-self.velocity_variation, self.velocity_variation)
                    velocity = max(1, min(127, velocity))
                    
                    # Play note
                    await self.send_midi_message(mido.Message('note_on', 
                        channel=self.channel, note=note, velocity=velocity))
                    
                    # Sustain duration
                    sustain_time = duration * random.uniform(0.6, 0.9)
                    await asyncio.sleep(sustain_time)
                    
                    # Release note
                    await self.send_midi_message(mido.Message('note_off', 
                        channel=self.channel, note=note, velocity=0))
                    
                    # Gap between notes in phrase
                    if i < phrase_len - 1:  # Not the last note
                        gap = duration * (1.0 - sustain_time/duration) + random.uniform(0.5, 2.0)
                        await asyncio.sleep(gap)
                
                # Gap between phrases
                phrase_rest = random.uniform(*self.phrase_gap)
                print(f"🔇 {self.name}: Phrase gap for {phrase_rest:.1f}s")
                await asyncio.sleep(phrase_rest)
                
            except Exception as e:
                print(f"❌ {self.name}: Error in melody loop - {e}")
                await asyncio.sleep(1.0)
    
    def get_exotic_scale(self, scale_name):
        """Get scale intervals for exotic scales"""
        scales = {
            "phrygian": [0, 1, 3, 5, 7, 8, 10],
            "locrian": [0, 1, 3, 5, 6, 8, 10], 
            "hungarian": [0, 2, 3, 6, 7, 8, 11],
            "arabic": [0, 1, 4, 5, 7, 8, 11],
            "whole_tone": [0, 2, 4, 6, 8, 10],
            "altered": [0, 1, 3, 4, 6, 8, 10],
            "diminished": [0, 2, 3, 5, 6, 8, 9, 11],
            "prometheus": [0, 2, 4, 6, 9, 10],
            "double_harmonic": [0, 1, 4, 5, 7, 8, 11],
            "neapolitan": [0, 1, 3, 5, 7, 8, 11]
        }
        return scales.get(scale_name, scales["phrygian"])
    
    def choose_melodic_note(self):
        """Choose note from current scale with harmonic awareness"""
        # Get available scale notes in playing range
        scale_notes = []
        for octave in range(3, 7):  # C3 to C7
            for interval in self.current_scale:
                note = self.root_note + (octave - 4) * 12 + interval
                if 36 <= note <= 96:  # Valid MIDI range
                    scale_notes.append(note)
        
        # Sometimes choose notes that harmonize with current chord
        if self.harmonic_awareness and self.current_harmony and random.random() < self.chord_tone_probability:
            # Find scale notes that are chord tones or consonant intervals
            harmonic_notes = []
            for note in scale_notes:
                for chord_note in self.current_harmony:
                    interval = abs(note - chord_note) % 12
                    if interval in [0, 3, 4, 7, 8]:  # Unison, minor/major 3rd, perfect 5th, minor 6th
                        harmonic_notes.append(note)
                        break
            
            if harmonic_notes:
                return random.choice(harmonic_notes)
        
        # Default: choose randomly from scale
        return random.choice(scale_notes) if scale_notes else 60
    
    def change_scale(self, scale_name=None):
        """Change to a different exotic scale"""
        scales = ["phrygian", "locrian", "hungarian", "arabic", "whole_tone", 
                 "altered", "diminished", "prometheus", "double_harmonic", "neapolitan"]
        
        if scale_name and scale_name in scales:
            self.current_scale_name = scale_name
        else:
            # Choose random different scale
            available_scales = [s for s in scales if s != self.current_scale_name]
            self.current_scale_name = random.choice(available_scales)
        
        self.current_scale = self.get_exotic_scale(self.current_scale_name)
        print(f"🎵 {self.name}: Scale changed to {self.current_scale_name}")
    
    async def send_midi_message(self, message):
        """Send MIDI message via outport"""
        if self.outport:
            self.outport.send(message)
            await asyncio.sleep(0.001)
    
    async def handle_event(self, event):
        """Handle events from other modules"""
        if event.get('type') == 'harmonic_context':
            # Respond to harmonic changes from foundation
            self.current_harmony = event.get('chord', self.current_harmony)
            
            # Sometimes change scale based on harmonic complexity
            if event.get('complexity', 0) > 0.6 and random.random() < 0.3:
                self.change_scale()
            
            print(f"🎼 {self.name}: Responding to harmony {self.current_harmony}")
        
        elif event.get('type') == 'rhythmic_pulse':
            # Optional: sync to rhythmic events
            self.current_rhythm_info = event
            if self.rhythmic_awareness and random.random() < 0.2:
                print(f"🥁 {self.name}: Syncing to rhythm")
        
        elif event.get('type') == 'density_change':
            self.density_factor = max(0.1, min(1.0, event.get('density', self.density_factor)))
            print(f"🎛️ {self.name}: Density updated to {self.density_factor:.2f}")
        
        elif event.get('type') == 'scale_change':
            self.change_scale(event.get('scale'))
