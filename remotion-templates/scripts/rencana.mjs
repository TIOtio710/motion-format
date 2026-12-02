// Cetak rencana komposisi sebagai JSON: {dur, fps, audio}. Dipakai mf.py (kata, render).
//   node scripts/rencana.mjs <id> [folder-proyek] [kueri]
import {bundle} from '@remotion/bundler';
import {selectComposition} from '@remotion/renderer';
import path from 'path';
import {cariBrowser} from './chrome.mjs';
import {fileURLToPath} from 'url';

const akar = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const [id, proyek, kueri] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.join(akar, 'src/index.ts'), publicDir: proyek || undefined});
const komp = await selectComposition({serveUrl, id, inputProps: {rencana: true, kueri: kueri || ''}, browserExecutable: cariBrowser(), chromiumOptions: {gl: 'angle'}});
process.stdout.write(JSON.stringify({dur: komp.durationInFrames / komp.fps, fps: komp.fps, audio: komp.props.audio ?? null}));
