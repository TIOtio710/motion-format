import os, pathlib, shutil, subprocess, sys, tempfile, unittest

AKAR = pathlib.Path(__file__).resolve().parent.parent
MF = AKAR / 'scripts' / 'mf.py'


def jalan(rt, *args):
    return subprocess.run([sys.executable, str(MF), *args], capture_output=True, text=True, env={**os.environ, 'MF_RT': str(rt)})


class UjiMf(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix='mf-uji-'))
        for rel in ['src/gaya/dasar-2d', 'src/proyek']:
            (self.tmp / rel).mkdir(parents=True)
        shutil.copy(AKAR / 'remotion-templates/src/gaya/dasar-2d/scene.ts', self.tmp / 'src/gaya/dasar-2d/scene.ts')
        shutil.copy(AKAR / 'remotion-templates/src/proyek/daftar.ts', self.tmp / 'src/proyek/daftar.ts')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_slug_nama_aneh(self):
        sys.path.insert(0, str(AKAR / 'scripts'))
        import mf
        self.assertEqual(mf.slug('Kopi Teras ☕'), 'kopi-teras')
        self.assertEqual(mf.slug('☕☕'), 'video')

    def test_baru_membuat_proyek_dan_mendaftar(self):
        r = jalan(self.tmp, 'baru', 'Kopi Teras', '--dasar', 'dasar-2d', '--rasio', '16:9')
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        p = self.tmp / 'proyek' / 'kopi-teras'
        self.assertEqual((p / 'kata.json').read_text().strip(), '[]')
        sc = (p / 'scene.ts').read_text()
        self.assertIn("id: 'kopi-teras'", sc)
        self.assertIn("rasio: '16:9'", sc)
        self.assertIn("'../../src/mesin'", sc)
        d = (self.tmp / 'src/proyek/daftar.ts').read_text()
        self.assertIn("kopi-teras/scene", d)
        self.assertEqual(d.count("id: 'kopi-teras'"), 1)

    def test_baru_dua_kali_ditolak(self):
        jalan(self.tmp, 'baru', 'uji', '--dasar', 'dasar-2d')
        r = jalan(self.tmp, 'baru', 'uji', '--dasar', 'dasar-2d')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('sudah ada', r.stderr + r.stdout)

    def test_dasar_alias_2d(self):
        r = jalan(self.tmp, 'baru', 'uji2', '--dasar', '2d')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_kata_menulis_kata_json(self):
        sys.path.insert(0, str(AKAR / 'scripts'))
        import argparse, json, mf
        ff = mf.cari_ffmpeg(wajib=False)
        if not ff:
            self.skipTest('ffmpeg tidak ada')
        mf.PROYEK_DIR = self.tmp / 'proyek'
        p = mf.PROYEK_DIR / 'k'
        (p / 'assets' / 'audio').mkdir(parents=True)
        (p / 'scene.ts').write_text('dur: 5')
        subprocess.run([ff, '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'sine=frequency=220:duration=3', str(p / 'assets/audio/vo.wav')], check=True)
        mf.rencana = lambda _p: {'audio': {'vo': [{'src': 'assets/audio/vo.wav', 'at': 0.4, 'teks': 'Halo ini uji suara.'}]}}
        mf.cmd_kata(argparse.Namespace(proyek='k'))
        kata = json.loads((p / 'kata.json').read_text())
        self.assertEqual([k['w'] for k in kata], ['Halo', 'ini', 'uji', 'suara.'])
        self.assertGreaterEqual(kata[0]['t0'], 0.4)

    def test_baca_dur_semua_gaya(self):
        sys.path.insert(0, str(AKAR / 'scripts'))
        import mf
        for d in sorted(x for x in (AKAR / 'remotion-templates/src/gaya').iterdir() if x.is_dir()):
            self.assertGreater(mf.baca_dur(d), 0, d.name)

    def test_baru_menolak_nama_gaya_bawaan(self):
        r = jalan(self.tmp, 'baru', 'dasar-2d', '--dasar', 'dasar-2d')
        self.assertNotEqual(r.returncode, 0)

    def test_baru_kueri_aneh_dan_ulang_setelah_hapus(self):
        r = jalan(self.tmp, 'baru', 'uji3', '--dasar', 'dasar-2d', '--kueri', "v=it's\\x")
        self.assertEqual(r.returncode, 0, r.stderr)
        shutil.rmtree(self.tmp / 'proyek' / 'uji3')
        r = jalan(self.tmp, 'baru', 'uji3', '--dasar', 'dasar-2d')
        self.assertEqual(r.returncode, 0, r.stderr)
        d = (self.tmp / 'src/proyek/daftar.ts').read_text()
        self.assertEqual(d.count('import {gaya as g_uji3}'), 1)
        self.assertEqual(d.count("id: 'uji3'"), 1)

    def test_proyek_di_luar_folder_proyek_ditolak(self):
        r = jalan(self.tmp, 'riwayat', str(self.tmp))
        self.assertNotEqual(r.returncode, 0)

    def test_kata_vo_hilang_gagal_jelas(self):
        sys.path.insert(0, str(AKAR / 'scripts'))
        import argparse, mf
        mf.PROYEK_DIR = self.tmp / 'proyek'
        p = mf.PROYEK_DIR / 'h'; p.mkdir(parents=True); (p / 'scene.ts').write_text('dur: 5')
        mf.rencana = lambda _p: {'audio': {'vo': [{'src': 'assets/audio/tidak-ada.mp3', 'at': 0, 'teks': 'halo dunia'}]}}
        with self.assertRaises(SystemExit):
            mf.cmd_kata(argparse.Namespace(proyek='h'))


if __name__ == '__main__':
    unittest.main()
