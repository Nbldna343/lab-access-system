#!/usr/bin/env python3
"""
Test script untuk debug AS608 Fingerprint Sensor
Jalankan: python test_fingerprint.py
"""

import sys
import time

def detect_baudrate(serial_port):
    """Detect correct baud rate untuk AS608"""
    from pyfingerprint.pyfingerprint import PyFingerprint
    
    baud_rates = [57600, 9600, 115200, 19200, 38400]
    
    for baudrate in baud_rates:
        try:
            sensor = PyFingerprint(serial_port, baudrate, 0xFFFFFFFF, 0x00000000)
            if sensor.verifyPassword():
                return baudrate, sensor
        except:
            pass
    
    return None, None

def test_serial_port():
    """Test koneksi serial port"""
    print("[TEST 1] Cek Serial Port")
    print("=" * 50)
    
    import serial
    
    ports_to_try = [
        '/dev/serial0',
        '/dev/ttyAMA0',
        '/dev/ttyS0',
    ]
    
    for port in ports_to_try:
        try:
            print(f"  Mencoba {port}...", end=" ")
            ser = serial.Serial(port, 57600, timeout=1)
            print("✅ TERBUKA")
            ser.close()
            return port
        except Exception as e:
            print(f"❌ {str(e)[:30]}")
    
    print("\n❌ Tidak ada serial port yang bisa dibuka!")
    print("   Cek: ls -l /dev/serial* /dev/ttyAMA* /dev/ttyS*")
    return None


def test_fingerprint_sensor(serial_port):
    """Test koneksi ke AS608 sensor"""
    print("\n[TEST 2] Koneksi AS608 Sensor")
    print("=" * 50)
    
    try:
        from pyfingerprint.pyfingerprint import PyFingerprint
        print("  ✅ PyFingerprint library loaded")
    except ImportError:
        print("  ❌ PyFingerprint tidak terinstall!")
        print("     Jalankan: pip install pyfingerprint")
        return False
    
    # Try multiple baud rates
    baud_rates = [57600, 9600, 115200, 19200, 38400]
    
    for baudrate in baud_rates:
        try:
            print(f"  Coba baudrate {baudrate}...", end=" ")
            sensor = PyFingerprint(serial_port, baudrate, 0xFFFFFFFF, 0x00000000)
            
            if sensor.verifyPassword():
                print("✅ OK")
                
                print("  Template count...", end=" ")
                count = sensor.getTemplateCount()
                print(f"✅ {count} templates")
                
                print(f"\n  ✅ AS608 SIAP! (Baud rate: {baudrate})")
                return True
            
        except Exception as e:
            print(f"❌")
    
    print("\n  ❌ Tidak bisa connect ke sensor dengan baud rate apapun")
    print(f"\n  Troubleshooting:")
    print(f"  1. Cek kabel TX/RX (mungkin terbalik):")
    print(f"     Raspberry Pi GPIO14 (TX) → AS608 RX")
    print(f"     Raspberry Pi GPIO15 (RX) → AS608 TX")
    print(f"  2. Coba reverse kabel TX/RX jika masih gagal")
    print(f"  3. Verifikasi GND juga terhubung")
    print(f"  4. Cek /boot/firmware/config.txt: enable_uart=1")
    print(f"  5. Coba: stty -F {serial_port} 57600")
    return False


def test_fingerprint_scan(serial_port):
    """Test scan fingerprint"""
    print("\n[TEST 3] Test Scan Fingerprint")
    print("=" * 50)
    
    try:
        # Detect correct baud rate
        print("  Detect baud rate...", end=" ")
        baudrate, sensor = detect_baudrate(serial_port)
        
        if not sensor:
            print("❌")
            print("  ❌ Tidak bisa connect ke AS608!")
            return False
        
        print(f"✅ ({baudrate} baud)")
        
        print("  ⏳ Tempel jari ke sensor (timeout 10 detik)...")
        print("  Waiting", end="")
        
        start_time = time.time()
        timeout = 10
        
        while time.time() - start_time < timeout:
            print(".", end="", flush=True)
            try:
                if sensor.readImage():
                    print(" ✅ TERBACA!")
                    
                    # Convert image
                    print("  Convert image...", end=" ")
                    sensor.convertImage(0x01)
                    print("✅")
                    
                    # Search template
                    print("  Cari di database...", end=" ")
                    position, accuracy = sensor.searchTemplate()
                    
                    if position >= 0:
                        print(f"✅ COCOK! Slot: {position}, Accuracy: {accuracy}")
                    else:
                        print(f"❌ Tidak cocok (accuracy: {accuracy})")
                    
                    return True
            except Exception as e:
                pass
            
            time.sleep(0.5)
        
        print(" ❌ TIMEOUT")
        print("  Pastikan jari ditempel dengan benar")
        return False
        
    except Exception as e:
        print(f"❌ {str(e)}")
        return False


def test_fingerprint_enroll(serial_port):
    """Test enrollment fingerprint"""
    print("\n[TEST 4] Test Enrollment (Daftar Jari)")
    print("=" * 50)
    
    try:
        # Detect correct baud rate
        print("  Detect baud rate...", end=" ")
        baudrate, sensor = detect_baudrate(serial_port)
        
        if not sensor:
            print("❌")
            print("  ❌ Tidak bisa connect ke AS608!")
            return False
        
        print(f"✅ ({baudrate} baud)")
        
        # Step 1: Read first image
        print("  [1] Tempel jari pertama kali...", end=" ")
        start_time = time.time()
        while time.time() - start_time < 15:
            if sensor.readImage():
                print("✅")
                break
            time.sleep(0.5)
        else:
            print("❌ TIMEOUT")
            return False
        
        # Step 2: Convert first image
        print("  [2] Convert image...", end=" ")
        sensor.convertImage(0x01)
        print("✅")
        
        # Step 3: Check if already exists
        print("  [3] Cek sudah terdaftar...", end=" ")
        position, accuracy = sensor.searchTemplate()
        if position >= 0:
            print(f"⚠️  Sudah ada di slot {position}!")
            return False
        print("✅ Baru")
        
        # Step 4: Wait for finger removal
        print("  [4] Angkat jari, tunggu 2 detik...", end=" ")
        time.sleep(2)
        print("✅")
        
        # Step 5: Read second image
        print("  [5] Tempel jari yang sama sekali lagi...", end=" ")
        start_time = time.time()
        while time.time() - start_time < 15:
            if sensor.readImage():
                print("✅")
                break
            time.sleep(0.5)
        else:
            print("❌ TIMEOUT")
            return False
        
        # Step 6: Convert second image
        print("  [6] Convert image...", end=" ")
        sensor.convertImage(0x02)
        print("✅")
        
        # Step 7: Create & store template
        print("  [7] Create template...", end=" ")
        sensor.createTemplate()
        print("✅")
        
        print("  [8] Store template...", end=" ")
        position = sensor.storeTemplate()
        print(f"✅ Stored at slot {position}")
        
        print(f"\n  ✅ ENROLLMENT BERHASIL! Fingerprint ID: {position}")
        print(f"\n  💡 Update config.py dengan baud rate: {baudrate}")
        return True
        
    except Exception as e:
        print(f"❌ {str(e)}")
        return False


def main():
    print("\n" + "=" * 50)
    print("  AS608 FINGERPRINT SENSOR TEST")
    print("=" * 50)
    
    # Test 1: Serial Port
    serial_port = test_serial_port()
    if not serial_port:
        print("\n❌ Test gagal: serial port tidak ditemukan")
        sys.exit(1)
    
    # Test 2: Sensor Connection & detect baudrate
    if not test_fingerprint_sensor(serial_port):
        print("\n❌ Test gagal: sensor tidak terdeteksi")
        print("\n💡 Kemungkinan masalah:")
        print("  1. TX/RX kabel terbalik (coba tukar GPIO14 ↔ GPIO15)")
        print("  2. GND tidak terhubung")
        print("  3. Cek /boot/firmware/config.txt: enable_uart=1")
        sys.exit(1)
    
    # Detect correct baud rate
    print("\n  Detecting correct baud rate...", end=" ")
    baudrate, _ = detect_baudrate(serial_port)
    if baudrate:
        print(f"✅ {baudrate} baud")
        print(f"\n  💡 UPDATE config.py:")
        print(f"     fingerprint_baudrate: int = {baudrate}")
    
    # Test 3: Scan
    if not test_fingerprint_scan(serial_port):
        print("\n⚠️  Scan test gagal (mungkin belum ada template)")
    
    # Offer enrollment test
    print("\n" + "=" * 50)
    response = input("Mau test enrollment (daftar jari baru)? (y/n): ").strip().lower()
    if response == 'y':
        test_fingerprint_enroll(serial_port)
    
    print("\n" + "=" * 50)
    print("✅ Testing selesai!")
    print("=" * 50 + "\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing dihentikan oleh user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
