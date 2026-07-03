# ⚡ QUICK START - USB to TTL ke Raspberry Pi

## 3 Step Setup (5 Menit)

### Step 1️⃣: Sambungkan Wiring

```
USB to TTL Adapter    AS608 Sensor
GND (hitam)    →      GND (PIN 1)
VCC (merah)    →      VCC (PIN 2) - 5V
TX (putih)     →      RX (PIN 3)
RX (hijau)     →      TX (PIN 4)

Plug USB adapter → Raspberry Pi USB port
```

---

### Step 2️⃣: Detect Port (Di Raspberry Pi)

SSH ke Raspberry Pi:

```bash
ssh nabila@10.85.28.30
cd ~/labaccess_controller
source .venv/bin/activate

# Run auto-detect
python detect_usb_sensor.py
```

Output akan terlihat seperti:

```
[STEP 1] Scanning for USB serial ports...
  ✅ Found 1 port(s):
     - /dev/ttyUSB0

[STEP 2] Testing for AS608 sensor...
  Testing /dev/ttyUSB0... ✅ SENSOR FOUND!

[STEP 3] Getting sensor info...

✅ SUCCESS!

Port: /dev/ttyUSB0
Baudrate: 57600
Templates stored: 5

Sensor: AS608 WORKING ✅
```

**Catat port-nya:** `/dev/ttyUSB0` (atau ttyUSB1, ttyACM0, dll)

---

### Step 3️⃣: Update & Run Program

Edit register_fingerprint.py:

```bash
nano register_fingerprint.py
```

Cari line:
```python
finger = AS608(port='/dev/ttyAMA0', baudrate=57600)
```

Ubah ke (sesuai hasil detect):
```python
finger = AS608(port='/dev/ttyUSB0', baudrate=57600)
```

Save (Ctrl+X, Y, Enter)

Jalankan:

```bash
python register_fingerprint.py
```

Output:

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
> 1

Mendaftarkan sidik jari pada ID 1...
Tempelkan jari...
Gambar berhasil diambil
Angkat jari...
Tempelkan jari yang sama lagi...
Gambar kedua berhasil diambil

✅ SUKSES! Sidik jari ID 1 berhasil disimpan!
```

---

## ✅ Done!

Fingerprint sudah terdaftar. Sekarang bisa:
- Test verify di main.py
- Integrate dengan website
- Deploy ke production

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Port tidak terdeteksi | Cek `lsusb`, port USB adapter ada? |
| Sensor tidak respond | Cek wiring (TX/RX terbalik?) |
| "Permission denied" | `sudo usermod -a -G dialout $USER` |
| Sensor respond tapi error | Cek VCC 5V, GND terhubung |

---

## File References

- `detect_usb_sensor.py` - Auto-detect USB port
- `register_fingerprint.py` - Main registration program
- `USB_ADAPTER_RASPBERRY_PI.md` - Detailed guide

Done! 🚀
