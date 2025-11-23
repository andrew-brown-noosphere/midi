#!/usr/bin/env python3
"""
Test script for the complete quartet: Bedrock + Pulse + Felt Piano + Cello
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.bedrock_module import BedrockModule
from modules.pulse_module import PulseModule
from modules.feltpiano_module import FeltpianoModule
from modules.cello_module import CelloModule
from event_bus import EventBus

async def test_quartet_interaction():
    print("🎼🥁🎹🎻 Testing Complete Quartet: Bedrock + Pulse + Piano + Cello...")
    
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
        
        # Create the complete musical quartet
        bedrock = BedrockModule(outport, 0, name="Foundation", event_bus=event_bus)    # Channel 1 - bass
        pulse = PulseModule(outport, 9, name="Rhythm", event_bus=event_bus)           # Channel 10 - drums  
        piano = FeltpianoModule(outport, 4, name="Piano", event_bus=event_bus)        # Channel 5 - piano
        cello = CelloModule(outport, 5, name="Cello", event_bus=event_bus)            # Channel 6 - cello
        
        print("""🎵 Starting musical quartet... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Channel 1: Load BASS sounds (Bedrock harmonic foundation)
  - Channel 5: Load PIANO/RHODES sounds (exotic mode melodies)
  - Channel 6: Load CELLO/STRING sounds (counterpoint melodies)
  - Channel 10: Load DRUM KIT (adaptive rhythmic patterns)
  
🎼 Musical Interactions:
  - Bedrock provides sparse harmonic foundation (every 8-20 seconds)
  - Piano plays exotic scale phrases that adapt to harmonic context
  - Cello creates counterpoint with piano using species counterpoint rules
  - Drums respond to harmonic tension and system changes
  
🎻 Counterpoint Features:
  - First species: Note-against-note counterpoint
  - Second species: Two cello notes against one piano note
  - Florid counterpoint: Ornamental, fast passages
  - Parallel/contrary motion: Medieval-style voice leading
  
🎹 Exotic Scales:
  - Phrygian, Locrian, Hungarian Minor, Double Harmonic
  - Whole Tone, Altered Scale, Diminished Octatonic
  - Prometheus Scale, Quarter-tone approximations
        
🔄 Watch the console for interaction messages!
        """)
        
        # Run all four modules concurrently
        await asyncio.gather(
            bedrock.start(),
            pulse.start(),
            piano.start(),
            cello.start()
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping musical quartet...")
        bedrock.stop()
        pulse.stop()
        piano.stop()
        cello.stop()
        outport.close()
        print("✅ Musical quartet complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_quartet_interaction())
