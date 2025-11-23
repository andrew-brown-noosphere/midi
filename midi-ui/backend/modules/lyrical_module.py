# modules/lyrical_module.py
from .base_module import BaseModule
import asyncio
import mido
import random

MODES = {
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
}

class LyricalModule(BaseModule):
    def __init__(self, outport, channel, name=None):
        super().__init__(outport, channel, name)
        self.root = 60
        self.mode = "dorian"
        self.scale = self.compute_scale()

    def compute_scale(self):
        intervals = MODES.get(self.mode, MODES["dorian"])
        return [self.root + interval for interval in intervals]

    def update_tonality(self, *, root, mode):
        self.root = root
        self.mode = mode
        self.scale = self.compute_scale()
        print(f"[Lyrical] Updated tonality: root={root}, mode={mode}")

    async def start(self):
        self.running = True
        print(f"[Lyrical] started on channel {self.channel+1}")
        while self.running:
            note = random.choice(self.scale)
            velocity = random.randint(70, 110)
            self.outport.send(mido.Message('note_on', note=note, velocity=velocity, channel=self.channel))
            await asyncio.sleep(0.25)
            self.outport.send(mido.Message('note_off', note=note, velocity=0, channel=self.channel))
            await asyncio.sleep(0.5)

        print(f"[Lyrical] stopped")

    def stop(self):
        self.running = False
