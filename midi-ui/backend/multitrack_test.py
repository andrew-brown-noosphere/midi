import mido
import time
import logging

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s %(message)s')

output_name = [name for name in mido.get_output_names() if "IAC" in name][0]
logging.info(f"Opening MIDI output port: {output_name}")
outport = mido.open_output(output_name)

channels = list(range(16))  # Channels 0-15
note = 60
velocity = 100
duration = 0.3

try:
    logging.info(f"Sending MIDI to {output_name} on channels 1-16. CTRL+C to stop.")
    while True:
        for ch in channels:
            msg_on = mido.Message('note_on', note=note, velocity=velocity, channel=ch)
            outport.send(msg_on)
            logging.debug(f"Note ON  - Channel: {ch+1}, Note: {note}, Velocity: {velocity}")

            time.sleep(duration)

            msg_off = mido.Message('note_off', note=note, velocity=0, channel=ch)
            outport.send(msg_off)
            logging.debug(f"Note OFF - Channel: {ch+1}, Note: {note}")

        time.sleep(0.2)

except KeyboardInterrupt:
    logging.info("Stopped.")
