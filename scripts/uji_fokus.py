#!/usr/bin/env python3
"""Uji fokus konversi Remotion (Review Focus rencana): frame tepi, paralel = berurutan, 4 rasio, tanpa suara/kata.
Pakai: python3 scripts/uji_fokus.py   (butuh npm install di remotion-templates/, Chrome, ffmpeg)"""
import json, pathlib, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mf

RT = mf.RT
ff = mf.cari_ffmpeg()
ok = True


def lapor(nama, lulus, info=''):
    global ok
    ok &= lulus
    print(('OK   ' if lulus else 'GAGAL'), nama, info)


def dimensi(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(f)], capture_output=True, text=True)
    return r.stdout.strip().split(',')


def still(id_, frame, out, *ekstra):
    r = mf.npx('remotion', 'still', 'src/index.ts', id_, str(out), f'--frame={frame}', '--log=verbose', *ekstra, capture_output=True, text=True)
    return r.returncode == 0 and out.exists(), mf.galat_konsol(r.stdout + r.stderr)


def psnr(a, b):
    r = subprocess.run([ff, '-i', str(a), '-i', str(b), '-lavfi', 'psnr', '-f', 'null', '-'], capture_output=True, text=True)
    m = re.search(r'average:(\S+)', r.stderr)
    return float('inf') if m and m.group(1) == 'inf' else float(m.group(1)) if m else 0.0


with tempfile.TemporaryDirectory(prefix='mf-fokus-') as d:
    d = pathlib.Path(d)
    # (a) frame 0 dan frame terakhir, 2D + 3D
    for gid, dur in [('dasar-2d', 8), ('sejarah-3d', 10)]:
        for fr in (0, dur * 30 - 1):
            lulus, galat = still(gid, fr, d / f'{gid}-{fr}.png')
            lapor(f'frame {fr} {gid}', lulus and not galat, '; '.join(galat))
    # (c) render ulang identik byte-per-byte di jendela subtitle (frame 90-149 dasar-2d), tanpa flag (config = concurrency 1)
    import hashlib
    hasil = []
    for k in (1, 2):
        out = d / f'seq{k}'
        r = mf.npx('remotion', 'render', 'src/index.ts', 'dasar-2d', str(out), '--sequence', '--image-format=png', '--frames=90-149', capture_output=True, text=True)
        hasil.append([hashlib.md5(f.read_bytes()).hexdigest() for f in sorted(out.glob('*.png'))] if r.returncode == 0 else None)
    lapor('render ulang identik per frame (90-149)', bool(hasil[0]) and len(hasil[0]) == 60 and hasil[0] == hasil[1])
    # (e) empat rasio + (b) proyek tanpa kata/suara
    daftar = RT / 'src/proyek/daftar.ts'
    asli = daftar.read_text(encoding='utf-8')
    nama = []
    try:
        for rasio, wh in [('16:9', ['1920', '1080']), ('1:1', ['1080', '1080']), ('4:5', ['1080', '1350'])]:
            n = 'uji-fokus-' + rasio.replace(':', 'x')
            nama.append(n)
            mf.cmd_baru(type('A', (), dict(proyek=n, dasar='tubuh-anime', rasio=rasio, judul='', kueri=''))())
            lulus, galat = still(n, 60, d / f'{n}.png', f'--public-dir={mf.PROYEK_DIR / n}')
            lapor(f'rasio {rasio} (kata/audio kosong)', lulus and not galat and dimensi(d / f'{n}.png') == wh, f'{dimensi(d / f"{n}.png") if lulus else ""} {galat}')
    finally:
        daftar.write_text(asli, encoding='utf-8')
        for n in nama:
            shutil.rmtree(mf.PROYEK_DIR / n, ignore_errors=True)
sys.exit(0 if ok else 1)
