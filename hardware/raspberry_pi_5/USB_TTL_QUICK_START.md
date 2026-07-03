# QUICK START - USB to TTL Test untuk AS608

## ⚡ 5 Menit Setup

### Yang Dibutuhkan
- [ ] USB to TTL adapter (CH340 atau FT232)
- [ ] AS608 fingerprint sensor
- [ ] 4 kabel jumper female-to-female
- [ ] Laptop Windows
- [ ] Python 3.7+ (dengan pyserial)

---

## 📋 Wiring Checklist

```
USB Adapter Pin    Color    AS608 Pin      Color
─────────────────────────────────────────────────
GND                Black  → GND (PIN 1)    Hitam
VCC (5V)           Red    → VCC (PIN 2)    Merah
TX (Output)        White  → RX (PIN 3)     Putih
RX (Input)         Green  → TX (PIN 4)     Hijau
```

**PENTING:**
- ✅ GND HARUS terhubung
- ✅ VCC harus 5V (periksa dengan multimeter)
- ✅ TX dari adapter → RX sensor (DATA FLOW)
- ✅ RX dari adapter → TX sensor (DATA FLOW)

---

## 🔧 Setup Steps (5 menit)

### 1️⃣ Sambungkan Wiring (1 menit)
```
1. Disconnect sensor dari Raspberry Pi
2. Hubungkan 4 kabel jumper sesuai tabel di atas
3. Plug USB adapter ke laptop
```

### 2️⃣ Cari COM Port (1 menit)
```powershell
# Buka Device Manager (Win + X → Device Manager)
# Lihat Ports (COM & LPT)
# Catat: COM3, COM4, dll

# Atau test dengan PowerShell:
mode COM3
```

### 3️⃣ Install pyserial jika belum (1 menit)
```powershell
pip install pyserial
```

### 4️⃣ Jalankan Test Script (2 menit)
```powershell
# Copy file test_usb_ttl.py ke Desktop
# Buka PowerShell di folder Desktop

python test_usb_ttl.py
```

---

## ✅ Expected Output (BERHASIL)

```
===========================================================
  USB TO TTL - AS608 FINGERPRINT SENSOR TEST
  Untuk Windows
===========================================================

[STEP 1] Detecting COM ports...
  ✅ Found 2 COM port(s): COM3, COM4

[STEP 2] Testing each port for AS608 sensor...

  Testing COM3 at 57600 baud...
    ✅ Response received (12 bytes)!
    ✅ VALID AS608 RESPONSE!

✅ SENSOR FOUND ON COM3!

Press ENTER untuk complete test...

============================================================
  COMPLETE TEST ON COM3
============================================================

  [1] Verify Password...
      ✅ Response received

  [2] Get Template Count...
      ✅ Response received
      Template count: 5

  [3] Get System Parameters...
      ✅ Response received (26 bytes)
      Hex: ef0100000100...

  ✅ SENSOR WORKING ON COM3!
```

**Kesimpulan:** Sensor WORKING! 🎉

---

## ❌ Troubleshooting

### COM port tidak terdeteksi
```
Solusi:
1. Restart laptop
2. Cek Device Manager
3. Install driver: https://bit.ly/ch340driver
4. Coba USB port lain
```

### Sensor ditemukan tapi "No response"
```
Solusi:
1. Cek wiring ulang (TX/RX mungkin terbalik)
2. Cek GND connection (PALING PENTING!)
3. Cek VCC = 5V dengan multimeter
4. Coba reverse TX/RX pins
5. Cek sensor ada power (LED nyala?)
```

### "VALID AS608 RESPONSE!" tapi incomplete test
```
Solusi:
1. Sensor respond tapi ada masalah komunikasi
2. Coba baud rate lain (9600, 115200)
3. Cek GND connection
4. Cek quality kabel jumper
```

---

## 🎯 Hasil Test & Next Steps

### ✅ Jika Test BERHASIL:
- Sensor **WORKING** ✅
- Wiring **CORRECT** ✅
- Tidak ada hardware problem ✅

**Next:**
- Problem adalah **Raspberry Pi UART**
- Atau GPIO14/15 **wiring berbeda**
- Coba setup **USB adapter ke Raspberry Pi**

### ❌ Jika Test GAGAL:
- Cek wiring fisik dulu
- Cek power dengan multimeter (CRITICAL!)
- Coba reverse TX/RX
- Jika masih gagal, sensor mungkin rusak

---

## 📞 Debugging Tips

Jika masih bingung, cek:

1. **Device Manager:**
   - Win + X → Device Manager
   - Lihat Ports (COM & LPT)
   - Catat COM port exact number

2. **Multimeter Check:**
   ```
   VCC to GND: 4.8V - 5.2V (normal)
   GND to GND: 0V (harus! jika tidak = terputus)
   TX pin: pulses 0V-5V (dengan data)
   ```

3. **Kabel Test:**
   - Coba kabel jumper lain
   - Cek ujung kabel tidak korosi/putus

---

## File References

- `test_usb_ttl.py` - Main test script
- `USB_TTL_SETUP.md` - Detailed setup guide
- `register_fingerprint.py` - Final registration program

**Happy testing!** 🚀
