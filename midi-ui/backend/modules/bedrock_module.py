import asyncio
import random
import math
import mido
from modules.base_module import BaseModule

# Abstract/experimental harmonic systems
HARMONIC_SYSTEMS = {
    # Traditional but with extensions
    "quartal": [0, 5, 10, 15],  # Perfect 4ths stacked
    "quintal": [0, 7, 14, 21],  # Perfect 5ths stacked
    
    # Microtonal/spectral inspired
    "spectral": [0, 4, 7, 10, 14, 17, 21],  # Based on harmonic series
    "golden": [0, 8, 13, 21],  # Golden ratio intervals (approximated in 12-TET)
    
    # Symmetric/mechanical
    "diminished": [0, 3, 6, 9],  # Diminished chord cycles
    "augmented": [0, 4, 8],  # Augmented triad cycles
    "chromatic_cluster": [0, 1, 2, 3, 4],  # Dense clusters
    
    # Abstract systems
    "fibonacci": [0, 1, 1, 2, 3, 5, 8],  # Fibonacci sequence mod 12
    "prime": [0, 2, 3, 5, 7, 11],  # Prime numbers mod 12
    "pentatonic_wide": [0, 3, 7, 10, 14],  # Wide pentatonic intervals
}

class BedrockModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Core harmonic parameters
        self.base_frequency = 55  # A1 as foundation (55 Hz)
        self.current_root = 33    # A1 in MIDI (very low bass)
        self.harmonic_system = "quartal"
        self.system_intervals = HARMONIC_SYSTEMS[self.harmonic_system]
        
        # Evolution parameters
        self.drift_rate = 0.001   # How fast the root drifts
        self.system_change_rate = 0.1  # Probability of changing harmonic system
        self.root_drift = 0.0     # Accumulated drift amount
        
        # Timing and rhythm
        self.base_interval = 12.0  # Even slower - very long intervals
        self.breath_phase = 0.0
        self.breath_rate = 0.01   # Extremely slow breathing
        self.beat_count = 0
        
        # Harmonic complexity
        self.chord_density = 1    # Start with single notes, can build to chords
        self.max_density = 3      # Maximum simultaneous notes
        
        # Long-term structure - time-based instead of beat-based
        self.last_system_change = 0  # Track time since last system change
        self.system_change_interval = 60.0  # Change system every 60 seconds
        self.last_evolution = 0  # Track time since last parameter evolution
        self.evolution_interval = 20.0  # Evolve every 20 seconds
        self.current_chord_notes = []
        
        # Evolution state
        self.evolution_phase = 0.0
        self.harmonic_tension = 0.0  # 0-1, affects interval choices
        
        print(f"{self.name} initialized as harmonic foundation")
        print(f"Starting system: {self.harmonic_system}")
        print(f"Root frequency: {self.base_frequency} Hz (MIDI note {self.current_root})")

    def calculate_current_root(self):
        """Calculate the current root note with slow drift"""
        
        # Long-term harmonic drift (very slow)
        self.root_drift += random.uniform(-self.drift_rate, self.drift_rate)
        
        # Breathing modulation (ultra-slow)
        breath_modulation = 0.5 * math.sin(self.breath_phase)
        self.breath_phase += 0.001  # Very slow breath cycle
        
        # Calculate final root (keep in bass register)
        drifted_root = self.current_root + self.root_drift + breath_modulation
        
        # Constrain to bass register (24-48 = C1 to C3)
        final_root = max(24, min(48, int(drifted_root)))
        
        return final_root

    def select_harmonic_system(self, current_time):
        """Choose harmonic system based on evolution and tension"""
        
        # Change systems based on time, not beats
        if current_time - self.last_system_change >= self.system_change_interval:
            if random.random() < self.system_change_rate:
                old_system = self.harmonic_system
                
                # Choose new system based on current tension level
                if self.harmonic_tension < 0.3:
                    # Low tension: consonant systems
                    candidates = ["quartal", "quintal", "pentatonic_wide"]
                elif self.harmonic_tension < 0.7:
                    # Medium tension: modal/symmetric systems
                    candidates = ["spectral", "golden", "fibonacci"]
                else:
                    # High tension: dissonant/clustered systems
                    candidates = ["diminished", "chromatic_cluster", "prime"]
                
                self.harmonic_system = random.choice(candidates)
                self.system_intervals = HARMONIC_SYSTEMS[self.harmonic_system]
                self.last_system_change = current_time
                
                print(f"🔄 {self.name}: {old_system} → {self.harmonic_system} (tension: {self.harmonic_tension:.2f})")
                
                # Broadcast system change to other modules
                if self.event_bus:
                    asyncio.create_task(self.event_bus.publish({
                        "type": "harmonic_system_change",
                        "system": self.harmonic_system,
                        "intervals": self.system_intervals,
                        "root": self.current_root,
                        "tension": self.harmonic_tension
                    }))

    def generate_chord_notes(self, root_note):
        """Generate chord notes based on current harmonic system"""
        
        # Start with root
        chord_notes = [root_note]
        
        # Add intervals based on current density and system
        available_intervals = self.system_intervals[1:]  # Skip unison
        
        # Add notes based on current chord density
        for i in range(min(self.chord_density - 1, len(available_intervals))):
            interval = available_intervals[i % len(available_intervals)]
            chord_note = root_note + interval
            
            # Keep in reasonable bass range
            if chord_note <= 72:  # Don't go above C5
                chord_notes.append(chord_note)
        
        return chord_notes

    def evolve_parameters(self, current_time):
        """Slowly evolve harmonic parameters"""
        
        # Only evolve if enough time has passed
        if current_time - self.last_evolution < self.evolution_interval:
            return
            
        self.last_evolution = current_time
        
        # Evolve harmonic tension over long cycles
        tension_rate = 0.02  # More significant changes since they're less frequent
        self.harmonic_tension += random.uniform(-tension_rate, tension_rate)
        self.harmonic_tension = max(0.0, min(1.0, self.harmonic_tension))
        
        # Evolve chord density based on tension
        target_density = 1 + int(self.harmonic_tension * self.max_density)
        if self.chord_density != target_density:
            # Gradual density changes
            if self.chord_density < target_density:
                self.chord_density = min(self.chord_density + 1, self.max_density)
            else:
                self.chord_density = max(self.chord_density - 1, 1)
            
            print(f"🎼 {self.name}: Chord density → {self.chord_density}")
        
        # Evolve timing slightly
        timing_variation = random.uniform(-0.5, 0.5)  # Bigger timing changes
        self.base_interval = max(8.0, min(20.0, self.base_interval + timing_variation))
        
        print(f"🌊 {self.name}: Tension={self.harmonic_tension:.2f}, Interval={self.base_interval:.1f}s")

    async def broadcast_harmonic_state(self):
        """Broadcast current harmonic state to other modules"""
        
        if self.event_bus:
            await self.event_bus.publish({
                "type": "harmonic_update",
                "root": self.current_root,
                "system": self.harmonic_system,
                "intervals": self.system_intervals,
                "chord_notes": self.current_chord_notes,
                "tension": self.harmonic_tension,
                "density": self.chord_density
            })

    async def start(self):
        self.running = True
        import time
        start_time = time.time()
        print(f"{self.name} started - providing sparse harmonic foundation")
        
        while self.running:
            current_time = time.time() - start_time
            
            # Calculate completely irregular timing (8-20 second intervals)
            base_variation = random.uniform(0.8, 1.5)  # Wider variation
            interval = self.base_interval * base_variation
            
            print(f"🕐 {self.name}: Next harmony in {interval:.1f} seconds (total time: {current_time:.1f}s)")
            
            # Much higher chance to skip for true sparseness
            if random.random() < 0.5:  # 50% chance to skip
                print(f"⏩ {self.name}: Skipping this harmony")
                await asyncio.sleep(interval * 0.6)  # Wait but less time
                continue
            
            # Update harmonic parameters (time-based)
            self.current_root = self.calculate_current_root()
            self.select_harmonic_system(current_time)
            self.evolve_parameters(current_time)
            
            # Generate current chord
            self.current_chord_notes = self.generate_chord_notes(self.current_root)
            
            print(f"🎵 {self.name}: Playing {len(self.current_chord_notes)} notes: {self.current_chord_notes}")
            
            # Play the harmonic foundation
            for note in self.current_chord_notes:
                velocity = random.randint(50, 80)  # Quieter, more subtle
                self.outport.send(mido.Message(
                    'note_on', 
                    note=note, 
                    velocity=velocity, 
                    channel=self.channel
                ))
            
            # Broadcast harmonic state to other modules
            await self.broadcast_harmonic_state()
            
            # Hold the harmony for most of the interval (very long sustains)
            hold_time = interval * 0.85  # Long pad-like sustains
            await asyncio.sleep(hold_time)
            
            # Release notes
            for note in self.current_chord_notes:
                self.outport.send(mido.Message(
                    'note_off', 
                    note=note, 
                    velocity=0, 
                    channel=self.channel
                ))
            
            # Brief silence between harmonies
            silence_time = interval * 0.15
            await asyncio.sleep(silence_time)

    def stop(self):
        self.running = False
        # Send all notes off
        for note in self.current_chord_notes:
            self.outport.send(mido.Message(
                'note_off', 
                note=note, 
                velocity=0, 
                channel=self.channel
            ))
        print(f"{self.name} stopped")

    async def handle_event(self, event):
        """Handle events from other modules"""
        
        if event.get("type") == "pulse_intensity":
            # Adjust harmonic tension based on rhythmic intensity
            intensity = event.get("intensity", 0.5)
            self.harmonic_tension = 0.7 * self.harmonic_tension + 0.3 * intensity
            
        elif event.get("type") == "tempo_change":
            # Adjust foundation timing based on global tempo
            bpm = event.get("bpm", 120)
            # Foundation should be slow regardless, but scale slightly
            self.base_interval = max(2.0, min(8.0, 60.0 / (bpm * 0.25)))  # Whole notes or slower
