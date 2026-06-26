# Aplikasi Penilaian Antar Anggota Kelompok (Peer-to-Peer)

Aplikasi web (Streamlit) untuk penilaian **peer-to-peer** pada proyek kelompok
mata kuliah S1. Setiap mahasiswa login, lalu menilai **rekan satu kelompoknya**
(tanpa menilai diri sendiri) pada **5 dimensi** dengan skala Likert **1–5**.
Hasil disimpan otomatis ke **Google Sheets**. Seluruh antarmuka berbahasa Indonesia.

## Fitur

- Login per mahasiswa (NIM + kata sandi) dari file `roster.csv`.
- Form penilaian (`st.form`) untuk semua rekan sekelompok sekaligus.
- Panduan rubrik tampil sebagai tooltip dan panel yang dapat dibuka.
- Justifikasi **wajib** bila memberi nilai 5, 2, atau 1 (sesuai catatan rubrik).
- Penyimpanan permanen ke Google Sheets (tahan restart Streamlit Cloud).
- Pencegahan pengisian ganda (satu kali per mahasiswa).

## Struktur Berkas

| Berkas | Fungsi |
|--------|--------|
| `app.py` | Aplikasi utama (alur login + form penilaian) |
| `rubric.py` | Data 5 dimensi & interpretasi tiap skor (Bahasa Indonesia) |
| `auth.py` | Membaca roster & verifikasi login |
| `gsheet.py` | Koneksi & penulisan ke Google Sheets |
| `roster.csv` | Daftar mahasiswa (Anda isi sendiri) |
| `requirements.txt` | Daftar dependensi Python |
| `.streamlit/secrets.toml.example` | Contoh konfigurasi rahasia |

## 1. Menyiapkan Roster

Edit `roster.csv`. Kolom wajib:

```csv
kelompok,nim,nama,password
1,2101001,Andi Pratama,rahasia1
1,2101002,Budi Santoso,rahasia2
2,2101005,Eka Putra,rahasia3
```

- **`nim`** dipakai sebagai username saat login.
- Mahasiswa dengan **`kelompok`** sama akan saling menilai (kecuali diri sendiri).
- **`password`** di sini berupa teks biasa (plaintext) — praktis, tetapi bukan
  keamanan tingkat tinggi. Cukup untuk penggunaan di kelas.

### (Opsional) Kata sandi lebih aman dengan bcrypt

Ganti kolom `password` menjadi `password_hash`, lalu isi dengan hash bcrypt:

```bash
python auth.py "katasandiku"   # mencetak hash, salin ke kolom password_hash
```

`auth.py` otomatis mendeteksi kolom mana yang dipakai.

## 2. Menyiapkan Google Sheets

1. Buat **Spreadsheet** baru di Google Sheets. Salin **ID** dari URL:
   `https://docs.google.com/spreadsheets/d/`**`<ID_SPREADSHEET>`**`/edit`
2. Buat **Service Account** di [Google Cloud Console](https://console.cloud.google.com/):
   - Aktifkan **Google Sheets API** dan **Google Drive API**.
   - Buat service account → buat **kunci** (Key) format **JSON** → unduh.
3. **Bagikan** spreadsheet ke alamat email service account
   (`...@...iam.gserviceaccount.com`) dengan akses **Editor**.
4. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`
   dan isi `[gcp_service_account]` (dari JSON) serta `spreadsheet_id`.

> Aplikasi otomatis membuat worksheet `Hasil` beserta baris header saat pertama
> kali menyimpan data.

### Bukti (Evidence)

Mahasiswa **tidak mengunggah berkas** ke aplikasi. Sebagai gantinya, mereka
mengunggah bukti (PDF/gambar) ke Google Drive **mereka sendiri**, lalu menempelkan
**tautannya** di kolom isian opsional. Tautan itu disimpan apa adanya pada kolom
`evidence` di Google Sheet untuk Anda periksa. Ingatkan mahasiswa untuk mengatur
berbagi tautan agar dapat Anda buka.

## 3. Menjalankan Secara Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

Buka URL yang ditampilkan (biasanya `http://localhost:8501`).

## 4. Deploy ke Streamlit Community Cloud

> ✅ **Roster TIDAK ikut ke GitHub.** `roster.csv` (berisi password) sudah
> diabaikan `.gitignore`. Saat deploy, roster ditempel ke **Streamlit Secrets**
> (blok `[roster]`), bukan ke repositori — jadi password tetap aman meski repo
> publik. Aplikasi membaca roster dari secrets bila ada; jika tidak, baru membaca
> file `roster.csv` lokal.

**Langkah deploy:**

1. **Buat repo GitHub** lalu unggah berkas proyek (roster & secrets otomatis
   dikecualikan oleh `.gitignore`):
   ```bash
   cd D:\Model\peer-to-peer
   git init
   git add .
   git commit -m "Aplikasi penilaian peer-to-peer"
   git branch -M main
   git remote add origin https://github.com/<user>/<repo>.git
   git push -u origin main
   ```
2. Cek di GitHub bahwa **`secrets.toml` dan `roster.csv` TIDAK ada** di repo.
   Yang ada hanya berkas kode (`app.py`, `auth.py`, dll.).
3. Buka [share.streamlit.io](https://share.streamlit.io) → **Create app** →
   pilih repo tadi, branch `main`, main file **`app.py`** → **Deploy**.
4. Buka **Settings → Secrets**, lalu tempel:
   - seluruh isi `.streamlit/secrets.toml` lokal Anda (`[gcp_service_account]`
     dan `[gsheet]`), **dan**
   - seluruh isi file **`roster_secrets_block.txt`** (blok `[roster]` yang dibuat
     otomatis di folder proyek — berisi roster lengkap sebagai CSV).

   Simpan; aplikasi akan otomatis restart.
5. Bagikan URL aplikasi ke mahasiswa beserta `nim` + `password` masing-masing.

> **Memperbarui roster setelah deploy:** edit `roster.csv`, jalankan ulang langkah
> pembuatan `roster_secrets_block.txt` (atau edit blok `[roster]` langsung), lalu
> perbarui isinya di **Settings → Secrets**. Tidak perlu push ulang ke GitHub.

> **Opsi lebih aman (bcrypt):** ganti kolom `password` menjadi `password_hash`
> berisi hash bcrypt (`python auth.py "passwordnya"`). `auth.py` otomatis
> mendukungnya, baik dari file maupun dari secrets.

## Kolom Hasil di Google Sheet

`timestamp, kelompok, nim_penilai, nama_penilai, nim_dinilai, nama_dinilai,
kontribusi, keandalan, kualitas, kolaborasi, inisiatif, total, justifikasi, evidence`

Satu baris = satu penilaian (penilai → satu rekan).

## Catatan Etika Penilaian

Penilaian bersifat **rahasia**. Mahasiswa diminta menilai berdasarkan perilaku
dan bukti nyata selama proyek — bukan pertemanan, kepribadian, atau popularitas.
Dosen dapat menyesuaikan nilai bila tampak tidak konsisten, bias, atau tidak
didukung bukti proyek.
