import asyncio
import random
import math
import mido
from modules.base_module import BaseModule

# GM Drum Map (MIDI Channel 10) - Only the sounds we need
DRUM_MAP = {
    'kick': 36,          # Bass Drum 1
    'snare': 38,         # Acoustic Snare  
    'hihat_closed': 42,  # Closed Hi Hat
    'ride': 51,          # Ride Cymbal 1
    'cowbell': 56,       # Cowbell
}

class PulseModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Prefer channel 9 (MIDI channel 10 for drums) but allow override
        if not hasattr(self, 'channel') or self.channel != 9:
            print(f"PulseModule: Using channel {self.channel + 1} (recommend channel 10 for drums)")
        
        self.is_drum_channel = (self.channel == 9)
        
        # Core timing parameters  
        self.base_interval = 0.25    # Base pulse rate (16th notes at 120 BPM)
        self.breathing_rate = 0.06   # Subtle tempo breathing
        self.breath_phase = 0.0
        self.breath_cycle_length = 24.0  # seconds for full breath cycle
        
        # Focused rhythmic layers with more regular patterns
        self.layers = {
            'kick': {
                'instrument': 'kick',
                'pattern': [1, 0, 0, 1, 0, 0, 1, 0],  # Strong, regular kick pattern
                'interval_multiplier': 2,  # Every 2nd pulse (8th notes)
                'velocity_range': (95, 115),
                'chaos': 0.01,  # Very minimal variation
                'accent_pattern': [1, 0, 0, 0, 1, 0, 0, 0],  # Accents on 1 and 5
            },
            'snare': {
                'instrument': 'snare', 
                'pattern': [0, 0, 1, 0, 0, 0, 1, 0],  # Clean backbeat (2 & 4)
                'interval_multiplier': 4,  # Every 4th pulse (quarter notes)
                'velocity_range': (85, 105),
                'chaos': 0.02,
                'accent_pattern': [0, 0, 1, 0, 0, 0, 1, 0],  # Consistent backbeat
            },
            'hihat': {
                'instrument': 'hihat_closed',
                'pattern': [1, 1, 0, 1, 1, 0, 1, 0],  # Steady but not mechanical
                'interval_multiplier': 1,  # Every pulse (16th notes)
                'velocity_range': (40, 60),
                'chaos': 0.05,  # Slight variation for groove
                'ghost_notes': True,  # Can play softer ghost notes
            },
            'ride': {
                'instrument': 'ride',
                'pattern': [1, 0, 1, 0, 1, 0, 1, 0],  # Simple 8th note ride
                'interval_multiplier': 2,  # Every 2nd pulse 
                'velocity_range': (60, 80),
                'chaos': 0.03,
                'swing_factor': 0.1,  # Slight swing feel
            },
            'cowbell': {
                'instrument': 'cowbell',
                'pattern': [0, 0, 0, 1, 0, 0, 0, 0],  # Sparse, on beat 4
                'interval_multiplier': 8,  # Every 8th pulse (half notes)
                'velocity_range': (50, 70),
                'chaos': 0.08,
                'probability': 0.6,  # Not every time
            }
        }
        
        # Evolution parameters
        self.pulse_count = 0
        self.evolution_rate = 0.0003  # Very slow evolution
        
        if self.is_drum_channel:
            print(f"{self.name} initialized - focused drum kit on channel 10")
        else:
            print(f"{self.name} initialized - rhythmic patterns on channel {self.channel + 1}")

    async def calculate_next_interval(self):
        """Calculate timing with subtle breathing variation"""
        
        # Breathing modulation (very subtle)
        breath_multiplier = 1.0 + (self.breathing_rate * math.sin(self.breath_phase))
        self.breath_phase += (2 * math.pi) / (self.breath_cycle_length / self.base_interval)
        
        # Calculate final interval
        interval = self.base_interval * breath_multiplier
        
        # Keep within reasonable bounds
        return max(0.1, min(1.0, interval))

    def should_trigger_layer(self, layer_name, layer_config):
        """Check if layer should trigger with more regular, musical patterns"""
        
        # Check interval multiplier
        if self.pulse_count % layer_config['interval_multiplier'] != 0:
            return False
            
        # Get pattern position within the layer's cycle
        pattern = layer_config['pattern']
        pattern_position = (self.pulse_count // layer_config['interval_multiplier']) % len(pattern)
        base_trigger = pattern[pattern_position]
        
        # Handle probability-based layers (like cowbell)
        if 'probability' in layer_config:
            if base_trigger == 1 and random.random() > layer_config['probability']:
                return False
        
        # If pattern says no, check for ghost notes (hihat only)
        if base_trigger == 0:
            if layer_config.get('ghost_notes', False) and layer_name == 'hihat':
                ghost_chance = 0.1  # 10% chance for ghost notes
                if random.random() < ghost_chance:
                    return "ghost"  # Special marker for ghost notes
            return False
        
        # If pattern says yes, check for accents and apply minimal chaos
        if base_trigger == 1:
            # Check for accent pattern
            accent_pattern = layer_config.get('accent_pattern')
            if accent_pattern:
                accent_position = (self.pulse_count // layer_config['interval_multiplier']) % len(accent_pattern)
                is_accent = accent_pattern[accent_position] == 1
                if is_accent:
                    return "accent"  # Special marker for accented notes
            
            # Very small chance to miss (much more regular than before)
            miss_chance = layer_config['chaos'] * 0.1  # Very reduced from before
            return random.random() > miss_chance
            
        return False

    def calculate_velocity(self, velocity_range, layer_chaos):
        """Calculate velocity with subtle variation"""
        base_velocity = random.randint(velocity_range[0], velocity_range[1])
        
        # Breathing affects velocity subtly
        breath_velocity_mod = 8 * math.sin(self.breath_phase * 0.7)  
        
        # Layer-specific variation
        chaos_mod = random.uniform(-layer_chaos * 15, layer_chaos * 15)
        
        final_velocity = int(base_velocity + breath_velocity_mod + chaos_mod)
        return max(1, min(127, final_velocity))

    async def evolve_parameters(self):
        """Very subtle long-term evolution"""
        
        # Occasionally shift a pattern by one position for variation
        if random.random() < 0.15:  # 15% chance each evolution cycle
            layer_name = random.choice(list(self.layers.keys()))
            pattern = self.layers[layer_name]['pattern']
            # Rotate pattern by one position
            self.layers[layer_name]['pattern'] = pattern[1:] + [pattern[0]]
            print(f"🔄 {self.name}: {layer_name} pattern shifted")
        
        # Very slowly evolve chaos levels
        for layer_config in self.layers.values():
            evolution = random.uniform(-self.evolution_rate, self.evolution_rate)
            layer_config['chaos'] = max(0.01, min(0.15, 
                layer_config['chaos'] + evolution))

    async def start(self):
        self.running = True
        print(f"{self.name} started - focused percussion patterns")
        
        while self.running:
            # Calculate next timing
            interval = await self.calculate_next_interval()
            notes_played = []
            
            # Check each layer for potential triggers
            for layer_name, layer_config in self.layers.items():
                trigger_result = self.should_trigger_layer(layer_name, layer_config)
                
                if trigger_result:  # Can be True, "ghost", or "accent"
                    
                    # Get the specific instrument for this layer
                    instrument_name = layer_config['instrument']
                    note = DRUM_MAP[instrument_name]
                    
                    # Calculate velocity based on trigger type
                    base_velocity = self.calculate_velocity(
                        layer_config['velocity_range'], 
                        layer_config['chaos']
                    )
                    
                    # Modify velocity based on trigger type
                    if trigger_result == "accent":
                        velocity = min(127, int(base_velocity * 1.3))  # Accented notes louder
                    elif trigger_result == "ghost":
                        velocity = max(1, int(base_velocity * 0.4))   # Ghost notes much softer
                    else:
                        velocity = base_velocity
                    
                    # Apply swing if configured
                    if layer_config.get('swing_factor') and self.pulse_count % 2 == 1:
                        # Slightly delay off-beats for swing feel
                        swing_delay = layer_config['swing_factor'] * interval
                        await asyncio.sleep(swing_delay)
                    
                    # Send MIDI note
                    self.outport.send(mido.Message(
                        'note_on', 
                        note=note, 
                        velocity=velocity, 
                        channel=self.channel
                    ))
                    
                    notes_played.append(note)
            
            # Short note duration for drums
            if notes_played:
                note_duration = min(0.08, interval * 0.25)
                await asyncio.sleep(note_duration)
                
                # Send note offs
                for note in notes_played:
                    self.outport.send(mido.Message(
                        'note_off', 
                        note=note, 
                        velocity=0, 
                        channel=self.channel
                    ))
                
                # Wait remaining interval
                remaining_interval = interval - note_duration
            else:
                remaining_interval = interval
            
            # Evolve parameters occasionally (very infrequent)
            if self.pulse_count % 256 == 0:  # Every 256 pulses
                await self.evolve_parameters()
            
            # Wait for next pulse
            if remaining_interval > 0:
                await asyncio.sleep(remaining_interval)
            
            self.pulse_count += 1

    def stop(self):
        self.running = False
        print(f"{self.name} stopped")

    async def handle_event(self, event):
        """Handle events from other modules"""
        if event.get("type") == "tempo_change":
            self.base_interval = 60.0 / (event.get("bpm", 120) * 4)  # 16th notes
            print(f"{self.name} adjusted tempo to {event.get('bpm', 120)} BPM")
            
        elif event.get("type") == "harmonic_update":
            # Respond to Bedrock's harmonic state
            tension = event.get("tension", 0.5)  # 0-1
            chord_density = event.get("density", 1)
            harmonic_system = event.get("system", "quartal")
            
            # Adjust rhythm complexity based on harmonic tension
            self.adjust_to_harmonic_tension(tension, chord_density, harmonic_system)
            
        elif event.get("type") == "harmonic_system_change":
            # React to major harmonic shifts
            new_system = event.get("system", "quartal")
            tension = event.get("tension", 0.5)
            
            print(f"🎼 {self.name}: Responding to harmonic shift → {new_system}")
            self.respond_to_system_change(new_system, tension)

    def adjust_to_harmonic_tension(self, tension, chord_density, harmonic_system):
        """Adjust rhythmic parameters based on harmonic tension"""
        
        # Map tension to rhythmic complexity
        # Low tension = simpler rhythms, High tension = more complex
        
        # Adjust layer probabilities based on tension
        base_adjustments = {
            'kick': 0.1 * tension,      # Slightly more kicks with tension
            'snare': 0.2 * tension,     # More snare activity
            'hihat': 0.3 * tension,     # Much more hi-hat complexity
            'ride': 0.4 * tension,      # More polyrhythmic ride
            'cowbell': 0.5 * tension    # More cowbell at high tension
        }
        
        for layer_name, adjustment in base_adjustments.items():
            if layer_name in self.layers:
                # Gradually adjust chaos levels
                current_chaos = self.layers[layer_name]['chaos']
                target_chaos = min(0.25, 0.02 + adjustment)
                self.layers[layer_name]['chaos'] = 0.9 * current_chaos + 0.1 * target_chaos
        
        # Adjust global timing based on chord density
        density_factor = 1.0 + (chord_density - 1) * 0.1  # Slightly faster with more harmony
        self.breathing_rate = max(0.02, min(0.15, 0.06 + tension * 0.05))
        
        # Subtle timing adjustment based on harmonic system
        system_timing_mods = {
            'quartal': 0.0,       # Stable timing
            'quintal': 0.0,       # Stable timing  
            'spectral': 0.02,     # Slightly more organic
            'golden': 0.03,       # More organic
            'diminished': -0.01,  # Slightly more mechanical
            'augmented': -0.01,   # More mechanical
            'chromatic_cluster': 0.05,  # Very organic/chaotic
            'fibonacci': 0.04,    # Organic but structured
            'prime': 0.03,        # Moderately organic
            'pentatonic_wide': 0.01  # Slightly organic
        }
        
        timing_mod = system_timing_mods.get(harmonic_system, 0.0)
        self.breathing_rate = max(0.02, min(0.15, self.breathing_rate + timing_mod))

    def respond_to_system_change(self, new_system, tension):
        """React to major harmonic system changes"""
        
        # Different rhythmic responses to different harmonic systems
        system_responses = {
            'quartal': self._set_stable_groove,
            'quintal': self._set_stable_groove,
            'spectral': self._set_organic_groove,
            'golden': self._set_organic_groove,
            'diminished': self._set_angular_groove,
            'augmented': self._set_angular_groove,
            'chromatic_cluster': self._set_chaotic_groove,
            'fibonacci': self._set_mathematical_groove,
            'prime': self._set_mathematical_groove,
            'pentatonic_wide': self._set_flowing_groove
        }
        
        response_func = system_responses.get(new_system, self._set_stable_groove)
        response_func(tension)
        
        # Occasionally trigger accent on system changes
        if tension > 0.6 and random.random() < 0.7:
            self._trigger_system_change_accent()

    def _set_stable_groove(self, tension):
        """Stable, foundational groove for consonant harmonies"""
        self.layers['kick']['chaos'] = min(0.05, 0.02 + tension * 0.03)
        self.layers['snare']['chaos'] = min(0.08, 0.03 + tension * 0.05)
        
    def _set_organic_groove(self, tension):
        """More flowing, organic rhythms"""
        for layer in self.layers.values():
            layer['chaos'] = min(0.15, 0.05 + tension * 0.1)
        self.breathing_rate = min(0.12, 0.08 + tension * 0.04)
        
    def _set_angular_groove(self, tension):
        """More angular, geometric rhythms"""
        # Reduce chaos but increase precision
        for layer in self.layers.values():
            layer['chaos'] = max(0.01, 0.03 - tension * 0.01)
        
    def _set_chaotic_groove(self, tension):
        """High complexity, chaotic rhythms"""
        for layer in self.layers.values():
            layer['chaos'] = min(0.25, 0.1 + tension * 0.15)
        self.breathing_rate = min(0.15, 0.1 + tension * 0.05)
        
    def _set_mathematical_groove(self, tension):
        """Structured but complex rhythms"""
        # Moderate chaos but shift some patterns
        for layer in self.layers.values():
            layer['chaos'] = min(0.12, 0.06 + tension * 0.06)
            
        # Occasionally shift patterns for mathematical feel
        if random.random() < 0.4:
            layer_name = random.choice(list(self.layers.keys()))
            pattern = self.layers[layer_name]['pattern']
            self.layers[layer_name]['pattern'] = pattern[1:] + [pattern[0]]
            
    def _set_flowing_groove(self, tension):
        """Smooth, flowing rhythms"""
        for layer in self.layers.values():
            layer['chaos'] = min(0.10, 0.04 + tension * 0.06)
        self.breathing_rate = min(0.10, 0.06 + tension * 0.04)
        
    def _trigger_system_change_accent(self):
        """Trigger a rhythmic accent when harmonic system changes"""
        # This could trigger a fill or accent pattern
        # For now, just increase chaos temporarily
        for layer in self.layers.values():
            layer['chaos'] = min(0.3, layer['chaos'] * 1.5)
        
        print(f"💥 {self.name}: System change accent triggered!")
