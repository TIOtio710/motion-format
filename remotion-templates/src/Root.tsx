import {Composition} from 'remotion';
import {KataKinetik, kataDefaults, kataDurasi, KataProps} from './KataKinetik';
import {DaftarTips, tipsDefaults, tipsDurasi, TipsProps} from './DaftarTips';
import {GAYA_BAWAAN} from './gaya';
import {Proyek} from './Proyek';
import {PROYEK} from './proyek/daftar';
import {UKURAN, type Gaya, type Kata} from './mesin';

const FPS = 30;
const komposisi = (id: string, gaya: Gaya, kata?: Kata[]) => {
  const [w, h] = UKURAN[gaya.rasio];
  const Komp = () => <Proyek gaya={gaya} kata={kata} />;
  return <Composition key={id} id={id} component={Komp} width={w} height={h} fps={FPS} durationInFrames={Math.max(1, Math.round(gaya.dur * FPS))} />;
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
    {PROYEK.map((p) => komposisi(p.id, p.gaya, p.kata))}
  </>
);
