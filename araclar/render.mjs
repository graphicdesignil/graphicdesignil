// HTML animasyonunu kare kare MP4 videoya dönüştürür (ücretsiz: Playwright + ffmpeg).
//
// Kullanım:
//   node araclar/render.mjs <sahne.html> <cikti.mp4> [--fps 30] [--sure 15] [--w 1080] [--h 1350]
//
// Sayfa sözleşmesi: sayfa `window.seek(saniye)` fonksiyonunu tanımlar (ör. GSAP
// timeline'ı `tl.pause(); window.seek = t => tl.seek(t)`), isteğe bağlı olarak
// `window.SURE` ile toplam süreyi bildirir. Zaman kare kare ayarlandığı için
// çıktı her seferinde birebir aynıdır; gerçek zamanlı kayıttaki takılmalar olmaz.

import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

// Playwright önce yerel, bulunamazsa global kurulumdan yüklenir.
const req = createRequire(import.meta.url);
let chromium;
try {
  ({ chromium } = req('playwright'));
} catch {
  const globalRoot = execSync('npm root -g').toString().trim();
  ({ chromium } = createRequire(`${globalRoot}/`)('playwright'));
}

const args = process.argv.slice(2);
const opt = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? Number(args[i + 1]) : def;
};
const [input, output] = args.filter((a, i) => !a.startsWith('--') && !(args[i - 1] || '').startsWith('--'));
if (!input || !output) {
  console.error('Kullanım: node araclar/render.mjs <sahne.html> <cikti.mp4> [--fps 30] [--sure 15] [--w 1080] [--h 1350]');
  process.exit(1);
}
const fps = opt('fps', 30);
const width = opt('w', 1080);
const height = opt('h', 1350);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('Sayfa hatası:', e.message));
await page.goto(pathToFileURL(resolve(input)).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForFunction(() => typeof window.seek === 'function', null, { timeout: 15000 });

const duration = opt('sure', await page.evaluate(() => window.SURE ?? 15));
const frames = Math.round(duration * fps);

// Kareler önce geçici klasöre yazılır, sonra ffmpeg ile videoya çevrilir.
const tmp = mkdtempSync(join(tmpdir(), 'render-'));
for (let f = 0; f < frames; f++) {
  await page.evaluate((t) => { window.seek(t); }, f / fps);
  await page.screenshot({ path: join(tmp, `${String(f).padStart(5, '0')}.png`) });
  if (f % fps === 0) process.stdout.write(`\r${(f / fps).toFixed(0)}/${duration} sn`);
}
await browser.close();
execFileSync('ffmpeg', [
  '-y', '-v', 'error', '-framerate', String(fps), '-i', join(tmp, '%05d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium',
  '-movflags', '+faststart', resolve(output),
], { stdio: 'inherit' });
rmSync(tmp, { recursive: true, force: true });
console.log(`\nTamam: ${output} (${frames} kare, ${fps} fps, ${width}×${height})`);
