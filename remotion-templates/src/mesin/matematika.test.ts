import {describe, expect, it} from 'vitest';
import {E, clamp, hash, lerp, nz, rng, seg, sstep} from './matematika';

// Nilai harapan dihasilkan dari rumus asli legacy/assets/mesin/core.html (dijalankan di node).
describe('matematika mesin = core.html', () => {
  it('easing', () => {
    expect(E.io(0.25)).toBeCloseTo(0.0625, 12);
    expect(E.back(0.5)).toBeCloseTo(1.075, 12);
    expect(E.pegas(0.3)).toBeCloseTo(1.1482331692233851, 12);
    expect(E.out(0.4)).toBeCloseTo(0.784, 12);
    expect(E.ox(0.5)).toBeCloseTo(0.96875, 12);
  });
  it('seg, sstep, lerp, clamp', () => {
    expect(seg(5, 3, 4)).toBe(1);
    expect(seg(2, 3, 4)).toBe(0);
    expect(seg(3.5, 3, 4)).toBe(0.5);
    expect(sstep(0, 8, 4)).toBe(0.5);
    expect(lerp(10, 20, 0.25)).toBe(12.5);
    expect(clamp(-1)).toBe(0);
  });
  it('nz dan hash', () => {
    expect(nz(1.5, 2)).toBeCloseTo(-0.7279776251098679, 12);
    expect(hash(3)).toBeCloseTo(0.18006409671943402, 12);
  });
  it('rng berbenih: urutan identik', () => {
    const r = rng(42);
    expect([r(), r(), r()]).toEqual([0.6011037519201636, 0.44829055899754167, 0.8524657934904099]);
  });
});
