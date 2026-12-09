# CampusCycle
Marketplace mahasiswa: jual-beli, sewa, dan pinjam barang, lengkap dengan Borrowing Tracker.
Stack: Python · Streamlit · Supabase (Postgres, Auth, Storage, RLS) · GitHub · Streamlit Community Cloud.

## Tech Stack
•⁠  ⁠Python 3.12+
•⁠  ⁠Streamlit (frontend & application logic)
•⁠  ⁠Supabase (PostgreSQL, Auth, Storage, RLS)
•⁠  ⁠GitHub (version control)
•⁠  ⁠Streamlit Community Cloud (deployment)

## Instalasi

*Windows (PowerShell):*
⁠ powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
 ⁠

*macOS (Terminal):*
⁠ bash
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt



## 1. Konfigurasi Supabase
1. Buat project baru di supabase.com.
2. SQL Editor, jalankan berurutan: `schema.sql` → `database/migrations/001_add_wishlist.sql` → `database/migrations/002_add_reviews.sql` → `rls.sql` → `seed.sql`.
3. Authentication → Providers → Email. Untuk demo, matikan "Confirm email" agar daftar langsung masuk (untuk demo).
4. Settings → API: salin **Project URL** dan **anon/publishable key**. Jangan pakai `service_role` key.

## 2. Menjalankan Secara Lokal
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # isi URL dan anon key
streamlit run app.py
python -m pytest tests
```

## 3. Deploy (Streamlit Community Cloud)
1. Push ke GitHub (`secrets.toml` sudah di `.gitignore`).
2. share.streamlit.io → New app → pilih repo, branch, file `app.py`.
3. Advanced settings → Secrets: tempel isi `SUPABASE_URL` dan `SUPABASE_ANON_KEY`.
4. Deploy, lalu buka URL dari dua perangkat untuk uji multi-device.

## Struktur
| Path | Isi |
|---|---|
| `app.py` | Entry point, routing, dan pengecekan login |
| `views/` | Satu file per halaman |
| `services/` | Semua akses ke Supabase |
| `components/` | Navbar, kartu barang, filter, styling |
| `utils/` | Validasi dan helper |
| `database/` | Client Supabase dan migration |
| `*.sql` | Schema, RLS, dan data contoh |

## Desain transaksi
- Perubahan status (terima/tolak/batal/kembali) hanya lewat fungsi Postgres `respond_request`, `cancel_request`, `return_item`; tidak ada policy UPDATE langsung pada `requests`.
- `respond_request` mengunci baris barang (`FOR UPDATE`), sehingga dua request tidak bisa diterima bersamaan. Unique index mencegah dua request ACCEPTED per barang dan request PENDING ganda dari pengguna yang sama.
- Terima pembelian: request COMPLETED, barang SOLD. Terima sewa/pinjam: barang LOANED, baris `borrowings` dibuat. Request PENDING lain untuk barang itu otomatis REJECTED.
- OVERDUE: `refresh_overdue()` dipanggil saat halaman Peminjaman dibuka, dan UI juga menghitung ulang di sisi tampilan.
- Kolom `status` barang tidak bisa diubah langsung oleh client (column-level grant).

## Fitur
- Jelajahi barang dengan pencarian, filter kategori dan tipe, serta urutan
- Pasang, ubah, dan hapus barang beserta foto
- Ajukan permintaan beli, sewa, atau pinjam; pemilik menerima atau menolak
- Pencatatan peminjaman dengan status jatuh tempo
- Wishlist, rating dan review, serta pengingat jatuh tempo

## Status
Fitur sudah ditulis, tetapi belum diuji end-to-end dengan project Supabase sungguhan.
Yang sudah diuji: validasi input (`tests/test_validators.py`).

## Keterbatasan yang diketahui
- Sesi login hilang saat halaman di-refresh.
- Seluruh aplikasi membutuhkan login, termasuk Home.
- Kontak di listing terlihat oleh semua pengguna yang login. Jangan isi data sensitif.
- Foto disimpan di bucket publik.
- Satu foto per listing.
- Belum ada rate limit atau moderasi konten.

## Contributors
| Nama | Kontribusi |
|---|---|
| Ahmad Ibrahim | Setup project, database & Supabase, fitur Wishlist, deployment |
| Edbert Jayawangsa | PR template, fitur Rating & Review, perbaikan bug query database |
| Indira Ghandi | README & setup guide, fitur Reminder jatuh tempo |