#!/usr/bin/env python3
"""
Debug UART routing dan test raw bytes
"""
import os
import subprocess
import serial
import time

def test_uart_mapping():
    """Check which UART device maps to GPIO14/15"""
    print("\n[1] Check UART Device Mapping")
    print("=" * 50)
    
    # Check device tree
    print("  Device tree aliases:")
    result = subprocess.run("cat /proc/device-tree/aliases | grep uart", 
                          shell=True, capture_output=True, text=True)
    if result.stdout:
        print(f"  {result.stdout.strip()}")
    
    # Check pinctrl info
    print("\n  GPIO14/15 pinctrl info:")
    result = subprocess.run("cat /proc/device-tree/uart0/status 2>/dev/null || echo 'N/A'", 
                          shell=True, capture_output=True, text=True)
    print(f"  {result.stdout.strip()}")
    
    # List all tty devices
    print("\n  Available tty devices:")
    result = subprocess.run("ls -la /dev/tty* | grep -E 'serial|AMA|S0'", 
                          shell=True, capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        if line:
            print(f"    {line}")

def test_dmesg_uart():
    """Check dmesg for UART messages"""
    print("\n[2] Check Kernel UART Initialization")
    print("=" * 50)
    
    result = subprocess.run("dmesg | grep -i 'uart\\|pl011\\|amba' | tail -20", 
                          shell=True, capture_output=True, text=True)
    if result.stdout:
        for line in result.stdout.split('\n'):
            if line:
                print(f"  {line}")
    else:
        print("  No UART messages in dmesg")

def test_config_txt():
    """Check /boot/firmware/config.txt"""
    print("\n[3] Check /boot/firmware/config.txt")
    print("=" * 50)
    
    result = subprocess.run("grep -E 'uart|gpio|disable' /boot/firmware/config.txt | grep -v '^#'", 
                          shell=True, capture_output=True, text=True)
    
    print("  Active UART settings:")
    if result.stdout:
        for line in result.stdout.split('\n'):
            if line:
                print(f"    {line}")
    else:
        print("    (none found)")
    
    # Check if enable_uart=1 exists
    result = subprocess.run("grep 'enable_uart=1' /boot/firmware/config.txt", 
                          shell=True, capture_output=True)
    if result.returncode == 0:
        print("  ✅ enable_uart=1 found")
    else:
        print("  ⚠️  enable_uart=1 NOT FOUND - this might be the issue!")

def test_raw_serial_with_hex_dump():
    """Test serial with hex dump of bytes"""
    print("\n[4] Test Raw Serial Bytes (57600)")
    print("=" * 50)
    
    # Use /dev/ttyAMA0 directly (UART0 on GPIO14/15)
    port = '/dev/ttyAMA0'
    
    try:
        print(f"  Opening {port}...")
        ser = serial.Serial(port, 57600, timeout=2)
        print(f"  ✅ Opened")
        
        # Clear buffers
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        
        # Send raw AS608 command bytes
        # Command: Get system parameters
        # Format simplified: EF 01 FFFFFFFF 01 00 03 05 0D 0D 0D
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x05, 0x0D, 0x0D, 0x0D])
        
        print(f"  Send command (hex): {cmd.hex().upper()}")
        print(f"  Send command (bytes): {' '.join(f'{b:02X}' for b in cmd)}")
        
        ser.write(cmd)
        ser.flush()
        time.sleep(0.5)
        
        # Read response
        print(f"\n  Waiting for response (timeout 2 sec)...")
        response = b""
        start = time.time()
        
        while time.time() - start < 2:
            chunk = ser.read(1)
            if chunk:
                response += chunk
                print(f"    Byte {len(response)}: {chunk.hex().upper()} ({chunk})")
            else:
                time.sleep(0.01)
        
        if response:
            print(f"\n  ✅ RECEIVED {len(response)} bytes")
            print(f"  Hex dump: {response.hex().upper()}")
            print(f"  Raw: {response}")
            
            # Check for AS608 header
            if response[0:2] == bytes([0xEF, 0x01]):
                print("  ✅ VALID AS608 HEADER!")
                return True
            else:
                print(f"  ❌ No valid header (expected EF 01, got {response[0:2].hex().upper()})")
        else:
            print(f"  ❌ NO RESPONSE received")
        
        ser.close()
        return False
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def test_strace_serial():
    """Monitor actual serial calls with strace"""
    print("\n[5] Monitor Serial Communication")
    print("=" * 50)
    
    print("  ⚠️  Testing serial communication at OS level...")
    
    # Try to see if anything is reading/writing to /dev/serial0
    result = subprocess.run("fuser /dev/serial0 2>/dev/null || echo 'Not in use'", 
                          shell=True, capture_output=True, text=True)
    print(f"  Process using /dev/serial0: {result.stdout.strip()}")
    
    # Check actual device node
    result = subprocess.run("ls -la /dev/serial0 /dev/ttyAMA0 2>/dev/null", 
                          shell=True, capture_output=True, text=True)
    print(f"\n  Device nodes:")
    for line in result.stdout.split('\n'):
        if line:
            print(f"    {line}")

def main():
    print("\n" + "=" * 50)
    print("  UART ROUTING DEBUG")
    print("=" * 50)
    
    test_uart_mapping()
    test_dmesg_uart()
    test_config_txt()
    test_raw_serial_with_hex_dump()
    test_strace_serial()
    
    print("\n" + "=" * 50)
    print("  TROUBLESHOOTING GUIDE")
    print("=" * 50)
    print("""
  If /dev/serial0 is NOT responding but /dev/ttyAMA0 IS:
    → /dev/serial0 might be reserved for Bluetooth or console
    → Use /dev/ttyAMA0 instead in your code
  
  If BOTH fail:
    → Check: cat /boot/firmware/config.txt | grep -E 'uart|gpio'
    → Should have: enable_uart=1
    → Should NOT have: dtoverlay=disable-bt
  
  To enable UART on GPIO14/15:
    → sudo raspi-config → Interface Options → Serial Port
    → Or edit /boot/firmware/config.txt:
       enable_uart=1
    → Then reboot: sudo reboot
  
  If still failing:
    → Check GPIO14/15 with: gpioinfo gpiochip0 | grep -E "GPIO 14|GPIO 15"
    → Verify with multimeter: VCC should be 5V, GND should be 0V
    """)
    print("=" * 50 + "\n")

if __name__ == "__main__":
    main()
