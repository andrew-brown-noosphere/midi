#!/usr/bin/env python3
"""
Quick test script for the PulseModule
Run this to test the drum patterns before integrating with the full system
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.pulse_module import PulseModule

async def test_pulse_module():
    print("🥁 Testing PulseModule...")
    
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
        print("✅ MIDI port opened successfully")
        
        # Create pulse module
        pulse = PulseModule(outport, 9, name="Test Pulse")  # Channel 9 = MIDI channel 10 (drums)
        
        print("🎵 Starting pulse module... (Press Ctrl+C to stop)")
        print("📡 Make sure your DAW is receiving MIDI on channel 10 with drum sounds loaded!")
        
        # Run for a test period
        await pulse.start()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping pulse module...")
        pulse.stop()
        outport.close()
        print("✅ Test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_pulse_module())
