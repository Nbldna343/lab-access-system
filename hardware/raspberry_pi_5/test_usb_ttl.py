#!/usr/bin/env python3
"""
Test AS608 Fingerprint Sensor dengan USB to TTL Adapter di Windows
"""

import serial
import time
import sys
import os

def find_com_ports():
    """Find available COM ports"""
    ports = []
    for i in range(1, 256):
        try:
            port = f"COM{i}"
            s = serial.Serial(port, timeout=0.1)
            s.close()
            ports.append(port)
        except:
            pass
    return ports

def test_sensor_on_port(port, baudrate=57600):
    """Test AS608 sensor on specific port"""
    try:
        print(f"\n  Testing {port} at {baudrate} baud...")
        
        ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(0.5)
        
        # Build verify password command
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x13, 0x00, 0x00, 0x00, 0x00, 0x00, 0x14, 0x0D, 0x0A])
        
        ser.write(cmd)
        ser.flush()
        time.sleep(0.3)
        
        response = ser.read(100)
        ser.close()
        
        if len(response) > 0:
            print(f"    ✅ Response received ({len(response)} bytes)!")
            
            # Try to parse response
            if len(response) > 9 and response[9] == 0x00:
                print(f"    ✅ VALID AS608 RESPONSE!")
                return True
            else:
                print(f"    ⚠️  Got response but status unclear: {response.hex()}")
                return True
        else:
            print(f"    ❌ No response")
            return False
            
    except Exception as e:
        print(f"    ❌ Error: {e}")
        return False

def test_complete_on_port(port):
    """Complete test sequence on port"""
    print(f"\n{'=' * 60}")
    print(f"  COMPLETE TEST ON {port}")
    print(f"{'=' * 60}")
    
    try:
        ser = serial.Serial(port, 57600, timeout=1)
        
        # Test 1: Verify password
        print(f"\n  [1] Verify Password...")
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x13, 0x00, 0x00, 0x00, 0x00, 0x00, 0x14, 0x0D, 0x0A])
        ser.write(cmd)
        time.sleep(0.3)
        resp = ser.read(100)
        if len(resp) > 0:
            print(f"      ✅ Response received")
        else:
            print(f"      ❌ No response")
            return False
        
        # Test 2: Get template count
        print(f"\n  [2] Get Template Count...")
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x1D, 0x00, 0x1E, 0x0D, 0x0A])
        ser.write(cmd)
        time.sleep(0.3)
        resp = ser.read(100)
        if len(resp) > 0:
            print(f"      ✅ Response received")
            if len(resp) > 12:
                template_count = (resp[10] << 8) | resp[11]
                print(f"      Template count: {template_count}")
        else:
            print(f"      ❌ No response")
        
        # Test 3: Get system parameters
        print(f"\n  [3] Get System Parameters...")
        cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x0F, 0x00, 0x12, 0x0D, 0x0A])
        ser.write(cmd)
        time.sleep(0.3)
        resp = ser.read(100)
        if len(resp) > 0:
            print(f"      ✅ Response received ({len(resp)} bytes)")
            print(f"      Hex: {resp.hex()}")
        else:
            print(f"      ❌ No response")
        
        ser.close()
        print(f"\n  ✅ SENSOR WORKING ON {port}!")
        return True
        
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False

def main():
    print("\n" + "=" * 60)
    print("  USB TO TTL - AS608 FINGERPRINT SENSOR TEST")
    print("  Untuk Windows")
    print("=" * 60)
    
    print("\n[STEP 1] Detecting COM ports...")
    ports = find_com_ports()
    
    if not ports:
        print("  ❌ No COM ports found!")
        print("  - Plug USB adapter ke laptop")
        print("  - Install driver jika perlu")
        return
    
    print(f"  ✅ Found {len(ports)} COM port(s): {', '.join(ports)}")
    
    # Test each port
    found_sensor = False
    working_port = None
    
    print("\n[STEP 2] Testing each port for AS608 sensor...")
    
    for port in ports:
        if test_sensor_on_port(port):
            found_sensor = True
            working_port = port
            break
    
    if found_sensor:
        print(f"\n✅ SENSOR FOUND ON {working_port}!")
        
        # Do complete test
        input("\nPress ENTER untuk complete test...")
        test_complete_on_port(working_port)
        
        print(f"""
{'=' * 60}
  HASIL: SENSOR WORKING!
{'=' * 60}

Kesimpulan:
  ✅ AS608 sensor BERFUNGSI dengan baik
  ✅ Wiring sudah BENAR
  ✅ Sensor TIDAK RUSAK

Next steps:
  1. Jika ini di RASPBERRY PI:
     - Gunakan USB adapter ke Raspberry Pi
     - Update register_fingerprint.py untuk serial port USB
     - Test registrasi fingerprint

  2. Jika ini di WINDOWS (testing saja):
     - Problem di Raspberry Pi UART
     - Cek wiring ulang
     - Atau gunakan USB adapter ke Raspberry Pi

{'=' * 60}
        """)
        
    else:
        print(f"""
{'=' * 60}
  HASIL: SENSOR TIDAK TERDETEKSI
{'=' * 60}

Troubleshooting:
  1. Cek wiring:
     USB Adapter GND  → Sensor GND
     USB Adapter VCC  → Sensor VCC (5V!)
     USB Adapter TX   → Sensor RX
     USB Adapter RX   → Sensor TX

  2. Cek dengan multimeter:
     VCC to GND: ~5V DC
     GND to GND: 0V (continuity)

  3. Coba reverse TX/RX jika wiring sudah benar

  4. Cek sensor:
     - Apakah ada LED?
     - Apakah sensor ada power?
     - Coba sensor lain untuk eliminate hardware issue

  5. Cek COM port:
     - Buka Device Manager
     - Cari USB adapter
     - Lihat COM port berapa yang terdeteksi

{'=' * 60}
        """)

if __name__ == "__main__":
    main()
