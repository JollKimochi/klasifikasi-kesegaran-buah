# Klasifikasi Kesegaran Buah

Aplikasi Android native untuk menilai apakah sebuah buah masih **segar** atau sudah **tidak segar** dari satu foto. Dibuat untuk tugas mata kuliah Kecerdasan Buatan dengan pendekatan CNN.

## Fitur

- Foto langsung dari kamera atau pilih dari galeri.
- Klasifikasi berjalan sepenuhnya di perangkat memakai TensorFlow Lite, foto tidak diunggah.
- Hasil ditampilkan sebagai **Segar** atau **Tidak Segar** beserta tingkat keyakinannya.
- Ukuran masukan model dibaca otomatis dari berkas `.tflite`, tidak ditulis mati di kode.

## Cara kerja model

- CNN dilatih dari nol di Google Colab dengan citra 150 x 150 piksel.
- Normalisasi `Rescaling(1./255)` berada di dalam model, sehingga aplikasi mengirim piksel mentah 0 sampai 255.
- Keluaran satu nilai sigmoid: probabilitas kelas **tidak segar**. Nilai di bawah 0,5 berarti segar.
- Model diekspor ke TFLite dengan kuantisasi float16 sehingga berkasnya sekitar 9,6 MB.

### Kenapa ada `.keras` dan `.tflite`

Model asli hasil pelatihan dari notebook Colab disimpan sebagai `model_kesegaran_buah.keras` (sekitar 58 MB) di folder unduhan. Itu format native Keras dan hanya bisa dibuka lewat Python, jadi tidak dipakai langsung oleh aplikasi Android.

Android menjalankan model lewat runtime TensorFlow Lite, yang hanya membaca `.tflite`. Karena itu model diekspor memakai `convert_tflite.py`:

```bash
python convert_tflite.py \
  --keras ~/Downloads/model_kesegaran_buah.keras \
  --output app-android/app/src/main/assets/model.tflite
```

Jalankan dengan Python yang sudah terpasang TensorFlow 2.x. Skrip memakai kuantisasi float16: ukuran turun dari sekitar 58 MB menjadi 9,6 MB, sedangkan arsitektur dan keluarannya tetap sama (masukan 150 x 150 x 3, keluaran satu nilai sigmoid). Berkas `.keras` tidak di-commit ke repo karena ukurannya besar; yang dipakai aplikasi adalah hasil ekspornya.

## Struktur

```
klasifikasi_buah/
├── convert_tflite.py            # ekspor model .keras ke .tflite
└── app-android/
    ├── app/src/main/
    │   ├── java/com/kelompok1/kesegaranbuah/
    │   │   ├── MainActivity.kt      # kamera, galeri, tampilan hasil
    │   │   └── KlasifikasiBuah.kt   # pembungkus TensorFlow Lite
    │   ├── res/                     # layout, tema, ikon
    │   └── assets/
    │       ├── model.tflite
    │       └── labels.txt
    └── build.gradle.kts
```

## Unduh aplikasi

APK siap pasang ada di halaman **[Releases](https://github.com/JollKimochi/klasifikasi-kesegaran-buah/releases/latest)**.

## Spesifikasi

| Bagian | Nilai |
| --- | --- |
| Bahasa | Kotlin |
| Minimum Android | 7.0 (SDK 24) |
| Target/compile SDK | 35 |
| Runtime model | TensorFlow Lite |
| Masukan model | float32 `[1, 150, 150, 3]`, piksel 0–255 |
| Keluaran model | float32 `[1, 1]` (sigmoid) |
