import asyncio
import random
import mido

class MidiGenerator:
    def __init__(self, outport, tempo_bpm_getter, scale_getter):
        self.outport = outport
        self.tempo_bpm_getter = tempo_bpm_getter
        self.scale_getter = scale_getter
        self._task = None
        self._stop_event = asyncio.Event()

    async def _run(self):
        while not self._stop_event.is_set():
            tempo = self.tempo_bpm_getter()
            interval = 60 / tempo
            scale = self.scale_getter()

            note = random.choice(scale)
            velocity = random.randint(60, 127)
            duration = random.choice([0.25, 0.5, 1.0]) * interval

            self.outport.send(mido.Message('note_on', note=note, velocity=velocity))
            await asyncio.sleep(duration)
            self.outport.send(mido.Message('note_off', note=note, velocity=0))
            await asyncio.sleep(max(interval - duration, 0))

    def start(self):
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run())

    async def stop(self):
        self._stop_event.set()
        if self._task:
            await self._task
