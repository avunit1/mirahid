import pywinusb.hid as hid
import re

TARGET_VID = 0x258A
TARGET_PID = 0x0049

devices = hid.HidDeviceFilter(
    vendor_id=TARGET_VID,
    product_id=TARGET_PID
).get_devices()

for dev in devices:
    path = dev.device_path.lower()
    mi_match = re.search(r"&mi_(\d+)", path)
    interface = int(mi_match.group(1)) if mi_match else -1

    dev.open()
    try:
        print(
            f"VID={hex(dev.vendor_id)} "
            f"PID={hex(dev.product_id)} "
            f"IF={interface} "
            f"UsagePage={hex(dev.hid_caps.usage_page)} "
            f"Usage={hex(dev.hid_caps.usage)}"
        )
    finally:
        dev.close()
