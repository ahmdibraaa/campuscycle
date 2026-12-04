# ♻️ CampusCycle
Marketplace mahasiswa: jual-beli, sewa, dan pinjam barang, lengkap dengan Borrowing Tracker.
Stack: Python · Streamlit · Supabase (Postgres, Auth, Storage, RLS) · GitHub · Streamlit Community Cloud.

## Struktur
`app.py` (router + auth gate) · `views/` (halaman) · `components/` · `services/` (akses DB) · `database/` · `utils/` · `tests/` · `schema.sql` · `rls.sql` · `seed.sql`.
Halaman ada di `views/` (bukan `pages/`) supaya Streamlit tidak membuat navigasi otomatis yang melewati login.
## Tech Stack
•⁠  ⁠Python 3.12+
•⁠  ⁠Streamlit (frontend & application logic)
•⁠  ⁠Supabase (PostgreSQL, Auth, Storage, RLS)
•⁠  ⁠GitHub (version control)
•⁠  ⁠Streamlit Community Cloud (deployment)
## Project Structure
CampusCycle/
├── app.py # entry point, routing antar halaman
├── config.py # konstanta aplikasi
├── views/ # satu file per halaman
├── components/ # navbar, kartu barang, filter, styling
├── services/ # fungsi akses Supabase (auth, item, request, borrowing)
├── database/ # koneksi client Supabase
├── utils/ # validasi input, helper tampilan
├── tests/ # unit test
├── schema.sql, rls.sql, seed.sql # struktur & keamanan database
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
 ⁠

## Contributors
| Nama | Kontribusi |
|---|---|
| Ahmad Ibrahim | Setup project, database & Supabase, fitur Wishlist, deployment |
| Edbert Jayawangsa | PR template, fitur Rating & Review, perbaikan bug query database |
| Indira Ghandi | README & setup guide, fitur Reminder jatuh tempo |

## 1. Konfigurasi Supabase
1. Buat project di supabase.com.
2. SQL Editor, jalankan berurutan: `schema.sql` → `rls.sql` (termasuk bucket `item-images` dan policy Storage) → `seed.sql`.
3. Authentication → Providers → Email. Untuk demo, matikan "Confirm email" agar daftar langsung masuk.
4. Settings → API: salin **Project URL** dan **anon/publishable key**. Jangan pakai `service_role` key.
5. (Opsional) Daftarkan satu akun dulu, lalu jalankan ulang bagian contoh barang di `seed.sql`.

## 2. Jalan lokal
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

## Desain transaksi
- Perubahan status (terima/tolak/batal/kembali) hanya lewat fungsi Postgres `respond_request`, `cancel_request`, `return_item`; tidak ada policy UPDATE langsung pada `requests`.
- `respond_request` mengunci baris barang (`FOR UPDATE`), sehingga dua request tidak bisa diterima bersamaan. Unique index mencegah dua request ACCEPTED per barang dan request PENDING ganda dari pengguna yang sama.
- Terima pembelian: request COMPLETED, barang SOLD. Terima sewa/pinjam: barang LOANED, baris `borrowings` dibuat. Request PENDING lain untuk barang itu otomatis REJECTED.
- OVERDUE: `refresh_overdue()` dipanggil saat halaman Peminjaman dibuka, dan UI juga menghitung ulang di sisi tampilan.
- Kolom `status` barang tidak bisa diubah langsung oleh client (column-level grant).

## Test report
Status jujur, per fitur:

| Pengujian | Hasil |
|---|---|
| Seluruh file Python ter-compile (`compileall`) | ✅ Lulus |
| Unit test validator (listing, harga, foto, tanggal): 6 tes | ✅ Lulus |
| Import Streamlit/Supabase, koneksi DB, auth, upload, RLS, alur request, tracker, multi-device | ⏳ **Belum diuji**: lingkungan build tanpa jaringan dan tanpa Streamlit/Supabase terpasang, serta tanpa akun Supabase |

Daftar uji manual 16 butir dari brief sebaiknya dijalankan setelah Supabase dikonfigurasi. Jangan anggap aplikasi siap publik sebelum itu.

## Fitur
Selesai (kode ditulis, belum diuji live): Home, Explore (search, filter kategori dan tipe, sort), Item Detail (plus barang serupa), Add/Edit/Delete Listing dengan upload foto, My Listings, Request System, Borrowing Tracker, Login/Register, Profil dasar (ubah nama).
Belum dikerjakan: Wishlist, Rating/Review, Reminder, fitur opsional (chat, cart, notifikasi).

## Keterbatasan yang diketahui
- Sesi login hilang saat halaman di-refresh (tanpa penyimpanan token).
- Seluruh aplikasi membutuhkan login, termasuk Home.
- Kontak di listing bersifat opsional dan terlihat oleh semua pengguna yang login. Jangan isi data sensitif.
- Foto disimpan di bucket publik (URL bisa dibuka siapa saja yang tahu link).
- Satu foto per listing (tabel `item_images` belum dibuat).
- Tidak ada rate limit atau moderasi konten.
