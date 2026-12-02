#!/usr/bin/env python3
"""Bandingkan frame mesin HTML (mf.py lama) dengan komposisi Remotion untuk gaya yang sama.

  python3 scripts/bandingkan.py <id-gaya> [--t 0.5,3,7] [--min 25] [--q v=noir] [--props '{"varian":"noir"}']

Cetak PSNR (dB) per detik; keluar 1 bila ada yang di bawah --min. Detik bawaan diambil dari bagian
"Gambar uji" resep gayanya (references/gaya/<id>.md), cadangan 0.5,3,7.
"""
import argparse, pathlib, re, subprocess, sys, tempfile

AKAR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR / 'scripts'))
import mf_html as mf  # noqa: E402

FPS = 30
DASAR = {'dasar-2d': '2d', 'dasar-3d': '3d'}   # id Remotion -> --dasar mf.py


def detik_bawaan(gid):
    f = AKAR / 'references' / 'gaya' / f'{gid}.md'
    if f.exists():
        bagian = re.split(r'^## Gambar uji', f.read_text(encoding='utf-8'), flags=re.M)
        if len(bagian) > 1:
            m = re.search(r'--t\s+([0-9.,<>a-zA-Z ]+?)(?:[`\s*]|$)', bagian[1])
            if m:
                ts = [float(x) for x in m.group(1).split(',') if re.fullmatch(r'\d+(\.\d+)?', x.strip())]
                if ts:
                    return ts
    return [0.5, 3, 7]


def potret_html(gid, ts, q, tmp):
    p = tmp / 'html'
    mf.cmd_baru(argparse.Namespace(proyek=str(p), dasar=DASAR.get(gid, gid), rasio='9:16', judul=''))
    hal = mf.Halaman(mf.rakit(p), q)
    try:
        out = []
        for i, t in enumerate(ts):
            hal.ke(t)
            f = tmp / f'html-{i}.jpg'
            f.write_bytes(hal.foto(95))
            out.append(f)
        return out
    finally:
        hal.tutup()


def potret_remotion(gid, ts, props, tmp):
    out = []
    for i, t in enumerate(ts):
        f = tmp / f'rem-{i}.png'
        cmd = ['npx', 'remotion', 'still', 'src/index.ts', gid, str(f), f'--frame={round(t * FPS)}']
        if props:
            cmd.append(f'--props={props}')
        subprocess.run(cmd, cwd=AKAR / 'remotion-templates', check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        out.append(f)
    return out


def psnr(a, b):
    ff = mf.cari_ffmpeg()
    r = subprocess.run([ff, '-i', str(a), '-i', str(b), '-lavfi', '[0:v][1:v]scale2ref[x][y];[x][y]psnr', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'average:(\S+)', r.stderr)
    if not m:
        sys.exit('ffmpeg psnr gagal:\n' + r.stderr[-400:])
    return float('inf') if m.group(1) == 'inf' else float(m.group(1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('gaya'); ap.add_argument('--t', default=''); ap.add_argument('--min', type=float, default=25)
    ap.add_argument('--q', default=''); ap.add_argument('--props', default='')
    a = ap.parse_args()
    ts = [round(float(x) * FPS) / FPS for x in a.t.split(',') if x.strip()] if a.t else [round(t * FPS) / FPS for t in detik_bawaan(a.gaya)]
    with tempfile.TemporaryDirectory(prefix='mf-banding-') as d:
        tmp = pathlib.Path(d)
        h, r = potret_html(a.gaya, ts, a.q, tmp), potret_remotion(a.gaya, ts, a.props, tmp)
        gagal = False
        for t, x, y in zip(ts, h, r):
            p = psnr(x, y)
            gagal |= p < a.min
            print(f'{a.gaya}  t={t:g}s  PSNR {p:.1f} dB' + ('  <-- DI BAWAH AMBANG' if p < a.min else ''))
            if a.gaya and p < a.min:   # simpan pasangan untuk dilihat mata
                keep = AKAR / 'remotion-templates' / 'out' / f'banding-{a.gaya}-{t:g}'
                x.rename(str(keep) + '-html.jpg'); y.rename(str(keep) + '-remotion.png')
    sys.exit(1 if gagal else 0)


if __name__ == '__main__':
    main()
