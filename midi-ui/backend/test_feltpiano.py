#!/usr/bin/env python3
"""
Test script specifically for the Felt Piano module
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.feltpiano_module import FeltpianoModule
from event_bus import EventBus

async def test_feltpiano_module():
    print("🎹 Testing Felt Piano Module...")
    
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
        
        # Create felt piano module on channel 4 (MIDI channel 5)
        piano = FeltpianoModule(outport, 4, name="Test Felt Piano", event_bus=event_bus)
        
        print("""🎹 Starting felt piano test... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Make sure MIDI channel 5 is receiving 
  - Load felt piano or soft piano sounds on channel 5
  - You should hear sparse, beautiful melodic phrases
        
🎼 What you'll hear:
  - Melodic phrases (3-8 notes each)
  - Long gaps between phrases (8+ seconds)
  - Soft velocities (felt piano style)
  - Pentatonic scales initially
        """)
        
        # Run the felt piano
        await piano.start()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping felt piano test...")
        piano.stop()
        outport.close()
        print("✅ Test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_feltpiano_module())
