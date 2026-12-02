import {Config} from '@remotion/cli/config';
// @ts-ignore — berkas .mjs tanpa tipe
import {cariBrowser} from './scripts/chrome.mjs';

const ada = cariBrowser();
if (ada) Config.setBrowserExecutable(ada);

// three.js (gaya 3D) butuh WebGL; 'angle' memakai GPU Mac. Render 3D: tambahkan --concurrency=1 (lihat mf.py).
Config.setChromiumOpenGlRenderer('angle');

// Frame yang dirender paralel pada Chrome sistem kadang kehilangan subtitle/ubin canvas; satu tab = hasil identik tiap render.
Config.setConcurrency(1);
