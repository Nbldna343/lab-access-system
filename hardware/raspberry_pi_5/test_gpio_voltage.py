#!/usr/bin/env python3
"""
Test GPIO voltage and configuration untuk debug sensor
"""
import os
import subprocess
import time

def run_cmd(cmd):
    """Run command dan return output"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        return result.stdout.strip()
    except:
        return None

def test_gpio_config():
    """Cek GPIO configuration"""
    print("\n[1] GPIO Configuration")
    print("=" * 50)
    
    # Check if GPIO14 and GPIO15 are available
    print("  Checking GPIO allocation...")
    
    # List GPIO status
    result = run_cmd("cat /proc/device-tree/aliases | grep uart")
    if result:
        print(f"  {result}")
    
    # Check boot config
    print("\n  Checking /boot/firmware/config.txt...")
    result = run_cmd("grep -E 'uart|gpio' /boot/firmware/config.txt")
    if result:
        for line in result.split('\n'):
            if line.strip() and not line.strip().startswith('#'):
                print(f"    {line}")
    else:
        print("    ⚠️  Harus ada: enable_uart=1")
    
    # Check if device tree says GPIO14/15 is UART
    print("\n  Device tree info:")
    result = run_cmd("ls -la /dev/serial* /dev/ttyAMA* 2>/dev/null")
    if result:
        print(f"  {result}")

def test_voltage():
    """Test voltage dengan i2cdetect atau gpioinfo"""
    print("\n[2] Check Voltage & Hardware")
    print("=" * 50)
    
    # Try gpioinfo jika available
    print("  GPIO Information:")
    result = run_cmd("gpioinfo gpiochip0 2>/dev/null | head -20")
    if result:
        print(result)
    else:
        print("    gpioinfo not available")
    
    # Check power pins
    print("\n  Power pins check:")
    print("    Cek apakah power dari jumper/breadboard stable")
    print("    Required: 5V untuk AS608 VCC")
    print("    Required: GND connected (CRITICAL!)")

def test_uart_loopback():
    """Test UART dengan loopback (TX ke RX)"""
    print("\n[3] UART Loopback Test")
    print("=" * 50)
    
    print("  ⚠️  Untuk test ini, temporary connect GPIO14 → GPIO15")
    print("  (TX ke RX untuk loopback test)\n")
    
    import serial
    
    try:
        ser = serial.Serial('/dev/serial0', 57600, timeout=2)
        
        # Send test data
        test_data = b"LOOPBACK_TEST_123"
        print(f"  Sending: {test_data}")
        ser.write(test_data)
        
        time.sleep(0.5)
        
        # Try to receive
        received = ser.read(len(test_data))
        
        if received == test_data:
            print(f"  ✅ Loopback works! UART functional")
            return True
        elif received:
            print(f"  ⚠️  Got response but not same: {received}")
        else:
            print(f"  ❌ No loopback response")
        
        ser.close()
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    return False

def test_sensor_power():
    """Check if sensor is powered"""
    print("\n[4] Check Sensor Power Status")
    print("=" * 50)
    
    print("  ⚠️  Untuk test ini, you need:")
    print("  1. Multimeter atau power probe")
    print("  2. Measure voltage at AS608:")
    print("     - VCC pin: harus 5V (tegangan DC)")
    print("     - GND pin: reference untuk ground")
    print("     - RX pin: monitoring untuk activity")
    print("\n  Jika menggunakan multimeter:")
    print("    - Pastikan power supply dalam keadaan menyala")
    print("    - Ukur tegangan VCC ke GND seharusnya ~5V DC")
    print("    - Ukur tegangan setiap GPIO pin")

def test_dmesg_for_errors():
    """Check kernel messages for UART errors"""
    print("\n[5] Kernel Messages")
    print("=" * 50)
    
    result = run_cmd("dmesg | grep -i 'uart\\|serial\\|gpio' | tail -10")
    if result:
        print("  Recent UART/GPIO messages:")
        for line in result.split('\n'):
            print(f"    {line}")
    else:
        print("  No recent UART/GPIO messages")

def test_overlay_status():
    """Check device tree overlays"""
    print("\n[6] Device Tree Overlays")
    print("=" * 50)
    
    result = run_cmd("cat /proc/device-tree/overlays 2>/dev/null")
    if result:
        print(f"  {result}")
    else:
        print("  No overlays info available")
    
    # Check raspi-config if available
    result = run_cmd("cat /proc/cmdline | grep -o 'uart[^= ]*'")
    if result:
        print(f"  {result}")

def main():
    print("\n" + "=" * 50)
    print("  AS608 GPIO/VOLTAGE DEBUG")
    print("=" * 50)
    
    test_gpio_config()
    test_voltage()
    test_uart_loopback()
    test_sensor_power()
    test_dmesg_for_errors()
    test_overlay_status()
    
    print("\n" + "=" * 50)
    print("  NEXT STEPS")
    print("=" * 50)
    print("""
  Jika semua test di atas gagal:
  
  1️⃣  PALING PENTING: Cek PHYSICAL CONNECTIONS
      - Pastikan GND BENAR-BENAR TERHUBUNG ke Raspberry Pi GND
      - Pastikan VCC 5V tersedia
      - Cek dengan multimeter
  
  2️⃣  Coba dengan oscilloscope (jika ada):
      - Probe GPIO14 (TX)
      - Lihat apakah ada signal saat program berjalan
      - Expected: TTL serial data (0V/5V pulses)
  
  3️⃣  Alternative approach:
      - Coba pakai USB to Serial adapter (CH340/FT232) sebagai bridge
      - Lebih mudah untuk troubleshoot
      - Bisa langsung connect ke laptop untuk testing
  
  4️⃣  Cek sensor status:
      - Apakah ada LED di sensor? Nyala tidak?
      - Coba reset sensor (power cycle)
      - Cek apakah sensor compatible dengan 3.3V atau perlu 5V
    """)
    print("=" * 50 + "\n")

if __name__ == "__main__":
    main()
