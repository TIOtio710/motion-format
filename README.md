# Skill Motion Format v2.1.0

Skill Claude untuk membuat video motion graphic lewat chat dengan alur kerja Motion Format:
brief → gaya → gambar uji adegan 1 → naskah → suara → semua adegan → revisi → MP4.

## Yang baru di v2.1

- **Mesin sekarang Remotion.** Alur 8 langkah sama, tapi video dirender lewat Remotion (`remotion-templates/`). Hasil 7 gaya sama dengan versi HTML sebelumnya (dicek per frame).
- `mf.py studio <proyek>` membuka Remotion Studio untuk pratinjau; proyek tersimpan di `remotion-templates/proyek/`.
- Setelah pasang: `cd ~/.claude/skills/motion-format/remotion-templates && npm install` (sekali saja).

## Yang baru di v2

- **Ditulis ulang dari nol** dengan alur kerja tim Motion Format.
- **7 resep gaya dari seri konten kami**: Isometrik Dibongkar, Sejarah 3D Sinematik, Tubuh Manusia
  Anime, Dunia 2D Bertekstur, Kartun Cel Cerah, Peta Relief Sinematik, Promo Produk & Iklan —
  masing-masing dengan contoh adegan yang langsung jalan.
- **Gaya yang kamu sebut langsung dipakai.** Claude tidak lagi menawarkan gaya lain kalau kamu
  sudah menentukan gayanya. Belum menentukan? Claude memberi 3 pilihan.
- **Gambar uji adegan 1 dulu**, baru suara. Kredit suara tidak terbuang kalau gayanya
  masih direvisi.
- **9:16 + subtitle per kata** jadi bawaan (Reels/TikTok/Shorts).
- **Setiap revisi dicadangkan otomatis.** Bilang "balikin yang tadi" kapan saja.
- Satu alat kerja `scripts/mf.py` (buat proyek, potret cek, waktu subtitle, cadangan, render MP4).

## Pasang

1. Ambil dari GitHub, langsung ke folder skill:
   ```bash
   git clone https://github.com/TIOtio710/motion-format.git ~/.claude/skills/motion-format
   ```
   Sudah pernah clone? Perbarui dengan `git -C ~/.claude/skills/motion-format pull`.
   Tanpa git: di halaman repo klik **Code → Download ZIP**, ekstrak, lalu salin foldernya ke
   `~/.claude/skills/motion-format`.
2. Mulai chat baru, lalu tanya: *"skill motion-format versi berapa yang aktif?"* → harus **2.1.0**.

Butuh: Google Chrome (atau Brave/Edge), Python 3, Node 18+, dan ffmpeg (Mac: `brew install ffmpeg`, Windows:
`winget install Gyan.FFmpeg`). Untuk suara: salah satu dari Fish Audio, HeyGen, atau Agen Arman (MCP professionals.ai) di Kustomisasi → Konektor. Arman hanya ada di project `professionals-ai`; di project lain, buat Agent voice cloning dengan model OmniVoice.

> Punya skill lain untuk motion graphic yang terpasang bersamaan? Sebaiknya pakai salah satu saja,
> supaya Claude tidak bingung memilih.

## Cara pakai

Cukup ngobrol:
- *"bikin video 9:16 gaya isometrik dibongkar: gimana kulkas bikin dingin, 40 detik, pakai suara"*
- *"bikin promo 15 detik untuk kopi susu Kopi Teras, warna brand hijau tua, ini logonya"*
- *"bikin video sejarah 3D tentang Mercusuar Alexandria"*
- *"pakai gaya ini"* + kirim gambar contoh

Revisi cukup satu kalimat: *"adegan 2 kelamaan"*, *"kurang detail"*, *"ganti suaranya lebih
semangat"*, *"balikin yang tadi"*.

## Isi

```
motion-format/
  SKILL.md                 alur kerja (dibaca Claude)
  references/              aturan video, mesin Remotion, suara, revisi, racik gaya, resep tiap gaya
  remotion-templates/      mesin Remotion: src/mesin, src/gaya/<gaya>/scene.ts, proyek/<video>/
  scripts/mf.py            alat kerja proyek (baru, potret, kata, render, studio, cadangan)
  legacy/                  mesin HTML lama (assets/, mf_html.py; hanya dipakai bandingkan.py)
```

## Lisensi

Lisensi Pembeli Motion Format — lihat `LICENSE`. Video yang kamu buat sepenuhnya milikmu.
