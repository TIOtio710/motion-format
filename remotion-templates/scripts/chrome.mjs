import {existsSync} from 'fs';

// Chrome/Brave/Edge yang sudah terpasang (tanpa mengunduh browser); CHROME=/path menimpa. Dipakai remotion.config.ts dan rencana.mjs.
export const cariBrowser = () =>
  [
    process.env.CHROME,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ].find((p) => p && existsSync(p)) ?? null;
