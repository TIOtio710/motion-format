import {rng} from './matematika';

// Butiran film: tekstur dibuat sekali; geser tiap 1/12 dtk (fungsi dari t).
export function buatGrain(el: HTMLElement, kanvas: (w: number, h: number) => HTMLCanvasElement) {
  return {
    on(opacity = 0.3, blend = 'overlay') {
      const c = kanvas(220, 220), x = c.getContext('2d')!, d = x.createImageData(220, 220), r = rng(7);
      for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
      x.putImageData(d, 0, 0);
      el.style.backgroundImage = `url(${c.toDataURL()})`; el.style.opacity = String(opacity); el.style.mixBlendMode = blend;
    },
    frame(t: number) {
      const k = Math.floor(t * 12);
      el.style.transform = `translate(${(k * 37) % 64 - 32}px,${(k * 53) % 64 - 32}px)`;
    },
  };
}
