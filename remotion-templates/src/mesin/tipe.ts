import type gsap from 'gsap';
import type {Mesin} from './index';

export type Rasio = '9:16' | '16:9' | '1:1' | '4:5';
export const UKURAN: Record<Rasio, [number, number]> = {'9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350]};
export type Kata = {w: string; t0: number; t1: number};
export type Aman = {atas: number; bawah: number; kiri: number; kanan: number};

export type SubCfg = {
  gaya?: 'polos' | 'pil' | 'mati'; maks?: number; font?: string; warna?: string; aksen?: string; kunci?: string[];
  y?: number | ((t: number, frasa: unknown) => {x?: number | null; y: number});
};

export type AudioPlan = {
  vo?: {src: string; at: number; teks?: string; vol?: number}[];
  sfx?: {src: string; at: number; vol?: number}[];
  music?: {src: string; vol?: number; at?: number} | null;
  loops?: {src: string; a: number; b: number; vol?: number}[];
};

export type SceneDef = {
  dur: number;
  frame(t: number): void;
  build?(tl: gsap.core.Timeline): void;
  audio?: AudioPlan;
  kata?: Kata[];
  sub?: SubCfg;
  muat?(): Promise<unknown>;
  siap?(t: number): Promise<unknown>;
};

export type Gaya = {
  id: string; judul: string; rasio: Rasio; dur: number;
  fontUrls: string[]; css: string; body: string;
  buat: (m: Mesin, opsi?: {varian?: string}) => SceneDef;
};
