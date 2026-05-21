import hid
import time

VID = 0x258A
PID = 0x0049

PAYLOAD_LEN = 387  # exact report length for Aqirys Mira

# RGB plane offsets
R_BASE = 0x2F
G_BASE = 0xA0
B_BASE = 0x120

A_INDEX = 0
B_INDEX = 1

# Base payload (ALL LEDs OFF)
base_payload_hex = (
    "1c00b02913620ea6ffff000000001b0000020006000002830100000021090b0301007b010b09"
    + "00" * (PAYLOAD_LEN - 27)
)
base_payload = bytearray.fromhex(base_payload_hex)

def set_key_rgb(buf, key, r, g, b):
    buf[R_BASE + key * 3] = r
    buf[G_BASE + key * 3] = g
    buf[B_BASE + key * 3] = b

def hsv(h):
    """Convert h (0..1) to RGB 0..255"""
    r = int(255 * max(0, min(1, abs(h * 6 - 3) - 1)))
    g = int(255 * max(0, min(1, 2 - abs(h * 6 - 2))))
    b = int(255 * max(0, min(1, 2 - abs(h * 6 - 4))))
    return r, g, b

# Open device
dev = hid.device()
dev.open(VID, PID)
dev.set_nonblocking(True)  # optional

print("Flashing A and B keys (Ctrl+C to stop)")

t = 0.0
try:
    while True:
        buf = bytearray(base_payload)

        r1, g1, b1 = hsv(t % 1.0)
        r2, g2, b2 = hsv((t + 0.5) % 1.0)

        set_key_rgb(buf, A_INDEX, r1, g1, b1)
        set_key_rgb(buf, B_INDEX, r2, g2, b2)

        # Write the report
        dev.write(buf)

        t += 0.01
        time.sleep(0.02)

except KeyboardInterrupt:
    print("Stopping, clearing LEDs")
    dev.write(base_payload)
    dev.close()
