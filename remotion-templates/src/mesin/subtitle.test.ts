import {describe, expect, it} from 'vitest';
import {bagiFrasa} from './subtitle';
import type {Kata} from './tipe';

const k = (w: string, t0: number, t1: number): Kata => ({w, t0, t1});
// kata contoh dari legacy/assets/mesin/contoh-2d.html
const KATA = [k('Saat', 3, 3.3), k('matahari', 3.3, 3.8), k('rendah,', 3.8, 4.3), k('cahaya', 4.6, 5), k('biru', 5, 5.3),
  k('tersebar', 5.3, 5.8), k('habis.', 5.8, 6.4), k('Tinggal', 6.6, 6.95), k('merahnya.', 6.95, 7.6)];

describe('bagiFrasa', () => {
  it('menutup frasa di tanda baca, bukan hanya saat penuh', () => {
    expect(bagiFrasa(KATA, 4).map((f) => f.map((x) => x.w))).toEqual([
      ['Saat', 'matahari', 'rendah,'], ['cahaya', 'biru', 'tersebar', 'habis.'], ['Tinggal', 'merahnya.']]);
  });
  it('menutup frasa saat penuh (maks) dan saat jeda > 0,35 dtk', () => {
    expect(bagiFrasa([k('a', 0, 1), k('b', 1, 2), k('c', 2, 3)], 2).map((f) => f.length)).toEqual([2, 1]);
    expect(bagiFrasa([k('a', 0, 1), k('b', 1.5, 2)], 5).map((f) => f.length)).toEqual([1, 1]);
  });
  it('kata kosong -> tanpa frasa', () => {
    expect(bagiFrasa([], 4)).toEqual([]);
  });
});
