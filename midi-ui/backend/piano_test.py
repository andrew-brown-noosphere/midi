import mido
import time

output_name = next((name for name in mido.get_output_names() if "IAC" in name), None)
if not output_name:
    raise RuntimeError("No IAC output found")

outport = mido.open_output(output_name)

# Channel 4 = Track 5
channel = 4

note = 60
velocity = 100
duration = 6

print(f"Sending note {note} to Logic on channel {channel + 1}")
outport.send(mido.Message('note_on', note=note, velocity=velocity, channel=channel))
time.sleep(duration)
outport.send(mido.Message('note_off', note=note, velocity=0, channel=channel))