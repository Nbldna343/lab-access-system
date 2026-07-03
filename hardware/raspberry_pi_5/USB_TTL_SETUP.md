# USB to TTL Adapter Setup untuk AS608 Fingerprint Sensor

## Komponen yang Dibutuhkan
- USB to TTL adapter (CH340, FT232, atau PL2303)
- Kabel jumper female-to-female (minimal 4 buah)
- Power supply 5V (atau gunakan dari adapter)
- AS608 fingerprint sensor
- Laptop Windows

---

## Wiring Diagram

```
USB to TTL Adapter          AS608 Sensor
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
GND (black)    ────────→   GND (hitam)
VCC (red)      ────────→   VCC (merah) - 5V
TX (white)     ────────→   RX (putih)
RX (green)     ────────→   TX (hijau)

Notes:
- TX dari adapter → RX sensor
- RX dari adapter → TX sensor
- GND HARUS terhubung!
- VCC harus 5V
```

---

## Step 1: Hubungkan Wiring Fisik

1. **Disconnect sensor dari Raspberry Pi** (jika masih terhubung)
2. **Hubungkan kabel jumper:**
   ```
   Adapter GND  → Sensor GND
   Adapter VCC  → Sensor VCC (pastikan 5V!)
   Adapter TX   → Sensor RX
   Adapter RX   → Sensor TX
   ```
3. **Plug adapter ke USB port laptop Windows**

---

## Step 2: Identify COM Port di Windows

1. **Buka Device Manager:**
   - Press `Win + X` → Device Manager
   - Atau: Settings → Bluetooth & devices → USB devices

2. **Cari "USB to UART Bridge Controller" atau "CH340":**
   - Catat COM port-nya (misal: COM3, COM4, dll)
   - Jika tidak terdeteksi, install driver:
     - CH340: https://github.com/WCHSoftware/ch340/releases
     - FT232: https://ftdichip.com/drivers/

3. **Test connection:**
   ```powershell
   mode COM3  # Ganti COM3 dengan COM port Anda
   ```

---

## Step 3: Install Python Serial Library (jika belum)

Di laptop Windows, buka PowerShell:

```powershell
pip install pyserial
```

---

## Step 4: Test Sensor dengan Python

Copy file berikut ke laptop: `test_usb_ttl.py`

Kemudian jalankan:

```powershell
cd C:\Users\[YourUsername]\Downloads  # atau path dimana file berada
python test_usb_ttl.py
```

Script akan:
1. ✅ Detect COM port otomatis
2. ✅ Send AS608 command
3. ✅ Lihat response dari sensor
4. ✅ Hitung template tersimpan
5. ✅ Test scan fingerprint

---

## Step 5: Interpretasi Hasil

**Jika berhasil (sensor RESPOND):**
```
✅ Found COM port: COM3
✅ Connected to sensor!
✅ Template count: 5
✅ SENSOR WORKING!
```

Berarti:
- ✅ Sensor baik-baik saja
- ✅ Problem dengan Raspberry Pi UART atau wiring
- ✅ Lanjut test di Raspberry Pi dengan USB adapter

**Jika GAGAL (sensor NO RESPONSE):**
```
❌ No response from sensor
```

Berarti:
- ❌ Cek wiring lagi (TX/RX mungkin terbalik)
- ❌ Cek power (5V harus ada)
- ❌ Sensor mungkin rusak
- ❌ Coba reverse TX/RX

---

## Troubleshooting

### COM port tidak terdeteksi
- Restart laptop
- Install driver CH340/FT232
- Coba port USB lain
- Cek Device Manager untuk error

### Response tidak valid
- Pastikan baud rate 57600 (script sudah set ini)
- Reverse TX/RX pins
- Cek GND connection (PENTING!)
- Cek voltage dengan multimeter (VCC harus 5V)

### Sensor sudah terdeteksi di Raspberry Pi sebelumnya?
- Cek baud rate yang digunakan saat itu
- Update config.py jika berbeda

---

## Next Steps (Setelah Berhasil di USB to TTL)

1. **Jika USB to TTL BERHASIL:**
   - Sensor OK! Problem di Raspberry Pi
   - Cek ulang wiring Raspberry Pi
   - Coba reverse GPIO14↔GPIO15
   - Atau gunakan USB to TTL ke Raspberry Pi (lebih mudah)

2. **Jika USB to TTL GAGAL:**
   - Cek power dengan multimeter
   - Cek wiring physical
   - Sensor mungkin rusak
   - Coba sensor lain atau SSH ke Raspberry Pi untuk verify ulang

