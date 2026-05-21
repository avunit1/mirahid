#!/usr/bin/env python3
"""
Windows Keyboard LED Controller using HID API
Toggles the A key between red and off every second
"""

import pywinusb.hid as hid
import time
import sys

# Keyboard specifications
VENDOR_ID = 0x258a
PRODUCT_ID = 0x0049
REPORT_ID = 0x0b  # Individual key color control

# Key ID for A key (discovered from captures)
KEY_A_ID = 0x0b09

# Color channels
RED_CHANNEL = 0x00
GREEN_CHANNEL = 0x04
BLUE_CHANNEL = 0x08

class KeyboardController:
    def __init__(self):
        self.device = None
        
    def find_keyboard(self):
        """Find the keyboard HID device"""
        print("Searching for keyboard...")
        
        # Get all devices with our Vendor/Product ID
        all_devices = hid.HidDeviceFilter(vendor_id=VENDOR_ID, product_id=PRODUCT_ID).get_devices()
        
        if not all_devices:
            print(f"No devices found with Vendor ID: 0x{VENDOR_ID:04x}, Product ID: 0x{PRODUCT_ID:04x}")
            return False
        
        print(f"Found {len(all_devices)} device(s). Trying to find the RGB interface...")
        
        # Try to find the device that supports feature reports (likely the RGB interface)
        for i, device in enumerate(all_devices):
            try:
                print(f"\nTrying device {i+1}: {device.product_name}")
                
                # Open the device
                device.open()
                
                # Try to get feature report capabilities
                # The RGB interface should support sending feature reports
                if hasattr(device, 'send_feature_report'):
                    # Test if we can send a small feature report
                    test_report = bytearray(65)  # Small test report
                    test_report[0] = REPORT_ID
                    
                    try:
                        # Try to send a feature report
                        result = device.send_feature_report(test_report)
                        print(f"  ✓ Can send feature reports")
                        self.device = device
                        return True
                    except:
                        print(f"  ✗ Cannot send feature reports")
                        device.close()
                else:
                    print(f"  ✗ No send_feature_report method")
                    device.close()
                    
            except Exception as e:
                print(f"  ✗ Error: {e}")
                if device.is_opened():
                    device.close()
        
        print("\nCould not find a device that accepts feature reports.")
        print("This might be the wrong interface or the device needs a different approach.")
        return False
    
    def create_color_report(self, key_id, r, g, b):
        """
        Create a HID feature report for setting key colors (388 bytes)
        
        Structure:
        - Byte 0: Report ID (0x0B)
        - Bytes 1-387: Report data
        """
        report = bytearray(388)  # Report ID + 387 bytes
        
        # Report ID
        report[0] = REPORT_ID
        
        # Header (starting at offset 1)
        report[1:5] = [0x01, 0x00, 0x7b, 0x01]  # Fixed header
        # Bytes 5-14 are zero (padding)
        
        offset = 15  # Start after Report ID and header
        
        # Add red channel if r > 0
        if r > 0:
            report[offset:offset+6] = [
                (key_id >> 8) & 0xFF,  # Key ID high byte
                key_id & 0xFF,         # Key ID low byte
                RED_CHANNEL,           # Red channel
                r,                     # Red value
                0x00, 0x00             # Effect bytes (static)
            ]
            offset += 6
        
        # Add green channel if g > 0
        if g > 0:
            report[offset:offset+6] = [
                (key_id >> 8) & 0xFF,
                key_id & 0xFF,
                GREEN_CHANNEL,
                g,
                0x00, 0x00
            ]
            offset += 6
        
        # Add blue channel if b > 0
        if b > 0:
            report[offset:offset+6] = [
                (key_id >> 8) & 0xFF,
                key_id & 0xFF,
                BLUE_CHANNEL,
                b,
                0x00, 0x00
            ]
            offset += 6
        
        return bytes(report)
    
    def send_color(self, key_id, r, g, b):
        """Send a color report to the keyboard"""
        if not self.device:
            print("No device connected!")
            return False
        
        try:
            # Create the report
            report = self.create_color_report(key_id, r, g, b)
            
            # Send the feature report
            result = self.device.send_feature_report(report)
            
            if result:
                # print(f"Successfully sent color report: R={r}, G={g}, B={b}")
                return True
            else:
                print("Failed to send color report")
                return False
                
        except Exception as e:
            print(f"Error sending color report: {e}")
            return False
    
    def toggle_a_key(self, state):
        """Toggle A key LED state"""
        if state:
            # Turn A key red
            success = self.send_color(KEY_A_ID, 255, 0, 0)
            if success:
                return "RED"
        else:
            # Turn A key off
            success = self.send_color(KEY_A_ID, 0, 0, 0)
            if success:
                return "OFF"
        
        return None
    
    def close(self):
        """Close the device connection"""
        if self.device and self.device.is_opened():
            self.device.close()
            print("Device closed.")

def main():
    """Main function to toggle A key LED"""
    print("=" * 60)
    print("Windows Keyboard LED Controller - A Key Blinker")
    print("=" * 60)
    
    # Create controller
    controller = KeyboardController()
    
    try:
        # Find and connect to keyboard
        if not controller.find_keyboard():
            print("\nFailed to connect to keyboard.")
            print("\nTroubleshooting:")
            print("1. Try running as Administrator (right-click -> Run as Administrator)")
            print("2. Try a different USB port")
            print("3. Close any keyboard control software")
            print("4. Try unplugging and replugging the keyboard")
            return 1
        
        print("\n✓ Connected to keyboard!")
        print("Starting A key LED toggle...")
        print("Press Ctrl+C to stop")
        print("-" * 50)
        
        state = True  # Start with red
        cycle_count = 0
        
        try:
            while True:
                cycle_count += 1
                
                # Toggle the A key LED
                result = controller.toggle_a_key(state)
                if result:
                    print(f"Cycle {cycle_count}: A key = {result}")
                else:
                    print(f"Cycle {cycle_count}: Failed to set color")
                
                # Toggle state for next cycle
                state = not state
                
                # Wait 1 second
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\nStopping...")
        
        # Turn off A key when exiting
        print("Turning off A key before exiting...")
        controller.toggle_a_key(False)
        
        print("\nDone!")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        # Always close the device
        controller.close()
    
    return 0

if __name__ == "__main__":
    # Check if running as administrator (not required but recommended)
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        if not is_admin:
            print("NOTE: Running as Administrator might improve reliability.")
            print("Right-click on Command Prompt/PowerShell and select 'Run as Administrator'")
            print("Then navigate to this folder and run: python akeyredtest.py")
            print("\nPress Enter to continue anyway...")
            input()
    except:
        pass
    
    sys.exit(main())