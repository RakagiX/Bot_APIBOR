# 🚀 9router TokenHarbor (tokenbor) Free Models Patch

Patch otomatis untuk mendaftarkan dan mengonfigurasi provider **TokenHarbor (`tokenbor`)** ke dalam **9router** beserta **3 model gratis (*Free Tier*)** yang sudah teruji dan mematikan model-model berbayar yang menghasilkan error saldo (*403 balance_zero*).

---

## 📦 Isi Folder `patch_9router`

| File | Keterangan |
| :--- | :--- |
| **`apply_patch.py`** | Script Python utama untuk menerapkan patch ke database SQLite 9router. |
| **`test_connection.py`** | Script untuk menguji endpoint 9router (`/v1/models` & `/v1/chat/completions`). |
| **`run_patch.bat`** | Script shortcut 1-klik untuk pengguna Windows. |
| **`run_patch.sh`** | Script shortcut untuk pengguna Linux / macOS. |
| **`README.md`** | Dokumentasi teknis & panduan penggunaan. |

---

## 🎯 Model yang Dikonfigurasi

### ✅ 3 Model Gratis (Aktif & Berfungsi 100%):
- **`tokenbor/mimo-v2.5:free`** *(Default)*
- **`tokenbor/deepseek-v4-flash:free`**
- **`tokenbor/qwen3.8-27b:free`**

*(Tersedia juga alias langsung tanpa prefix, misalnya `mimo-v2.5:free` atau `deepseek-v4-flash:free`)*.

### 🚫 17 Model Berbayar yang Otomatis Dinonaktifkan:
`th-orchestra`, `claude-opus-5`, `claude-sonnet-5`, `grok-4.6`, `kimi-k3`, `glm-5.3`, `mimo-v2.5-pro`, `mimo-v2.5`, `deepseek-v4-pro`, `claude-fable-5`, `deepseek-v4-flash`, `qwen3.8-27b`, `qwen3.8-max`, `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-5.6-terra`, `gemini-3.7-flash`.

---

## 🛠️ Cara Penggunaan di PC Lain

### Opsi 1: Menjalankan Patch Otomatis (Auto-Detect DB)
Cukup jalankan di terminal:
```bash
python apply_patch.py
```
*Script akan secara otomatis mendeteksi lokasi database 9router (`%APPDATA%\9router\db\data.sqlite` di Windows atau `~/.9router/db/data.sqlite` di Linux/Mac).*

---

### Opsi 2: Menjalankan Patch Sekaligus Menambahkan API Key TokenHarbor
Jika Anda ingin langsung menginjeksi API Key TokenHarbor baru:
```bash
python apply_patch.py --add-key "thk_live_xxxxxxxxxxxxxxxxxxxxxxxxxx" --email "akun1@example.com"
```

---

### Opsi 3: Menentukan Path Database Secara Manual
Jika database 9router berada di lokasi khusus:
```bash
python apply_patch.py --db "C:\CustomPath\9router\db\data.sqlite"
```

---

## 🧪 Verifikasi & Pengujian

Setelah patch dijalankan dan server 9router aktif (misal di port 20128):
```bash
python test_connection.py --port 20128
```
Script akan memeriksa daftar model dan mengirimkan pesan uji coba ke ketiga model gratis untuk memastikan status **`200 OK`**.

---

## 🤖 Petunjuk untuk AI Coding Assistant di PC Lain

Jika Anda memberikan folder ini ke AI coding assistant di PC lain, berikan instruksi berikut:
> *"Tolong jalankan script `apply_patch.py` di dalam folder `patch_9router` untuk mengonfigurasi database 9router, lalu restart server 9router dan jalankan `test_connection.py` untuk memverifikasi bahwa model tokenbor free aktif."*
