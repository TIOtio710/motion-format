# Konversi Motion Format ke Remotion — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Alur 8 langkah Motion Format berjalan di Remotion, 7 gaya + 2 contoh dasar menghasilkan frame yang sama dengan mesin HTML.

**Architecture:** Pustaka mesin TS (`src/mesin/`) meniru perkakas `core.html` (`$ mk kanvas label wIn grain sub` + matematika) pada elemen host React. Tiap gaya jadi modul `buat(m): SceneDef` dengan kode gambar canvas/three.js hampir utuh. Komponen `Proyek` memasang scene sekali, lalu tiap frame memanggil `tl.seek(t)`, `scene.frame(t)`, `subFrame(t)`. `mf.py` tetap satu pintu, kini memanggil Remotion CLI.

**Tech Stack:** Remotion 4.0.290, React 18.3.1, TypeScript 5.6.3, gsap 3.12.5, three 0.128.0 (+@types/three 0.128), vitest (tes pustaka), Python 3 + ffmpeg (`mf.py`).

**Spec:** `docs/superpowers/specs/2026-12-02-remotion-konversi-design.md`

## Global Constraints

- Semua gerak = fungsi murni dari `t = frame / fps`; dilarang `Date`, `performance.now`, `requestAnimationFrame`, `setTimeout`, `Math.random()` tanpa benih (pakai `rng(seed)`).
- Tampilan tidak boleh didesain ulang; rumus disalin dari `assets/mesin/core.html`.
- Rasio: `9:16`=1080×1920, `16:9`=1920×1080, `1:1`=1080×1080, `4:5`=1080×1350. FPS 30.
- three.js pin `0.128.0`; `preserveDrawingBuffer: true`; render 3D dengan `--gl=angle` dan `--concurrency=1`.
- Dokumentasi, pesan CLI, komentar: Bahasa Indonesia. Nama berkas/identifier ikut gaya repo (`mesin`, `gaya`, `proyek`, `kata`).
- Jalur HTML lama (`assets/`, `core.html`, fungsi HTML di `mf.py`) tetap utuh sampai Task 15; hanya dipindah ke `legacy/` setelah semua gaya lolos pembandingan dan user setuju.
- Satu folder proyek = `remotion-templates/proyek/<nama>/` berisi `scene.ts`, `kata.json`, `assets/audio/`, `assets/gambar/`, `gaya.md`, `naskah.md`; dirender dengan `--public-dir=<folder itu>`.
- Commit hanya setelah user mengizinkan; pesan diakhiri `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

## Review Focus

1. Frame terakhir (`t = dur - 1/fps`) dan frame 0: scene tidak boleh error atau kosong.
2. `kata.json` kosong / tanpa VO / `audio` kosong: subtitle tidak dibuat, render tetap jalan.
3. Frame dirender tidak berurutan dan paralel oleh Remotion: hasil sama dengan berurutan (scene murni dari `t`).
4. Aset hilang (`assets/gambar/produk.png` tidak ada, font gagal dimuat): tidak menggantung, tercatat sebagai peringatan, render tetap selesai.
5. Keempat rasio (9:16, 16:9, 1:1, 4:5): `AMAN` dan `sub.y` benar, tidak ada teks di luar zona aman.

---

### Task 1: Pustaka matematika + infrastruktur tes

**Files:**
- Modify: `remotion-templates/package.json` (dependensi `gsap@3.12.5`, `three@0.128.0`, dev `@types/three@0.128.0`, `vitest`, `jsdom`; script `test`)
- Create: `remotion-templates/src/mesin/matematika.ts`, `remotion-templates/src/mesin/matematika.test.ts`

**Interfaces:**
- Produces (semua `export`): `lerp(a,b,k)`, `clamp(x,a=0,b=1)`, `sstep(a,b,x)`, `seg(t,a,b)`, `E: {lin,out,in,io,s,ox,back,pegas}` (masing-masing `(k:number)=>number`), `nz(t,s=0)`, `rng(seed:number): () => number`, `hash(n:number)`.

- [ ] **Step 1: Buat cabang `remotion-konversi`, `npm i` dependensi di atas, tambah script `"test": "vitest run"`.**
- [ ] **Step 2: Tulis tes `matematika.test.ts`.** Nilai harapan dihasilkan sekali dengan menjalankan potongan asli `core.html` di node (salin baris matematika, cetak hasil), lalu ditulis literal. Cakup: `E.io(.25)`, `E.back(.5)`, `E.pegas(.3)`, `seg(5,3,4)===1`, `seg(2,3,4)===0`, `sstep(0,8,4)`, `nz(1.5,2)`, `hash(3)`, dan tiga nilai pertama `rng(42)` (harus identik, urutan sama).
- [ ] **Step 3: Jalankan `npx vitest run` — harapan: GAGAL (modul belum ada).**
- [ ] **Step 4: Implementasi `matematika.ts`** dengan menyalin rumus persis dari `core.html` baris "matematika kecil" (jangan menyederhanakan konstanta).
- [ ] **Step 5: Jalankan `npx vitest run` — harapan: semua LULUS. Commit `feat(mesin): matematika + tes paritas`.**

### Task 2: Perkakas DOM, teks, label, subtitle, butiran

**Files:**
- Create: `remotion-templates/src/mesin/index.ts` (pabrik `buatMesin`), `dom.ts`, `teks.ts`, `label.ts`, `subtitle.ts`, `grain.ts`
- Test: `remotion-templates/src/mesin/subtitle.test.ts`, `label.test.ts`

**Interfaces:**
- Consumes: Task 1 (`matematika.ts`).
- Produces:
  - `type Rasio = '9:16'|'16:9'|'1:1'|'4:5'`; `UKURAN: Record<Rasio,[number,number]>`; `type Kata = {w:string;t0:number;t1:number}`.
  - `bagiFrasa(kata: Kata[], maks: number): Kata[][]` (aturan `subSiapkan`: tutup frasa bila penuh, kata sebelumnya berakhir `[.,!?;:…]`, atau jeda > .35 dtk).
  - `hitungAman(W:number,H:number): {atas:number;bawah:number;kiri:number;kanan:number}` (nilai persis `AMAN` di `core.html`).
  - `tataLabel(o:{x:number;y:number;dx?:number;dy?:number;teks:string;ukuran?:number}, aman): {kanan:boolean;tx:number;ty:number}` (logika `tata` di `label()`).
  - `buatMesin(host: HTMLElement, cfg: {rasio: Rasio; kata?: Kata[]}): Mesin` dengan anggota: `W H RASIO TEGAK AMAN`, matematika Task 1, `$ $$ mk svgEl kanvas`, `wIn wOut` (butuh `tl: gsap.core.Timeline`), `label(o)` → `{atur(t,a,b?,x?,y?)}`, `grainOn(opacity,blend?)`, `grainFrame(t)`, `subSiapkan(cfg)`, `subFrame(t)`, `tl` (timeline `paused`), `alasPembersih(fn: () => void): void` (daftarkan pembersih, mis. `renderer.dispose()`), `bersihkan()` (jalankan semua pembersih, lepas yang dipasang).
  - `$`/`$$`/`mk` mencari/menaruh di `host`, bukan `document`; `host` memiliki `#dunia`-style anak yang dibuat scene sendiri.

- [ ] **Step 1: Tulis `subtitle.test.ts`:** `bagiFrasa` pada kata contoh dari `assets/mesin/contoh-2d.html` dengan `maks:4` menghasilkan pembagian `[Saat matahari rendah,] [cahaya biru tersebar habis.]…` (hitung dengan tangan dari aturan di atas; assert panjang tiap frasa), dan `bagiFrasa([],4)` → `[]`.
- [ ] **Step 2: Tulis `label.test.ts`:** `tataLabel` dengan `x` dekat tepi kanan zona aman 9:16 memilih `kanan:false`; `ty` selalu terjepit di `[aman.atas+ukuran, aman.bawah-ukuran]`; `hitungAman(1080,1920)` = `{atas:180,bawah:1620,kiri:70,kanan:930}`; `hitungAman(1920,1080)` = `{atas:70,bawah:990,kiri:110,kanan:1810}`.
- [ ] **Step 3: Jalankan vitest — GAGAL.**
- [ ] **Step 4: Implementasi** semua modul dengan memindahkan logika `core.html` (bagian label, subtitle, `split/wIn/wOut`, grain) menjadi fungsi/kelas yang bekerja pada `host`. `wIn/wOut` tetap memakai GSAP (`tl.fromTo`). Tidak ada `requestAnimationFrame`/`Date`.
- [ ] **Step 5: Jalankan vitest + `npx tsc --noEmit` — LULUS. Commit `feat(mesin): dom, teks, label, subtitle, grain`.**

### Task 3: Komponen `Proyek`, registri, dan port `dasar-2d`

**Files:**
- Create: `remotion-templates/src/mesin/tipe.ts` (`SceneDef`, `Gaya`, `ProyekMeta`), `remotion-templates/src/Proyek.tsx`, `remotion-templates/src/gaya/dasar-2d/scene.ts`, `remotion-templates/src/proyek/daftar.ts`
- Modify: `remotion-templates/src/Root.tsx`, `remotion-templates/package.json` (script `studio` memakai `--public-dir`)

**Interfaces:**
- Consumes: Task 2 `buatMesin`, `Mesin`, `Rasio`, `Kata`.
- Produces:
  - `type SceneDef = { dur:number; frame(t:number):void; build?(tl): void; audio?:{vo?:{src:string;at:number;teks?:string;vol?:number}[]; sfx?:{src:string;at:number;vol?:number}[]; music?:{src:string;vol?:number;at?:number}|null; loops?:{src:string;a:number;b:number;vol?:number}[]}; kata?:Kata[]; sub?:SubCfg; muat?():Promise<unknown>; siap?(t:number):Promise<unknown> }`.
  - `type Gaya = { id:string; judul:string; rasio:Rasio; fontUrls:string[]; css:string; body:string; buat:(m:Mesin)=>SceneDef }`.
  - `Proyek: React.FC<{gaya:Gaya; kata?:Kata[]}>` — memasang scene sekali (`useLayoutEffect`), memegang `delayRender` sampai font + `muat()` selesai, lalu tiap frame `m.tl.seek(t,false); scene.frame(t); m.subFrame(t); m.grainFrame(t); await scene.siap?.(t)` (tutup `delayRender` per frame). Menampilkan `<Audio src={staticFile(src)} startFrom/from>` per VO/SFX/musik (lewat `<Sequence from={round(at*fps)}>`); klip hilang → `console.warn`, tidak melempar.
  - `daftar.ts`: `export const PROYEK: {id:string; gaya:Gaya; kata:Kata[]}[]`; `Root.tsx` membuat satu `<Composition>` per entri + satu per gaya bawaan (`id = gaya.id`), `durationInFrames = round(dur*30)` dihitung dari `scene.dur` lewat `calculateMetadata`.

- [ ] **Step 1: Port `assets/mesin/contoh-2d.html` ke `gaya/dasar-2d/scene.ts`.** `css`/`body`/`fontUrls` diambil dari blok `@HEAD`/`@BODY`; isi `@SCRIPT` jadi isi `buat(m)` dengan `m.$`, `m.kanvas`, `m.label`, dst. didestruktur di atas.
- [ ] **Step 2: Tulis `scripts/bandingkan.py`** lebih dulu di Task 4 jika perlu; di sini cukup `npx remotion still src/index.ts dasar-2d out/dasar-2d-3.png --frame=90` lalu baca PNG dengan Read: langit senja + judul + subtitle sesuai.
- [ ] **Step 3: `npx remotion render src/index.ts dasar-2d out/dasar-2d.mp4 --frames=0-59`; periksa nol error konsol, MP4 480×… sesuai rasio, 60 frame.**
- [ ] **Step 4: `npx tsc --noEmit` lulus (logika murni sudah dites di Task 1–2; komponen diverifikasi lewat Step 2–3). Commit `feat: komponen Proyek + dasar-2d`.**

### Task 4: Alat pembanding `bandingkan.py`

**Files:**
- Create: `scripts/bandingkan.py`

**Interfaces:**
- Consumes: `Halaman`, `cari_ffmpeg` dari `scripts/mf.py`; komposisi Remotion `<id-gaya>` dari Task 3.
- Produces: CLI `python3 scripts/bandingkan.py <id-gaya> [--t 0.5,3,7] [--min 25] [--q v=noir]` — cetak `t, PSNR` per detik; keluar `1` bila ada PSNR < `--min` (default 25 dB).

- [ ] **Step 1: Implementasi.** Detik default dibaca dari bagian "Gambar uji" `references/gaya/<id>.md` (fallback `0.5,3,7`). Potret HTML: `Halaman(rakit(proyek_sementara_dari_gaya)).ke(t); foto()`. Potret Remotion: `npx remotion still ... --frame=round(t*30) --public-dir=…`. PSNR: `ffmpeg -i a -i b -lavfi psnr -f null -` (ambil `average`). Berkas sementara di `tempfile`.
- [ ] **Step 2: Uji asap:** `python3 scripts/bandingkan.py dasar-2d` → cetak 3 baris PSNR; PSNR ≥ 25 (kecil karena butiran film/blur GSAP boleh berbeda sedikit). Bila di bawah, selidiki dan perbaiki Task 3 sebelum lanjut.
- [ ] **Step 3: Commit `feat: alat pembanding HTML vs Remotion`.**

### Task 5: Port `tubuh-anime`

**Files:**
- Create: `remotion-templates/src/gaya/tubuh-anime/scene.ts`
- Modify: `remotion-templates/src/proyek/daftar.ts` (daftar gaya)

**Interfaces:**
- Consumes: `Gaya`, `SceneDef`, `Mesin` (Task 2–3).
- Produces: `export const tubuhAnime: Gaya` dengan `id: 'tubuh-anime'`.

- [ ] **Step 1: Port `assets/gaya/tubuh-anime/scene.html` (266 baris)** sesuai pola Task 3 Step 1; daftarkan di `daftar.ts`/`Root.tsx`.
- [ ] **Step 2: `python3 scripts/bandingkan.py tubuh-anime` — semua PSNR ≥ 25; lihat PNG kedua sisi dengan Read; nol error konsol.**
- [ ] **Step 3: Commit `feat(gaya): tubuh-anime di Remotion`.**

### Task 6: Port `kartun-cel` (456 baris, 1 canvas, label+wIn)

**Files:** Create `remotion-templates/src/gaya/kartun-cel/scene.ts`; Modify `daftar.ts`.
**Interfaces:** Produces `kartunCel: Gaya` (`id:'kartun-cel'`).

- [ ] **Step 1: Port** `assets/gaya/kartun-cel/scene.html`.
- [ ] **Step 2: `bandingkan.py kartun-cel` ≥ 25 dB, dilihat mata, nol error. Commit `feat(gaya): kartun-cel`.**

### Task 7: Port `dunia-2d` (717 baris, 8 canvas, varian `?v=`)

**Files:** Create `remotion-templates/src/gaya/dunia-2d/scene.ts`; Modify `daftar.ts`.
**Interfaces:** Produces `dunia2d: Gaya`; varian (noir/cat air/ukiran/anime) dipilih lewat prop `varian?: string` pada `Gaya.buat(m, opsi?: {varian?: string})` — tambahkan parameter opsional `opsi` ke tipe `Gaya.buat` di `tipe.ts` dan teruskan dari `Proyek` (default tanpa varian).

- [ ] **Step 1: Baca cara scene asli membaca `?v=` (`q.get('v')`); ganti dengan `opsi.varian`.**
- [ ] **Step 2: Port; `bandingkan.py dunia-2d --q v=noir` dan satu varian lain (`--q v=<varian>`) ≥ 25 dB; Commit `feat(gaya): dunia-2d`.**

### Task 8: Port `promo-produk` (637 baris, DOM+canvas, gambar produk)

**Files:** Create `remotion-templates/src/gaya/promo-produk/scene.ts`; Modify `daftar.ts`.
**Interfaces:** Produces `promoProduk: Gaya`. Gambar memakai `SceneDef.muat` dengan `staticFile('assets/gambar/produk.png')`; gagal muat → `console.warn` dan lanjut (Review Focus 4).

- [ ] **Step 1: Tes tertulis dulu:** komposisi dirender tanpa `assets/gambar/produk.png` tidak menggantung dan tidak melempar (periksa dengan `remotion still` pada proyek uji tanpa gambar; harapan: PNG jadi + 1 peringatan).
- [ ] **Step 2: Port; `bandingkan.py promo-produk` ≥ 25 dB. Commit `feat(gaya): promo-produk`.**

### Task 9: Port `peta-relief` (431 baris, three+canvas, data garis pantai)

**Files:** Create `remotion-templates/src/gaya/peta-relief/scene.ts`, `daratan-50m.ts` (ubah dari `assets/gaya/peta-relief/daratan-50m.js`, `export const DARATAN = …`); Modify `daftar.ts`.
**Interfaces:** Produces `petaRelief: Gaya`; memakai `import * as THREE from 'three'`.

- [ ] **Step 1: Port; renderer `WebGLRenderer({antialias:true, preserveDrawingBuffer:true})`.**
- [ ] **Step 2: `npx remotion still ... --gl=angle` tampil bukan hitam (jebakan r128); `bandingkan.py peta-relief` ≥ 25 dB. Commit `feat(gaya): peta-relief`.**

### Task 10: Port `isometrik-dibongkar` + `dasar-3d`

**Files:** Create `src/gaya/isometrik-dibongkar/scene.ts`, `src/gaya/dasar-3d/scene.ts` (dari `assets/mesin/contoh-3d.html`); Modify `daftar.ts`.
**Interfaces:** Produces `isometrikDibongkar: Gaya`, `dasar3d: Gaya`. Pembersihan: daftarkan `renderer.dispose()` lewat `m.alasPembersih(fn)` (Task 2).

- [ ] **Step 1: Port keduanya; `clippingPlanes` + `localClippingEnabled` dipertahankan.**
- [ ] **Step 2: `bandingkan.py isometrik-dibongkar` dan `dasar-3d` ≥ 25 dB; ukur waktu render 10 frame dengan `--gl=angle --concurrency=1` dan catat di komentar kepala berkas. Commit `feat(gaya): isometrik-dibongkar + dasar-3d`.**

### Task 11: Port `sejarah-3d` (510 baris, three + bloom `HalfFloatType`)

**Files:** Create `src/gaya/sejarah-3d/scene.ts`; Modify `daftar.ts`.
**Interfaces:** Produces `sejarah3d: Gaya`.

- [ ] **Step 1: Port; bloom/render target tetap `HalfFloatType`.**
- [ ] **Step 2: `bandingkan.py sejarah-3d` ≥ 25 dB; render 8 detik (`--frames=0-239`) selesai tanpa error. Commit `feat(gaya): sejarah-3d`.**

### Task 12: Pintu `mf.py` untuk Remotion

**Files:**
- Modify: `scripts/mf.py` (perintah `baru`, `potret`, `kata`, `render`, `cadangan`; bantuan di docstring)
- Test: `scripts/test_mf_remotion.py` (unittest)

**Interfaces:**
- Consumes: `Gaya` ids (Task 3–11), `src/proyek/daftar.ts` (penanda baris `// @PROYEK-MULAI` / `// @PROYEK-SELESAI`).
- Produces: `proyek_dir(nama: str) -> pathlib.Path` (nama polos → `remotion-templates/proyek/<nama>`; nama berspasi/berhuruf non-ASCII dibersihkan jadi slug); `cmd_baru` membuat folder, menyalin `scene.ts` gaya menjadi `scene.ts` proyek (mengekspor `Gaya` bernama sama), menulis `kata.json` = `[]`, `naskah.md`, menambah baris impor ke `daftar.ts`, mencetak perintah studio; `cmd_potret` memanggil `remotion still` per `--t` lalu `lembar.jpg` (ffmpeg tile seperti sekarang) dan keluar `1` bila ada error konsol; `cmd_kata` menulis `kata.json` (logika bobot suara tetap, hanya format keluaran); `cmd_render` menjalankan `npx remotion render --public-dir=<proyek>` (3D ⇒ `--gl=angle --concurrency=1`), `--sampai N` ⇒ `--frames=0-<N*fps-1>`, lalu ffmpeg `loudnorm` ±-15 LUFS seperti `campur_audio` lama; `SIMPAN` pada `cmd_cadangan` menjadi `['scene.ts','naskah.md','kata.json','gaya.md']`.

- [ ] **Step 1: Tes `test_mf_remotion.py`:** `proyek_dir('Kopi Teras ☕')` → slug `kopi-teras`; `baru` ke direktori sementara menghasilkan `scene.ts`, `kata.json == []`, satu baris baru di `daftar.ts` di antara penanda; `baru` kedua dengan nama sama keluar dengan pesan "sudah ada" (kode ≠ 0); `kata` pada proyek tanpa audio menulis `[]` tanpa error.
- [ ] **Step 2: Jalankan `python3 -m unittest scripts.test_mf_remotion` — GAGAL.**
- [ ] **Step 3: Implementasi sesuai Interfaces.** Perintah `rakit` dihapus dari CLI baru (tidak ada lagi `index.html`); jalur HTML lama tetap ada di `legacy/` setelah Task 15 dan hanya dipanggil lewat `python3 legacy/mf-html.py` bila diperlukan.
- [ ] **Step 4: Tes lulus. Uji tangan: `mf.py baru uji --dasar tubuh-anime --rasio 9:16`, `mf.py potret uji --t 1,4`, `mf.py render uji --sampai 2` — MP4 2 detik ada, nol error.** Commit `feat(mf): perintah Remotion`.

### Task 13: Uji penuh Review Focus

**Files:** Test: `scripts/uji_fokus.py` (skrip verifikasi, bukan bagian produk)

**Interfaces:** Consumes semua gaya + `mf.py`.

- [ ] **Step 1: Skrip menjalankan, untuk `dasar-2d` dan satu gaya 3D:** (a) `remotion still` di frame `dur*30-1` dan frame 0; (b) render dengan `kata.json=[]` dan `audio` kosong; (c) render `--frames` 0-29 dengan `--concurrency=1` lalu `--concurrency=4`, bandingkan PSNR antar kedua MP4 (harapan: tak terhingga/≥ 50 dB); (d) proyek `promo-produk` tanpa gambar; (e) `--rasio` 16:9, 1:1, 4:5 menghasilkan ukuran MP4 yang benar (ffprobe).
- [ ] **Step 2: Jalankan; semua baris `OK`. Perbaiki mesin/gaya untuk tiap yang gagal. Commit `test: uji fokus Remotion`.**

### Task 14: Dokumentasi

**Files:** Modify `SKILL.md`, `README.md`, `CHANGELOG.md`, `references/mesin.md` (→ pindah isi jadi `references/mesin-remotion.md`), `references/revisi.md`, `references/suara.md`, `references/racik-gaya.md`, `references/gaya/*.md` (7), `CREDITS.md` bila three/gsap perlu dicatat.

**Interfaces:** Consumes semua perintah/nama berkas dari Task 12.

- [ ] **Step 1: Perbarui `SKILL.md`:** langkah 3–8 menyebut `scene.ts`, `kata.json`, `potret`/`render` via Remotion; tabel folder proyek baru; aturan emas tetap; Node + `npm i` di `remotion-templates/` jadi syarat (bersama Chrome/ffmpeg).
- [ ] **Step 2: `mesin-remotion.md`:** ganti struktur `scene.html` (`@HEAD/@BODY/@SCRIPT`) dengan struktur `Gaya` (`fontUrls/css/body/buat`), tabel `SceneDef`, perkakas `Mesin`, jebakan (komentar `//`, nama bentrok) yang masih berlaku; jebakan three r128 + `--gl=angle`. Setiap resep gaya: ganti rujukan `scene.html` dengan `gaya/<id>/scene.ts`.
- [ ] **Step 3: `CHANGELOG` 2.1.0 (Remotion).** Commit `docs: alur Remotion`.

### Task 15: Pindahkan jalur HTML ke `legacy/` dan verifikasi akhir

**Files:** Move `assets/` → `legacy/assets/`; copy HTML-era `scripts/mf.py` → `legacy/mf-html.py` (lalu `scripts/mf.py` sudah versi Remotion dari Task 12); Modify `scripts/bandingkan.py`.

**Interfaces:** Consumes semua tugas sebelumnya; tidak ada yang bergantung pada tugas ini.

- [ ] **Step 1: Tanya user** apakah semua 7 gaya sudah terlihat sama dan setuju HTML lama dipindah (jangan lanjut tanpa jawaban). Tunjukkan tabel PSNR dari Task 5–11.
- [ ] **Step 2: Setelah setuju:** `git mv assets legacy/assets`, salin `mf.py` HTML ke `legacy/mf-html.py`, sesuaikan path `MESIN`/`GAYA` di salinan itu; `bandingkan.py` memakai `legacy/` (ubah konstanta path).
- [ ] **Step 3: Verifikasi akhir:** `npx tsc --noEmit`, `npx vitest run`, `python3 -m unittest scripts.test_mf_remotion`, `bandingkan.py` untuk 7 gaya ≥ 25, render penuh gaya 3D terberat (catat durasi), satu render bersuara 8 detik (`mf.py render ... --sampai 8`) dengan VO uji. Semua hijau. Commit `chore: pindahkan jalur HTML ke legacy/`.
