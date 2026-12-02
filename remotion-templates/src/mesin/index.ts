import gsap from 'gsap';
import {buatDom} from './dom';
import {hitungAman} from './aman';
import {buatGrain} from './grain';
import {buatLabel} from './label';
import * as M from './matematika';
import {buatSub} from './subtitle';
import {W8, wIn, wOut} from './teks';
import {UKURAN, type Kata, type Rasio, type SubCfg} from './tipe';

export * from './tipe';
export {hitungAman} from './aman';
export * from './matematika';

// Pabrik mesin: meniru perkakas core.html pada elemen `host` (panggung W×H).
export function buatMesin(host: HTMLElement, cfg: {rasio: Rasio; kata?: Kata[]; kueri?: string}) {
  const [W, H] = UKURAN[cfg.rasio], TEGAK = H > W, AMAN = hitungAman(W, H);
  const dom = buatDom(host, W, H);
  const pembersih: (() => void)[] = [];
  const svgNS = 'http://www.w3.org/2000/svg';
  const lab = document.createElementNS(svgNS, 'svg');
  lab.id = 'mfLab';
  lab.setAttribute('viewBox', `0 0 ${W} ${H}`);
  Object.assign(lab.style, {position: 'absolute', inset: '0', pointerEvents: 'none', zIndex: '70', overflow: 'visible'});
  const subBox = document.createElement('div');
  subBox.id = 'mfSub';
  Object.assign(subBox.style, {position: 'absolute', left: '0', top: '0', width: '100%', pointerEvents: 'none', zIndex: '80', textAlign: 'center'});
  const grainEl = document.createElement('div');
  grainEl.id = 'grain';
  Object.assign(grainEl.style, {position: 'absolute', inset: '-64px', pointerEvents: 'none', zIndex: '90', mixBlendMode: 'overlay', opacity: '0'});
  host.append(lab, subBox, grainEl);

  const sub = buatSub({box: subBox, W, H, TEGAK, aman: AMAN, mk: dom.mk});
  const grain = buatGrain(grainEl, dom.kanvas);
  const label = buatLabel({lab: lab as SVGElement, aman: AMAN, TEGAK, W, H, svgEl: dom.svgEl, fontBawaan: sub.fontCfg});
  const tl = gsap.timeline({paused: true});

  return {
    W, H, RASIO: cfg.rasio, TEGAK, AMAN, host, q: new URLSearchParams(cfg.kueri ?? ''), kataProyek: cfg.kata, ...M, ...dom, wIn, wOut, W8, SUB: sub, label, MFlabel: label, tl,
    grainOn: grain.on, grainFrame: grain.frame,
    subSiapkan: (user?: SubCfg, kata?: Kata[]) => sub.siapkan(kata ?? cfg.kata, user),
    subFrame: sub.frame,
    alasPembersih: (fn: () => void) => { pembersih.push(fn); },
    bersihkan() { pembersih.forEach((f) => f()); tl.kill(); lab.remove(); subBox.remove(); grainEl.remove(); },
  };
}
export type Mesin = ReturnType<typeof buatMesin>;
