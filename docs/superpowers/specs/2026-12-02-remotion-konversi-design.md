# Konversi alur Motion Format ke Remotion — desain

## Tujuan
Seluruh 8 langkah alur (brief → gaya → gambar uji → naskah → suara → bangun adegan → revisi → render)
berjalan di Remotion, dengan hasil gerak 7 gaya yang sama seperti mesin HTML sekarang.
Alasan: pemilik skill suka hasil motion-nya dan butuh Remotion bisa menghasilkan yang serupa.

## Bukan tujuan
- Tidak mendesain ulang tampilan/gerak gaya.
- Tidak menulis ulang gambar canvas/three.js jadi DOM/SVG React.
- Tidak mengubah penyedia suara (Fish Audio/HeyGen/Agen Arman) atau aturan video.

## Anti-tujuan (gagal walau "jalan")
- Frame Remotion berbeda nyata dari frame mesin HTML pada detik yang sama.
- Pemula harus menyentuh React/TS; Claude tetap yang mengedit.

## Pendekatan (dipilih: hibrida)
Alternatif ditolak: tulis ulang penuh ke React (tampilan bergeser, jauh lebih lama).
1. **Pustaka mesin** `remotion-templates/src/mesin/` (TS): `lerp clamp sstep seg E nz rng hash`, `AMAN`,
   `<Label>`, `<Subtitle>` (frasa dari `kata.json`), `<Grain>`, teks per kata. Rumus disalin dari `core.html`.
2. **Gaya** `src/gaya/<id>/Scene.tsx`: kode gambar canvas/three.js dipindah hampir apa adanya;
   `frame(t)` dipanggil dari `useLayoutEffect` dengan `t = frame/fps`. Tekstur berat dibuat sekali (`useMemo`/ref).
   Gambar/font/data dimuat dengan `delayRender`/`continueRender`.
3. **Komposisi umum** `Proyek`: baca `proyek.json` (durasi, rasio, kata, audio) → `<Audio>` per klip VO/SFX/musik.
4. **Alat** `scripts/mf.py` tetap satu pintu: `baru` (salin gaya ke `src/proyek/<nama>`, daftar di Root),
   `potret` (`remotion still` → lembar cek), `kata` (tulis `kata.json`), `cadangan/riwayat/pulihkan` (tak berubah),
   `render` (`remotion render` lalu ffmpeg loudnorm ±-15 LUFS; `--sampai 8` = cek 8 detik).
5. **Docs**: `SKILL.md` + `references/mesin.md` (→ `mesin-remotion.md`) + 7 resep gaya diperbarui; semua tetap Bahasa Indonesia.

## Keputusan yang kuambil (koreksi bila salah)
- Teks GSAP (`build(tl)`, `wIn/wOut`): timeline GSAP dibuat `paused` lalu `tl.seek(t)` tiap frame — paling dekat dengan hasil lama.
- three.js: `preserveDrawingBuffer`, render dengan `--gl=angle`, concurrency 1 untuk gaya 3D.
- Jalur HTML lama dipindah ke `legacy/` dan dihapus hanya setelah semua gaya lolos pembandingan dan kamu setuju.
- Folder `remotion-templates/` dipertahankan (nama sama); 2 template teks yang ada tetap.

## Urutan kerja
1. Pustaka mesin + `Proyek` + `contoh-2d` (uji asap, bandingkan frame).
2. Port gaya satu per satu: tubuh-anime → kartun-cel → dunia-2d → promo-produk → peta-relief → isometrik → sejarah-3d.
3. `mf.py` + docs.
4. Verifikasi akhir.

## Verifikasi (definisi selesai)
- Tiap gaya: 3 frame (detik dari "Gambar uji" resepnya) Remotion vs mesin HTML, selisih rata-rata piksel kecil; dilihat mata.
- Nol error konsol; `mf.py render --sampai 8` menghasilkan MP4 bersuara tiap gaya; satu render penuh gaya terberat (3D) kuukur waktunya.

## Diserahkan ke pembangun
Ambang selisih piksel, struktur detail `proyek.json`, penanganan font (`@remotion/google-fonts`), nama berkas lembar cek.
