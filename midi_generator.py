import mido
import time
import random

# Find the IAC output port (change if named differently)
output_name = [name for name in mido.get_output_names() if "IAC to Logic Man 2 Bus 1" in name]

if not output_name:
    print("Error: IAC to Logic Man 2 Bus 1 not found!")
    exit(1)

outport = mido.open_output(output_name[0])

scale = [60, 62, 65, 67, 69, 72]  # C major pentatonic
tempo_bpm = 90
interval = 60 / tempo_bpm  # seconds per beat

print(f"Sending MIDI to: {output_name[0]} (CTRL+C to stop)")

try:
    while True:
        note = random.choice(scale)
        velocity = random.randint(60, 127)
        duration = random.choice([0.25, 0.5, 1.0]) * interval

        outport.send(mido.Message('note_on', note=note, velocity=velocity))
        time.sleep(duration)
        outport.send(mido.Message('note_off', note=note, velocity=0))
        time.sleep(interval - duration)
except KeyboardInterrupt:
    print("Stopped.")
