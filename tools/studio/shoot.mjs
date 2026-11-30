#!/usr/bin/env node
// Studio stills of GLB models with two finishes, via headless Chromium and three.js.
//
//   node tools/studio/shoot.mjs --three <dir with three.js> --out <dir> [--bg light|dark]
//        [--views hero,front,top,side] [--size 1400] model.glb [more.glb ...]
//
// Writes <out>/<model>-<view>.png. three.js is not copied here: point --three at
// viewer/vendor/three (added by B6). Needs the `playwright` package.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = { three: 'viewer/vendor/three', out: '.', bg: 'light', views: 'hero,front,top,side', size: '1400', frame: '21' };
const glbs = [];
for (let i = 0; i < args.length; i++) {
  if (args[i].startsWith('--')) opt[args[i].slice(2)] = args[++i];
  else glbs.push(path.resolve(args[i]));
}
const threeDir = path.resolve(opt.three);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };

const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://x');
  let file;
  if (url.pathname === '/stage.html') file = path.join(here, 'stage.html');
  else if (url.pathname.startsWith('/three/')) file = path.join(threeDir, url.pathname.slice(7));
  else if (url.pathname.startsWith('/glb/')) file = glbs[+url.pathname.slice(5)];
  if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

fs.mkdirSync(opt.out, { recursive: true });
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const size = +opt.size;
const page = await browser.newPage({ viewport: { width: size, height: size }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('page error:', e.message));
page.on('console', (m) => { if (m.type() === 'error' || m.text().startsWith('timing')) console.error('console:', m.text()); });
await page.goto(`http://127.0.0.1:${port}/stage.html?size=${size}&bg=${opt.bg}&frame=${opt.frame}`);
await page.waitForFunction('window.done === true', null, { timeout: 300000 });
for (let i = 0; i < glbs.length; i++) {
  const stem = path.basename(glbs[i], '.glb');
  for (const view of opt.views.split(',')) {
    await page.evaluate(([g, v]) => window.shoot(g, v), [`/glb/${i}`, view]);
    const suffix = opt.bg === 'dark' ? `${view}-dark` : view;
    const file = path.join(opt.out, `${stem}-${suffix}.png`);
    await page.locator('#c').screenshot({ path: file });
    console.log(file);
  }
}
await browser.close();
server.close();
