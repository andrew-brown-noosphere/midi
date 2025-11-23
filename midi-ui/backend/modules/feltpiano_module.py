import asyncio
import random
import math
import mido
from modules.base_module import BaseModule

# Musical scales and modes for felt piano - favoring exotic/unfamiliar modes
PIANO_SCALES = {
    # Exotic church modes (less familiar)
    "phrygian": [0, 1, 3, 5, 7, 8, 10],          # Dark, Spanish flavor
    "locrian": [0, 1, 3, 5, 6, 8, 10],           # Most dissonant, unstable
    "lydian": [0, 2, 4, 6, 7, 9, 11],            # Dreamy, ethereal
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],        # Bluesy, rock-like
    
    # Exotic scales from world music
    "hungarian_minor": [0, 2, 3, 6, 7, 8, 11],   # Dark, Eastern European
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],    # Classical, dramatic
    "double_harmonic": [0, 1, 4, 5, 7, 8, 11],   # Arabic/Byzantine flavor
    "neapolitan_minor": [0, 1, 3, 5, 7, 8, 11],  # Romantic era, exotic
    
    # Synthetic/modern modes
    "altered_scale": [0, 1, 3, 4, 6, 8, 10],      # Jazz fusion, very dissonant
    "whole_tone": [0, 2, 4, 6, 8, 10],           # Debussy, impressionist
    "diminished_octatonic": [0, 1, 3, 4, 6, 7, 9, 10],  # Symmetrical, Stravinsky
    "prometheus_scale": [0, 2, 4, 6, 9, 10],      # Scriabin's mystic chord
    
    # Microtonal-inspired (approximated in 12-TET)
    "quarter_tone_approx": [0, 1, 2, 4, 5, 6, 8, 9, 10],  # Dense chromatic
    "11_limit_just": [0, 2, 4, 5, 7, 9, 10, 11], # Just intonation approximation
    
    # Very sparse, open scales
    "tritone_scale": [0, 6],                      # Just tritones
    "perfect_fourths": [0, 5, 10],                # Stacked 4ths
    "augmented_triad": [0, 4, 8],                 # Augmented symmetry
}

class FeltpianoModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Don't force channel - use whatever the orchestrator assigns
        # The orchestrator should assign this to the correct channel
        print(f"{self.name} assigned to MIDI channel {self.channel + 1}")
        
        # Musical parameters
        self.root_note = 60      # Middle C starting point
        self.current_scale = "phrygian"  # Start with exotic Phrygian
        self.scale_notes = PIANO_SCALES[self.current_scale]
        self.octave_range = [3, 4, 5, 6]  # Wider range for exotic modes
        
        # Phrase and melody parameters
        self.phrase_length = random.randint(3, 7)  # Notes per phrase
        self.current_phrase_position = 0
        self.phrase_direction = 1  # 1 for ascending, -1 for descending
        self.last_note = None
        self.phrase_center = 60  # Melodic center of current phrase
        
        # Chord parameters
        self.chord_probability = 0.4      # 40% chance to play chords instead of single notes
        self.chord_density = 2             # Number of notes in chord (2-4)
        self.chord_spread = 12             # Maximum spread of chord in semitones
        self.chord_inversion = 0           # Current chord inversion
        self.voice_leading_preference = 0.7 # Preference for smooth voice leading
        
        # Timing parameters
        self.base_interval = 4.0     # Much longer base note spacing (4 seconds)
        self.phrase_gap = 15.0       # Much longer gaps between phrases (15+ seconds)
        self.timing_chaos = 0.3      # Rhythmic variation
        self.breath_phase = 0.0
        self.breath_rate = 0.015     # Slower breathing
        
        # Silence and space parameters
        self.rest_probability = 0.4  # 40% chance to rest instead of playing
        self.long_rest_probability = 0.15  # 15% chance for very long rests
        self.long_rest_duration = (20.0, 45.0)  # 20-45 second long rests
        
        # Expression parameters
        self.base_velocity = 45      # Soft, felt piano touch
        self.velocity_variation = 15 # Subtle dynamics
        self.sustain_factor = 0.7    # How long notes ring
        
        # Harmonic awareness (responds to Bedrock)
        self.harmonic_root = 60
        self.harmonic_system = "quartal"
        self.harmonic_tension = 0.3
        self.scale_adaptation_rate = 0.1
        
        # Long-term evolution
        self.last_scale_change = 0
        self.scale_change_interval = 45.0  # Change scale every 45 seconds
        self.note_count = 0
        
        print(f"{self.name} initialized on MIDI channel {self.channel + 1}")
        print(f"Starting scale: {self.current_scale}")
        print(f"Octave range: {self.octave_range}")

    def update_scale_from_harmony(self):
        """Adapt piano scale based on current harmonic context - favoring exotic modes"""
        
        # Categorize scales by character and exoticism
        scale_categories = {
            "dark_exotic": ["phrygian", "locrian", "hungarian_minor", "neapolitan_minor", "double_harmonic"],
            "ethereal_exotic": ["lydian", "whole_tone", "prometheus_scale", "altered_scale"],
            "dramatic_exotic": ["harmonic_minor", "diminished_octatonic", "quarter_tone_approx"],
            "sparse_abstract": ["tritone_scale", "perfect_fourths", "augmented_triad", "11_limit_just"],
            "modal_interesting": ["mixolydian", "phrygian", "locrian"]
        }
        
        # Map harmonic systems to preferred exotic scale categories
        system_scale_preferences = {
            "quartal": ["sparse_abstract", "ethereal_exotic"],
            "quintal": ["dark_exotic", "modal_interesting"], 
            "spectral": ["ethereal_exotic", "dramatic_exotic"],
            "golden": ["ethereal_exotic", "sparse_abstract"],
            "diminished": ["dramatic_exotic", "dark_exotic"],
            "augmented": ["sparse_abstract", "ethereal_exotic"],
            "chromatic_cluster": ["dramatic_exotic", "quarter_tone_approx"],
            "fibonacci": ["sparse_abstract", "ethereal_exotic"],
            "prime": ["dramatic_exotic", "dark_exotic"],
            "pentatonic_wide": ["sparse_abstract", "modal_interesting"]
        }
        
        # Get preferred categories for current harmonic system
        preferred_categories = system_scale_preferences.get(self.harmonic_system, ["dark_exotic"])
        
        # Adjust category preference based on tension
        if self.harmonic_tension < 0.3:
            # Low tension: favor ethereal and sparse modes
            category_weights = {"ethereal_exotic": 0.4, "sparse_abstract": 0.3, "modal_interesting": 0.2, "dark_exotic": 0.1}
        elif self.harmonic_tension < 0.7:
            # Medium tension: favor dramatic and dark modes
            category_weights = {"dark_exotic": 0.3, "dramatic_exotic": 0.3, "ethereal_exotic": 0.2, "sparse_abstract": 0.2}
        else:
            # High tension: favor the most exotic and dissonant
            category_weights = {"dramatic_exotic": 0.4, "dark_exotic": 0.3, "sparse_abstract": 0.2, "ethereal_exotic": 0.1}
        
        # Choose category based on weights and preferences
        available_scales = []
        for category in preferred_categories:
            if category in scale_categories:
                available_scales.extend(scale_categories[category])
        
        # If no scales from preferred categories, use all exotic scales
        if not available_scales:
            available_scales = [scale for scales in scale_categories.values() for scale in scales]
        
        # Remove duplicates while preserving order
        available_scales = list(dict.fromkeys(available_scales))
        
        # Heavily bias towards the most exotic scales
        exotic_bias = ["locrian", "double_harmonic", "altered_scale", "diminished_octatonic", 
                      "tritone_scale", "hungarian_minor", "prometheus_scale", "quarter_tone_approx"]
        
        # Increase probability of exotic scales
        weighted_scales = []
        for scale in available_scales:
            if scale in exotic_bias:
                weighted_scales.extend([scale] * 3)  # 3x weight for most exotic
            else:
                weighted_scales.append(scale)
        
        new_scale = random.choice(weighted_scales)
            
        if new_scale != self.current_scale:
            self.current_scale = new_scale
            self.scale_notes = PIANO_SCALES[self.current_scale]
            print(f"🎹 {self.name}: Scale adapted to {self.current_scale} (tension: {self.harmonic_tension:.2f})")
            
            # Broadcast scale change to other modules (especially cello)
            if hasattr(self, 'event_bus') and self.event_bus:
                asyncio.create_task(self.event_bus.publish({
                    "type": "piano_scale_change",
                    "scale": self.current_scale,
                    "root": self.harmonic_root,
                    "tension": self.harmonic_tension
                }))

    def generate_phrase_center(self):
        """Generate a new melodic center for the next phrase"""
        
        # Base the phrase center on the harmonic root
        harmonic_offset = self.harmonic_root - 60  # Offset from middle C
        
        # Choose octave based on harmonic tension
        if self.harmonic_tension < 0.4:
            # Low tension: middle register
            target_octave = random.choice([4, 5])
        elif self.harmonic_tension < 0.7:
            # Medium tension: wider range
            target_octave = random.choice([4, 5, 6])
        else:
            # High tension: full range including lower register
            target_octave = random.choice([3, 4, 5, 6])
        
        # Calculate phrase center
        base_note = (target_octave * 12) + (harmonic_offset % 12)
        
        # Add some variation within the octave
        scale_offset = random.choice(self.scale_notes)
        self.phrase_center = base_note + scale_offset
        
        # Keep within reasonable piano range
        self.phrase_center = max(36, min(84, self.phrase_center))  # C2 to C6

    def generate_next_note(self):
        """Generate the next note in the current phrase"""
        
        if self.last_note is None:
            # First note of phrase - start at phrase center
            note = self.phrase_center
        else:
            # Continue the phrase with stepwise motion
            scale_steps = [-2, -1, 0, 1, 2]  # Step sizes in scale degrees
            
            # Bias towards phrase direction
            if self.phrase_direction == 1:  # Ascending
                scale_steps = [0, 1, 2, 3]  # Favor upward motion
            else:  # Descending
                scale_steps = [-3, -2, -1, 0]  # Favor downward motion
            
            # Choose step size
            step = random.choice(scale_steps)
            
            # Find current position in scale
            scale_position = 0
            last_note_in_scale = (self.last_note - self.phrase_center) % 12
            
            for i, interval in enumerate(self.scale_notes):
                if interval == last_note_in_scale:
                    scale_position = i
                    break
            
            # Calculate new position
            new_position = (scale_position + step) % len(self.scale_notes)
            scale_interval = self.scale_notes[new_position]
            
            # Calculate note with octave consideration
            octave_adjust = 0
            if step > 2:
                octave_adjust = 12  # Jump up an octave sometimes
            elif step < -2:
                octave_adjust = -12  # Jump down an octave sometimes
                
            note = self.phrase_center + scale_interval + octave_adjust
        
        # Keep within piano range
        note = max(21, min(108, note))  # A0 to C8
        
        # Occasionally change phrase direction
        if random.random() < 0.3:
            self.phrase_direction *= -1
            
        return int(note)

    def generate_chord_from_scale(self, root_note):
        """Generate a chord based on current exotic scale"""
        
        # Determine if we should play a chord
        if random.random() > self.chord_probability:
            return [root_note]  # Single note
        
        # Start with root note
        chord_notes = [root_note]
        
        # Get available scale intervals from root
        available_intervals = []
        for interval in self.scale_notes[1:]:  # Skip unison
            chord_note = root_note + interval
            if 21 <= chord_note <= 108:  # Piano range
                available_intervals.append(interval)
        
        # Add chord tones based on current density
        target_density = min(self.chord_density, len(available_intervals) + 1)
        
        # Different chord-building strategies for different exotic scales
        if self.current_scale in ["phrygian", "locrian", "hungarian_minor"]:
            # Dark scales: use close intervals, minor-flavored chords
            preferred_intervals = [i for i in available_intervals if i in [3, 5, 7, 8, 10]]  # Minor 3rd, 4th, 5th, minor 6th, minor 7th
        elif self.current_scale in ["lydian", "whole_tone", "prometheus_scale"]:
            # Ethereal scales: use augmented and lydian intervals
            preferred_intervals = [i for i in available_intervals if i in [4, 6, 7, 9, 11]]  # Major 3rd, tritone, 5th, 6th, maj7
        elif self.current_scale in ["altered_scale", "diminished_octatonic"]:
            # Dissonant scales: use cluster-like intervals
            preferred_intervals = [i for i in available_intervals if i in [1, 3, 4, 6, 8, 10]]  # Minor 2nd, minor 3rd, etc.
        else:
            # Default: use consonant intervals
            preferred_intervals = [i for i in available_intervals if i in [3, 4, 7, 9]]  # 3rds, 5ths, 6ths
        
        # If no preferred intervals, use any available
        if not preferred_intervals:
            preferred_intervals = available_intervals
        
        # Build chord with voice leading consideration
        for i in range(target_density - 1):
            if preferred_intervals:
                # Choose interval based on voice leading if we have a previous chord
                if hasattr(self, 'last_chord_notes') and self.last_chord_notes and self.voice_leading_preference > random.random():
                    # Prefer intervals that create smooth voice leading
                    interval = self.choose_smooth_voice_leading_interval(root_note, preferred_intervals)
                else:
                    # Random choice from preferred intervals
                    interval = random.choice(preferred_intervals)
                
                chord_note = root_note + interval
                if chord_note not in chord_notes and 21 <= chord_note <= 108:
                    chord_notes.append(chord_note)
                    preferred_intervals.remove(interval)  # Don't repeat intervals
        
        # Sort chord notes for cleaner voicing
        chord_notes.sort()
        
        # Apply inversion occasionally
        if len(chord_notes) > 2 and random.random() < 0.3:
            inversion = random.randint(0, min(2, len(chord_notes) - 1))
            for _ in range(inversion):
                # Move lowest note up an octave
                lowest = chord_notes.pop(0)
                chord_notes.append(lowest + 12)
        
        # Store for voice leading
        self.last_chord_notes = chord_notes.copy()
        
        return chord_notes
    
    def choose_smooth_voice_leading_interval(self, root_note, available_intervals):
        """Choose interval that creates smoothest voice leading from last chord"""
        
        if not hasattr(self, 'last_chord_notes') or not self.last_chord_notes:
            return random.choice(available_intervals)
        
        # Calculate which interval creates smallest total voice leading motion
        best_interval = available_intervals[0]
        smallest_motion = float('inf')
        
        for interval in available_intervals:
            candidate_note = root_note + interval
            # Find smallest distance to any note in last chord
            min_distance = min(abs(candidate_note - last_note) for last_note in self.last_chord_notes)
            
            if min_distance < smallest_motion:
                smallest_motion = min_distance
                best_interval = interval
        
        return best_interval

    def calculate_note_timing(self):
        """Calculate timing for the next note"""
        
        # Base timing with breathing and chaos
        breath_mod = 1.0 + (self.breath_rate * math.sin(self.breath_phase))
        self.breath_phase += 0.01
        
        chaos_mod = random.uniform(1.0 - self.timing_chaos, 1.0 + self.timing_chaos)
        
        # Adjust timing based on harmonic tension
        tension_mod = 0.7 + (self.harmonic_tension * 0.6)  # Faster with more tension
        
        interval = self.base_interval * breath_mod * chaos_mod * tension_mod
        
        return max(0.5, min(6.0, interval))

    def calculate_velocity(self):
        """Calculate velocity for felt piano expression"""
        
        # Base felt piano velocity
        base_vel = self.base_velocity
        
        # Add musical phrasing - slightly louder towards phrase center
        phrase_progress = self.current_phrase_position / max(1, self.phrase_length)
        phrase_curve = 1.0 + 0.3 * math.sin(phrase_progress * math.pi)
        
        # Add breathing expression
        breath_expression = 1.0 + 0.2 * math.sin(self.breath_phase * 0.7)
        
        # Random variation
        variation = random.uniform(-self.velocity_variation, self.velocity_variation)
        
        # Tension affects dynamics slightly
        tension_dynamics = 1.0 + (self.harmonic_tension * 0.3)
        
        final_velocity = int(base_vel * phrase_curve * breath_expression * tension_dynamics + variation)
        
        return max(1, min(127, final_velocity))

    async def start(self):
        self.running = True
        import time
        start_time = time.time()
        print(f"{self.name} started - sparse felt piano melodies")
        
        while self.running:
            current_time = time.time() - start_time
            
            # Check for long rest periods
            if random.random() < self.long_rest_probability:
                rest_duration = random.uniform(self.long_rest_duration[0], self.long_rest_duration[1])
                print(f"🔇 {self.name}: Long rest for {rest_duration:.1f} seconds")
                await asyncio.sleep(rest_duration)
                continue
            
            # Check for regular rest
            if random.random() < self.rest_probability:
                rest_duration = random.uniform(8.0, 20.0)
                print(f"🔇 {self.name}: Rest for {rest_duration:.1f} seconds")
                await asyncio.sleep(rest_duration)
                continue
            
            # Start new phrase
            if self.current_phrase_position == 0:
                self.phrase_length = random.randint(3, 8)
                self.generate_phrase_center()
                self.update_scale_from_harmony()
                
                print(f"🎼 {self.name}: New phrase ({self.phrase_length} notes) in {self.current_scale}")
                
                # Longer gap before starting new phrase
                if self.note_count > 0:  # Not the first phrase
                    gap_variation = random.uniform(0.7, 1.4)
                    gap_time = self.phrase_gap * gap_variation
                    print(f"🔇 {self.name}: Phrase gap for {gap_time:.1f} seconds")
                    await asyncio.sleep(gap_time)
            
            # Generate and play note/chord
            root_note = self.generate_next_note()
            chord_notes = self.generate_chord_from_scale(root_note)
            velocity = self.calculate_velocity()
            timing = self.calculate_note_timing()
            
            if len(chord_notes) == 1:
                print(f"🎹 {self.name}: Note {chord_notes[0]} (vel {velocity}) - phrase {self.current_phrase_position+1}/{self.phrase_length}")
            else:
                print(f"🎹 {self.name}: Chord {chord_notes} (vel {velocity}) - phrase {self.current_phrase_position+1}/{self.phrase_length}")
            
            # Play all notes in the chord
            for note in chord_notes:
                self.outport.send(mido.Message(
                    'note_on',
                    note=note,
                    velocity=velocity,
                    channel=self.channel
                ))
            
            # Broadcast piano note/chord to other modules (especially cello)
            if self.event_bus:
                await self.event_bus.publish({
                    "type": "piano_note",
                    "note": chord_notes[0],  # Root note for other modules
                    "chord_notes": chord_notes,  # Full chord
                    "velocity": velocity,
                    "scale": self.current_scale,
                    "root": self.harmonic_root
                })
            
            # Hold note/chord
            sustain_time = timing * self.sustain_factor
            await asyncio.sleep(sustain_time)
            
            # Release all notes in the chord
            for note in chord_notes:
                self.outport.send(mido.Message(
                    'note_off',
                    note=note,
                    velocity=0,
                    channel=self.channel
                ))
            
            # Wait remaining time
            remaining_time = timing * (1.0 - self.sustain_factor)
            await asyncio.sleep(remaining_time)
            
            # Update phrase state
            self.last_note = chord_notes[0]  # Use root note for melodic continuity
            self.current_phrase_position += 1
            self.note_count += 1
            
            # End of phrase?
            if self.current_phrase_position >= self.phrase_length:
                self.current_phrase_position = 0
                self.last_note = None
                
            # Occasionally evolve parameters
            if self.note_count % 12 == 0:  # Every 12 notes
                self.evolve_parameters(current_time)

    def evolve_parameters(self, current_time):
        """Slowly evolve piano parameters"""
        
        # Evolve timing parameters
        timing_drift = random.uniform(-0.1, 0.1)
        self.base_interval = max(1.0, min(4.0, self.base_interval + timing_drift))
        
        # Evolve expression
        velocity_drift = random.uniform(-2, 2)
        self.base_velocity = max(30, min(70, self.base_velocity + velocity_drift))
        
        # Evolve chaos
        chaos_drift = random.uniform(-0.02, 0.02)
        self.timing_chaos = max(0.1, min(0.5, self.timing_chaos + chaos_drift))
        
        # Evolve chord parameters
        chord_prob_drift = random.uniform(-0.05, 0.05)
        self.chord_probability = max(0.1, min(0.8, self.chord_probability + chord_prob_drift))
        
        # Evolve chord density based on harmonic tension
        if self.harmonic_tension > 0.6:
            target_density = 3  # More complex chords with high tension
        elif self.harmonic_tension > 0.3:
            target_density = 2  # Simple intervals
        else:
            target_density = 2  # Mostly single notes and simple intervals
            
        if self.chord_density != target_density:
            self.chord_density = target_density
            print(f"🎹 {self.name}: Chord density → {self.chord_density}")
        
        print(f"🌊 {self.name}: Evolved - interval={self.base_interval:.1f}s, velocity={self.base_velocity}, chord_prob={self.chord_probability:.2f}")

    def stop(self):
        self.running = False
        # Send all notes off on the assigned channel
        for note in range(21, 109):
            self.outport.send(mido.Message(
                'note_off',
                note=note,
                velocity=0,
                channel=self.channel
            ))
        print(f"{self.name} stopped")

    async def handle_event(self, event):
        """Handle events from other modules"""
        
        if event.get("type") == "harmonic_update":
            # Respond to Bedrock's harmonic state
            self.harmonic_root = event.get("root", 60)
            self.harmonic_system = event.get("system", "quartal")
            self.harmonic_tension = event.get("tension", 0.3)
            
            # Gradually adapt to harmonic changes
            if random.random() < self.scale_adaptation_rate:
                self.update_scale_from_harmony()
                
        elif event.get("type") == "harmonic_system_change":
            # React to major harmonic shifts
            new_system = event.get("system", "quartal")
            tension = event.get("tension", 0.3)
            
            print(f"🎼 {self.name}: Responding to harmonic shift → {new_system}")
            
            # Force scale update on system changes
            self.harmonic_system = new_system
            self.harmonic_tension = tension
            self.update_scale_from_harmony()
            
            # Start new phrase on major harmonic changes
            if self.current_phrase_position > 1:
                self.current_phrase_position = 0  # End current phrase
                self.last_note = None
                
        elif event.get("type") == "tempo_change":
            bpm = event.get("bpm", 120)
            # Adjust piano timing to complement tempo changes
            tempo_factor = 120.0 / bpm  # Slower BPM = longer intervals
            self.base_interval = max(1.0, min(5.0, 2.0 * tempo_factor))
            print(f"{self.name} adjusted to tempo: {bpm} BPM")
