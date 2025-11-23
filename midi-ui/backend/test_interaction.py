#!/usr/bin/env python3
"""
Test script for Bedrock + Pulse interaction
Shows how the rhythm responds to harmonic foundation
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.bedrock_module import BedrockModule
from modules.pulse_module import PulseModule
from event_bus import EventBus

async def test_bedrock_pulse_interaction():
    print("🎼🥁 Testing Bedrock + Pulse Interaction...")
    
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
        
        # Create modules
        bedrock = BedrockModule(outport, 0, name="Foundation", event_bus=event_bus)  # Channel 1 - bass
        pulse = PulseModule(outport, 9, name="Rhythm", event_bus=event_bus)  # Channel 10 - drums
        
        print("""🎵 Starting interactive system... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Channel 1: Load BASS sounds (for Bedrock harmonic foundation)
  - Channel 10: Load DRUM KIT (for Pulse rhythmic patterns)
  
🎹 What you'll hear:
  - Deep, evolving bass harmonies (Bedrock)
  - Rhythms that adapt to harmonic tension (Pulse)
  - System changes triggering rhythmic accents
  - Tension building → more complex rhythms
  - Harmonic shifts → different groove styles
        
🔄 Watch the console for interaction messages!
        """)
        
        # Run both modules concurrently
        await asyncio.gather(
            bedrock.start(),
            pulse.start()
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping interactive system...")
        bedrock.stop()
        pulse.stop()
        outport.close()
        print("✅ Test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_bedrock_pulse_interaction())
