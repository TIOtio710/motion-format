# Mesin adegan Motion Format (Remotion)

## 1. Cara kerjanya

Satu video = satu proyek di `remotion-templates/proyek/<nama>/` dengan `scene.ts` (yang kamu edit),
`kata.json`, `assets/audio/`, `assets/gambar/`. `mf.py baru` menyalin gaya ke sana dan mendaftarkannya di
`src/proyek/daftar.ts`. Remotion memanggil `buat(m)` sekali (membuat canvas/three.js/DOM), lalu **untuk tiap
frame** menggeser timeline GSAP ke `t = frame/30` dan memanggil `frame(t)`. Hasilnya setara mesin
HTML lama (PSNR 42–52 dB terhadap versi HTML di semua gaya). Render selalu `concurrency=1` (config): frame paralel pada Chrome sistem bisa kehilangan subtitle.
- Pratinjau: `python3 scripts/mf.py studio <proyek>` (Remotion Studio, ada penggeser waktu).
- Potret cek: `mf.py potret <proyek> --t 1,4` → `lembar.jpg` + daftar error JS.
- Render: `mf.py render <proyek> [--sampai 8]` → MP4 bersuara (suara dicampur ffmpeg, loudness ±-15 LUFS).

## 2. Susunan scene.ts

```ts
import type {Gaya, SceneDef} from '../../src/mesin';
export const gaya: Gaya = {
  id: 'nama-proyek', judul: 'Judul video', rasio: '9:16',   // 9:16 · 16:9 · 1:1 · 4:5
  dur: 32,                                                   // detik; HARUS sama dengan SCENE.dur di bawah
  fontUrls: ['https://fonts.googleapis.com/css2?family=...'],// font gaya
  css: `#stage{background:#000} .judul{...}`,                // gaya teks/latar
  body: `<div id="dunia"></div><div class="judul" id="tJudul">...</div>`,
  buat(m): SceneDef {
    const {W, H, AMAN, $, kanvas, E, seg, lerp, nz, rng, label, wIn, wOut /* ... */} = m;
    // ... kode gambar: sama dengan gaya HTML lama ...
    const SCENE = {dur: 32, frame(t) {/* gambar dunia pada detik t */}, build(tl) {/* teks GSAP */}, /* ... */};
    return SCENE;
  },
};
```
Berkas diawali `// @ts-nocheck` (kode gambar ditulis longgar seperti HTML lama).

`SceneDef` (yang dikembalikan `buat`):
| kunci | wajib | isi |
|---|---|---|
| `dur` | ya | durasi detik (sama dengan `gaya.dur`; beda = peringatan di konsol) |
| `frame(t)` | ya | gambar seluruh dunia pada detik `t` |
| `build(tl)` | – | animasi teks GSAP (`wIn`, `wOut`, `tl.to(...)`) pada timeline `tl` |
| `audio` | – | `{vo:[{src,at,teks,vol}], sfx:[{src,at,vol}], music:{src,vol}, loops:[{src,a,b,vol}]}`; `src` relatif ke folder proyek (`assets/audio/vo-01.mp3`) |
| `kata` | – | waktu kata `[{w,t0,t1}]`; bila kosong dipakai `kata.json` (dari `mf.py kata`) |
| `sub` | – | `{gaya:'polos'\|'pil'\|'mati', font, warna, aksen, kunci:[], maks:4, y:.68 \| (t,frasa)=>({x,y})}` |
| `muat()` | – | Promise yang ditunggu sebelum render (mis. memuat `assets/gambar/*.png` lewat `staticFile`) |
| `siap(t)` | – | Promise yang ditunggu setelah tiap frame (jarang perlu) |

## 3. Perkakas `m` (sama dengan mesin HTML lama)

| nama | guna |
|---|---|
| `W H RASIO TEGAK` | ukuran panggung (1080×1920 untuk 9:16), `TEGAK` = layar tegak |
| `AMAN` | `{atas,bawah,kiri,kanan}` batas zona aman teks |
| `$ $$ mk(tag,cls,parent,html) svgEl(tag,attrs,parent) kanvas(w,h,parent)` | DOM/SVG/canvas; `$('#stage')` = panggung |
| `lerp clamp sstep seg(t,a,b) E.{out,in,io,s,ox,back,pegas}` | hitungan gerak |
| `nz(t,benih)` | goyang halus -1..1 |
| `rng(benih)` `hash(n)` | angka acak berbenih (selalu sama tiap render) |
| `wIn(tl,el,at,{y,x,b,d,st})` `wOut(...)` `W8(el)` | teks masuk/keluar per kata dengan blur berarah |
| `label({x,y,dx,dy,teks,warna,ukuran,font})` → `L.atur(t,muncul,hilang[,x,y])` | label penunjuk |
| `grainOn(opacity)` | butiran film (bergerak otomatis) |
| `q` | `URLSearchParams` dari `--kueri` (mis. `v=noir&s=senja` untuk `dunia-2d`) |
| `host kataProyek SUB` | elemen panggung, isi `kata.json`, daftar frasa subtitle |

Pola waktu: hitung semua dari `t` di `frame(t)`:
```js
const k = E.io(seg(t, 3.0, 4.2));           // 0→1 antara detik 3 dan 4,2
obj.style.transform = `translateY(${lerp(80, 0, k)}px)`;
```
Detik dari kata: `const T = w => (kataProyek||[]).find(k => k.w.toLowerCase().startsWith(w))?.t0 ?? 0;`

**Aturan emas:** semua gerak fungsi dari `t`. Dilarang `Date`, `performance.now`, `requestAnimationFrame`,
`setTimeout`, `Math.random()` tanpa benih (pakai `rng(seed)`). Remotion merender frame **tidak berurutan dan
paralel**; scene yang bergantung urutan akan beda dari pratinjau.

## 4. Canvas 2D

- Satu canvas penuh (`kanvas(W,H,$('#dunia'))`), digambar ulang tiap frame dari `t`.
- Tekstur berat dibuat **sekali** di `buat(m)`, lalu ditempel (`drawImage`) tiap frame.
- Partikel: daftar dibuat sekali dengan `rng`, posisi dihitung analitis dari `t`.

## 5. three.js (r128, `import * as THREE from 'three'`)

- `new THREE.WebGLRenderer({antialias:true, preserveDrawingBuffer:true})` — wajib, tanpa itu frame hitam.
- `REN.outputEncoding = THREE.sRGBEncoding; REN.toneMapping = THREE.ACESFilmicToneMapping;`
  warna hex lewat `new THREE.Color(hex).convertSRGBToLinear()`.
- Render di dalam `frame(t)`, bukan di loop sendiri. Daftarkan `m.alasPembersih(() => REN.dispose())`.
- `mf.py render` otomatis memakai `--gl=angle` (config) dan `--concurrency=1` bila `scene.ts` memakai `THREE.`.
- Jebakan r128: `PMREMGenerator.fromScene` bisa hitam (pakai lampu hemisfer); bidang dua sisi butuh
  `side: THREE.DoubleSide`; benda terbelah pakai `material.clippingPlanes` + `REN.localClippingEnabled = true`;
  render target pasca-proses (bloom) `HalfFloatType`; `pow()` basis negatif → NaN, `clamp` dulu;
  lapisan berdempet berkedip → celah ±0,01. Satu frame idealnya < 1 detik.

## 6. Jebakan JavaScript

- **Komentar `//` di tengah ekspresi/objek satu baris** menelan sisa baris. Taruh di baris sendiri atau `/* … */`.
- **Nama sama dengan perkakas mesin** (`label`, `seg`, `E`, `W`, `H`, `AMAN`) menimpa perkakas itu. Pakai nama lain.
- Waktu tersebar di banyak tempat → kumpulkan di `const WAKTU = {...}`. Ubah `dur` di **dua** tempat (`gaya.dur` dan `SCENE.dur`).

## 7. Gambar dari user

Taruh di `remotion-templates/proyek/<proyek>/assets/gambar/` (folder proyek = folder publik Remotion). Muat lewat `muat()`:
```js
import {staticFile} from 'remotion';
const muatGambar = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => { console.warn('[mf] gambar hilang:', src); r(null); }; i.src = staticFile(src); });
// muat: () => muatGambar('assets/gambar/produk.png').then(i => FOTO = i)
```
Gambar hilang → `null` (peringatan, render tetap jalan); gambar AI diperlakukan sama.

## 8. Cek sendiri sebelum menunjukkan

- `mf.py potret <proyek>` → baca `lembar.jpg` dengan Read. Detail: `--t 3.2,3.6` lalu `.potret/00.jpg` dst.
- Error JS tercetak di akhir `potret`/`render`. Nol error sebelum lanjut.
- Pratinjau gerak: `mf.py studio <proyek>`.
- Render lambat (> 2 dtk/frame)? kurangi bayangan, partikel, atau ukuran tekstur.
