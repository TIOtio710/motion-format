import type gsap from 'gsap';

// Teks per kata: masuk/keluar dengan blur berarah (disalin dari core.html; animasi lewat timeline GSAP yang di-seek).
function split(el: any): HTMLElement[] {
  const out: HTMLElement[] = [];
  (function walk(n: Node) {
    [...n.childNodes].forEach((c: any) => {
      if (c.nodeType === 3) {
        const frag = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach((p: string) => {
          if (!p) return;
          if (/^\s+$/.test(p)) { frag.appendChild(document.createTextNode(' ')); return; }
          const wd = document.createElement('span'); wd.className = 'wd';
          const wi = document.createElement('span'); wi.className = 'wi'; wi.textContent = p;
          wd.appendChild(wi); frag.appendChild(wd); out.push(wi);
        });
        c.replaceWith(frag);
      } else if (c.nodeType === 1 && !c.classList.contains('wd')) walk(c);
    });
  })(el);
  return out;
}
export const W8 = (el: any): HTMLElement[] => el._w || (el._w = split(el));

type Tl = gsap.core.Timeline;
export type OpsiTeks = {y?: number; x?: number; b?: number; d?: number; st?: number; sy?: number; ease?: string};

export function wIn(tl: Tl, el: any, at: number, o: OpsiTeks = {}) {
  const ws = W8(el);
  tl.set(el, {autoAlpha: 1}, at);
  tl.fromTo(ws, {yPercent: o.y ?? 80, xPercent: o.x ?? 0, opacity: 0, filter: `blur(${o.b ?? 12}px)`, scaleY: o.sy ?? 1.25},
    {yPercent: 0, xPercent: 0, opacity: 1, filter: 'blur(0px)', scaleY: 1, duration: o.d ?? 0.6, ease: o.ease ?? 'power3.out', stagger: o.st ?? 0.07}, at);
  return tl;
}
export function wOut(tl: Tl, el: any, at: number, o: OpsiTeks = {}) {
  const ws = W8(el);
  tl.to(ws, {yPercent: o.y ?? -70, xPercent: o.x ?? 0, opacity: 0, filter: `blur(${o.b ?? 10}px)`, duration: o.d ?? 0.35, ease: 'power2.in', stagger: o.st ?? 0.025}, at);
  tl.set(el, {autoAlpha: 0}, at + (o.d ?? 0.35) + ws.length * (o.st ?? 0.025));
  return tl;
}
