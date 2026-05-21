#!/usr/bin/env python3
"""
Simple test to check if USB libraries are working
"""

print("Testing USB library installation...")

# Try importing
try:
    import usb.core
    print("✓ pyusb is installed")
    PUSB_AVAILABLE = True
except ImportError:
    print("✗ pyusb NOT installed")
    PUSB_AVAILABLE = False

try:
    import pywinusb.hid as hid
    print("✓ pywinusb is installed")
    HID_AVAILABLE = True
except ImportError:
    print("✗ pywinusb NOT installed")
    HID_AVAILABLE = False

if not PUSB_AVAILABLE and not HID_AVAILABLE:
    print("\nERROR: No USB libraries found!")
    print("\nTo install:")
    print("1. Open Command Prompt as Administrator")
    print("2. Run: pip install pyusb pywinusb")
    print("\nIf pip is not found, use full path:")
    print(r'C:\Users\ediba\AppData\Local\Programs\Python\Python313\Scripts\pip.exe install pyusb pywinusb')
else:
    print("\n✓ Libraries are installed correctly!")
    print("You can now run the keyboard control script.")