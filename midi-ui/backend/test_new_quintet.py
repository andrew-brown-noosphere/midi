#!/usr/bin/env python3
"""
Test script for the new experimental quintet:
Foundation + Groove + Melody + Strings + Texture
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.foundation_module import FoundationModule
from modules.groove_module import GrooveModule
from modules.melody_module import MelodyModule
from modules.string_module import StringModule
from modules.texture_module import TextureModule
from event_bus import EventBus

async def test_new_quintet():
    print("🎼🥁🎹🎻☁️ Testing New Experimental Quintet...")
    
    # Try to find IAC port
    PORT_NAME_PART = "IAC"
    available_ports = mido.get_output_names()
    print(f"Available MIDI ports: {available_ports}")
    
    output_name = next((name for name in available_ports if PORT_NAME_PART in name), None)
    if not output_name:
        print(f"❌ No IAC port found. Available ports: {available_ports}")
        print("Please set up an IAC driver in Audio MIDI Setup")
        return
    
    print(f"✅ Using MIDI port: {output_name}")
    
    try:
        outport = mido.open_output(output_name)
        event_bus = EventBus()  # Shared event bus for communication
        
        print("✅ MIDI port opened successfully")
        
        # Create the new experimental quintet
        foundation = FoundationModule(outport, 0, name="Foundation", event_bus=event_bus)    # Channel 1 - sparse harmony
        groove = GrooveModule(outport, 7, name="Groove", event_bus=event_bus)                # Channels 8+9 - polyrhythms  
        melody = MelodyModule(outport, 4, name="Melody", event_bus=event_bus)                # Channel 5 - exotic melodies
        strings = StringModule(outport, 5, name="Strings", event_bus=event_bus)              # Channel 6 - cello techniques
        texture = TextureModule(outport, 9, name="Texture", event_bus=event_bus)             # Channel 10 - atmospheric clusters
        
        print("""🎵 Starting experimental quintet... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Channel 1: Load BASS/PAD sounds (Foundation - sparse harmonic bedrock)
  - Channel 5: Load PIANO/RHODES sounds (Melody - exotic scale phrases)
  - Channel 6: Load CELLO/STRING sounds (Strings - sul ponticello, harmonics, etc.)
  - Channel 8: Load DRUM KIT (Groove base rhythm)
  - Channel 9: Load SYNTH sounds (Groove overlay rhythm + some texture)
  - Channel 10: Load STRING PADS/CHOIR (Texture - Ligeti-style clusters)
  
🎼 Musical Architecture:
  - Foundation: Provides harmonic context every 15-45 seconds
  - Groove: Polyrhythmic base (4/4) + overlay (3/4) with phase relationships
  - Melody: Exotic scale phrases responding to harmonic context
  - Strings: Cello techniques responding to melody activity
  - Texture: Atmospheric clusters that evolve slowly
  
🎛️ Event-Driven Intelligence:
  - All modules listen to each other via event bus
  - Foundation broadcasts harmonic changes
  - Groove broadcasts rhythmic pulses
  - Melody responds to harmony with exotic scales
  - Strings choose techniques based on musical context
  - Texture drifts cluster center toward current harmony
  
🎻 String Techniques Available:
  - Arco Normal: Standard bowing
  - Sul Ponticello: Near bridge (harsh, metallic)
  - Sul Tasto: Over fingerboard (soft, ethereal)
  - Harmonics: Natural harmonics (pure, bell-like)
  - Tremolo: Rapid bow movement
  - Pizzicato: Plucked strings
        
🔄 Watch the console for intelligent musical interactions!
        """)
        
        # Test some parameter changes after a delay
        async def test_parameter_changes():
            await asyncio.sleep(30)
            print("\n🎛️ Testing parameter changes...")
            
            # Change groove parameters
            if groove.event_bus:
                await groove.event_bus.publish({
                    'type': 'groove_update',
                    'data': {
                        'phase_offset': 0.25,
                        'overlay_intensity': 0.8,
                        'bpm': 90
                    }
                })
            
            await asyncio.sleep(20)
            
            # Change density
            await event_bus.publish({
                'type': 'density_change',
                'density': 0.7
            })
            
            await asyncio.sleep(20)
            
            # Force scale change
            await event_bus.publish({
                'type': 'scale_change',
                'scale': 'hungarian'
            })
        
        # Run all modules concurrently
        await asyncio.gather(
            foundation.start(),
            groove.start(),
            melody.start(),
            strings.start(),
            texture.start(),
            test_parameter_changes()
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping experimental quintet...")
        foundation.stop()
        groove.stop()
        melody.stop()
        strings.stop()
        texture.stop()
        outport.close()
        print("✅ Experimental quintet complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_new_quintet())
