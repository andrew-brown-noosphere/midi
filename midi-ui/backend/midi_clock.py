import asyncio
import mido

class MidiClock:
    def __init__(self, outport, tempo_bpm_getter):
        self.outport = outport
        self.tempo_bpm_getter = tempo_bpm_getter
        self._task = None
        self._stop_event = asyncio.Event()

    async def _run(self):
        while not self._stop_event.is_set():
            tempo = self.tempo_bpm_getter()
            interval = 60 / (tempo * 24)
            self.outport.send(mido.Message('clock'))
            await asyncio.sleep(interval)

    def start(self):
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run())

    async def stop(self):
        self._stop_event.set()
        if self._task:
            await self._task
