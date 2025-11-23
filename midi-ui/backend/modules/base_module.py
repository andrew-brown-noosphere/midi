import asyncio

class BaseModule:
    def __init__(self, outport, channel, name=None, event_bus=None):
        self.outport = outport
        self.channel = channel
        self.name = name or f"Track {channel+1}"
        self.running = False
        self.event_bus = event_bus
        if self.event_bus:
            self.event_bus.subscribe(self.handle_event)

    async def handle_event(self, event):
        # Override in subclasses
        pass

    async def start(self):
        self.running = True
        while self.running:
            await asyncio.sleep(0.1)

    def stop(self):
        self.running = False