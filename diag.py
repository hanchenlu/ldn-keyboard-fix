import hid

#Use lsusb to determine the VID and PID of your own LDN keyboard
VID = 0x0483
PID = 0x2020

print(f"Enumerating devices with VID={hex(VID)} PID={hex(PID)}")
devices = hid.enumerate(VID, PID)

for i, d in enumerate(devices):
    print(f"--- Device {i} ---")
    print(f"Path: {d['path']}")
    print(f"Interface: {d['interface_number']}")
    print(f"Usage Page: {d.get('usage_page')}")
    print("-" * 20)
