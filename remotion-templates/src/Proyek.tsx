import {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {Audio, cancelRender, continueRender, delayRender, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {buatMesin, UKURAN, type Gaya, type Kata, type Mesin, type SceneDef} from './mesin';

// CSS dasar dari core.html (kelas teks per kata, kotak panggung).
const CSS_DASAR = `#stage{position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}#stage *{box-sizing:border-box}
.abs{position:absolute}.wd{display:inline-block;white-space:nowrap}.wi{display:inline-block;will-change:transform}
#mfSub .sw,#stage .sw{display:inline-block;margin:0 .14em;transform-origin:50% 85%}`;

// Pasang font dari <link>; font gagal dimuat = peringatan, bukan penggantung.
const muatFont = (urls: string[]) =>
  Promise.all(urls.map((href) => new Promise<void>((ok) => {
    if (document.querySelector(`link[href="${href}"]`)) return ok();
    const l = document.createElement('link');
    l.rel = 'stylesheet'; l.href = href;
    l.onload = () => ok();
    l.onerror = () => { console.warn('[mf] font gagal dimuat:', href); ok(); };
    document.head.appendChild(l);
  })));

export const Proyek: React.FC<{gaya: Gaya; kata?: Kata[]; kueri?: string}> = ({gaya, kata, kueri}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const host = useRef<HTMLDivElement>(null);
  const st = useRef<{m: Mesin; sc: SceneDef} | null>(null);
  const [siap, setSiap] = useState(false);
  const [audio, setAudio] = useState<SceneDef['audio']>();
  const [W, H] = UKURAN[gaya.rasio];

  useLayoutEffect(() => {
    const h = delayRender(`muat ${gaya.id}`, {timeoutInMilliseconds: 90000});
    const el = host.current!;
    el.innerHTML = gaya.body;
    let batal = false;
    (async () => {
      await muatFont(gaya.fontUrls);
      if (batal) return;
      const m = buatMesin(el, {rasio: gaya.rasio, kata, kueri});
      const sc = gaya.buat(m);
      if (Math.abs(sc.dur - gaya.dur) > 1e-6) throw new Error(`[mf] ${gaya.id}: scene.dur (${sc.dur}) ≠ gaya.dur (${gaya.dur}); samakan keduanya`);
      if (sc.build) sc.build(m.tl);
      m.tl.set({}, {}, sc.dur);
      m.subSiapkan(sc.sub, sc.kata?.length ? sc.kata : kata);
      await Promise.all([document.fonts.ready, sc.muat ? Promise.resolve(sc.muat()).catch((e) => console.warn('[mf] muat gagal:', e)) : null]);
      await new Promise((r) => setTimeout(r, 80));
      if (batal) { m.bersihkan(); return; }
      st.current = {m, sc};
      setAudio(sc.audio);
      setSiap(true);
    })().catch((e) => { console.error(e); cancelRender(e); }).finally(() => continueRender(h));
    return () => { batal = true; st.current?.m.bersihkan(); st.current = null; setSiap(false); };
  }, [gaya, kata, kueri]);

  useEffect(() => {
    if (!siap || !st.current) return;
    const h = delayRender(`frame ${frame}`);
    const {m, sc} = st.current, t = frame / fps;
    (async () => {
      m.tl.pause(t, true);
      sc.frame(t);
      m.subFrame(t);
      m.grainFrame(t);
      if (sc.siap) await sc.siap(t);
    })().catch((e) => { console.error(e); cancelRender(e); }).finally(() => continueRender(h));
  }, [frame, siap, fps]);

  const klip = (src: string, at: number, vol: number, key: string) => (
    <Sequence key={key} from={Math.round(at * fps)} layout="none">
      <Audio src={staticFile(src)} volume={vol} onError={() => console.warn('[mf] audio hilang:', src)} />
    </Sequence>
  );
  return (
    <div style={{width: W, height: H, background: '#000'}}>
      <style>{CSS_DASAR + gaya.css}</style>
      <div id="stage" ref={host} style={{width: W, height: H}} />
      {audio?.vo?.map((v, i) => klip(v.src, v.at, v.vol ?? 1, 'vo' + i))}
      {audio?.sfx?.map((s, i) => klip(s.src, s.at, Math.min(1, s.vol ?? 0.5), 'sfx' + i))}
      {audio?.music ? klip(audio.music.src, audio.music.at ?? 0, Math.min(1, audio.music.vol ?? 0.15), 'musik') : null}
    </div>
  );
};
