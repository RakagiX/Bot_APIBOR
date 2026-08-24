<div align="center">

# ⚡ Bot_APIBOR — TokenHarbor & 9router Automation Suite

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=6,11,20&height=200&section=header&text=Bot_APIBOR&fontSize=68&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=TokenHarbor%20Auto-Register%20%7C%20Free%20AI%20Models%20%7C%201-Click%209router%20Integration&descAlignY=58&descAlign=50" width="100%"/>
</p>

[![Created By](https://img.shields.io/badge/Created%20By-Stealth%20--%20ConFeX%20--%20CCP-ff007f.svg?style=for-the-badge&logo=codeforces&logoColor=white)](https://github.com/RakagiX/Bot_APIBOR)
[![License Web](https://img.shields.io/badge/Get%20License-Web%20Generator-00f2fe.svg?style=for-the-badge&logo=googlechrome&logoColor=white)](https://apps.skensala.my.id/BORAPI/)
[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![9router Native](https://img.shields.io/badge/9router-Native%20Support-10b981.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://github.com/RakagiX/Bot_APIBOR)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-6366f1.svg?style=for-the-badge)](https://github.com/RakagiX/Bot_APIBOR)
[![Status](https://img.shields.io/badge/Status-Active%20%26%20Maintained-success.svg?style=for-the-badge)](https://github.com/RakagiX/Bot_APIBOR)

<p align="center">
  <b>Solusi all-in-one otomatisasi registrasi TokenHarbor, ekstraksi API Key instan, dan 1-Click integrasi ke 9router untuk menikmati model LLM Gratis kualitas tinggi.</b>
</p>

<p align="center">
  🔑 <b>Dapatkan Serial Key Otomatis:</b> <a href="https://apps.skensala.my.id/BORAPI/"><b>https://apps.skensala.my.id/BORAPI/</b></a>
</p>

<p align="center">
  🔥 <i>Proudly Crafted by <b>Stealth - ConFeX - CCP</b></i> 🔥
</p>

<p align="center">
  <a href="#-fitur-unggulan">Fitur Unggulan</a> •
  <a href="#-arsitektur--alur-kerja">Arsitektur</a> •
  <a href="#-model-ai-gratis">Model AI Gratis</a> •
  <a href="#-instalasi--persiapan">Instalasi</a> •
  <a href="#-panduan-penggunaan">Penggunaan</a> •
  <a href="#-integrasi-9router-3-langkah">Integrasi 9router</a> •
  <a href="#-faq--troubleshooting">FAQ</a>
</p>

---

</div>

## 🌟 Fitur Unggulan

<table>
  <tr>
    <td width="50%">
      <h3>🚀 Registrasi Otomatis & Cepat</h3>
      <ul>
        <li>⚡ Pembuatan akun TokenHarbor dalam hitungan detik.</li>
        <li>📩 Verifikasi OTP email sementara otomatis tanpa campur tangan manual.</li>
        <li>💾 Otomatis menyimpan kredensial ke <code>accounts.json</code> & <code>apikeys.txt</code>.</li>
      </ul>
    </td>
    <td width="50%">
      <h3>🎯 Fokus Model LLM Gratis</h3>
      <ul>
        <li>🎁 Otomatis mengaktifkan <i>Free Consent Agreement</i>.</li>
        <li>💎 100% stabil untuk:
          <b>Xiaomi MiMo v2.5</b>, <b>DeepSeek v4 Flash</b>, dan <b>Alibaba Qwen 3.8 27B</b>.
        </li>
        <li>🚫 Menghindari error saldo (403 <code>balance_zero</code>) pada model berbayar.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🔄 Integrasi 9router 1-Klik</h3>
      <ul>
        <li>🛠️ <b>Menu [8]</b>: Patch database 9router otomatis mendaftarkan node <code>tokenbor</code> & 3 model gratis.</li>
        <li>📥 <b>Menu [6]</b>: Injeksi massal seluruh akun ke 9router dengan auto-rotation.</li>
        <li>📊 <b>Menu [7]</b>: Monitor live status akun & koneksi aktif di 9router.</li>
      </ul>
    </td>
    <td width="50%">
      <h3>🛡️ Aman & Handal</h3>
      <ul>
        <li>🌐 Mendukung HTTP / HTTPS Proxy rotation untuk mencegah rate limit.</li>
        <li>🔒 Proteksi eksekusi berbasis Machine ID hardware.</li>
        <li>🧹 Auto reset lock database 9router saat server restart.</li>
      </ul>
    </td>
  </tr>
</table>

---

## 🏗️ Arsitektur & Alur Kerja

```mermaid
flowchart TD
    A[🤖 Bot_APIBOR by Stealth - ConFeX - CCP] -->|1. Generate Temp Email| B(📧 Temp-Mail Server)
    B -->|2. Terima Kode OTP| A
    A -->|3. Kirim Form Signup & Verifikasi| C[🌐 TokenHarbor.ai]
    C -->|4. Aktifkan Free Consent & Ambil Key| A
    A -->|5. Validasi LLM Response| D{Status 200 OK?}
    D -- Ya --> E[💾 Simpan di accounts.json & apikeys.txt]
    E -->|6. Menu 8 Patch & Menu 6 Inject| F[(🗄️ 9router SQLite Database)]
    F -->|7. Multi-Account Load Balancing| G[🌐 9router Gateway :20128]
    G -->|8. Terhubung ke Editor Coding AI| H[💻 Cline / Roo-Code / Cursor / OpenCode / Aider]
```

---

## 💎 Model AI Gratis yang Didukung

| Nama Model | ID Model di 9router | Provider | Keunggulan & Kegunaan | Kecepatan | Status |
| :--- | :--- | :---: | :--- | :---: | :---: |
| **Xiaomi MiMo v2.5** | `tokenbor/mimo-v2.5:free` | Xiaomi | Sangat responsif, pemahaman instruksi luar biasa untuk chat harian | ⚡⚡⚡⚡⚡ | <kbd style="background-color:#10b981;color:#fff;">Active</kbd> |
| **DeepSeek v4 Flash** | `tokenbor/deepseek-v4-flash:free` | DeepSeek | Super cepat, pemahaman logika kode tinggi, efisien untuk coding | ⚡⚡⚡⚡⚡ | <kbd style="background-color:#10b981;color:#fff;">Active</kbd> |
| **Qwen 3.8 27B** | `tokenbor/qwen3.8-27b:free` | Alibaba | Model 27B parameter yang cerdas untuk penalaran kompleks & refactoring | ⚡⚡⚡⚡ | <kbd style="background-color:#10b981;color:#fff;">Active</kbd> |

---

## 📥 Instalasi & Persiapan

### 1. Prasyarat
- **Python 3.8 atau lebih baru** ([Unduh Python](https://www.python.org/downloads/))
- **Git** ([Unduh Git](https://git-scm.com/))
- **9router** (Opsional, untuk routing multi-akun dan integrasi IDE)

### 2. Clone Repository
```bash
git clone https://github.com/RakagiX/Bot_APIBOR.git
cd Bot_APIBOR
```

### 3. Install Dependensi
```bash
pip install -r requirements.txt
```

---

## 🔑 Aktivasi Lisensi

Saat pertama kali bot dijalankan, salin **16 Karakter Machine ID** Anda, lalu buka generator web resmi:
👉 **[https://apps.skensala.my.id/BORAPI/](https://apps.skensala.my.id/BORAPI/)**

Masukkan Machine ID Anda pada website tersebut untuk mendapatkan **License Key** resmi secara instan.

---

## 🚀 Panduan Penggunaan

### 🎮 Mode Menu Interaktif (Direkomendasikan)
Jalankan bot melalui terminal atau klik file **`run.bat`** di Windows:
```bash
python bot.py
```

Antarmuka Menu:
```text
  =========================================================
   ApiBor - TokenHarbor Auto-Register & 9router Manager
   Created by Stealth - ConFeX - CCP
  =========================================================
  Model Default: mimo-v2.5:free

  [1] Buat 1 akun (+ test + inject)
  [2] Buat batch (N akun)
  [3] Test semua API key
  [4] List akun & key
  [5] Test 1 key (input)
  [6] Inject semua ke 9router (Fixed)
  [7] Lihat 9router entries (Fixed)
  [8] Patch 9router (Konfigurasi Free Models & Node)
  [0] Exit
```

---

### 💻 Mode Perintah Cepat (CLI)
```bash
# Membuat 1 akun baru dan langsung diinjeksi ke 9router
python bot.py 1

# Membuat 1 akun tanpa injeksi ke 9router
python bot.py 1 --no-inject

# Membuat batch 5 akun baru secara berurutan
python bot.py batch 5

# Menguji seluruh API key yang tersimpan di apikeys.txt
python bot.py test

# Menginjeksi seluruh akun di accounts.json ke database 9router
python bot.py inject

# Menampilkan daftar akun aktif yang ada di 9router
python bot.py 9router

# Menerapkan patch node provider & model gratis ke database 9router
python bot.py patch
```

---

## 🌐 Integrasi 9router (3 Langkah Mudah)

Untuk menghubungkan seluruh akun ke **9router**:

1. **Langkah 1: Terapkan Patch (Cukup 1x di awal)**
   - Jalankan `python bot.py` lalu pilih **`[8] Patch 9router`** (atau `python bot.py patch`).
   - Bot akan mendaftarkan node `openai-compatible-chat-tokenbor` dan mengaktifkan 3 model gratis.
2. **Langkah 2: Buat Akun & Injeksi**
   - Pilih **`[2] Buat batch`** untuk membuat akun (misal 5 akun).
   - Pilih **`[6] Inject semua ke 9router`** untuk memasukkan API key.
3. **Langkah 3: Buka Dashboard & Gunakan di AI Editor**
   - Buka browser: **`http://localhost:20128/dashboard/providers`**
   - Gunakan endpoint berikut di aplikasi AI Coding favorit Anda (Cline, Roo-Code, Cursor, OpenCode, Aider):
     ```yaml
     Base URL: http://localhost:20128/v1
     API Key : sk_9router
     Model   : tokenbor/mimo-v2.5:free
     ```

---

## 🌐 Konfigurasi Proxy (Opsional)

Jika ingin menggunakan proxy:
```bash
# Windows Command Prompt:
set BOTBOR_PROXY=http://username:password@ip_proxy:port

# Linux / macOS / Git Bash:
export BOTBOR_PROXY="http://username:password@ip_proxy:port"
```
Atau buat file `.env` di folder utama:
```env
BOTBOR_PROXY="http://username:password@ip_proxy:port"
```

---

## ❓ FAQ & Troubleshooting

<details>
<summary><b>1. Mengapa muncul pesan <i>Captcha / Human check triggered</i>?</b></summary>
<p>Cloudflare Turnstile pada TokenHarbor terkadang aktif jika mendeteksi lonjakan request dari IP yang sama. Cukup beri jeda 1-2 menit sebelum mencoba kembali atau gunakan fitur Proxy.</p>
</details>

<details>
<summary><b>2. Mengapa model berbayar TokenHarbor menghasilkan error 403 <i>balance_zero</i>?</b></summary>
<p>API Key gratis TokenHarbor dikhususkan untuk model tier gratis. Fitur Menu [8] (Patch) telah menonaktifkan model-model berbayar sehingga 9router hanya merutekan request ke model gratis yang 100% stabil.</p>
</details>

<details>
<summary><b>3. Di mana letak file database 9router?</b></summary>
<p>Bot secara otomatis mendeteksi database SQLite 9router di:
<br>• <b>Windows:</b> <code>%APPDATA%\9router\db\data.sqlite</code>
<br>• <b>Linux / macOS:</b> <code>~/.9router/db/data.sqlite</code></p>
</details>

---

## 📄 Lisensi & Pembuat
- **Lead Developer:** **Stealth - ConFeX - CCP**
- **Repository:** [https://github.com/RakagiX/Bot_APIBOR](https://github.com/RakagiX/Bot_APIBOR)
- **Web Key Generator:** [https://apps.skensala.my.id/BORAPI/](https://apps.skensala.my.id/BORAPI/)

<div align="center">
  <sub>🔥 <b>Bot_APIBOR</b> — Engineered with passion by <b>Stealth - ConFeX - CCP</b> 🔥</sub>
</div>
