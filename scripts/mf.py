#!/usr/bin/env python3
"""Motion Format · alat kerja proyek video (Remotion). Satu file, tanpa pip.

Butuh: Python 3.8+, Node 18+ (npm install di remotion-templates/), Chrome/Brave/Edge, dan ffmpeg.

  python3 mf.py baru <proyek> [--rasio 9:16|16:9|1:1|4:5] [--dasar <id-gaya>|2d|3d] [--judul "..."] [--kueri "v=noir"]
  python3 mf.py potret <proyek> [--t 0.3,1.5,4] [--n 9]      foto beberapa detik + lembar.jpg + cek error
  python3 mf.py kata <proyek>                                waktu tiap kata VO -> kata.json (untuk subtitle)
  python3 mf.py render <proyek> [--sampai 8] [--tanpa-audio] [--out nama.mp4]
  python3 mf.py cadangan <proyek> ["catatan"]   ·   riwayat <proyek>   ·   pulihkan <proyek> [nomor]
  python3 mf.py studio <proyek>                              buka Remotion Studio untuk pratinjau

<proyek> = nama proyek (folder remotion-templates/proyek/<nama>/).
Env opsional: CHROME=/path/chrome, FFMPEG=/path/ffmpeg, MF_RT=/path/remotion-templates.
"""
import argparse, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile, unicodedata

SKILL = pathlib.Path(__file__).resolve().parent.parent
RT = pathlib.Path(os.environ.get('MF_RT') or SKILL / 'remotion-templates')
PROYEK_DIR = RT / 'proyek'
RASIO = ('9:16', '16:9', '1:1', '4:5')
ALIAS_DASAR = {'2d': 'dasar-2d', '3d': 'dasar-3d'}
FPS = 30


# ---------------------------------------------------------------- alat bantu
def cari_ffmpeg(wajib=True):
    env = os.environ.get('FFMPEG')
    if env and os.path.exists(env):
        return env
    for p in [shutil.which('ffmpeg'), '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg']:
        if p and os.path.exists(p):
            return p
    if wajib:
        sys.exit('ffmpeg tidak ditemukan. Mac: "brew install ffmpeg" · Windows: "winget install Gyan.FFmpeg" · lalu ulangi.')
    return None


def slug(nama):
    s = unicodedata.normalize('NFKD', str(nama)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'video'


def proyek_dari(arg):
    p = pathlib.Path(arg).expanduser()
    if os.sep not in str(arg) and '/' not in str(arg):
        p = PROYEK_DIR / slug(arg)
    p = p.resolve()
    if p.parent != PROYEK_DIR.resolve():
        sys.exit(f'Proyek harus berada di {PROYEK_DIR} (id komposisi = nama folder). Pakai nama proyek, bukan path lain: {p}')
    if not (p / 'scene.ts').exists():
        sys.exit(f'Proyek tidak ada: {p} (butuh scene.ts). Buat dulu: mf.py baru <nama> --dasar <gaya>')
    return p


def npx(*args, cwd=None, **kw):
    return subprocess.run(['npx', *args], cwd=cwd or RT, **kw)


def baca_dur(p):
    m = re.search(r'^\s*dur:\s*([0-9.]+)', (p / 'scene.ts').read_text(encoding='utf-8'), flags=re.M)
    if not m:
        sys.exit(f'{p}/scene.ts: tidak ada baris "dur: <detik>".')
    return float(m.group(1))


def kueri_proyek(p):
    d = (RT / 'src' / 'proyek' / 'daftar.ts').read_text(encoding='utf-8')
    m = re.search(rf"id: '{re.escape(p.name)}'[^\n]*?kueri: (\"(?:[^\"\\\\]|\\\\.)*\")", d)
    return json.loads(m.group(1)) if m else ''


def rencana(p):
    """{dur, fps, audio} dari komposisi (membangun scene sekali di Chrome)."""
    r = subprocess.run(['node', 'scripts/rencana.mjs', p.name, str(p), kueri_proyek(p)], cwd=RT, capture_output=True, text=True)
    if r.returncode:
        sys.exit('gagal membaca rencana komposisi:\n' + r.stderr[-800:])
    return json.loads(r.stdout)


def galat_konsol(teks):
    """Baris galat JS dari log verbose Remotion (abaikan noise Chrome)."""
    return sorted({l.strip() for l in teks.splitlines()
                   if l.startswith('[Tab') and (re.search(r'\b\w*Error\b', l) or '[mf]' in l or 'Failed to load resource' in l)})


# ---------------------------------------------------------------- baru
def cmd_baru(a):
    nama = slug(a.proyek)
    p = PROYEK_DIR / nama
    if (p / 'scene.ts').exists():
        sys.exit(f'{p}/scene.ts sudah ada (proyek "{nama}" sudah ada). Pakai nama lain, atau hapus folder itu dulu.')
    dasar = ALIAS_DASAR.get(a.dasar, a.dasar)
    if (RT / 'src' / 'gaya' / nama).exists():
        sys.exit(f'Nama "{nama}" dipakai gaya bawaan (id komposisi bentrok). Pakai nama lain.')
    src = RT / 'src' / 'gaya' / dasar
    if not (src / 'scene.ts').exists():
        ada = sorted(d.name for d in (RT / 'src' / 'gaya').iterdir() if (d / 'scene.ts').exists())
        sys.exit(f'Dasar "{a.dasar}" tidak ada. Pilihan: 2d, 3d, {", ".join(ada)}')
    s = (src / 'scene.ts').read_text(encoding='utf-8')
    s = re.sub(r'export const \w+: Gaya = \{', 'export const gaya: Gaya = {', s, count=1)
    s = s.replace(f"id: '{dasar}'", f"id: '{nama}'", 1).replace("'../../mesin'", "'../../src/mesin'")
    s = re.sub(r"rasio: '[0-9]+:[0-9]+'", f"rasio: '{a.rasio}'", s, count=1)
    if a.judul:
        s = re.sub(r"judul: '[^']*'|judul: \"[^\"]*\"", lambda m: "judul: " + json.dumps(a.judul, ensure_ascii=False), s, count=1)
    (p / 'assets' / 'audio').mkdir(parents=True, exist_ok=True)
    (p / 'assets' / 'gambar').mkdir(parents=True, exist_ok=True)
    (p / 'scene.ts').write_text(s, encoding='utf-8')
    for f in src.iterdir():                      # berkas pendamping gaya (mis. data peta) ikut disalin
        if f.is_file() and f.name != 'scene.ts' and not f.name.startswith('.'):
            shutil.copy2(f, p / f.name)
    (p / 'kata.json').write_text('[]\n', encoding='utf-8')
    if not (p / 'naskah.md').exists():
        (p / 'naskah.md').write_text('# Naskah\n\n| # | Adegan (yang terlihat) | Kalimat VO | Durasi |\n|---|---|---|---|\n| 1 |  |  |  |\n', encoding='utf-8')
    daftar = RT / 'src' / 'proyek' / 'daftar.ts'
    d = daftar.read_text(encoding='utf-8')
    ident = nama.replace('-', '_')
    if '// @IMPOR-SELESAI' not in d or '  // @DAFTAR-SELESAI' not in d:
        sys.exit(f'{daftar}: penanda @IMPOR-SELESAI / @DAFTAR-SELESAI hilang; proyek tidak bisa didaftarkan.')
    if f"id: '{nama}'" not in d:                      # sudah terdaftar (folder pernah dihapus) = jangan dobel
        d = d.replace('// @IMPOR-SELESAI', f"import {{gaya as g_{ident}}} from '../../proyek/{nama}/scene';\nimport k_{ident} from '../../proyek/{nama}/kata.json';\n// @IMPOR-SELESAI")
        kueri = f", kueri: {json.dumps(a.kueri)}" if a.kueri else ''
        d = d.replace('  // @DAFTAR-SELESAI', f"  {{id: '{nama}', gaya: g_{ident}, kata: k_{ident}{kueri}}},\n  // @DAFTAR-SELESAI")
        daftar.write_text(d, encoding='utf-8')
    print(f'proyek dibuat: {p}\n  scene.ts dari gaya/{dasar} · rasio {a.rasio}\n  pratinjau: python3 scripts/mf.py studio {nama}')


def cmd_studio(a):
    p = proyek_dari(a.proyek)
    npx('remotion', 'studio', 'src/index.ts', f'--public-dir={p}')


# ---------------------------------------------------------------- potret & lembar cek
def cmd_potret(a):
    p = proyek_dari(a.proyek)
    dur = baca_dur(p)
    if a.t:
        ts = [float(x) for x in a.t.split(',') if x.strip()]
    else:
        n = max(2, a.n)
        ts = sorted(set([0.3, 1.5] + [round(dur * (i + .5) / n, 2) for i in range(n)]))
    ts = [min(max(0, t), dur - 1 / FPS) for t in ts]
    out = p / '.potret'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    kueri = kueri_proyek(p)
    props = ['--props=' + json.dumps({'kueri': kueri})] if kueri else []
    galat, files = [], []
    with tempfile.TemporaryDirectory(prefix='mf-bundle-') as b:
        r = npx('remotion', 'bundle', 'src/index.ts', f'--out-dir={b}', f'--public-dir={p}', capture_output=True, text=True)
        if r.returncode:
            sys.exit('bundle gagal:\n' + (r.stderr or r.stdout)[-1500:])
        for i, t in enumerate(ts):
            f = out / f'{i:02d}.jpg'
            r = npx('remotion', 'still', b, p.name, str(f), f'--frame={round(t * FPS)}', '--image-format=jpeg', '--jpeg-quality=92', '--log=verbose',
                    *props, capture_output=True, text=True)
            galat += galat_konsol(r.stdout + r.stderr)
            if r.returncode or not f.exists():
                sys.exit(f'still gagal di detik {t:g}:\n' + (r.stderr or r.stdout)[-1500:])
            files.append(f)
    galat = sorted(set(galat))
    ff = cari_ffmpeg(wajib=False)
    lembar = p / 'lembar.jpg'
    if ff:
        kol = 4
        bar = -(-len(files) // kol)
        lembar.unlink(missing_ok=True)
        subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '1', '-i', str(out / '%02d.jpg'),
                        '-vf', f'scale=270:-2,tile={kol}x{bar}:padding=6:color=0x222222', '-frames:v', '1', str(lembar)], check=False)
    print(f'durasi {dur:.2f} dtk · {len(files)} potret di {out}')
    print('detik:', ', '.join(f'{t:g}' for t in ts))
    if lembar.exists():
        print('lembar cek ->', lembar)
    print('error halaman:', 'tidak ada' if not galat else '\n  ' + '\n  '.join(galat))
    if galat:
        sys.exit(1)


# ---------------------------------------------------------------- waktu kata (subtitle)
def durasi_audio(ff, path):
    r = subprocess.run([ff, '-i', str(path), '-f', 'null', '-'], capture_output=True, text=True)
    m = re.findall(r'time=(\d+):(\d+):([\d.]+)', r.stderr)
    if not m:
        return 0.0
    h, mi, s = m[-1]
    return int(h) * 3600 + int(mi) * 60 + float(s)


def bagian_bicara(ff, path, total):
    """Rentang [mulai, akhir] berisi suara (membuang hening di awal/akhir) + daftar jeda di tengah."""
    r = subprocess.run([ff, '-i', str(path), '-af', 'silencedetect=n=-38dB:d=0.18', '-f', 'null', '-'], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    hening = list(zip(st, en + [total] * (len(st) - len(en))))
    mulai, akhir = 0.0, total
    tengah = []
    for a, b in hening:
        if a <= 0.05:
            mulai = b
        elif b >= total - 0.05:
            akhir = a
        else:
            tengah.append((a, b))
    return mulai, akhir, tengah


def bobot(w):
    inti = re.sub(r'[^\wÀ-ÿ]', '', w)
    suku = max(1, len(re.findall(r'[aiueoAIUEO]+', inti)))
    if re.search(r'\d', inti):
        suku = max(suku, len(inti) * 1.6)
    return suku + (0.6 if re.search(r'[.,!?;:…]$', w) else 0)


def cmd_kata(a):
    p = proyek_dari(a.proyek)
    ff = cari_ffmpeg()
    plan = rencana(p)['audio'] or {}
    vo = plan.get('vo') or []
    if not vo:
        sys.exit('audio.vo kosong. Isi `audio: {vo: [...]}` di scene.ts dengan {src, at, teks} dulu.')
    semua = []
    for v in vo:
        teks = (v.get('teks') or '').strip()
        if not teks:
            print(f'  ! {v["src"]} tidak punya "teks", dilewati (subtitle butuh teks VO).')
            continue
        f = p / v['src']
        if not f.exists():
            sys.exit(f'Berkas VO tidak ada: {f}')
        tot = durasi_audio(ff, f)
        mulai, akhir, jeda = bagian_bicara(ff, f, tot)
        kata = teks.split()
        at = float(v.get('at', 0))
        # segmen bicara (dipisah jeda di tengah klip)
        segmen, cur = [], mulai
        for a0, b0 in jeda:
            segmen.append((cur, a0)); cur = b0
        segmen.append((cur, akhir))
        bt = [bobot(w) for w in kata]
        tot_b = sum(bt)
        # tiap jeda dipasangkan ke batas kata terdekat (utamakan setelah tanda baca)
        kum = [sum(bt[:i + 1]) / tot_b for i in range(len(kata))]
        bicara = sum(b - a for a, b in segmen)
        batas, pakai, f = [], -1, 0.0
        for a0, b0 in segmen[:-1]:
            f += (b0 - a0) / bicara
            calon = [i for i in range(pakai + 1, len(kata) - 1)]
            if not calon:
                break
            skor = lambda i: abs(kum[i] - f) - (0.08 if re.search(r'[.,!?;:…]$', kata[i]) else 0)
            i = min(calon, key=skor)
            batas.append(i); pakai = i
        grup, mulai_i = [], 0
        for i in batas:
            grup.append(list(range(mulai_i, i + 1))); mulai_i = i + 1
        grup.append(list(range(mulai_i, len(kata))))
        if len(grup) < len(segmen):        # kata lebih sedikit dari segmen: gabung segmen sisa ke yang terakhir
            segmen = segmen[:len(grup) - 1] + [(segmen[len(grup) - 1][0], segmen[-1][1])]
        for g, (a0, b0) in zip(grup, segmen):
            jb = sum(bt[i] for i in g) or 1
            acc = 0.0
            for i in g:
                t0 = a0 + acc / jb * (b0 - a0)
                acc += bt[i]
                t1 = a0 + acc / jb * (b0 - a0)
                semua.append({'w': kata[i], 't0': round(at + t0, 3), 't1': round(at + t1 - 0.001, 3)})
    (p / 'kata.json').write_text(json.dumps(semua, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{len(semua)} kata -> {p / "kata.json"}  (perkiraan dari durasi & jeda suara; cek dengan potret di detik kata kunci)')




# ---------------------------------------------------------------- render MP4
def campur_audio(p, plan, dur, out_m4a, ff):
    inputs, filters, labels = [], [], []

    def add(src, at, vol, extra='', loop=False):
        path = p / src
        if not path.exists():
            print(f'   ! audio tidak ada, dilewati: {src}')
            return
        k = len(labels)
        if loop:
            inputs.extend(['-stream_loop', '-1'])
        inputs.extend(['-i', str(path)])
        ms = int(round(max(0.0, float(at)) * 1000))
        filters.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=stereo{extra},volume={vol},adelay={ms}|{ms}[a{k}]')
        labels.append(f'[a{k}]')

    for v in plan.get('vo') or []:
        if float(v.get('at', 0)) < dur:
            add(v['src'], v.get('at', 0), v.get('vol', 1))
    for s in plan.get('sfx') or []:
        if float(s.get('at', 0)) < dur:
            add(s['src'], s.get('at', 0), s.get('vol', .5))
    n_vo = len(labels)
    mus = plan.get('music')
    duck = bool(mus and mus.get('duck', True) and n_vo)
    if mus:
        add(mus['src'], mus.get('at', 0), mus.get('vol', .15), f',atrim=0:{dur:.2f},afade=t=out:st={max(0, dur - 2):.2f}:d=1.8', loop=True)
        if duck and len(labels) == n_vo:   # berkas musik tidak ada
            duck = False
    for lp in plan.get('loops') or []:
        a0, b0 = float(lp.get('a', lp.get('from', 0))), min(float(lp.get('b', lp.get('to', dur))), dur)
        if b0 > a0:
            add(lp['src'], a0, lp.get('vol', .12), f',atrim=0:{b0 - a0:.2f},asetpts=N/SR/TB,afade=t=in:d=0.5,'
                                                   f'afade=t=out:st={max(0, b0 - a0 - .7):.2f}:d=0.7', loop=True)
    if not labels:
        return False
    if duck:   # musik mengecil otomatis saat ada suara (VO + efek) — sidechain
        lain = labels[:n_vo] + labels[n_vo + 1:]
        musik = labels[n_vo]
        fc = ';'.join(filters) + ';' + ''.join(lain) + f'amix=inputs={len(lain)}:normalize=0:dropout_transition=0,asplit=2[suara][kunci];' + \
            f'{musik}[kunci]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[musikd];' + \
            f'[suara][musikd]amix=inputs=2:normalize=0:dropout_transition=0,apad=whole_dur={dur:.2f},atrim=0:{dur:.2f}[mix]'
    else:
        fc = ';'.join(filters) + ';' + ''.join(labels) + \
            f'amix=inputs={len(labels)}:normalize=0:dropout_transition=0,apad=whole_dur={dur:.2f},atrim=0:{dur:.2f}[mix]'
    raw = str(out_m4a) + '.wav'
    subprocess.run([ff, '-y', '-loglevel', 'error', *inputs, '-filter_complex', fc, '-map', '[mix]', '-c:a', 'pcm_s16le', raw], check=True)
    subprocess.run([ff, '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', '44100',
                    '-c:a', 'aac', '-b:a', '192k', str(out_m4a)], check=True)
    os.remove(raw)
    return True


def cmd_render(a):
    p = proyek_dari(a.proyek)
    ff = cari_ffmpeg()
    rc = rencana(p)
    dur = rc['dur']
    if a.sampai:
        dur = min(dur, a.sampai)
    n = max(1, int(round(dur * FPS)))
    nama = a.out or (p.name + ('-cek' if a.sampai else '') + '.mp4')
    out = pathlib.Path(nama) if os.path.isabs(nama) else p / nama
    sunyi, mix = p / '.video-sunyi.mp4', p / '.mix.m4a'
    cmd = ['remotion', 'render', 'src/index.ts', p.name, str(sunyi), f'--public-dir={p}', '--codec=h264', '--crf=18', '--muted',
           f'--frames=0-{n - 1}', '--log=verbose']
    kueri = kueri_proyek(p)
    if kueri:
        cmd.append('--props=' + json.dumps({'kueri': kueri}))
    if 'THREE.' in (p / 'scene.ts').read_text(encoding='utf-8'):
        cmd.append('--concurrency=1')                       # WebGL: satu tab, hindari rebutan GPU
    print(f'[1/3] render {n} frame · {dur:.1f} detik')
    r = npx(*cmd, capture_output=True, text=True)
    if r.returncode or not sunyi.exists():
        sys.exit('render gagal:\n' + (r.stderr or r.stdout)[-1500:])
    galat = galat_konsol(r.stdout + r.stderr)
    if galat:
        print('   ! error halaman selama render:', '; '.join(galat[:5]))
        sys.exit(1)
    print('[2/3] campur audio')
    plan = rc.get('audio')
    ada = bool(plan) and not a.tanpa_audio and campur_audio(p, plan, dur, mix, ff)
    if not ada:
        print('   (tanpa audio)')
    print('[3/3] gabung')
    if ada:
        subprocess.run([ff, '-y', '-loglevel', 'error', '-i', str(sunyi), '-i', str(mix), '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'copy', '-shortest', '-movflags', '+faststart', str(out)], check=True)
        mix.unlink()
        sunyi.unlink()
    else:
        shutil.move(str(sunyi), str(out))
    print('selesai ->', out)


# ---------------------------------------------------------------- cadangan / riwayat / pulihkan
SIMPAN = ['scene.ts', 'naskah.md', 'kata.json', 'gaya.md']


def _versi(p):
    r = p / '.riwayat'
    return sorted([d for d in r.iterdir() if d.is_dir()]) if r.exists() else []


def cmd_cadangan(a):
    p = proyek_dari(a.proyek)
    vs = _versi(p)
    nomor = (int(vs[-1].name.split('_')[0]) + 1) if vs else 1
    d = p / '.riwayat' / f'{nomor:03d}_{datetime.datetime.now():%Y%m%d-%H%M%S}'
    d.mkdir(parents=True)
    for f in SIMPAN:
        if (p / f).exists():
            shutil.copy2(p / f, d / f)
    if (p / 'assets' / 'audio').exists():   # audio kecil ikut disimpan (ganti suara = bisa dibatalkan)
        shutil.copytree(p / 'assets' / 'audio', d / 'audio')
    (d / 'catatan.txt').write_text(a.catatan or '', encoding='utf-8')
    print(f'versi {nomor} disimpan · {a.catatan or "(tanpa catatan)"}')


def cmd_riwayat(a):
    p = proyek_dari(a.proyek)
    vs = _versi(p)
    if not vs:
        print('belum ada versi tersimpan.')
    for d in vs:
        no, wkt = d.name.split('_', 1)
        cat = (d / 'catatan.txt').read_text(encoding='utf-8') if (d / 'catatan.txt').exists() else ''
        print(f'{int(no):>3}  {wkt}  {cat}')


def cmd_pulihkan(a):
    p = proyek_dari(a.proyek)
    vs = _versi(p)
    if not vs:
        sys.exit('belum ada versi tersimpan.')
    if a.nomor:
        pilih = next((d for d in vs if int(d.name.split('_')[0]) == a.nomor), None)
        if not pilih:
            sys.exit(f'versi {a.nomor} tidak ada.')
    else:
        pilih = vs[-2] if len(vs) >= 2 else vs[-1]
    cmd_cadangan(argparse.Namespace(proyek=str(p), catatan=f'otomatis sebelum pulihkan ke versi {int(pilih.name.split("_")[0])}'))
    for f in SIMPAN:
        if (pilih / f).exists():
            shutil.copy2(pilih / f, p / f)
    if (pilih / 'audio').exists():
        shutil.rmtree(p / 'assets' / 'audio', ignore_errors=True)
        shutil.copytree(pilih / 'audio', p / 'assets' / 'audio')
    print(f'dipulihkan ke versi {int(pilih.name.split("_")[0])}.')


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description='Motion Format · alat kerja proyek video (Remotion)')
    sp = ap.add_subparsers(dest='cmd', required=True)
    b = sp.add_parser('baru'); b.add_argument('proyek'); b.add_argument('--rasio', default='9:16', choices=list(RASIO))
    b.add_argument('--dasar', default='2d'); b.add_argument('--judul', default=''); b.add_argument('--kueri', default='', help='mis. v=noir untuk dunia-2d')
    b.set_defaults(f=cmd_baru)
    st = sp.add_parser('studio'); st.add_argument('proyek'); st.set_defaults(f=cmd_studio)
    po = sp.add_parser('potret'); po.add_argument('proyek'); po.add_argument('--t', default=''); po.add_argument('--n', type=int, default=9)
    po.set_defaults(f=cmd_potret)
    k = sp.add_parser('kata'); k.add_argument('proyek'); k.set_defaults(f=cmd_kata)
    re_ = sp.add_parser('render'); re_.add_argument('proyek')
    re_.add_argument('--sampai', type=float, default=0); re_.add_argument('--out', default=''); re_.add_argument('--tanpa-audio', action='store_true')
    re_.set_defaults(f=cmd_render)
    c = sp.add_parser('cadangan'); c.add_argument('proyek'); c.add_argument('catatan', nargs='?', default=''); c.set_defaults(f=cmd_cadangan)
    rw = sp.add_parser('riwayat'); rw.add_argument('proyek'); rw.set_defaults(f=cmd_riwayat)
    pu = sp.add_parser('pulihkan'); pu.add_argument('proyek'); pu.add_argument('nomor', nargs='?', type=int, default=0); pu.set_defaults(f=cmd_pulihkan)
    a = ap.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
