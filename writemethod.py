#!/usr/bin/env python3
"""
Try using write() method instead of send_feature_report()
"""

import pywinusb.hid as hid
import time

VENDOR_ID = 0x258a
PRODUCT_ID = 0x0049

def test_write_method():
    """Test using the write() method for output reports"""
    print("Testing write() method...")
    
    all_devices = hid.HidDeviceFilter(vendor_id=VENDOR_ID, product_id=PRODUCT_ID).get_devices()
    
    if not all_devices:
        print("No devices found!")
        return
    
    device = all_devices[0]
    
    try:
        device.open()
        
        # First, let's see what output reports are available
        output_reports = device.find_output_reports()
        
        if not output_reports:
            print("No output reports found. Trying raw write...")
            
            # Try writing raw data
            # Common HID output report sizes: 64, 65, 32 bytes
            for size in [64, 65, 32, 128, 256, 512]:
                print(f"\nTrying write with {size} bytes...")
                
                # Create test data
                data = bytearray(size)
                data[0] = 0x00  # Sometimes first byte is report ID, sometimes not
                data[1:5] = [0x01, 0x00, 0x7b, 0x01]
                
                # Only add A key red if there's enough space
                if size >= 21:
                    data[15:21] = [0x0b, 0x09, 0x00, 255, 0x00, 0x00]
                
                try:
                    # Try to write
                    bytes_written = device.write(data)
                    print(f"  Wrote {bytes_written} bytes")
                    
                    if bytes_written > 0:
                        print(f"  Check if A key turned red!")
                        time.sleep(2)
                        
                        # Try to turn off
                        if size >= 19:
                            data[18] = 0
                            device.write(data)
                            print(f"  Sent off command")
                        
                        break
                        
                except Exception as e:
                    print(f"  Error: {e}")
        
        else:
            print(f"Found {len(output_reports)} output reports")
            for i, report in enumerate(output_reports):
                print(f"\nTrying output report {i+1} (ID: {report.report_id})")
                
                # Try different sizes
                for size in [64, 65, 128, 256, 512]:
                    data = bytearray(size)
                    data[0] = report.report_id
                    data[1:5] = [0x01, 0x00, 0x7b, 0x01]
                    
                    if size >= 21:
                        data[15:21] = [0x0b, 0x09, 0x00, 255, 0x00, 0x00]
                    
                    try:
                        result = report.send(data)
                        print(f"  Sent {size} bytes: {result}")
                        
                        if result:
                            print(f"  Check keyboard!")
                            time.sleep(2)
                            
                            # Turn off
                            if size >= 19:
                                data[18] = 0
                                report.send(data)
                            
                            break
                            
                    except Exception as e:
                        print(f"  Error with size {size}: {e}")
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if device.is_opened():
            device.close()

def main():
    print("Testing write() method for AQIRYS keyboard")
    test_write_method()

if __name__ == "__main__":
    main()