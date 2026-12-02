import {describe, expect, it} from 'vitest';
import {hitungAman} from './aman';
import {tataLabel} from './label';

describe('hitungAman', () => {
  it('9:16', () => expect(hitungAman(1080, 1920)).toEqual({atas: 180, bawah: 1620, kiri: 70, kanan: 930}));
  it('16:9', () => expect(hitungAman(1920, 1080)).toEqual({atas: 70, bawah: 990, kiri: 110, kanan: 1810}));
});

describe('tataLabel', () => {
  const aman = hitungAman(1080, 1920);
  it('pindah ke kiri bila kanan tak muat', () => {
    const r = tataLabel({x: 900, y: 1000, dx: 170, dy: -140, teks: 'cahaya merah', ukuran: 54}, aman);
    expect(r.kanan).toBe(false);
    expect(r.tx).toBe(730);
  });
  it('ty terjepit di zona aman', () => {
    const r = tataLabel({x: 500, y: 100, dx: 170, dy: -140, teks: 'a', ukuran: 54}, aman);
    expect(r.ty).toBe(234);
    expect(tataLabel({x: 500, y: 1900, dx: 0, dy: 400, teks: 'a', ukuran: 54}, aman).ty).toBe(1566);
  });
});
