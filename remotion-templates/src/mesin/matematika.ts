// Disalin persis dari legacy/assets/mesin/core.html ("matematika kecil"). Semua gerak = fungsi dari t.
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const sstep = (a: number, b: number, x: number) => {
  const k = clamp((x - a) / (b - a));
  return k * k * (3 - 2 * k);
};
// 0..1 di rentang [a,b]
export const seg = (t: number, a: number, b: number) => clamp((t - a) / (b - a));

export const E = {
  lin: (k: number) => k,
  out: (k: number) => 1 - Math.pow(1 - k, 3),
  in: (k: number) => k * k * k,
  io: (k: number) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
  s: (k: number) => k * k * (3 - 2 * k),
  ox: (k: number) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k)),
  back: (k: number) => {
    const c1 = 1.6, c3 = c1 + 1;
    return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2);
  },
  pegas: (k: number) => (k >= 1 ? 1 : 1 - Math.exp(-6 * k) * Math.cos(12 * k)),
};

// goyang halus -1..1 (kamera handheld, daun, air)
export const nz = (t: number, s = 0) =>
  Math.sin(t * 1.31 + s * 7.13) * 0.5 + Math.sin(t * 2.71 + s * 3.37) * 0.3 + Math.sin(t * 0.613 + s * 1.71) * 0.2;

export function rng(seed: number): () => number {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 31.7) * 43758.5453;
  return s - Math.floor(s);
};
