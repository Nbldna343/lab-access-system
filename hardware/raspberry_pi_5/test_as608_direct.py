from pyfingerprint.pyfingerprint import PyFingerprint
from time import sleep

# Sesuaikan port serial Raspberry Pi Anda
# Raspberry Pi 5 biasanya menggunakan /dev/serial0
try:
    f = PyFingerprint('/dev/serial0', 57600, 0xFFFFFFFF, 0x00000000)

    if f.verifyPassword():
        print('\nSensor fingerprint ditemukan!')
    else:
        raise ValueError('Password sensor salah')

except Exception as e:
    print('Sensor fingerprint tidak ditemukan!')
    print('Pesan error:', e)
    exit(1)


while True:

    try:
        # Memasukkan ID terlebih dahulu
        positionNumber = int(input('\nMasukkan ID fingerprint (1-127): '))

        if positionNumber < 1 or positionNumber > 127:
            print('ID tidak valid!')
            continue

        print('Mendaftarkan sidik jari pada ID', positionNumber)

        # ================= Sidik jari pertama =================
        print('Tempelkan jari...')
        while f.readImage() == False:
            pass

        f.convertImage(0x01)
        print('Gambar pertama berhasil diambil')

        print('Angkat jari...')
        sleep(2)

        while f.readImage() == True:
            pass

        # ================= Sidik jari kedua =================
        print('Tempelkan jari yang sama lagi...')
        while f.readImage() == False:
            pass

        f.convertImage(0x02)
        print('Gambar kedua berhasil diambil')

        # Membandingkan kedua template
        if f.compareCharacteristics() == 0:
            raise Exception('Sidik jari tidak cocok')

        # Membuat model
        f.createTemplate()

        # Menyimpan ke ID yang dimasukkan
        f.storeTemplate(positionNumber)

        print('Pendaftaran berhasil!')
        print('Sidik jari berhasil disimpan pada ID', positionNumber)

        sleep(3)

    except Exception as e:
        print('Pendaftaran gagal!')
        print('Pesan error:', e)