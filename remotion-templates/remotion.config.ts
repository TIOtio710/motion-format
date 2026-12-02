import {Config} from '@remotion/cli/config';
import {existsSync} from 'fs';

// Pakai Chrome/Brave/Edge yang sudah terpasang (sama seperti mf.py lama); CHROME=/path menimpa.
const KANDIDAT = [
  process.env.CHROME,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
];
const ada = KANDIDAT.find((p) => p && existsSync(p));
if (ada) Config.setBrowserExecutable(ada);

// three.js (gaya 3D) butuh WebGL; 'angle' memakai GPU Mac. Render 3D: tambahkan --concurrency=1 (lihat mf.py).
Config.setChromiumOpenGlRenderer('angle');
