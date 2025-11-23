import asyncio
import random
import math
import mido
from modules.base_module import BaseModule

# Counterpoint intervals - consonant and dissonant relationships
COUNTERPOINT_INTERVALS = {
    # Perfect consonances
    "unison": 0,
    "octave": 12,
    "perfect_fifth": 7,
    "perfect_fourth": 5,
    
    # Imperfect consonances  
    "major_third": 4,
    "minor_third": 3,
    "major_sixth": 9,
    "minor_sixth": 8,
    
    # Mild dissonances (passing tones)
    "major_second": 2,
    "minor_seventh": 10,
    "major_seventh": 11,
    
    # Strong dissonances (tension)
    "minor_second": 1,
    "tritone": 6,
}

# Species counterpoint rules for different counterpoint types
COUNTERPOINT_SPECIES = {
    "first_species": {  # Note against note
        "preferred_intervals": ["perfect_fifth", "major_third", "minor_third", "octave"],
        "allowed_intervals": ["perfect_fourth", "major_sixth", "minor_sixth"],
        "avoid_intervals": ["minor_second", "major_seventh"],
        "cadence_intervals": ["octave", "perfect_fifth"],
        "timing_ratio": 1.0,  # Same timing as piano
    },
    
    "second_species": {  # Two notes against one
        "preferred_intervals": ["perfect_fifth", "major_third", "minor_third"],
        "allowed_intervals": ["major_second", "perfect_fourth", "major_sixth", "minor_sixth"],
        "passing_tones": ["minor_second", "major_second"],  # Can use as passing tones
        "timing_ratio": 0.5,  # Twice as fast as piano
    },
    
    "florid": {  # Free counterpoint with ornaments
        "preferred_intervals": ["perfect_fifth", "major_third", "minor_third"],
        "allowed_intervals": ["major_second", "perfect_fourth", "major_sixth", "minor_sixth", "minor_seventh"],
        "ornament_intervals": ["minor_second", "tritone"],  # Can use for ornaments
        "timing_ratio": 0.3,  # Much faster, ornamental
    },
    
    "parallel_motion": {  # Moves in same direction (medieval style)
        "preferred_intervals": ["perfect_fifth", "perfect_fourth"],
        "parallel_intervals": ["perfect_fifth", "perfect_fourth", "major_third"],
        "timing_ratio": 1.0,
    },
    
    "contrary_motion": {  # Moves in opposite direction
        "preferred_intervals": ["major_third", "minor_third", "perfect_fifth"],
        "avoid_parallel": True,
        "timing_ratio": 0.8,
    }
}

class CelloModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Don't force channel - use orchestrator assignment
        print(f"{self.name} assigned to MIDI channel {self.channel + 1}")
        
        # Cello range and character
        self.cello_range = (36, 76)  # C2 to E5 (cello range)
        self.preferred_range = (40, 67)  # More comfortable playing range
        self.current_register = "tenor"  # "bass", "tenor", "alto"
        
        # Counterpoint parameters
        self.counterpoint_species = "first_species"
        self.counterpoint_rules = COUNTERPOINT_SPECIES[self.counterpoint_species]
        self.last_piano_note = None
        self.last_cello_note = 48  # Start around C3
        self.phrase_direction = 1  # 1 for ascending, -1 for descending
        
        # Musical context awareness
        self.current_scale = "phrygian"
        self.scale_notes = [0, 1, 3, 5, 7, 8, 10]  # Will be updated
        self.harmonic_root = 60
        self.harmonic_tension = 0.3
        
        # Expression parameters
        self.base_velocity = 55       # Warm cello tone
        self.velocity_variation = 20  # More dynamic than piano
        self.vibrato_phase = 0.0      # For expression
        self.bow_changes = 0          # Track bowing for realism
        
        # Timing and phrase structure
        self.note_timing_offset = 0.2  # Longer delay after piano for counterpoint
        self.phrase_sync_probability = 0.5  # Less frequent sync with piano phrases
        self.rest_probability = 0.5   # Much higher chance to rest (let piano breathe)
        self.long_rest_probability = 0.2  # Chance for very long rests
        self.long_rest_duration = (15.0, 40.0)  # 15-40 second long rests
        self.ornament_probability = 0.1  # Reduced chance for ornamental passages
        
        # Long-term structure
        self.species_change_interval = 30.0  # Change counterpoint style every 30s
        self.last_species_change = 0
        self.note_count = 0
        self.phrase_position = 0
        
        # Listening state (tracks piano activity)
        self.piano_active = False
        self.piano_note_queue = []  # Recent piano notes for analysis
        self.waiting_for_piano = True
        
        print(f"{self.name} initialized on MIDI channel {self.channel + 1} (cello)")
        print(f"Starting counterpoint species: {self.counterpoint_species}")
        print(f"Cello range: {self.cello_range[0]}-{self.cello_range[1]} (C2-E5)")

    def update_from_piano_context(self, piano_scale, piano_root):
        """Update musical context based on piano activity"""
        self.current_scale = piano_scale
        self.harmonic_root = piano_root
        
        # Map scale names to interval patterns
        scale_patterns = {
            "phrygian": [0, 1, 3, 5, 7, 8, 10],
            "locrian": [0, 1, 3, 5, 6, 8, 10],
            "lydian": [0, 2, 4, 6, 7, 9, 11],
            "mixolydian": [0, 2, 4, 5, 7, 9, 10],
            "hungarian_minor": [0, 2, 3, 6, 7, 8, 11],
            "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
            "double_harmonic": [0, 1, 4, 5, 7, 8, 11],
            "whole_tone": [0, 2, 4, 6, 8, 10],
            "altered_scale": [0, 1, 3, 4, 6, 8, 10],
            "diminished_octatonic": [0, 1, 3, 4, 6, 7, 9, 10],
        }
        
        self.scale_notes = scale_patterns.get(piano_scale, [0, 1, 3, 5, 7, 8, 10])
        print(f"🎻 {self.name}: Adapted to piano scale {piano_scale}")

    def calculate_counterpoint_note(self, piano_note):
        """Calculate cello note based on counterpoint rules and piano note"""
        
        if piano_note is None:
            # No piano reference, create independent line
            return self.generate_independent_note()
        
        # Get current counterpoint rules
        rules = self.counterpoint_rules
        
        # Choose interval based on species and phrase position
        if self.counterpoint_species == "parallel_motion":
            # Parallel motion - maintain same interval
            preferred_intervals = rules["parallel_intervals"]
            interval_semitones = COUNTERPOINT_INTERVALS[random.choice(preferred_intervals)]
            
            # Move in same direction as last motion
            if self.phrase_direction == 1:
                target_note = piano_note - interval_semitones  # Cello below
            else:
                target_note = piano_note + interval_semitones  # Cello above
                
        elif self.counterpoint_species == "contrary_motion":
            # Contrary motion - move opposite to piano
            interval_name = random.choice(rules["preferred_intervals"])
            interval_semitones = COUNTERPOINT_INTERVALS[interval_name]
            
            # Determine piano motion direction
            if self.last_piano_note:
                piano_motion = 1 if piano_note > self.last_piano_note else -1
                # Move cello in opposite direction
                cello_motion = -piano_motion
                
                if cello_motion == 1:
                    target_note = piano_note + interval_semitones
                else:
                    target_note = piano_note - interval_semitones
            else:
                target_note = piano_note - interval_semitones  # Default: cello below
                
        else:
            # Traditional species counterpoint
            # Choose interval based on phrase position and rules
            if self.phrase_position % 8 == 0:  # Phrase beginnings - stable intervals
                interval_options = rules["preferred_intervals"]
            elif self.phrase_position % 4 == 0:  # Mid-phrase - more freedom
                interval_options = rules["preferred_intervals"] + rules.get("allowed_intervals", [])
            else:  # Ornamental positions
                interval_options = rules.get("allowed_intervals", rules["preferred_intervals"])
                
            interval_name = random.choice(interval_options)
            interval_semitones = COUNTERPOINT_INTERVALS[interval_name]
            
            # Cello usually plays below piano, but varies by register
            if self.current_register == "bass":
                target_note = piano_note - interval_semitones
            elif self.current_register == "alto":
                target_note = piano_note + interval_semitones  # Above piano
            else:  # tenor
                # Mix of above and below
                direction = random.choice([-1, 1])
                target_note = piano_note + (direction * interval_semitones)
        
        # Ensure note is in scale
        target_note = self.quantize_to_scale(target_note)
        
        # Keep in cello range
        target_note = max(self.cello_range[0], min(self.cello_range[1], target_note))
        
        return int(target_note)

    def quantize_to_scale(self, note):
        """Quantize note to current scale"""
        # Get note within octave
        note_class = note % 12
        octave = note // 12
        
        # Find closest scale note
        closest_scale_note = min(self.scale_notes, key=lambda x: abs(x - note_class))
        
        return octave * 12 + closest_scale_note

    def generate_independent_note(self):
        """Generate cello note when piano is not active"""
        # Create independent melodic line in current scale
        
        # Choose scale degree based on harmonic context
        if self.harmonic_tension < 0.3:
            # Low tension - stable scale degrees
            preferred_degrees = [0, 2, 4]  # Root, third, fifth equivalent
        elif self.harmonic_tension < 0.7:
            # Medium tension - more variety
            preferred_degrees = [0, 1, 2, 3, 4, 5, 6]
        else:
            # High tension - chromatic approach
            preferred_degrees = list(range(len(self.scale_notes)))
        
        degree = random.choice(preferred_degrees)
        scale_note = self.scale_notes[degree % len(self.scale_notes)]
        
        # Choose octave based on current register
        if self.current_register == "bass":
            octave = random.choice([2, 3])
        elif self.current_register == "tenor":
            octave = random.choice([3, 4])
        else:  # alto
            octave = random.choice([4, 5])
            
        target_note = octave * 12 + scale_note + (self.harmonic_root % 12)
        
        # Stepwise motion from last note
        if self.last_cello_note:
            interval = target_note - self.last_cello_note
            # Limit large leaps
            if abs(interval) > 7:  # Larger than a fifth
                if interval > 0:
                    target_note = self.last_cello_note + random.randint(1, 4)
                else:
                    target_note = self.last_cello_note - random.randint(1, 4)
        
        return max(self.cello_range[0], min(self.cello_range[1], target_note))

    def calculate_note_timing(self):
        """Calculate timing based on counterpoint species"""
        
        base_interval = 2.0  # Base timing
        species_timing = self.counterpoint_rules["timing_ratio"]
        
        # Add some organic variation
        variation = random.uniform(0.8, 1.2)
        
        # Adjust for harmonic tension
        tension_factor = 0.7 + (self.harmonic_tension * 0.6)
        
        final_timing = base_interval * species_timing * variation * tension_factor
        
        return max(0.5, min(8.0, final_timing))

    def calculate_velocity(self):
        """Calculate expressive velocity for cello"""
        
        base_vel = self.base_velocity
        
        # Bow changes affect dynamics
        bow_factor = 1.0 + 0.2 * math.sin(self.bow_changes * 0.3)
        
        # Phrase expression
        phrase_curve = 1.0 + 0.4 * math.sin((self.phrase_position / 8.0) * math.pi)
        
        # Vibrato expression
        vibrato = 1.0 + 0.1 * math.sin(self.vibrato_phase)
        self.vibrato_phase += 0.1
        
        # Random variation
        variation = random.uniform(-self.velocity_variation, self.velocity_variation)
        
        # Register affects dynamics
        register_factor = {"bass": 1.2, "tenor": 1.0, "alto": 0.9}[self.current_register]
        
        final_velocity = int(base_vel * bow_factor * phrase_curve * vibrato * register_factor + variation)
        
        return max(1, min(127, final_velocity))

    def evolve_counterpoint_species(self, current_time):
        """Change counterpoint species over time"""
        
        if current_time - self.last_species_change >= self.species_change_interval:
            species_options = list(COUNTERPOINT_SPECIES.keys())
            
            # Bias towards more complex species with higher tension
            if self.harmonic_tension > 0.6:
                weights = [1, 2, 3, 1, 2]  # Favor florid and contrary motion
            else:
                weights = [3, 2, 1, 2, 2]  # Favor simpler species
                
            new_species = random.choices(species_options, weights=weights)[0]
            
            if new_species != self.counterpoint_species:
                self.counterpoint_species = new_species
                self.counterpoint_rules = COUNTERPOINT_SPECIES[new_species]
                self.last_species_change = current_time
                
                print(f"🎻 {self.name}: Evolved to {new_species} counterpoint")

    async def start(self):
        self.running = True
        import time
        start_time = time.time()
        print(f"{self.name} started - creating counterpoint with piano")
        
        while self.running:
            current_time = time.time() - start_time
            
            # Evolve counterpoint species occasionally
            self.evolve_counterpoint_species(current_time)
            
            # Check for long rest periods
            if random.random() < self.long_rest_probability:
                rest_duration = random.uniform(self.long_rest_duration[0], self.long_rest_duration[1])
                print(f"🔇 {self.name}: Long rest for {rest_duration:.1f} seconds")
                await asyncio.sleep(rest_duration)
                continue
            
            # Check if we should rest (let piano breathe)
            if random.random() < self.rest_probability:
                rest_time = random.uniform(5.0, 15.0)  # Longer regular rests
                print(f"🔇 {self.name}: Resting for {rest_time:.1f}s")
                await asyncio.sleep(rest_time)
                continue
            
            # Wait for piano note if we're syncing
            if self.waiting_for_piano and not self.piano_note_queue:
                # Small delay then generate independent note
                await asyncio.sleep(self.note_timing_offset)
                piano_reference = None
            else:
                # Use most recent piano note as reference
                piano_reference = self.piano_note_queue[-1] if self.piano_note_queue else None
                await asyncio.sleep(self.note_timing_offset)  # Slight delay for counterpoint
            
            # Generate cello note
            if piano_reference:
                cello_note = self.calculate_counterpoint_note(piano_reference)
                self.last_piano_note = piano_reference
            else:
                cello_note = self.generate_independent_note()
            
            # Calculate timing and expression
            timing = self.calculate_note_timing()
            velocity = self.calculate_velocity()
            
            print(f"🎻 {self.name}: Note {cello_note} (vel {velocity}) - {self.counterpoint_species} species")
            
            # Play cello note
            self.outport.send(mido.Message(
                'note_on',
                note=cello_note,
                velocity=velocity,
                channel=self.channel
            ))
            
            # Hold note (cello sustains well)
            sustain_time = timing * 0.8
            await asyncio.sleep(sustain_time)
            
            # Release note
            self.outport.send(mido.Message(
                'note_off',
                note=cello_note,
                velocity=0,
                channel=self.channel
            ))
            
            # Brief gap between notes
            gap_time = timing * 0.2
            await asyncio.sleep(gap_time)
            
            # Update state
            self.last_cello_note = cello_note
            self.phrase_position += 1
            self.note_count += 1
            self.bow_changes += 1
            
            # Occasionally change register
            if self.note_count % 16 == 0:
                registers = ["bass", "tenor", "alto"]
                self.current_register = random.choice(registers)
                print(f"🎻 {self.name}: Moved to {self.current_register} register")

    def stop(self):
        self.running = False
        # Send all notes off
        for note in range(self.cello_range[0], self.cello_range[1] + 1):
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
            self.harmonic_tension = event.get("tension", 0.3)
            
        elif event.get("type") == "piano_note":
            # Track piano notes for counterpoint
            piano_note = event.get("note")
            if piano_note:
                self.piano_note_queue.append(piano_note)
                # Keep only recent notes
                if len(self.piano_note_queue) > 5:
                    self.piano_note_queue.pop(0)
                self.piano_active = True
                
        elif event.get("type") == "piano_scale_change":
            # Adapt to piano's scale changes
            piano_scale = event.get("scale", "phrygian")
            piano_root = event.get("root", 60)
            self.update_from_piano_context(piano_scale, piano_root)
            
        elif event.get("type") == "harmonic_system_change":
            # React to major harmonic shifts
            tension = event.get("tension", 0.3)
            self.harmonic_tension = tension
            
            # Change counterpoint style on major shifts
            if tension > 0.7:
                self.counterpoint_species = "florid"
                self.counterpoint_rules = COUNTERPOINT_SPECIES["florid"]
                print(f"🎻 {self.name}: Switched to florid counterpoint (high tension)")
