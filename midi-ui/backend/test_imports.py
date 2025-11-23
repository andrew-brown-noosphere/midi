#!/usr/bin/env python3
"""
Simple validation script to test module imports
"""

import sys
import os

# Add the backend directory to Python path
sys.path.append('/Users/andrewbrown/Sites/midi/midi-ui/backend')

def test_imports():
    print("🧪 Testing new module imports...")
    
    try:
        from modules.foundation_module import FoundationModule
        print("✅ FoundationModule imported successfully")
    except Exception as e:
        print(f"❌ FoundationModule import failed: {e}")
    
    try:
        from modules.groove_module import GrooveModule
        print("✅ GrooveModule imported successfully")
    except Exception as e:
        print(f"❌ GrooveModule import failed: {e}")
    
    try:
        from modules.melody_module import MelodyModule
        print("✅ MelodyModule imported successfully")
    except Exception as e:
        print(f"❌ MelodyModule import failed: {e}")
    
    try:
        from modules.string_module import StringModule
        print("✅ StringModule imported successfully")
    except Exception as e:
        print(f"❌ StringModule import failed: {e}")
    
    try:
        from modules.texture_module import TextureModule
        print("✅ TextureModule imported successfully")
    except Exception as e:
        print(f"❌ TextureModule import failed: {e}")
    
    try:
        from event_bus import EventBus
        print("✅ EventBus imported successfully")
    except Exception as e:
        print(f"❌ EventBus import failed: {e}")
    
    try:
        from orchestrator import Orchestrator
        print("✅ Enhanced Orchestrator imported successfully")
    except Exception as e:
        print(f"❌ Orchestrator import failed: {e}")

def test_module_creation():
    print("\n🧪 Testing module instantiation...")
    
    try:
        from event_bus import EventBus
        event_bus = EventBus()
        
        # Mock outport for testing
        class MockOutport:
            def send(self, message):
                pass
        
        outport = MockOutport()
        
        # Test each module
        from modules.foundation_module import FoundationModule
        foundation = FoundationModule(outport, 0, name="TestFoundation", event_bus=event_bus)
        print("✅ FoundationModule created successfully")
        
        from modules.groove_module import GrooveModule
        groove = GrooveModule(outport, 7, name="TestGroove", event_bus=event_bus)
        print("✅ GrooveModule created successfully")
        
        from modules.melody_module import MelodyModule
        melody = MelodyModule(outport, 4, name="TestMelody", event_bus=event_bus)
        print("✅ MelodyModule created successfully")
        
        from modules.string_module import StringModule
        strings = StringModule(outport, 5, name="TestStrings", event_bus=event_bus)
        print("✅ StringModule created successfully")
        
        from modules.texture_module import TextureModule
        texture = TextureModule(outport, 9, name="TestTexture", event_bus=event_bus)
        print("✅ TextureModule created successfully")
        
        print("\n🎼 All modules created successfully!")
        
        # Test orchestrator
        from orchestrator import Orchestrator
        orchestrator = Orchestrator(outport)
        print("✅ Enhanced Orchestrator created successfully")
        
        print(f"\n📊 Module classes found: {len(orchestrator.module_classes)}")
        for name, cls in orchestrator.module_classes:
            print(f"  - {name}: {cls.__name__}")
        
    except Exception as e:
        print(f"❌ Module creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_imports()
    test_module_creation()
    print("\n🎉 All tests completed!")
