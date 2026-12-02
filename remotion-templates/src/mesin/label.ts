import {E, clamp, seg} from './matematika';
import type {Aman} from './tipe';

export type OpsiLabel = {x?: number; y?: number; dx?: number; dy?: number; teks: string; warna?: string; warnaTeks?: string; ukuran?: number; tebal?: number; font?: string};

// Tata letak murni (dites): sisi teks dijaga di zona aman, siku digeser ke dalam bila tak ada sisi lega.
export function tataLabel(o: Pick<OpsiLabel, 'dx' | 'dy' | 'teks'> & {x: number; y: number; ukuran: number}, aman: Aman) {
  const {x, y, ukuran: fs} = o;
  const d0 = Math.abs(o.dx ?? 160), lebar = fs * 0.58 * String(o.teks).length + 56;
  const muatKanan = x + d0 + lebar <= aman.kanan, muatKiri = x - d0 - lebar >= aman.kiri;
  const kanan = (o.dx ?? 160) >= 0
    ? muatKanan || (!muatKiri && aman.kanan - x >= x - aman.kiri)
    : !(muatKiri || (!muatKanan && x - aman.kiri >= aman.kanan - x));
  const tx = kanan ? Math.min(x + d0, aman.kanan - lebar) : Math.max(x - d0, aman.kiri + lebar);
  const ty = clamp(y + (o.dy ?? -140), aman.atas + fs, aman.bawah - fs);
  return {kanan, tx, ty, lebar};
}

type Deps = {
  lab: SVGElement; aman: Aman; TEGAK: number | boolean; W: number; H: number;
  svgEl: (t: string, a: Record<string, string | number>, p?: Element | null) => SVGElement;
  fontBawaan: () => string | undefined;
};

export function buatLabel({lab, aman, TEGAK, W, H, svgEl, fontBawaan}: Deps) {
  return function label(o: OpsiLabel) {
    const g = svgEl('g', {opacity: 0}, lab), w = o.warna || '#FFE7B0', fs = o.ukuran || (TEGAK ? 54 : 44);
    const halo = svgEl('circle', {r: 22, fill: w, opacity: 0.25}, g), dot = svgEl('circle', {r: 8, fill: w}, g);
    const ln = svgEl('polyline', {fill: 'none', stroke: w, 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, g);
    const tt = svgEl('text', {fill: o.warnaTeks || '#FFFFFF', 'font-size': fs, 'font-weight': o.tebal || 800,
      style: 'paint-order:stroke;stroke:rgba(0,0,0,.55);stroke-width:10px;stroke-linejoin:round'}, g) as SVGTextElement & {_f?: number};
    tt.textContent = o.teks;
    let len = 0, kunci = '';
    function tata(x: number, y: number) {
      const kk = Math.round(x) + ',' + Math.round(y);
      if (kk === kunci) return;
      kunci = kk;
      const {kanan, tx, ty} = tataLabel({x, y, dx: o.dx, dy: o.dy, teks: o.teks, ukuran: fs}, aman);
      halo.setAttribute('cx', String(x)); halo.setAttribute('cy', String(y)); dot.setAttribute('cx', String(x)); dot.setAttribute('cy', String(y));
      ln.setAttribute('points', `${x},${y} ${tx},${ty} ${tx + (kanan ? 40 : -40)},${ty}`);
      len = Math.hypot(tx - x, ty - y) + 40;
      ln.setAttribute('stroke-dasharray', String(len));
      tt.setAttribute('x', String(tx + (kanan ? 56 : -56))); tt.setAttribute('y', String(ty + fs * 0.35));
      tt.setAttribute('text-anchor', kanan ? 'start' : 'end');
    }
    tata(o.x ?? W / 2, o.y ?? H / 2);
    return {
      g,
      atur(t: number, a: number, b = 1e9, x?: number, y?: number) {
        if (!tt._f) {
          tt._f = 1;
          const f = fontBawaan();
          tt.setAttribute('font-family', o.font || (f ? f.replace(/^.*?\d+px\s*/, '') : 'system-ui,sans-serif'));
        }
        if (x != null && y != null) tata(x, y);
        const k = E.out(seg(t, a, a + 0.5)), h = 1 - seg(t, b, b + 0.3);
        g.setAttribute('opacity', String(Math.min(1, k * 3) * h));
        ln.setAttribute('stroke-dashoffset', String(len * (1 - k)));
        tt.setAttribute('opacity', String(E.out(seg(t, a + 0.25, a + 0.6))));
        halo.setAttribute('r', String(22 + 8 * Math.sin(t * 4)));
      },
    };
  };
}
