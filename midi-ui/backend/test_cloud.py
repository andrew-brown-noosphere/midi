#!/usr/bin/env python3
"""
Test script for the CloudModule - Ligeti-style textural clusters
"""

import asyncio
import mido
import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

from modules.cloud_module import CloudModule
from event_bus import EventBus

async def test_cloud_module():
    print("☁️ Testing CloudModule - Ligeti-style Atmosphères...")
    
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
        
        # Create cloud module on channel 9 (was drums)
        cloud = CloudModule(outport, 9, name="Textural Cloud", event_bus=event_bus)
        
        print("""☁️ Starting Ligeti-style textural cloud... (Press Ctrl+C to stop)
        
📡 DAW Setup:
  - Channel 10: Load STRINGS/PADS/CHOIR sounds (for textural clusters)
  - Set up long sustain and reverb
  - Expect 12-20 simultaneous notes creating dense clusters
        
🎼 What you'll experience:
  - Dense chromatic clusters (like Ligeti's Atmosphères)
  - Slowly morphing pitch centers
  - Micropolyphonic voice movement
  - Continuous textural evolution
  - No rhythm - pure texture and timbre
  - Voices that last 15-45 seconds each
        
☁️ Cluster Types:
  - Chromatic: Dense semitone clusters
  - Diatonic: Scale-based clusters  
  - Spectral: Overtone series clusters
  - Quartal: Stacked perfect 4ths
  - Pentatonic: Open, sparse clusters
        
🔄 Watch the console for cluster evolution!
        """)
        
        # Run the cloud module
        await cloud.start()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping textural cloud...")
        cloud.stop()
        outport.close()
        print("✅ Test complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_cloud_module())
