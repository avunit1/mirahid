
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
