import {Composition} from 'remotion';
import {KataKinetik, kataDefaults, kataDurasi, KataProps} from './KataKinetik';
import {DaftarTips, tipsDefaults, tipsDurasi, TipsProps} from './DaftarTips';
import {GAYA_BAWAAN} from './gaya';
import {Proyek} from './Proyek';
import {PROYEK} from './proyek/daftar';
import {buatMesin, UKURAN, type Gaya, type Kata} from './mesin';

const FPS = 30;
// Komposisi menerima prop `kueri` (mis. "v=noir&s=senja") — pengganti ?v=noir di mesin HTML lama.
// Rencana audio untuk mf.py: bangun scene di elemen lepas (tanpa dipasang) hanya bila diminta lewat props.rencana.
const rencanaAudio = (gaya: Gaya, kata: Kata[] | undefined, kueri: string) => {
  const host = document.createElement('div');
  host.innerHTML = gaya.body;
  const m = buatMesin(host, {rasio: gaya.rasio, kata, kueri});
  try { return gaya.buat(m).audio ?? null; } finally { m.bersihkan(); }
};
const komposisi = (id: string, gaya: Gaya, kata?: Kata[], kueri0 = '') => {
  const [w, h] = UKURAN[gaya.rasio];
  const Komp = ({kueri}: {kueri?: string; rencana?: boolean; audio?: unknown}) => <Proyek gaya={gaya} kata={kata} kueri={kueri} />;
  return <Composition key={id} id={id} component={Komp} width={w} height={h} fps={FPS} defaultProps={{kueri: kueri0, rencana: false, audio: null as unknown}}
    calculateMetadata={async ({props}: {props: {kueri?: string; rencana?: boolean}}) =>
      props.rencana ? {props: {...props, audio: rencanaAudio(gaya, kata, props.kueri ?? '')}} : {}} durationInFrames={Math.max(1, Math.round(gaya.dur * FPS))} />;
};

// Template teks 9:16 (1080x1920, 30 fps) + gaya bawaan + proyek.
export const Root = () => (
  <>
    <Composition
      id="KataKinetik"
      component={KataKinetik}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={kataDurasi(kataDefaults)}
      defaultProps={kataDefaults}
      calculateMetadata={({props}: {props: KataProps}) => ({durationInFrames: kataDurasi(props)})}
    />
    <Composition
      id="DaftarTips"
      component={DaftarTips}
      width={1080}
      height={1920}
      fps={30}
      durationInFrames={tipsDurasi(tipsDefaults)}
      defaultProps={tipsDefaults}
      calculateMetadata={({props}: {props: TipsProps}) => ({durationInFrames: tipsDurasi(props)})}
    />
    {GAYA_BAWAAN.map((g) => komposisi(g.id, g))}
    {PROYEK.map((p) => komposisi(p.id, p.gaya, p.kata, p.kueri))}
  </>
);
