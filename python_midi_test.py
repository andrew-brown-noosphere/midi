import mido
import time

outport = mido.open_output("My IAC Driver Bus 1")

print("Sending middle C note ON")
outport.send(mido.Message('note_on', note=60, velocity=100))
time.sleep(1)
print("Sending middle C note OFF")
outport.send(mido.Message('note_off', note=60, velocity=0))
