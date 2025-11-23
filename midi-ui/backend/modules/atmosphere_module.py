# modules/atmosphere_module.py
from .base_module import BaseModule
import mido
import asyncio
import random

class AtmosphereModule(BaseModule):
    def __init__(self, outport, channel, name=None):
        super().__init__(outport, channel, name or "Atmosphere")
        self.scale = [60, 62, 64, 65, 67, 69, 71]  # simple scale

    async def start(self):
        self.running = True
        interval = 2.0  # longer, slow pads
        print(f"{self.name} started on channel {self.channel + 1}")
        while self.running:
            note = random.choice(self.scale)
            velocity = random.randint(30, 70)
            self.outport.send(mido.Message('note_on', note=note, velocity=velocity, channel=self.channel))
            await asyncio.sleep(1.5)
            self.outport.send(mido.Message('note_off', note=note, velocity=0, channel=self.channel))
            await asyncio.sleep(interval - 1.5)

    def stop(self):
        self.running = False
        print(f"{self.name} stopped")