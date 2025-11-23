#!/usr/bin/env python3
"""
String Module - Cello Techniques
Creates interesting string textures using various playing techniques
"""

import asyncio
import random
import mido
from modules.base_module import BaseModule

class StringModule(BaseModule):
    def __init__(self, outport, channel, name="Strings", event_bus=None):
        super().__init__(outport, channel, name, event_bus)
        
        # Role: Textural/melodic complement using string techniques
        self.role = "texture_melody"
        self.character = "string_techniques"
        
        # String techniques
        self.current_technique = "arco_normal"
        self.techniques = {
            "arco_normal": {
                "velocity_range": (50, 80),
                "duration_range": (3.0, 12.0),
                "pitch_bend": False,
                "cc_effects": None,
                "description": "Normal bowing"
            },
            "sul_ponticello": {  # Near bridge - harsh, metallic
                "velocity_range": (30, 60), 
                "duration_range": (4.0, 15.0),
                "pitch_bend": False,
                "cc_effects": {"filter_cutoff": (74, 20)},  # Bright/harsh
                "description": "Near bridge (harsh, metallic)"
            },
            "sul_tasto": {  # Over fingerboard - soft, ethereal
                "velocity_range": (25, 45),
                "duration_range": (6.0, 20.0), 
                "pitch_bend": False,
                "cc_effects": {"filter_cutoff": (74, 100)},  # Soft/warm
                "description": "Over fingerboard (soft, ethereal)"
            },
            "harmonics": {  # Natural harmonics - pure, bell-like
                "velocity_range": (35, 65),
                "duration_range": (8.0, 25.0),
                "pitch_bend": False,
                "cc_effects": {"resonance": (71, 80)},
                "description": "Natural harmonics (pure, bell-like)"
            },
            "tremolo": {  # Rapid bow movement
                "velocity_range": (40, 70),
                "duration_range": (2.0, 8.0),
                "pitch_bend": False,
                "cc_effects": {"modulation": (1, 60)},
                "description": "Rapid bow movement"
            },
            "pizzicato": {  # Plucked strings
                "velocity_range": (45, 85),
                "duration_range": (0.5, 2.0),
                "pitch_bend": False,
                "cc_effects": {"expression": (11, 30)},  # Shorter, plucked
                "description": "Plucked strings"
            }
        }
        
        # Register and range (cello range)
        self.low_register = 36   # Low C (C2)
        self.high_register = 84  # High C (C6)
        
        # Responsiveness
        self.melody_response_probability = 0.6
        self.harmonic_response_probability = 0.4
        self.density_factor = 0.3
        
        # Musical context awareness
        self.current_harmony = [60, 64, 67]
        self.current_melody_activity = 0.0
        self.last_technique_change = 0
        
        print(f"✨ {self.name}: Initialized with string techniques")

    async def start(self):
        """Main generation loop"""
        self.running = True
        print(f"🎻 {self.name}: Starting string textures...")
        
        while self.running:
            try:
                # Check density
                if random.random() > self.density_factor:
                    rest_time = random.uniform(10.0, 30.0)
                    print(f"🔇 {self.name}: Rest for {rest_time:.1f}s")
                    await asyncio.sleep(rest_time)
                    continue
                
                # Choose technique based on context
                self.choose_technique()
                technique = self.techniques[self.current_technique]
                
                print(f"🎻 {self.name}: {technique['description']}")
                
                # Generate note/gesture
                note = self.choose_string_note()
                velocity = random.randint(*technique["velocity_range"])
                duration = random.uniform(*technique["duration_range"])
                
                # Apply technique-specific effects
                if technique["cc_effects"]:
                    for cc_type, (cc_num, cc_val) in technique["cc_effects"].items():
                        await self.send_midi_message(mido.Message('control_change',
                            channel=self.channel, control=cc_num, value=cc_val))
                        await asyncio.sleep(0.01)
                
                # Handle special techniques
                if self.current_technique == "tremolo":
                    await self.play_tremolo(note, velocity, duration)
                elif self.current_technique == "pizzicato":
                    await self.play_pizzicato(note, velocity, duration)
                elif self.current_technique == "harmonics":
                    await self.play_harmonics(note, velocity, duration)
                else:
                    await self.play_sustained_note(note, velocity, duration)
                
                # Rest between gestures
                rest_time = random.uniform(5.0, 15.0)
                await asyncio.sleep(rest_time)
                
            except Exception as e:
                print(f"❌ {self.name}: Error in string loop - {e}")
                await asyncio.sleep(1.0)
    
    def choose_technique(self):
        """Choose technique based on musical context"""
        # Weight techniques based on context
        weights = {
            "arco_normal": 1.0,
            "sul_ponticello": 0.6,
            "sul_tasto": 0.8,
            "harmonics": 0.5,
            "tremolo": 0.7,
            "pizzicato": 0.4
        }
        
        # Adjust weights based on melody activity
        if self.current_melody_activity > 0.5:
            # When melody is active, use more textural techniques
            weights["sul_ponticello"] *= 1.5
            weights["tremolo"] *= 1.5
            weights["arco_normal"] *= 0.5
        else:
            # When melody is quiet, use more melodic techniques
            weights["arco_normal"] *= 1.5
            weights["pizzicato"] *= 1.5
        
        # Choose technique
        techniques = list(weights.keys())
        technique_weights = list(weights.values())
        self.current_technique = random.choices(techniques, weights=technique_weights)[0]
    
    def choose_string_note(self):
        """Choose note appropriate for cello and current context"""
        # Favor cello's natural register
        if random.random() < 0.7:
            # Stay in comfortable cello range
            note = random.randint(36, 72)  # C2 to C5
        else:
            # Occasionally use higher register
            note = random.randint(60, 84)  # C4 to C6
        
        # Sometimes choose harmonically related notes
        if self.current_harmony and random.random() < self.harmonic_response_probability:
            # Find note that harmonizes
            for harmony_note in self.current_harmony:
                interval = abs(note - harmony_note) % 12
                if interval in [0, 3, 4, 5, 7, 9]:  # Consonant intervals
                    return max(self.low_register, min(self.high_register, note))
        
        return max(self.low_register, min(self.high_register, note))
    
    async def play_sustained_note(self, note, velocity, duration):
        """Play a sustained note (normal bowing)"""
        await self.send_midi_message(mido.Message('note_on',
            channel=self.channel, note=note, velocity=velocity))
        
        await asyncio.sleep(duration)
        
        await self.send_midi_message(mido.Message('note_off', 
            channel=self.channel, note=note, velocity=0))
    
    async def play_tremolo(self, note, velocity, duration):
        """Play tremolo effect (rapid repeated notes)"""
        tremolo_rate = 0.1  # Very fast repetition
        total_time = 0.0
        
        while total_time < duration:
            await self.send_midi_message(mido.Message('note_on',
                channel=self.channel, note=note, velocity=velocity))
            await asyncio.sleep(tremolo_rate * 0.5)
            await self.send_midi_message(mido.Message('note_off', 
                channel=self.channel, note=note, velocity=0))
            await asyncio.sleep(tremolo_rate * 0.5)
            total_time += tremolo_rate
    
    async def play_pizzicato(self, note, velocity, duration):
        """Play pizzicato (short, plucked)"""
        await self.send_midi_message(mido.Message('note_on',
            channel=self.channel, note=note, velocity=velocity))
        
        # Very short duration for plucked effect
        await asyncio.sleep(min(duration, 0.3))
        
        await self.send_midi_message(mido.Message('note_off', 
            channel=self.channel, note=note, velocity=0))
    
    async def play_harmonics(self, note, velocity, duration):
        """Play natural harmonics (transpose up octaves)"""
        # Play harmonic series: octave, fifth, fourth
        harmonic_notes = [note + 12, note + 19, note + 24]  # Oct, 5th, Oct
        harmonic_notes = [n for n in harmonic_notes if n <= self.high_register]
        
        if harmonic_notes:
            chosen_harmonic = random.choice(harmonic_notes)
            await self.send_midi_message(mido.Message('note_on',
                channel=self.channel, note=chosen_harmonic, velocity=velocity))
            
            await asyncio.sleep(duration)
            
            await self.send_midi_message(mido.Message('note_off', 
                channel=self.channel, note=chosen_harmonic, velocity=0))
    
    async def send_midi_message(self, message):
        """Send MIDI message via outport"""
        if self.outport:
            self.outport.send(message)
            await asyncio.sleep(0.001)
    
    async def handle_event(self, event):
        """Handle events from other modules"""
        if event.get('type') == 'harmonic_context':
            self.current_harmony = event.get('chord', self.current_harmony)
            print(f"🎼 {self.name}: Responding to harmony {self.current_harmony}")
        
        elif event.get('type') == 'melody_activity':
            # Track melody module activity level
            self.current_melody_activity = event.get('activity', 0.0)
            print(f"🎵 {self.name}: Melody activity level: {self.current_melody_activity:.2f}")
        
        elif event.get('source') == 'Melody':
            # Any event from melody module increases activity sense
            self.current_melody_activity = min(1.0, self.current_melody_activity + 0.1)
        
        elif event.get('type') == 'density_change':
            self.density_factor = max(0.1, min(1.0, event.get('density', self.density_factor)))
            print(f"🎛️ {self.name}: Density updated to {self.density_factor:.2f}")
        
        elif event.get('type') == 'technique_change':
            technique = event.get('technique')
            if technique in self.techniques:
                self.current_technique = technique
                print(f"🎛️ {self.name}: Technique changed to {technique}")
