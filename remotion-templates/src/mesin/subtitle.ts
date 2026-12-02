import {E, seg} from './matematika';
import type {Aman, Kata, SubCfg} from './tipe';

// Frasa 2..maks kata: tutup bila penuh, kata sebelumnya berakhir tanda baca, atau jeda > 0,35 dtk (aturan core.html).
export function bagiFrasa(kata: Kata[], maks: number): Kata[][] {
  const out: Kata[][] = [];
  let cur: Kata[] = [];
  const tutup = () => { if (cur.length) out.push(cur); cur = []; };
  kata.forEach((k, i) => {
    const prev = kata[i - 1];
    if (cur.length && (cur.length >= maks || /[.,!?;:…]$/.test(prev.w) || k.t0 - prev.t1 > 0.35)) tutup();
    cur.push(k);
  });
  tutup();
  return out;
}

type Frasa = {el: HTMLElement; spans: HTMLElement[]; ws: Kata[]; a: number; b: number};
type Deps = {
  box: HTMLElement; W: number; H: number; TEGAK: boolean; aman: Aman;
  mk: (tag: string, cls?: string, parent?: HTMLElement | null, html?: string | null) => any;
};

export function buatSub({box, W, H, TEGAK, aman, mk}: Deps) {
  let frasa: Frasa[] = [];
  let cfg: Required<Pick<SubCfg, 'gaya' | 'maks' | 'y' | 'warna' | 'aksen' | 'kunci' | 'font'>> | null = null;
  const norm = (w: string) => String(w).toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

  function siapkan(kata: Kata[] | undefined, user?: SubCfg) {
    cfg = Object.assign({gaya: 'polos', maks: TEGAK ? 4 : 6, y: TEGAK ? 0.68 : 0.84, warna: '#FFFFFF', aksen: '#FFB547', kunci: [] as string[],
      font: `800 ${TEGAK ? 64 : 52}px system-ui,sans-serif`}, user || {}) as NonNullable<typeof cfg>;
    frasa = [];
    if (!kata || !kata.length || cfg.gaya === 'mati') return;
    const c = cfg, kunci = new Set(c.kunci.map(norm));
    box.style.font = c.font; box.style.color = c.warna;
    box.style.textShadow = c.gaya === 'pil' ? 'none' : '0 2px 2px rgba(0,0,0,.9),0 0 14px rgba(0,0,0,.75),0 0 40px rgba(0,0,0,.5)';
    frasa = bagiFrasa(kata, c.maks).map((ws) => {
      const el = mk('div', 'sf', box);
      el.style.cssText = `position:absolute;left:0;width:100%;opacity:0;padding:0 ${W - aman.kanan}px 0 ${aman.kiri}px`;
      const inner = c.gaya === 'pil' ? mk('span', '', el) : el;
      if (c.gaya === 'pil') inner.style.cssText = 'display:inline-block;padding:.12em .5em .18em;border-radius:.6em;background:rgba(12,12,20,.72)';
      const spans = ws.map((k) => { const s = mk('span', 'sw', inner); s.textContent = k.w; if (kunci.has(norm(k.w))) s.style.color = c.aksen; return s; });
      const nxt = kata.indexOf(ws[ws.length - 1]) + 1;
      return {el, spans, ws, a: ws[0].t0 - 0.06, b: Math.min(ws[ws.length - 1].t1 + 0.35, kata[nxt] ? kata[nxt].t0 - 0.07 : 1e9)};
    });
  }

  function frame(t: number) {
    if (!frasa.length || !cfg) return;
    const c = cfg;
    frasa.forEach((f) => {
      const on = t >= f.a && t < f.b;
      f.el.style.opacity = on ? '1' : '0';
      if (!on) return;
      const p = typeof c.y === 'function' ? c.y(t, f) : {x: W / 2, y: H * c.y};
      f.el.style.top = p.y - f.el.offsetHeight / 2 + 'px';
      f.el.style.left = p.x != null && p.x !== W / 2 ? p.x - W / 2 + 'px' : '0px';
      f.spans.forEach((s, i) => {
        const k = f.ws[i], m = E.back(seg(t, k.t0 - 0.04, k.t0 + 0.14));
        s.style.opacity = t < k.t0 - 0.04 ? (c.gaya === 'pil' ? '.35' : '0') : '1';
        s.style.transform = `translateY(${(1 - m) * 18}px) scale(${0.86 + 0.14 * m})`;
      });
    });
  }
  return {siapkan, frame, fontCfg: () => cfg?.font, get frasa() { return frasa; }};
}
