# Kitab Air & Regulasi ⚖️🌊

Aplikasi web modern untuk **pencarian instan peraturan perundang-undangan (UU, PP, Perpres, Permen, Perda)** di Indonesia. Ketika Anda mengetik kata kunci atau topik, pasal-pasal dan aturan hukum yang relevan akan langsung muncul secara seketika (*as-you-type search*).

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
