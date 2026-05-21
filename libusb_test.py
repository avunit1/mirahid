#!/usr/bin/env python3
"""
AQIRYS Keyboard RGB Control using libusb
"""

import usb.core
import usb.util
import time
import sys

VENDOR_ID = 0x258a
PRODUCT_ID = 0x0049

def find_keyboard():
    """Find the keyboard using libusb"""
    print("Searching for keyboard with libusb...")
    
    # Find all devices with our VID/PID
    devices = list(usb.core.find(find_all=True, idVendor=VENDOR_ID, idProduct=PRODUCT_ID))
    
    if not devices:
        print("No devices found!")
        return None
    
    print(f"Found {len(devices)} device(s)")
    
    # Try each device
    for i, dev in enumerate(devices):
        print(f"\nDevice {i+1}:")
        print(f"  Bus: {dev.bus}, Address: {dev.address}")
        
        # Try to read device descriptor
        try:
            # Get string descriptors
            manufacturer = usb.util.get_string(dev, dev.iManufacturer)
            product = usb.util.get_string(dev, dev.iProduct)
            print(f"  Manufacturer: {manufacturer}")
            print(f"  Product: {product}")
            
            # Check configurations
            for cfg in dev:
                print(f"  Configuration {cfg.bConfigurationValue}:")
                for intf in cfg:
                    print(f"    Interface {intf.bInterfaceNumber}: "
                          f"Class {intf.bInterfaceClass:#04x}, "
                          f"Subclass {intf.bInterfaceSubClass:#04x}, "
                          f"Protocol {intf.bInterfaceProtocol:#04x}")
            
            return dev
            
        except Exception as e:
            print(f"  Error reading device info: {e}")
    
    return None

def send_color_report(dev, key_id, r, g, b):
    """Send a color report using control transfer"""
    # Create the report (387 bytes)
    report = bytearray(387)
    
    # Header
    report[0:4] = [0x01, 0x00, 0x7b, 0x01]
    
    # Add color entries
    offset = 4
    
    if r > 0:
        report[offset:offset+6] = [
            (key_id >> 8) & 0xFF,  # Key ID high
            key_id & 0xFF,         # Key ID low
            0x00,                  # Red channel
            r,                     # Red value
            0x00, 0x00             # Effect bytes
        ]
        offset += 6
    
    if g > 0:
        report[offset:offset+6] = [
            (key_id >> 8) & 0xFF,
            key_id & 0xFF,
            0x04,                  # Green channel
            g,
            0x00, 0x00
        ]
        offset += 6
    
    if b > 0:
        report[offset:offset+6] = [
            (key_id >> 8) & 0xFF,
            key_id & 0xFF,
            0x08,                  # Blue channel
            b,
            0x00, 0x00
        ]
    
    # Send SET_REPORT control transfer
    # bmRequestType: 0x21 (Host to device, Class, Interface)
    # bRequest: 0x09 (SET_REPORT)
    # wValue: 0x030B (Report Type 3, Report ID 0x0B)
    # wIndex: 0x0001 (Interface 1)
    try:
        dev.ctrl_transfer(
            0x21,           # bmRequestType
            0x09,           # bRequest
            0x030B,         # wValue
            0x0001,         # wIndex
            report          # Data
        )
        return True
    except Exception as e:
        print(f"Control transfer error: {e}")
        return False

def main():
    print("=" * 60)
    print("AQIRYS Keyboard Test with libusb")
    print("=" * 60)
    
    # Find keyboard
    dev = find_keyboard()
    if not dev:
        print("\nKeyboard not found or cannot access.")
        print("Make sure:")
        print("1. Keyboard is connected")
        print("2. libusb driver installed with Zadig")
        print("3. Running as Administrator")
        return
    
    print("\nTrying to send RGB commands...")
    print("Press Ctrl+C to stop")
    
    try:
        # Detach kernel driver if needed (not on Windows)
        try:
            if dev.is_kernel_driver_active(1):
                dev.detach_kernel_driver(1)
        except:
            pass  # Windows doesn't have this
        
        # Set configuration
        dev.set_configuration()
        
        # A key ID
        KEY_A_ID = 0x0b09
        
        # Toggle A key red
        state = True
        cycle = 0
        
        while True:
            cycle += 1
            
            if state:
                print(f"\nCycle {cycle}: Setting A key to RED")
                success = send_color_report(dev, KEY_A_ID, 255, 0, 0)
            else:
                print(f"\nCycle {cycle}: Turning A key OFF")
                success = send_color_report(dev, KEY_A_ID, 0, 0, 0)
            
            if success:
                print("  Command sent successfully")
            else:
                print("  Failed to send command")
                break
            
            state = not state
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nStopping...")
        # Turn off LED
        send_color_report(dev, KEY_A_ID, 0, 0, 0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    # Run as admin check
    try:
        import ctypes
        if not ctypes.windll.shell32.IsUserAnAdmin():
            print("WARNING: Run as Administrator for best results!")
            print("Press Enter to continue anyway...")
            input()
    except:
        pass
    
    main()