import type {Aman} from './tipe';

// Zona aman teks: sama persis dengan AMAN di legacy/assets/mesin/core.html.
export const hitungAman = (W: number, H: number): Aman =>
  H > W ? {atas: 180, bawah: H - 300, kiri: 70, kanan: W - 150} : {atas: 70, bawah: H - 90, kiri: 110, kanan: W - 110};
