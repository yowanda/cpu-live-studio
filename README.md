<div align="center">

# cpu-live-studio

**Live TikTok dari PC/VPS tanpa GPU — encode x264 di CPU, push RTMP.**

[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![ffmpeg](https://img.shields.io/badge/ffmpeg-libx264-green)](https://ffmpeg.org/)
[![GPU](https://img.shields.io/badge/GPU-tidak%20perlu-brightgreen)](#kenapa-ini-bisa)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

</div>

---

## Masalahnya

TikTok LIVE Studio mewajibkan GPU **NVIDIA GTX 10 series ke atas atau AMD
Radeon**, RAM 8 GB. VPS murah dan server tanpa GPU langsung ditolak di cek
hardware, sekuat apa pun CPU-nya. Spoofing nama GPU tidak menolong, karena
yang dibutuhkan encoder aslinya.

## Kenapa ini bisa

TikTok punya jalur resmi kedua untuk live dari komputer: **akses live PC**
dengan **server URL + stream key per sesi**, diambil dari
[LIVE Producer](https://livecenter.tiktok.com/producer). Jalur ini tidak
melewati LIVE Studio sama sekali — encoder apa pun yang bisa push RTMP
boleh dipakai, dan **x264 di CPU sanggup** untuk stream vertikal
720×1280@30. Repo ini encoder-nya: satu script Python + ffmpeg, auto-restart
kalau koneksi putus, stream key tidak pernah tercetak di log.

> Jujur soal batasnya: repo ini tidak bisa membuat stream key. Key hanya
> keluar kalau akunmu disetujui akses live PC oleh TikTok. Tanpa persetujuan
> itu, tidak ada jalur resmi live dari server tanpa GPU.

## Langkah 1 — minta akses live PC (sekali saja, gratis)

Syarat di halaman aplikasi resmi TikTok: akun berumur **30+ hari**, umur
**18+**, akses LIVE tidak sedang disuspend, tidak ada suspend LIVE dalam
30 hari terakhir, data yang diajukan asli. Halaman aplikasi tidak mencantumkan
syarat jumlah follower.

1. Buka halaman aplikasi akses live PC TikTok, login akun yang akan live.
2. Isi form-nya. TikTok bisa meminta tautan channel platform lain
   (mis. YouTube) + screenshot bukti kepemilikan.
3. Tunggu persetujuan. Pengalaman kreator lain: bisa disetujui dalam
   hitungan menit, tapi tidak ada jaminan waktu/hasil.

## Langkah 2 — ambil server URL + stream key (tiap sesi live)

1. Buka [livecenter.tiktok.com/producer](https://livecenter.tiktok.com/producer),
   login akun yang disetujui.
2. **Go LIVE**, isi judul (maks 32 karakter), pilih opsi agar LIVE tidak
   berakhir otomatis, mulai.
3. Salin **Server URL** dan **Stream Key** sesi itu.
4. Key berlaku per sesi dan kedaluwarsa setelah tidak aktif — buat
   **kurang dari 1 jam sebelum** live, jangan dipakai ulang sesi berikutnya.

## Langkah 3 — jalankan encoder

Butuh Python 3.9+ dan ffmpeg dengan libx264.

```bash
git clone https://github.com/yowanda/cpu-live-studio.git
cd cpu-live-studio

# Cek dulu CPU sanggup realtime atau tidak (encode test 10 detik)
./scripts/check-cpu.sh

# Live dari file video (loop) + musik
export RTMP_URL='rtmp://server-url-dari-live-producer'
export STREAM_KEY='stream-key-sesi-ini'
python3 stream.py --source file --input scene.mp4 --audio musik.mp3
```

| Opsi | Default | Keterangan |
| --- | --- | --- |
| `--width` / `--height` | 720×1280 | Vertikal untuk TikTok. 1080×1920 kalau CPU kuat |
| `--fps` | 30 | |
| `--bitrate` | 2500 kbps | Naikkan ke 4000–6000 kalau upload kencang |
| `--preset` | `veryfast` | CPU lemah: `superfast` / `ultrafast` |
| `--test-out out.mp4` | — | Encode ke file lokal, tidak push (buat tes) |
| `--no-restart` | — | Matikan auto-restart |

## Keamanan stream key

- Key hanya lewat environment variable, **tidak pernah** ditulis ke file
  repo dan dimasking (`***`) di semua log.
- `.env` masuk `.gitignore`. Jangan commit, jangan screenshot, jangan
  tempel di chat mana pun — siapa pun yang pegang key bisa live atas
  namamu di sesi itu.
- Key bocor = akhiri sesi LIVE-nya, buat sesi baru untuk key baru.

## Hasil tes

Di VM 1,5 vCPU bersama: encode test 720×1280@30 `veryfast` 10 detik
selesai realtime dengan total CPU ±3,4 detik — headroom besar. VPS
2–4 core biasa lebih dari cukup; yang menentukan tinggal kecepatan upload
(minimal 2× bitrate) dan persetujuan akses live PC dari TikTok.

## Lisensi

MIT. Bukan produk TikTok, tidak berafiliasi. Pakai hanya untuk akunmu
sendiri dan patuhi Ketentuan Layanan serta Panduan Komunitas TikTok.
