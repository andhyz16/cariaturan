# Kitab Air & Regulasi ⚖️🌊

Aplikasi web modern untuk **pencarian instan peraturan perundang-undangan (UU, PP, Perpres, Permen, Perda)** di Indonesia. Ketika Anda mengetik kata kunci atau topik, pasal-pasal dan aturan hukum yang relevan akan langsung muncul secara seketika (*as-you-type search*).

---

## 📚 Daftar Peraturan yang Tersedia (Katalog Aktif)

Untuk menghindari penambahan dokumen ganda (*duplicate*), berikut adalah daftar 8 regulasi resmi yang saat ini telah terindeks:

| No | Jenis | Nomor/Tahun | Judul Aturan | Jumlah Pasal | Halaman |
|:--:|:-----:|:-----------:|:-------------|:------------:|:-------:|
| 1 | **Permen** | No. 04/2026 | Pedoman Penggunaan SDA Air Tanah & Denda Administratif PNBP | 53 Pasal | 34 Hal |
| 2 | **Permen** | No. 14/2024 | Penyelenggaraan Izin Pengusahaan & Persetujuan Penggunaan Air Tanah | 40 Pasal | 33 Hal |
| 3 | **Permen** | No. 07/2026 | Standar Kegiatan Usaha Berbasis Risiko Sektor ESDM | 22 Pasal | 325 Hal |
| 4 | **PP** | No. 28/2025 | Penyelenggaraan Perizinan Berusaha Berbasis Risiko | 1.133 Pasal | 383 Hal |
| 5 | **UU** | No. 01/2022 | Hubungan Keuangan Antara Pemerintah Pusat Dan Pemerintahan Daerah | 430 Pasal | 143 Hal |
| 6 | **UU** | No. 17/2019 | Sumber Daya Air (UU SDA Utama) | 173 Pasal | 90 Hal |
| 7 | **UU** | No. 06/2023 | Cipta Karya (Sektor Sumber Daya Air) | 27 Pasal | 15 Hal |
| 8 | **UU** | No. 06/2023 | Cipta Karya (Lengkap Seluruh Klaster) | 2.835 Pasal | 1.127 Hal |

*Lihat rincian lengkap di file [DAFTAR_PERATURAN.md](DAFTAR_PERATURAN.md).*

---

## ✨ Fitur Utama

1. **⚡ Pencarian Instan (Live As-You-Type Search)**
   - Hasil muncul otomatis saat mengetik tanpa perlu klik tombol Enter atau reload halaman.
   - Didukung oleh mesin **SQLite FTS5 (Full-Text Search)** lokal berkecepatan tinggi (<50ms).
   - Penyorotan kata kunci (*highlighting*) otomatis pada teks pasal yang cocok.

2. **📄 Ekstraksi & Pengelolaan PDF Cerdas**
   - Pengguna dapat mengunggah dokumen PDF peraturan perundang-undangan sendiri.
   - Sistem secara cerdas mendeteksi metadata: Nomor, Tahun, Judul, BAB, serta memecah teks per masing-masing **Pasal**.
   - Hapus dan kelola dokumen kapan saja melalui modal *Kelola Dokumen*.

3. **🎯 Filter Presisi**
   - Filter cepat berdasarkan jenis aturan: **Semua, UU, PP, Perpres, Permen**.
   - Filter spesifik berdasarkan dokumen peraturan tertentu.
   - Tag pencarian cepat untuk topik umum (misal: *Izin Pengusahaan Air, Sanksi Pidana, Pencemaran, Hak Rakyat atas Air*).

4. **📋 Salin & Kutip Sekali Klik**
   - Tombol **Salin** langsung menyalin bunyi pasal beserta sitasi lengkap dokumen dan pasalnya ke clipboard.
   - Pratinjau lengkap pasal (*modal viewer*) dan tautan langsung ke file PDF aslinya.

5. **🔒 100% Offline & Lokal**
   - Berjalan sepenuhnya di perangkat Anda secara aman tanpa mengirim data dokumen ke server pihak ketiga.

---

## 🚀 Cara Menjalankan Aplikasi

Pastikan Python telah terpasang di sistem Anda.

### 1. Jalankan Server
Cukup jalankan perintah berikut di terminal:
```bash
python run.py
```
Aplikasi akan secara otomatis membuka peramban web (*browser*) Anda di alamat:
👉 **`http://127.0.0.1:8000`**

*(Atau Anda juga dapat menjalankan via Uvicorn langsung: `uvicorn app.main:app --reload`)*

---

## 📁 Struktur Direktori

```
16. Kitab Air/
├── app/
│   ├── database.py       # Pengelolaan koneksi SQLite & tabel FTS5
│   ├── parser.py         # Parser PDF & detektor struktur pasal/bab
│   ├── search.py         # Mesin query pencarian teks & penyorotan kata
│   ├── seed_data.py      # Data awal regulasi (UU SDA 17/2019, PP 122/2015, dll)
│   └── main.py           # Backend FastAPI & endpoint REST API
├── static/
│   ├── css/style.css     # Styling tampilan antarmuka
│   └── js/app.js         # Logika interaktif frontend (Live search, modal, upload)
├── templates/
│   └── index.html        # Halaman utama aplikasi (Tailwind CSS)
├── storage/
│   ├── database.sqlite   # Database SQLite lokal
│   └── uploads/          # Berkas PDF yang diunggah
├── run.py                # Script peluncur satu langkah
└── requirements.txt      # Daftar dependensi Python
```
