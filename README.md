# TokoKasir Pro – Point of Sale System

Sistem kasir toko modern berbasis Flask & Python, siap deploy ke Vercel (gratis).

## 🗂️ Struktur Folder

```
kasir-toko/
├── api/
│   └── index.py          ← Flask app utama (entry point Vercel)
├── templates/
│   ├── base.html          ← Layout & sidebar
│   ├── login.html         ← Halaman login
│   ├── kasir.html         ← POS / Transaksi
│   ├── produk.html        ← Manajemen produk
│   ├── riwayat.html       ← Riwayat transaksi
│   └── laporan.html       ← Laporan & analitik (admin)
├── static/                ← Aset statis (jika ada)
├── requirements.txt       ← Flask dependency
├── vercel.json            ← Konfigurasi Vercel
└── README.md
```

## 🚀 Deploy ke Vercel (Gratis)

### 1. Persiapan
```bash
npm install -g vercel
```

### 2. Clone / Upload project
```bash
cd kasir-toko
vercel login
vercel --prod
```

### 3. Tambahkan Environment Variable di Vercel Dashboard
```
SECRET_KEY = your-super-secret-key-here
```

## 💻 Jalankan Lokal

```bash
pip install flask
cd kasir-toko
python api/index.py
# Buka http://localhost:5000
```

## 🔐 Akun Default

| Username | Password   | Role  |
|----------|------------|-------|
| admin    | admin123   | Admin |
| kasir1   | kasir123   | Kasir |

> ⚠️ **Ganti password di file `api/index.py` sebelum deploy!**

## ✨ Fitur

- ✅ Login multi-user (Admin & Kasir)
- ✅ POS / Kasir dengan keranjang belanja
- ✅ Cari produk by nama / barcode
- ✅ Filter kategori produk
- ✅ Hitung kembalian otomatis
- ✅ Diskon per transaksi
- ✅ Manajemen stok real-time
- ✅ Riwayat transaksi dengan filter tanggal
- ✅ Laporan penjualan per kategori (Admin)
- ✅ Alert stok menipis
- ✅ UI biru gradasi modern & responsif

## 📝 Catatan

Data disimpan **in-memory** (hilang saat restart). Untuk production, tambahkan database seperti SQLite atau PostgreSQL (via Supabase/Neon yang gratis).
