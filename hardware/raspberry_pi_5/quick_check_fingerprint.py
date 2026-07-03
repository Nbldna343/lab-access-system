#!/usr/bin/env python3
"""
Quick Check Fingerprint Connection
Test AS608 sensor pada /dev/ttyUSB0 langsung di Raspberry Pi terminal
"""

import serial
import time
import sys

def check_sensor_connected():
    """Check apakah fingerprint sensor terhubung ke ttyUSB0"""
    
    port = '/dev/ttyUSB0'
    baudrate = 57600
    
    print("\n" + "=" * 60)
    print("  FINGERPRINT SENSOR CONNECTION CHECK")
    print("  Raspberry Pi 5 Terminal")
    print("=" * 60)
    
    # Step 1: Check port exists
    print("\n[1/4] Checking port existence...", end=" ")
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        print("✅")
    except Exception as e:
        print("❌")
        print(f"      Error: {e}")
        print(f"      Port {port} tidak ditemukan!")
        print(f"\n      Troubleshooting:")
        print(f"      $ ls -la /dev/ttyUSB*")
        print(f"      $ lsusb")
        return False
    
    # Step 2: Clear buffers
    print("[2/4] Clearing buffers...", end=" ")
    ser.reset_input_buffer()
    ser.reset_output_buffer()
    time.sleep(0.2)
    print("✅")
    
    # Step 3: Send verify password command
    print("[3/4] Sending verification command...", end=" ", flush=True)
    
    try:
        # AS608 Verify Password Command
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x13, 0x00, 0x00, 0x00, 0x00, 0x00, 0x14, 0x0D, 0x0A])
        
        ser.write(cmd)
        ser.flush()
        print("✅")
    except Exception as e:
        print("❌")
        print(f"      Error: {e}")
        ser.close()
        return False
    
    # Step 4: Wait for response
    print("[4/4] Waiting for response...", end=" ", flush=True)
    
    time.sleep(0.5)
    
    try:
        response = ser.read(100)
        
        if len(response) > 0:
            print("✅")
            
            # Parse response
            print("\n" + "-" * 60)
            print("  RESPONSE DETAILS:")
            print("-" * 60)
            
            print(f"  Bytes received: {len(response)}")
            print(f"  Hex dump: {response.hex().upper()}")
            
            # Check header
            if len(response) >= 2:
                if response[0] == 0xEF and response[1] == 0x01:
                    print(f"  Header: ✅ Valid (EF 01)")
                else:
                    print(f"  Header: ❌ Invalid ({response[0:2].hex().upper()})")
            
            # Check status
            if len(response) > 9:
                status = response[9]
                print(f"  Status: 0x{status:02X}", end="")
                
                if status == 0x00:
                    print(" (OK - Password verified)")
                elif status == 0x01:
                    print(" (EXECUTE_ERROR)")
                elif status == 0x02:
                    print(" (NO_FINGER)")
                elif status == 0x05:
                    print(" (FEATURE_FAIL)")
                elif status == 0x13:
                    print(" (INVALID_CMD)")
                else:
                    print(f" (Unknown error)")
            
            ser.close()
            return True
        else:
            print("❌")
            print(f"      No response from sensor!")
            print(f"\n      Troubleshooting:")
            print(f"      - Check wiring (TX/RX terbalik?)")
            print(f"      - Check GND connection")
            print(f"      - Check VCC = 5V")
            print(f"      - Try reverse TX/RX pins")
            ser.close()
            return False
            
    except Exception as e:
        print("❌")
        print(f"      Error reading: {e}")
        ser.close()
        return False

def get_template_count():
    """Get how many fingerprints stored"""
    
    port = '/dev/ttyUSB0'
    baudrate = 57600
    
    print("\n" + "=" * 60)
    print("  GET TEMPLATE COUNT")
    print("=" * 60)
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        
        # Get template count command
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x1D, 0x00, 0x1E, 0x0D, 0x0A])
        
        print("\nSending get template count command...", end=" ")
        ser.write(cmd)
        ser.flush()
        print("✅")
        
        time.sleep(0.3)
        response = ser.read(100)
        
        if len(response) > 12:
            template_count = (response[10] << 8) | response[11]
            print(f"Template count: {template_count}")
            print(f"Response hex: {response.hex().upper()}")
            
            ser.close()
            return template_count
        else:
            print("❌ Invalid response")
            ser.close()
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def interactive_mode():
    """Interactive test mode"""
    
    port = '/dev/ttyUSB0'
    baudrate = 57600
    
    print("\n" + "=" * 60)
    print("  INTERACTIVE TEST MODE")
    print("=" * 60)
    
    try:
        ser = serial.Serial(port, baudrate, timeout=1)
        
        print(f"\nConnected to {port} at {baudrate} baud")
        print("Commands:")
        print("  1 = Verify password")
        print("  2 = Get template count")
        print("  3 = Get image")
        print("  4 = Get system parameters")
        print("  q = Quit")
        
        while True:
            cmd_input = input("\nEnter command: ").strip().lower()
            
            if cmd_input == 'q':
                break
            elif cmd_input == '1':
                cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x13, 0x00, 0x00, 0x00, 0x00, 0x00, 0x14, 0x0D, 0x0A])
                ser.write(cmd)
                ser.flush()
                time.sleep(0.3)
                resp = ser.read(100)
                print(f"Response: {resp.hex().upper()}")
            elif cmd_input == '2':
                cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x1D, 0x00, 0x1E, 0x0D, 0x0A])
                ser.write(cmd)
                ser.flush()
                time.sleep(0.3)
                resp = ser.read(100)
                if len(resp) > 12:
                    count = (resp[10] << 8) | resp[11]
                    print(f"Templates: {count}")
                print(f"Response: {resp.hex().upper()}")
            elif cmd_input == '3':
                cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x01, 0x00, 0x04, 0x0D, 0x0A])
                print("Place finger on sensor...")
                ser.write(cmd)
                ser.flush()
                time.sleep(1)
                resp = ser.read(100)
                print(f"Response: {resp.hex().upper()}")
            elif cmd_input == '4':
                cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x0F, 0x00, 0x12, 0x0D, 0x0A])
                ser.write(cmd)
                ser.flush()
                time.sleep(0.3)
                resp = ser.read(100)
                print(f"Response ({len(resp)} bytes): {resp.hex().upper()}")
            else:
                print("Invalid command!")
        
        ser.close()
        
    except Exception as e:
        print(f"Error: {e}")

def main():
    
    print("\n" + "=" * 60)
    print("  FINGERPRINT SENSOR QUICK CHECK")
    print("  Raspberry Pi 5 - USB to TTL")
    print("=" * 60)
    
    print("\nPort: /dev/ttyUSB0")
    print("Baudrate: 57600")
    
    # Quick check
    if check_sensor_connected():
        print("\n" + "=" * 60)
        print("  ✅ SENSOR CONNECTED AND RESPONDING!")
        print("=" * 60)
        
        # Get template count
        count = get_template_count()
        if count is not None:
            print(f"\n✅ Fingerprints stored: {count}")
        
        # Ask next steps
        print("\n" + "-" * 60)
        print("Next steps:")
        print("  1. Run register_fingerprint.py to add new fingerprint")
        print("  2. Update register_fingerprint.py with port: /dev/ttyUSB0")
        print("  3. Test verify mode in main.py")
        print("-" * 60)
        
    else:
        print("\n" + "=" * 60)
        print("  ❌ SENSOR NOT RESPONDING")
        print("=" * 60)
        
        print("\nTroubleshooting checklist:")
        print("  [ ] USB adapter plugged in?")
        print("  [ ] ls -la /dev/ttyUSB* returns /dev/ttyUSB0?")
        print("  [ ] Wiring correct? (TX→RX, RX→TX, GND, VCC)")
        print("  [ ] Power 5V ada?")
        print("  [ ] GND terhubung?")
        print("\nTry:")
        print("  1. Unplug and replug USB adapter")
        print("  2. Reverse TX/RX pins")
        print("  3. Check with multimeter (VCC = 5V, GND = 0V)")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
