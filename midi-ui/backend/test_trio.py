#!/usr/bin/env python3
"""
Test script for Bedrock + Pulse + Felt Piano interaction
Shows the complete trio working together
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
from event_bus import EventBus

async def test_trio_interaction():
    print("🎼🥁🎹 Testing Bedrock + Pulse + Felt Piano Trio...")
    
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
        
        # Create the musical trio
        bedrock = BedrockModule(outport, 0, name="Foundation", event_bus=event_bus)     # Channel 1 - bass
        pulse = PulseModule(outport, 9, name="Rhythm", event_bus=event_bus)            # Channel 10 - drums  
        piano = FeltpianoModule(outport, 4, name="Felt Piano", event_bus=event_bus)    # Channel 5 - piano
        
        print("""🎵 Starting musical trio... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Channel 1: Load BASS sounds (Bedrock harmonic foundation)
  - Channel 5: Load FELT PIANO sounds (sparse melodic lines)
  - Channel 10: Load DRUM KIT (adaptive rhythmic patterns)
  
🎹 What you'll experience:
  - Deep, sparse bass harmonies evolving slowly (Bedrock)
  - Felt piano phrases that adapt to the harmonic context
  - Drums that respond to harmonic tension and changes
  - A cohesive musical system perfect for jamming
  
🎼 Musical Interactions:
  - Piano scales adapt to Bedrock's harmonic systems
  - Piano phrase timing responds to harmonic tension  
  - Drums get more complex as harmonic tension builds
  - System changes trigger new piano phrases and drum accents
        
🔄 Watch the console for interaction messages!
        """)
        
        # Run all three modules concurrently
        await asyncio.gather(
            bedrock.start(),
            pulse.start(),
            piano.start()
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping musical trio...")
        bedrock.stop()
        pulse.stop()
        piano.stop()
        outport.close()
        print("✅ Musical trio complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_trio_interaction())
