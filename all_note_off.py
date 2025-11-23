import mido

output_name = next(name for name in mido.get_output_names() if "IAC" in name)
outport = mido.open_output(output_name)

# Send "All Notes Off" to all channels
for channel in range(16):
    outport.send(mido.Message('control_change', control=123, value=0, channel=channel))

print("Sent 'All Notes Off' to all channels.")

