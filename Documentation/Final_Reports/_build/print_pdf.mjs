// Usage: node print_pdf.mjs <input.html> <output.pdf> <footerTitle>
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
const [,, inHtml, outPdf, title] = process.argv;
const edge = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const port = 9300 + Math.floor(Math.random()*500);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'edgepdf-'));
const proc = spawn(edge, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, '--no-first-run', '--disable-gpu', '--allow-file-access-from-files', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let wsUrl;
for (let i = 0; i < 60 && !wsUrl; i++) {
  await sleep(250);
  try { const r = await fetch(`http://127.0.0.1:${port}/json/list`); const j = await r.json(); const p = j.find(t => t.type === 'page'); if (p) wsUrl = p.webSocketDebuggerUrl; } catch {}
}
if (!wsUrl) { console.error('no devtools'); spawnSync('taskkill', ['/PID', String(proc.pid), '/T', '/F'], { stdio: 'ignore' }); process.exit(1); }
const ws = new WebSocket(wsUrl);
await new Promise(r => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const events = [];
ws.addEventListener('message', ev => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else events.push(m); });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable');
const url = 'file:///' + path.resolve(inHtml).split(path.sep).join('/');
await send('Page.navigate', { url });
for (let i = 0; i < 200; i++) { await sleep(100); if (events.some(e => e.method === 'Page.loadEventFired')) break; }
await sleep(800);
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const footer = `<div style="width:100%;font-family:'Segoe UI',Arial,sans-serif;font-size:7.5pt;color:#555;padding:0 16mm;display:flex;justify-content:space-between;"><span>${esc(title)}</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`;
const res = await send('Page.printToPDF', { printBackground: true, preferCSSPageSize: true, displayHeaderFooter: true, headerTemplate: '<div></div>', footerTemplate: footer, generateDocumentOutline: true, generateTaggedPDF: true, transferMode: 'ReturnAsBase64' });
if (!res.result) { console.error(JSON.stringify(res.error)); } else { fs.writeFileSync(outPdf, Buffer.from(res.result.data, 'base64')); console.log('ok', outPdf); }
ws.close();
try {
  const v = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json();
  const bws = new WebSocket(v.webSocketDebuggerUrl);
  await new Promise(r => bws.addEventListener('open', r));
  bws.send(JSON.stringify({ id: 1, method: 'Browser.close' }));
  await sleep(1500);
} catch {}
spawnSync('taskkill', ['/PID', String(proc.pid), '/T', '/F'], { stdio: 'ignore' });
await sleep(500);
try { fs.rmSync(prof, { recursive: true, force: true }); } catch {}
