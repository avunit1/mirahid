#!/usr/bin/env python3
"""
Direct Windows HID API access
"""

import subprocess
import time
import sys
import os

def create_powershell_script():
    """Create a PowerShell script to test HID communication"""
    
    ps_script = r"""
# PowerShell script to test HID communication with AQIRYS keyboard
$ErrorActionPreference = "Stop"

Write-Host "Searching for AQIRYS keyboard (VID: 258A, PID: 0049)..."

# Get all HID devices
$devices = Get-PnpDevice -Class HID | Where-Object { 
    $_.InstanceId -match "VID_258A.*PID_0049" -or 
    $_.InstanceId -match "VID_258a.*PID_0049"
}

if (-not $devices) {
    Write-Host "No AQIRYS keyboard found!"
    Write-Host "Make sure:"
    Write-Host "1. Keyboard is connected"
    Write-Host "2. Running as Administrator"
    Write-Host "3. Try different USB port"
    exit 1
}

Write-Host "Found $($devices.Count) AQIRYS device(s)`n"

# Try each device
foreach ($device in $devices) {
    Write-Host "========================================"
    Write-Host "Testing device: $($device.FriendlyName)"
    Write-Host "Instance ID: $($device.InstanceId)"
    
    # Convert instance ID to device path
    $devicePath = "\\\\.\\" + $device.InstanceId.Replace("\", "#")
    Write-Host "Device Path: $devicePath"
    
    try {
        # Try to open the device
        Write-Host "Trying to open device..."
        $fileStream = [System.IO.File]::OpenWrite($devicePath)
        Write-Host "  SUCCESS: Device opened!"
        
        # Test 1: Try 64-byte report (common HID output report size)
        Write-Host "`nTest 1: Sending 64-byte report..."
        $report64 = [byte[]]::new(64)
        
        # Add some data
        $report64[0] = 0x00  # Some devices don't use report ID in write
        $report64[1] = 0x01
        $report64[2] = 0x00
        $report64[3] = 0x7B
        $report64[4] = 0x01
        
        # A key red
        $report64[15] = 0x0B   # Key ID high
        $report64[16] = 0x09   # Key ID low
        $report64[17] = 0x00   # Red channel
        $report64[18] = 0xFF   # Red value = 255
        
        $fileStream.Write($report64, 0, $report64.Length)
        Write-Host "  Sent 64 bytes. Check if A key is RED..."
        Start-Sleep -Seconds 2
        
        # Turn off
        $report64[18] = 0x00
        $fileStream.Write($report64, 0, $report64.Length)
        Write-Host "  Turned off"
        Start-Sleep -Seconds 1)
        
        # Test 2: Try 65-byte report (with report ID)
        Write-Host "`nTest 2: Sending 65-byte report with Report ID 0x0B..."
        $report65 = [byte[]]::new(65)
        $report65[0] = 0x0B  # Report ID
        
        # Copy the same data starting at position 1
        for ($i = 0; $i -lt 64; $i++) {
            $report65[$i + 1] = $report64[$i]
        }
        
        $fileStream.Write($report65, 0, $report65.Length)
        Write-Host "  Sent 65 bytes. Check if A key is RED..."
        Start-Sleep -Seconds 2
        
        # Turn off
        $report65[19] = 0x00  # Note: offset is +1 because of report ID
        $fileStream.Write($report65, 0, $report65.Length)
        Write-Host "  Turned off"
        
        # Close the stream
        $fileStream.Close()
        
        Write-Host "`n✅ SUCCESS: This device accepted commands!"
        Write-Host "Device Path: $devicePath"
        Write-Host "Use this path for future communication."
        
        # Ask user if it worked
        $response = Read-Host "`nDid the A key light up red? (Y/N)"
        if ($response -eq 'Y' -or $response -eq 'y') {
            Write-Host "🎉 Excellent! We found the working interface!"
            Write-Host "Saving device info to working_device.txt..."
            "Working Device Path: $devicePath" | Out-File -FilePath "working_device.txt"
            exit 0
        } else {
            Write-Host "❌ This device didn't control the LED. Trying next device..."
        }
        
    } catch {
        Write-Host "  ERROR: $_"
        Write-Host "  This device didn't work. Trying next..."
    }
    
    Write-Host ""
}

Write-Host "`n========================================"
Write-Host "❌ No working device found."
Write-Host "========================================"
Write-Host "`nTroubleshooting steps:"
Write-Host "1. Run PowerShell as Administrator"
Write-Host "2. Close all keyboard software (Armoury Crate, iCue, etc.)"
Write-Host "3. Try different USB ports"
Write-Host "4. Unplug and replug the keyboard"
Write-Host "5. Try on a different computer"
exit 1
"""
    
    # Save the PowerShell script
    with open("test_keyboard.ps1", "w", encoding="utf-8") as f:
        f.write(ps_script)
    
    print("Created PowerShell script: test_keyboard.ps1")
    return "test_keyboard.ps1"

def run_powershell_script(script_name):
    """Run the PowerShell script"""
    print("\n" + "="*60)
    print("RUNNING KEYBOARD TEST")
    print("="*60)
    print("\nInstructions:")
    print("1. Watch your keyboard's A key")
    print("2. The script will try to make it flash RED")
    print("3. Answer 'Y' if it works, 'N' if it doesn't")
    print("\nStarting test in 3 seconds...")
    time.sleep(3)
    
    try:
        # Run PowerShell script
        result = subprocess.run(
            ["powershell", "-ExecutionPolicy", "Bypass", "-File", script_name],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        print("\n" + "="*60)
        print("SCRIPT OUTPUT:")
        print("="*60)
        print(result.stdout)
        
        if result.stderr:
            print("\nERRORS:")
            print(result.stderr)
            
    except subprocess.TimeoutExpired:
        print("\nScript timed out after 30 seconds")
    except Exception as e:
        print(f"\nError running script: {e}")

def main():
    print("="*60)
    print("AQIRYS Keyboard LED Control Test")
    print("="*60)
    
    # Check if running as admin
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
        if not is_admin:
            print("\n⚠️  WARNING: Not running as Administrator!")
            print("This script needs admin rights to access HID devices.")
            print("\nPlease:")
            print("1. Close this window")
            print("2. Right-click on PowerShell or Command Prompt")
            print("3. Select 'Run as Administrator'")
            print("4. Navigate to this folder")
            print("5. Run: python keyboard_test.py")
            print("\nPress Enter to exit...")
            input()
            sys.exit(1)
    except:
        print("\n⚠️  Could not check admin status. Continuing anyway...")
    
    # Create and run PowerShell script
    script_name = create_powershell_script()
    
    print(f"\nPowerShell script created: {script_name}")
    print("\nRunning the test...")
    
    run_powershell_script(script_name)
    
    # Check if we found a working device
    if os.path.exists("working_device.txt"):
        print("\n" + "="*60)
        print("🎉 SUCCESS! Found working device!")
        print("="*60)
        with open("working_device.txt", "r") as f:
            print(f.read())
        print("\nNext steps:")
        print("1. Use this device path in your Python scripts")
        print("2. You now know the correct communication method")
    else:
        print("\n" + "="*60)
        print("❌ No working device found.")
        print("="*60)
        
        print("\nNext things to try:")
        print("1. Make sure you're running as Administrator")
        print("2. Close ALL keyboard control software")
        print("3. Try a different USB port")
        print("4. The keyboard might need specific initialization")
        
        print("\nWould you like to try a different approach?")
        print("We can try sending different data patterns...")
        response = input("Continue? (Y/N): ")
        
        if response.lower() == 'y':
            try_different_patterns()

def try_different_patterns():
    """Try sending different data patterns"""
    print("\n" + "="*60)
    print("Trying different data patterns...")
    print("="*60)
    
    patterns = [
        # Pattern 1: Simple 8-byte command
        bytes([0x0B, 0x01, 0x00, 0x7B, 0x01, 0x0B, 0x09, 0xFF]),
        # Pattern 2: 16 bytes
        bytes([0x0B, 0x01, 0x00, 0x7B, 0x01] + [0x00]*3 + 
               [0x0B, 0x09, 0x00, 0xFF, 0x00, 0x00]),
        # Pattern 3: 32 bytes
        bytes([0x0B, 0x01, 0x00, 0x7B, 0x01] + [0x00]*10 +
               [0x0B, 0x09, 0x00, 0xFF, 0x00, 0x00] + [0x00]*11),
        # Pattern 4: Exact from capture (first 32 bytes)
        bytes([
            0x0B, 0x01, 0x00, 0x7B, 0x01, 0x0B, 0x09, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0x00, 0x00,
            0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
            0x00, 0x00
        ])
    ]
    
    print("\nWe'll try sending different byte patterns.")
    print("Watch your keyboard for any LED activity...")
    
    # Try to find HID devices using pywinusb
    try:
        import pywinusb.hid as hid
        
        VENDOR_ID = 0x258a
        PRODUCT_ID = 0x0049
        
        all_devices = hid.HidDeviceFilter(vendor_id=VENDOR_ID, product_id=PRODUCT_ID).get_devices()
        
        if not all_devices:
            print("No devices found with pywinusb")
            return
        
        print(f"\nFound {len(all_devices)} device(s) with pywinusb")
        
        for device_num, device in enumerate(all_devices):
            print(f"\n--- Testing Device {device_num + 1}: {device.product_name} ---")
            
            try:
                device.open()
                
                for pattern_num, pattern in enumerate(patterns):
                    print(f"\n  Pattern {pattern_num + 1} ({len(pattern)} bytes):")
                    
                    # Try as feature report
                    try:
                        result = device.send_feature_report(pattern)
                        if result:
                            print(f"    Sent as feature report")
                            time.sleep(1)
                    except:
                        print(f"    Failed as feature report")
                    
                    # Try to find output reports
                    output_reports = device.find_output_reports()
                    if output_reports:
                        for report in output_reports:
                            try:
                                # Need to match expected size
                                data = bytearray(report.get_max_data_length())
                                data[:len(pattern)] = pattern[:len(data)]
                                report.send(data)
                                print(f"    Sent via output report ID {report.report_id}")
                                time.sleep(1)
                            except:
                                pass
                
                device.close()
                
            except Exception as e:
                print(f"  Error with device: {e}")
                
    except ImportError:
        print("pywinusb not available. Install with: pip install pywinusb")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()