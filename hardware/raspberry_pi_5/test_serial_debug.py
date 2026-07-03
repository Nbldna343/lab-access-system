#!/usr/bin/env python3
"""
Deep serial port debugging untuk AS608
"""
import serial
import time
import sys

def test_stty_command():
    """Test dengan stty command"""
    print("\n[1] Test STTY Command")
    print("=" * 50)
    
    import os
    
    print("  Testing: stty -F /dev/serial0 57600")
    result = os.system("stty -F /dev/serial0 57600 2>&1")
    
    if result == 0:
        print("  ✅ STTY command sukses")
        return True
    else:
        print("  ❌ STTY command gagal")
        return False

def test_serial_raw(port, baudrate):
    """Test raw serial communication"""
    print(f"\n[2] Test Raw Serial ({baudrate} baud)")
    print("=" * 50)
    
    try:
        # Buka serial port
        print(f"  Membuka {port}...", end=" ")
        ser = serial.Serial(port, baudrate, timeout=1)
        print("✅")
        
        # Send AT command (generic test)
        print(f"  Send AT command...", end=" ")
        ser.write(b"AT\r\n")
        time.sleep(0.5)
        
        response = ser.read_all()
        if response:
            print(f"✅ Got response ({len(response)} bytes)")
            print(f"  Response (hex): {response.hex()}")
            print(f"  Response (raw): {response}")
            return True
        else:
            print("❌ No response")
            
        # Coba baca raw bytes
        print(f"  Flush buffer...", end=" ")
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        print("✅")
        
        print(f"  Waiting for incoming data (5 sec)...")
        start = time.time()
        data = b""
        while time.time() - start < 5:
            chunk = ser.read(1)
            if chunk:
                data += chunk
                print(f"    Byte: {chunk.hex()} ({chunk})")
        
        if data:
            print(f"  ✅ Received {len(data)} bytes:")
            print(f"    Hex: {data.hex()}")
            return True
        else:
            print(f"  ❌ No incoming data")
        
        ser.close()
        return False
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_as608_protocol(port, baudrate):
    """Test AS608 specific protocol"""
    print(f"\n[3] Test AS608 Protocol ({baudrate} baud)")
    print("=" * 50)
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        
        # AS608 command to get system params
        # Format: [EF 01] [AABB CCDD] [command] [checksum] [0D 0A]
        # Get system params command
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x05, 0x0D, 0x0D, 0x0D])
        
        print(f"  Send AS608 GetSystemParams command...")
        print(f"  Command (hex): {cmd.hex()}")
        
        ser.write(cmd)
        time.sleep(1)
        
        response = ser.read_all()
        
        if response:
            print(f"  ✅ Got response ({len(response)} bytes)")
            print(f"  Response (hex): {response.hex()}")
            
            # Check for valid AS608 header
            if response.startswith(bytes([0xEF, 0x01])):
                print("  ✅ Valid AS608 header detected!")
                return True
            else:
                print("  ❌ Response doesn't start with AS608 header (EF 01)")
                return False
        else:
            print("  ❌ No response")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_serial_ports():
    """Test multiple serial ports"""
    print("\n[0] Test Available Serial Ports")
    print("=" * 50)
    
    ports = ['/dev/serial0', '/dev/ttyAMA0', '/dev/ttyS0', '/dev/ttyUSB0']
    
    for port in ports:
        try:
            ser = serial.Serial(port, 57600, timeout=0.1)
            print(f"  {port} ✅ OPEN")
            ser.close()
        except:
            print(f"  {port} ❌ NOT AVAILABLE")

def main():
    print("\n" + "=" * 50)
    print("  AS608 SERIAL DEBUG TEST")
    print("=" * 50)
    
    # Test serial ports
    test_serial_ports()
    
    # Test stty
    test_stty_command()
    
    # Test raw serial at different baud rates
    port = '/dev/serial0'
    baud_rates = [57600, 9600, 115200, 19200, 38400]
    
    for br in baud_rates:
        if test_serial_raw(port, br):
            break
    
    # If we found working baudrate, test AS608 protocol
    print("\n[4] Summary")
    print("=" * 50)
    print("  ⚠️  Jika semua test gagal:")
    print("  1. Pastikan GND terhubung (sangat penting!)")
    print("  2. Cek voltage: VCC harus 5V")
    print("  3. Cek wiring: GPIO14→RX, GPIO15→TX")
    print("  4. Coba reverse TX/RX")
    print("  5. Cek enable_uart=1 di /boot/firmware/config.txt")
    print("=" * 50 + "\n")

if __name__ == "__main__":
    main()
