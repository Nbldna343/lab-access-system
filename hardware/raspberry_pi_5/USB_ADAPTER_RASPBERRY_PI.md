# USB to TTL Adapter Langsung ke Raspberry Pi USB Port

## Setup & Wiring

### Komponen
- USB to TTL adapter (CH340, FT232, dll)
- AS608 fingerprint sensor
- 4 kabel jumper female-to-female
- Raspberry Pi 5

---

## 🔧 Wiring (USB Adapter → AS608 Sensor)

```
USB Adapter Pin    AS608 Sensor Pin
─────────────────────────────────────
GND (black)    →   GND (PIN 1)
VCC (red)      →   VCC (PIN 2) - 5V
TX (white)     →   RX (PIN 3)
RX (green)     →   TX (PIN 4)
```

---

## 📋 Step-by-Step Setup

### Step 1: Sambungkan Wiring Fisik (2 menit)

1. **Disconnect sensor dari GPIO14/15 Raspberry Pi**

2. **Hubungkan 4 kabel jumper:**
   ```
   Adapter GND  → Sensor GND (PIN 1)
   Adapter VCC  → Sensor VCC (PIN 2) - 5V
   Adapter TX   → Sensor RX (PIN 3)
   Adapter RX   → Sensor TX (PIN 4)
   ```

3. **Plug USB adapter ke USB port Raspberry Pi**
   - Gunakan salah satu dari 4 USB port di belakang
   - Atau gunakan USB hub jika perlu

---

### Step 2: Detect USB Serial Port di Raspberry Pi (2 menit)

SSH ke Raspberry Pi:

```bash
ssh nabila@10.85.28.30
# atau: ssh raspberry@192.168.1.X
```

Cek port serial baru:

```bash
# Lihat semua serial port
ls -la /dev/ttyUSB*
ls -la /dev/ttyACM*
```

Output akan terlihat seperti:
```
crw-rw---- 1 root dialout 188, 0 Jun 24 10:30 /dev/ttyUSB0
```

**Catat port-nya:** `/dev/ttyUSB0` atau `/dev/ttyUSB1` dll

---

### Step 3: Test Koneksi Sensor (2 menit)

Di Raspberry Pi, buat test script:

```bash
cd ~/labaccess_controller
nano test_usb_sensor.py
```

Copy paste code ini:

```python
#!/usr/bin/env python3
import serial
import time

# Ganti ttyUSB0 sesuai hasil ls -la di atas
port = '/dev/ttyUSB0'
baudrate = 57600

print(f"Testing {port} at {baudrate} baud...")

try:
    ser = serial.Serial(port, baudrate, timeout=1)
    
    # Command: Verify password
    cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x13, 0x00, 0x00, 0x00, 0x00, 0x00, 0x14, 0x0D, 0x0A])
    
    print(f"Sending command...")
    ser.write(cmd)
    ser.flush()
    
    time.sleep(0.3)
    
    response = ser.read(100)
    
    if len(response) > 0:
        print(f"✅ Response received ({len(response)} bytes)!")
        print(f"Hex: {response.hex()}")
        
        if response[9] == 0x00:
            print(f"✅ SENSOR WORKING!")
        else:
            print(f"⚠️  Got response but status: {response[9]}")
    else:
        print(f"❌ No response from sensor")
    
    ser.close()
    
except Exception as e:
    print(f"❌ Error: {e}")
```

Save (Ctrl+X, Y, Enter)

Jalankan:

```bash
source .venv/bin/activate
python test_usb_sensor.py
```

Expected output:
```
✅ Response received (12 bytes)!
✅ SENSOR WORKING!
```

---

### Step 4: Update register_fingerprint.py dengan USB Port

Edit file:

```bash
nano register_fingerprint.py
```

Cari line:

```python
finger = AS608(port='/dev/ttyAMA0', baudrate=57600)
```

Ubah ke:

```python
finger = AS608(port='/dev/ttyUSB0', baudrate=57600)
```

(Ganti ttyUSB0 sesuai hasil Step 2)

Save (Ctrl+X, Y, Enter)

---

### Step 5: Test Registrasi Fingerprint

```bash
source .venv/bin/activate
python register_fingerprint.py
```

Expected output:
```
============================================================
  SISTEM PENDAFTARAN FINGERPRINT AS608
  Raspberry Pi 5
============================================================

🔌 Initializing sensor...
Initializing sensor... ✅
Verifying sensor... ✅
Sensor fingerprint ditemukan!

Masukkan ID fingerprint (1-127) atau 'q' untuk keluar:
```

Ketik ID (misal: 1), Enter

Ikuti prompts untuk tempel jari 2x

---

## ✅ Checklist

- [ ] USB adapter sudah terhubung ke sensor (4 kabel)
- [ ] USB adapter sudah terhubung ke Raspberry Pi USB port
- [ ] Jalankan `ls -la /dev/ttyUSB*` → ada hasil
- [ ] Jalankan `test_usb_sensor.py` → ✅ WORKING
- [ ] Update `register_fingerprint.py` dengan port yang benar
- [ ] Jalankan `register_fingerprint.py` → bisa input ID
- [ ] Tempel jari 2x → ✅ Saved!

---

## Troubleshooting

### `/dev/ttyUSB0` tidak muncul
```bash
# Cek dmesg
dmesg | grep -i ttyUSB

# Cek Device Manager / lsusb
lsusb

# Coba unplug/replug USB adapter
```

### Sensor tidak respond
- Cek wiring ulang (TX/RX mungkin terbalik)
- Cek GND connection (penting!)
- Cek VCC 5V dengan multimeter

### "Permission denied" saat buka port
```bash
# Tambah user ke dialout group
sudo usermod -a -G dialout $USER

# Logout dan login lagi
logout
```

---

## File References

- `register_fingerprint.py` - Main program (update port-nya)
- `test_usb_sensor.py` - Quick test (create di Rpi)

---

## Advantages vs GPIO

✅ **USB to TTL lebih baik:**
- Tidak ada conflict dengan Bluetooth
- Baud rate detection automatic
- Lebih mudah debugging
- Bisa dipindah-pindah ke device lain

---

Done! Setup-nya simple aja:

1. Wiring USB adapter → Sensor
2. Plug ke Raspberry Pi USB port
3. Detect port (`ls -la /dev/ttyUSB*`)
4. Update register_fingerprint.py
5. Run program!

Udah ready? 🚀
