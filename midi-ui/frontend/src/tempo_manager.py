# tempo_manager.py

class TempoManager:
    def __init__(self, initial_tempo: int = 90):
        self._tempo = initial_tempo

    def get_tempo(self) -> int:
        return self._tempo

    def set_tempo(self, new_tempo: int) -> None:
        if 20 <= new_tempo <= 300:
            self._tempo = new_tempo
        else:
            raise ValueError("Tempo must be between 20 and 300 BPM")