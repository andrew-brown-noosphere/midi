import asyncio
import random
import mido
from modules.base_module import BaseModule

class RhythmModule(BaseModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_root = 60
        self.current_mode = 'major'
        self.scale = [60, 62, 64, 65, 67, 69, 71]  # Default C major

    async def handle_event(self, event):
        if event.get("type") == "tonality_suggestion":
            self.current_root = event["root"]
            self.current_mode = event["mode"]
            print(f"{self.name} updated tonality to root {self.current_root}, mode {self.current_mode}")
            # Optionally update scale based on mode/root

    async def start(self):
        self.running = True
        interval = 0.5
        while self.running:
            note = random.choice(self.scale)
            velocity = random.randint(60, 127)
            print(f"{self.name} playing note {note} on channel {self.channel+1}")
            self.outport.send(mido.Message('note_on', note=note, velocity=velocity, channel=self.channel))
            await asyncio.sleep(0.1)
            self.outport.send(mido.Message('note_off', note=note, velocity=0, channel=self.channel))
            await asyncio.sleep(interval)
