import pywinusb.hid as hid

# Your keyboard's Vendor and Product ID
VENDOR_ID = 0x258a
PRODUCT_ID = 0x0049

# Find the keyboard
print("Searching for keyboard...")
all_devices = hid.HidDeviceFilter(vendor_id=VENDOR_ID, product_id=PRODUCT_ID).get_devices()

if all_devices:
    print(f"Found {len(all_devices)} device(s)")
    for device in all_devices:
        print(f"  - {device.vendor_name} - {device.product_name}")
else:
    print("No keyboard found. Make sure:")
    print("1. Keyboard is connected")
    print("2. WinUSB driver is installed via Zadig")
    print("3. Run as Administrator")