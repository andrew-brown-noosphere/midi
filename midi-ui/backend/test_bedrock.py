#!/usr/bin/env python3
"""
Test script for the enhanced BedrockModule
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.bedrock_module import BedrockModule
from event_bus import EventBus

async def test_bedrock_module():
    print("🎼 Testing Enhanced BedrockModule...")
    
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
        event_bus = EventBus()
        
        print("✅ MIDI port opened successfully")
        
        # Create bedrock module
        bedrock = BedrockModule(outport, 0, name="Test Bedrock", event_bus=event_bus)  # Channel 0
        
        print("🎵 Starting bedrock module... (Press Ctrl+C to stop)")
        print("📡 Make sure your DAW is receiving MIDI on channel 1 with bass sounds loaded!")
        print("🎹 You should hear slow, evolving harmonic foundations")
        print("🔄 Watch for harmonic system changes and chord density evolution")
        
        # Run the test
        await bedrock.start()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping bedrock module...")
        bedrock.stop()
        outport.close()
        print("✅ Test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_bedrock_module())
