import type {Gaya} from '../mesin';
import {dasar2d} from './dasar-2d/scene';
import {dasar3d} from './dasar-3d/scene';
import {dunia2d} from './dunia-2d/scene';
import {isometrikDibongkar} from './isometrik-dibongkar/scene';
import {kartunCel} from './kartun-cel/scene';
import {petaRelief} from './peta-relief/scene';
import {promoProduk} from './promo-produk/scene';
import {sejarah3d} from './sejarah-3d/scene';
import {tubuhAnime} from './tubuh-anime/scene';

// Gaya bawaan: tiap id jadi satu komposisi Remotion (untuk Studio, potret, dan pembanding).
export const GAYA_BAWAAN: Gaya[] = [dasar2d, dasar3d, tubuhAnime, kartunCel, dunia2d, promoProduk, petaRelief, isometrikDibongkar, sejarah3d];
