import asyncio
import random
import math
import mido
from modules.base_module import BaseModule

# Cluster types for different textural effects
CLUSTER_TYPES = {
    "chromatic": {"spread": 12, "density": 0.9, "voice_count": 16},      # Dense chromatic clusters
    "diatonic": {"spread": 14, "density": 0.7, "voice_count": 12},       # Diatonic clusters  
    "pentatonic": {"spread": 10, "density": 0.6, "voice_count": 10},     # Pentatonic clusters
    "spectral": {"spread": 24, "density": 0.5, "voice_count": 8},        # Overtone-based
    "quartal": {"spread": 20, "density": 0.4, "voice_count": 6},         # Stacked 4ths
}

class CloudModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        print(f"{self.name} assigned to MIDI channel {self.channel + 1}")
        
        # Core cluster parameters
        self.cluster_center = 60      # Central pitch of cluster
        self.cluster_type = "chromatic"
        self.cluster_config = CLUSTER_TYPES[self.cluster_type]
        
        # Active voices (continuously sounding)
        self.active_voices = {}       # note -> {"velocity": v, "start_time": t, "sustain_time": s}
        self.max_voices = 12          # Reduced maximum simultaneous voices
        self.target_voice_count = 6   # Much sparser target number of voices
        
        # Cluster evolution parameters
        self.morph_rate = 0.02        # Much slower voice changes
        self.drift_rate = 0.01        # Slower cluster center drift
        self.density_wave_phase = 0.0 # For density oscillations
        self.density_wave_rate = 0.005 # Slower density waves
        
        # Micropolyphonic parameters
        self.voice_independence = 0.15  # Less independent movement
        self.cluster_coherence = 0.85   # More coherent movement
        
        # Timing parameters (continuous, not rhythmic)
        self.evolution_cycle = 6.0     # Longer cycle time for changes
        self.breath_phase = 0.0
        self.breath_rate = 0.004       # Much slower breathing
        
        # Silence parameters
        self.silence_probability = 0.3  # 30% chance for cluster to go silent
        self.silence_duration = (10.0, 30.0)  # 10-30 second silences
        
        # Harmonic response (to Bedrock)
        self.harmonic_root = 60
        self.harmonic_tension = 0.3
        self.responding_to_harmony = True
        
        print(f"{self.name} initialized - Ligeti-style textural clusters")
        print(f"Starting cluster type: {self.cluster_type}")
        print(f"Target voices: {self.target_voice_count}")

    def calculate_cluster_notes(self):
        """Generate notes for current cluster based on type and parameters"""
        
        config = self.cluster_config
        spread = config["spread"]
        density = config["density"]
        voice_count = min(config["voice_count"], self.target_voice_count)
        
        # Adjust cluster center based on harmonic context
        harmonic_offset = (self.harmonic_root - 60) * 0.5  # Gentle attraction to harmonic root
        effective_center = int(self.cluster_center + harmonic_offset)
        
        cluster_notes = []
        
        if self.cluster_type == "chromatic":
            # Dense chromatic cluster
            for i in range(voice_count):
                offset = (i - voice_count // 2) * (spread / voice_count)
                note = int(effective_center + offset)
                cluster_notes.append(note)
                
        elif self.cluster_type == "diatonic":
            # Diatonic cluster (C major scale pattern)
            scale = [0, 2, 4, 5, 7, 9, 11]
            for i in range(voice_count):
                scale_degree = (i - voice_count // 2) % len(scale)
                octave_offset = (i - voice_count // 2) // len(scale)
                note = int(effective_center + scale[scale_degree] + octave_offset * 12)
                cluster_notes.append(note)
                
        elif self.cluster_type == "pentatonic":
            # Pentatonic cluster
            scale = [0, 2, 4, 7, 9]
            for i in range(voice_count):
                scale_degree = (i - voice_count // 2) % len(scale)
                octave_offset = (i - voice_count // 2) // len(scale)
                note = int(effective_center + scale[scale_degree] + octave_offset * 12)
                cluster_notes.append(note)
                
        elif self.cluster_type == "spectral":
            # Overtone series approximation
            overtones = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
            base_freq = 220 * (2 ** ((int(effective_center) - 69) / 12))  # A4 = 440Hz reference
            
            for i in range(min(voice_count, len(overtones))):
                overtone_freq = base_freq * overtones[i]
                note = int(69 + 12 * math.log2(overtone_freq / 440))
                if 21 <= note <= 108:  # Piano range
                    cluster_notes.append(note)
                    
        elif self.cluster_type == "quartal":
            # Stacked perfect 4ths
            for i in range(voice_count):
                note = int(effective_center + (i - voice_count // 2) * 5)  # Perfect 4ths = 5 semitones
                cluster_notes.append(note)
        
        # Keep notes within reasonable range
        cluster_notes = [n for n in cluster_notes if 21 <= n <= 108]
        
        return cluster_notes

    def evolve_cluster_center(self):
        """Slowly drift the cluster center"""
        
        # Random walk
        drift = random.uniform(-self.drift_rate, self.drift_rate)
        
        # Attraction to harmonic root
        harmonic_attraction = (self.harmonic_root - self.cluster_center) * 0.002
        
        # Breathing modulation
        breath_modulation = 0.1 * math.sin(self.breath_phase)
        self.breath_phase += self.breath_rate
        
        self.cluster_center += drift + harmonic_attraction + breath_modulation
        
        # Keep within reasonable bounds and ensure integer
        self.cluster_center = int(max(36, min(84, self.cluster_center)))

    def calculate_target_density(self):
        """Calculate target number of voices based on density wave and tension"""
        
        # Density wave (slow oscillation)
        density_wave = 0.5 + 0.5 * math.sin(self.density_wave_phase)
        self.density_wave_phase += self.density_wave_rate
        
        # Tension affects density
        tension_factor = 0.7 + (self.harmonic_tension * 0.6)
        
        # Calculate target
        base_density = self.cluster_config["voice_count"]
        self.target_voice_count = int(base_density * density_wave * tension_factor)
        self.target_voice_count = max(3, min(self.max_voices, self.target_voice_count))

    def select_cluster_type(self):
        """Choose cluster type based on harmonic context"""
        
        # Map harmonic systems to cluster types
        system_cluster_map = {
            "quartal": "quartal",
            "quintal": "quartal", 
            "spectral": "spectral",
            "golden": "diatonic",
            "diminished": "chromatic",
            "augmented": "chromatic",
            "chromatic_cluster": "chromatic",
            "fibonacci": "pentatonic",
            "prime": "chromatic",
            "pentatonic_wide": "pentatonic"
        }
        
        # Get harmonic system from context (if available)
        if hasattr(self, 'current_harmonic_system'):
            new_type = system_cluster_map.get(self.current_harmonic_system, "chromatic")
        else:
            # Default evolution based on tension
            if self.harmonic_tension < 0.3:
                new_type = random.choice(["diatonic", "pentatonic", "spectral"])
            elif self.harmonic_tension < 0.7:
                new_type = random.choice(["chromatic", "quartal", "spectral"])
            else:
                new_type = "chromatic"  # High tension = dense clusters
        
        if new_type != self.cluster_type:
            self.cluster_type = new_type
            self.cluster_config = CLUSTER_TYPES[self.cluster_type]
            print(f"☁️ {self.name}: Evolved to {self.cluster_type} cluster")

    async def update_voices(self):
        """Add, remove, and modify active voices"""
        
        # Get target cluster notes
        target_notes = self.calculate_cluster_notes()
        current_notes = set(self.active_voices.keys())
        target_notes_set = set(target_notes)
        
        # Remove voices that are no longer needed
        voices_to_remove = current_notes - target_notes_set
        for note in voices_to_remove:
            if random.random() < self.morph_rate * 2:  # More likely to remove
                await self.release_voice(note)
        
        # Add new voices
        voices_to_add = target_notes_set - current_notes
        for note in voices_to_add:
            if len(self.active_voices) < self.max_voices and random.random() < self.morph_rate:
                await self.start_voice(note)
        
        # Modify existing voices (micropolyphonic movement)
        for note in list(self.active_voices.keys()):
            if random.random() < self.voice_independence:
                # Independent voice movement
                new_note = note + random.choice([-1, 0, 1])  # Semitone steps
                if new_note != note and 21 <= new_note <= 108:
                    await self.move_voice(note, new_note)

    async def start_voice(self, note):
        """Start a new voice in the cluster"""
        
        # Calculate velocity based on cluster density and note position
        base_velocity = 35 + random.randint(-5, 5)  # Soft, pad-like
        
        # Voices near cluster center are slightly louder
        distance_from_center = abs(note - self.cluster_center)
        center_boost = max(0, 10 - distance_from_center)
        
        velocity = min(80, base_velocity + center_boost)
        
        # Very long sustain times
        sustain_time = random.uniform(15.0, 45.0)  # 15-45 seconds
        
        # Start the voice
        self.outport.send(mido.Message(
            'note_on',
            note=note,
            velocity=velocity,
            channel=self.channel
        ))
        
        # Track the voice
        import time
        self.active_voices[note] = {
            "velocity": velocity,
            "start_time": time.time(),
            "sustain_time": sustain_time
        }
        
        print(f"☁️ {self.name}: Started voice {note} (vel {velocity}, sustain {sustain_time:.1f}s)")

    async def release_voice(self, note):
        """Release a voice from the cluster"""
        
        if note in self.active_voices:
            self.outport.send(mido.Message(
                'note_off',
                note=note,
                velocity=0,
                channel=self.channel
            ))
            
            del self.active_voices[note]
            print(f"☁️ {self.name}: Released voice {note}")

    async def move_voice(self, old_note, new_note):
        """Move a voice to a new pitch (micropolyphonic motion)"""
        
        if old_note in self.active_voices and new_note not in self.active_voices:
            voice_data = self.active_voices[old_note]
            
            # Release old note
            await self.release_voice(old_note)
            
            # Start new note with similar characteristics
            await asyncio.sleep(0.05)  # Brief gap for voice leading
            
            self.outport.send(mido.Message(
                'note_on',
                note=new_note,
                velocity=voice_data["velocity"],
                channel=self.channel
            ))
            
            # Update tracking
            import time
            self.active_voices[new_note] = {
                "velocity": voice_data["velocity"],
                "start_time": time.time(),
                "sustain_time": voice_data["sustain_time"]
            }
            
            print(f"☁️ {self.name}: Moved voice {old_note} → {new_note}")

    async def check_voice_lifetimes(self):
        """Release voices that have exceeded their sustain time"""
        
        import time
        current_time = time.time()
        
        voices_to_release = []
        for note, voice_data in self.active_voices.items():
            if current_time - voice_data["start_time"] >= voice_data["sustain_time"]:
                voices_to_release.append(note)
        
        for note in voices_to_release:
            await self.release_voice(note)

    async def start(self):
        self.running = True
        import time
        start_time = time.time()
        
        print(f"{self.name} started - generating Ligeti-style textural clouds")
        
        while self.running:
            current_time = time.time() - start_time
            
            # Check for silence periods
            if random.random() < self.silence_probability:
                # Release all current voices
                for note in list(self.active_voices.keys()):
                    await self.release_voice(note)
                
                silence_duration = random.uniform(self.silence_duration[0], self.silence_duration[1])
                print(f"✨ {self.name}: Silence for {silence_duration:.1f} seconds")
                await asyncio.sleep(silence_duration)
                continue
            
            # Evolve cluster parameters
            self.evolve_cluster_center()
            self.calculate_target_density()
            
            # Occasionally change cluster type
            if current_time % 60 < 1 and random.random() < 0.1:  # Every ~60 seconds
                self.select_cluster_type()
            
            # Update active voices
            await self.update_voices()
            
            # Check voice lifetimes
            await self.check_voice_lifetimes()
            
            # Wait for next evolution cycle
            cycle_variation = random.uniform(0.8, 1.2)
            wait_time = self.evolution_cycle * cycle_variation
            
            await asyncio.sleep(wait_time)

    def stop(self):
        self.running = False
        
        # Release all active voices
        for note in list(self.active_voices.keys()):
            self.outport.send(mido.Message(
                'note_off',
                note=note,
                velocity=0,
                channel=self.channel
            ))
        
        self.active_voices.clear()
        print(f"{self.name} stopped - all voices released")

    async def handle_event(self, event):
        """Handle events from other modules"""
        
        if event.get("type") == "harmonic_update":
            # Respond to harmonic context
            self.harmonic_root = event.get("root", 60)
            self.harmonic_tension = event.get("tension", 0.3)
            
        elif event.get("type") == "harmonic_system_change":
            # Adapt cluster type to harmonic system
            system = event.get("system", "chromatic")
            tension = event.get("tension", 0.3)
            
            self.current_harmonic_system = system
            self.harmonic_tension = tension
            
            print(f"☁️ {self.name}: Responding to harmonic system → {system}")
            self.select_cluster_type()
