// Labelled contact sheets of the viewer. usage: node scripts/shots.mjs out.png cols size "title|query" ...
import { createRequire } from 'node:module'; import { createServer } from 'vite'; import fs from 'node:fs';
const { chromium } = createRequire('/')('playwright'); const [out, cols, size, ...shots] = process.argv.slice(2);
const srv = await createServer({ server: { port: +(process.env.PORT || 5199) }, logLevel: 'error' }); await srv.listen();
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const S = +size;
const take = async (s) => { const [title, query] = s.split('|'), p = await b.newPage({ viewport: { width: S, height: S } }); p.on('pageerror', (e) => console.log('PAGE ERROR', title, e.message)); p.on('console', (m) => m.type() === 'error' && console.log('console:', title, m.text().slice(0, 400)));
  await p.goto(`http://localhost:${process.env.PORT || 5199}/?clean&${query}`); await p.waitForFunction('window.__ready', null, { timeout: 60000 }); await p.waitForTimeout(300); const png = await p.screenshot(); await p.close(); return { title, png: png.toString('base64') }; };
const res = []; for (let i = 0; i < shots.length; i += 3) res.push(...await Promise.all(shots.slice(i, i + 3).map(take)));
const p = await b.newPage({ viewport: { width: S * +cols, height: 100 } });
await p.setContent(`<body style="margin:0;background:#11151b;color:#e4e9f0;font:600 ${S / 26}px system-ui"><div style="display:grid;grid-template-columns:repeat(${cols},1fr)">${res.map((r) => `<figure style="margin:0;position:relative"><img style="width:100%;display:block" src="data:image/png;base64,${r.png}"><figcaption style="position:absolute;left:14px;top:10px">${r.title}</figcaption></figure>`).join('')}</div>`);
fs.writeFileSync(out, await p.screenshot({ fullPage: true })); await b.close(); await srv.close(); process.exit(0);
