// Perkakas DOM/SVG/canvas yang bekerja pada elemen host (bukan document).
export function buatDom(host: HTMLElement, W: number, H: number) {
  // host = #stage: `$('#stage')` harus mengembalikan host sendiri (di core.html #stage adalah pembungkus).
  const $ = (s: string, r: ParentNode = host) => ((r === host && host.matches(s) ? host : r.querySelector(s)) as any);
  const $$ = (s: string, r: ParentNode = host) => [...r.querySelectorAll(s)] as any[];
  const mk = (tag: string, cls?: string, parent?: HTMLElement | null, html?: string | null) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    (parent || host).appendChild(e);
    return e as any;
  };
  const svgEl = (tag: string, attrs: Record<string, string | number>, parent?: Element | null) => {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const k in attrs) e.setAttribute(k, String(attrs[k]));
    if (parent) parent.appendChild(e);
    return e;
  };
  const kanvas = (w = W, h = H, parent?: HTMLElement | null) => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    if (parent) {
      c.style.cssText = `position:absolute;left:0;top:0;width:${w}px;height:${h}px`;
      parent.appendChild(c);
    }
    return c;
  };
  return {$, $$, mk, svgEl, kanvas};
}
