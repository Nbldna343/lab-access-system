#!/usr/bin/env python3
"""
Test GPIO14/15 physical connection - loopback test
Connect GPIO14 (TX) directly to GPIO15 (RX) untuk verify UART working
"""
import serial
import time

def test_uart_loopback():
    """
    Test UART loopback:
    1. Connect GPIO14 to GPIO15 directly (TX to RX)
    2. Send data from TX
    3. Read data from RX
    4. If received == sent, UART working!
    """
    
    print("\n" + "=" * 50)
    print("  UART LOOPBACK TEST")
    print("=" * 50)
    
    print("""
  INSTRUCTIONS:
  1. Disconnect sensor dari Raspberry Pi
  2. Hubungkan GPIO14 (TX) langsung ke GPIO15 (RX)
     (Pin jumper atau kabel langsung)
  3. Run test ini
  4. Jika data terima == data kirim, UART OK!
    """)
    
    input("Press ENTER when GPIO14-GPIO15 connected: ")
    
    try:
        port = '/dev/ttyAMA0'
        baudrate = 57600
        
        print(f"\nOpening {port} at {baudrate} baud...")
        ser = serial.Serial(port, baudrate, timeout=2)
        
        # Test data
        test_data = b"LOOPBACK_TEST_UART0_GPIO14_GPIO15_OK"
        
        print(f"Sending ({len(test_data)} bytes): {test_data}")
        ser.write(test_data)
        ser.flush()
        
        time.sleep(0.5)
        
        # Read back
        print("Reading response...")
        received = ser.read(len(test_data))
        
        print(f"Received ({len(received)} bytes): {received}")
        
        ser.close()
        
        if received == test_data:
            print("\n✅✅✅ SUCCESS! UART0 (GPIO14/15) WORKING!")
            print("Problem is NOT with Raspberry Pi UART")
            print("Problem is either:")
            print("  1. Sensor not powered")
            print("  2. Sensor wiring (VCC/GND)")
            print("  3. Sensor broken")
            return True
        else:
            print(f"\n❌ Mismatch!")
            print(f"  Sent:     {test_data.hex()}")
            print(f"  Received: {received.hex()}")
            print("UART0 may not be working correctly")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_sensor_power_pins():
    """Guide untuk cek sensor power"""
    print("\n" + "=" * 50)
    print("  SENSOR POWER CHECK")
    print("=" * 50)
    
    print("""
  Gunakan multimeter untuk cek:
  
  1. VCC pin (usually red):
     Measure: VCC to GND
     Expected: ~5V DC (or 3.3V if 3.3V module)
     
  2. GND pin (usually black):
     Measure: GND to any GND reference
     Expected: 0V
  
  3. TX pin (data from sensor):
     Measure: TX to GND
     Expected: Should see voltage pulses during activity
  
  4. RX pin (data to sensor):
     Measure: RX to GND
     Expected: Should pulse ~5V when sending commands
    """)

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  AS608 SENSOR TROUBLESHOOTING")
    print("=" * 50)
    
    # First test UART itself
    if test_uart_loopback():
        print("\nUART working! So problem is sensor side...")
        test_sensor_power_pins()
    else:
        print("\nUART not working. Cek config.txt atau GPIO pins...")
