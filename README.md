# 🎬 Kling AI Motion Bot — Telegram

Bot Telegram untuk mengubah gambar menjadi video bergerak menggunakan **Kling AI** dengan berbagai pilihan *motion control* kamera.

---

## ✨ Fitur

- 📸 Upload gambar → otomatis jadi video
- 🎥 8 pilihan motion control (Zoom, Pan, Tilt, Rotate, Auto)
- ⏱ Pilih durasi 5 atau 10 detik
- ⚡ Mode Webhook (Railway) & Polling (lokal)
- 🔄 Auto-retry polling hingga 5 menit

---

## 🚀 Deploy ke Railway

### 1. Persiapan

- Buat akun di [railway.app](https://railway.app)
- Buat bot Telegram via [@BotFather](https://t.me/BotFather) → simpan token
- Daftar & dapatkan API Key di [platform.klingai.com](https://platform.klingai.com)

### 2. Upload ke GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/username/kling-telegram-bot.git
git push -u origin main
```

### 3. Deploy di Railway

1. Buka [railway.app](https://railway.app) → **New Project**
2. Pilih **Deploy from GitHub repo** → pilih repo Anda
3. Railway akan otomatis detect Python & install dependencies

### 4. Set Environment Variables di Railway

Masuk ke tab **Variables** di Railway, tambahkan:

| Key | Value |
|-----|-------|
| `TELEGRAM_TOKEN` | Token dari BotFather |
| `KLING_ACCESS_KEY` | Access Key dari Kling AI |
| `KLING_SECRET_KEY` | Secret Key dari Kling AI |
| `WEBHOOK_URL` | *(kosongkan dulu, isi setelah deploy)* |

### 5. Dapatkan URL Railway

Setelah deploy berhasil:
1. Tab **Settings** → **Networking** → klik **Generate Domain**
2. Salin URL, contoh: `https://kling-bot-production.up.railway.app`

### 6. Set WEBHOOK_URL

Kembali ke tab **Variables**, isi:
```
WEBHOOK_URL = https://kling-bot-production.up.railway.app
```

Railway akan otomatis redeploy. Bot siap digunakan! ✅

---

## 💻 Jalankan Lokal (Development)

```bash
# Clone repo
git clone https://github.com/username/kling-telegram-bot.git
cd kling-telegram-bot

# Install dependencies
pip install -r requirements.txt

# Buat file .env
cp .env.example .env
# Edit .env dan isi nilai-nilainya
# Biarkan WEBHOOK_URL kosong untuk mode polling

# Jalankan
python bot.py
```

---

## 📂 Struktur File

```
kling-telegram-bot/
├── bot.py              # Handler utama bot
├── kling_api.py        # Wrapper Kling AI API
├── config.py           # Konfigurasi environment
├── requirements.txt    # Dependencies Python
├── Procfile            # Perintah start Railway
├── runtime.txt         # Versi Python
├── railway.toml        # Konfigurasi Railway
├── .env.example        # Template environment variables
├── .gitignore          # File yang diabaikan git
└── README.md           # Dokumentasi ini
```

---

## 🎥 Motion Control yang Tersedia

| Motion | Deskripsi |
|--------|-----------|
| General | Gerakan otomatis oleh AI |
| Zoom In | Kamera mendekat ke subjek |
| Zoom Out | Kamera menjauh dari subjek |
| Pan Left | Kamera bergeser ke kiri |
| Pan Right | Kamera bergeser ke kanan |
| Tilt Up | Kamera mendongak ke atas |
| Tilt Down | Kamera menunduk ke bawah |
| Rotate | Kamera berputar searah jarum jam |

---

## ⚠️ Catatan

- Video biasanya selesai dalam **1–3 menit**
- Bot polling status tiap 10 detik, maksimal 5 menit
- Pastikan kredit Kling AI Anda mencukupi
- Gambar harus dapat diakses publik (URL Telegram sudah otomatis publik)
