// node ciz.cjs <bölüm> kare 1.2,3.4 <klasör>   |   node ciz.cjs <bölüm> video [fps] [işçi]
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');
const [ep, mode, a1, a2] = process.argv.slice(2), root = __dirname, out = path.join(root, ep, 'build');
const mime = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root) || !fs.existsSync(f)) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
async function sayfa() {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('console', m => { if (m.type() === 'error' || mode === 'kare') console.log(m.text()); }); p.on('pageerror', e => { console.log('HATA', e.stack); process.exit(1); });
  await p.goto(`http://127.0.0.1:${srv.address().port}/${ep}/index.html`); await p.waitForFunction('window.hazir', null, { timeout: 120000 }); return [b, p];
}
srv.listen(0, '127.0.0.1', async () => {
  try {
    if (mode === 'kare') { const [b, p] = await sayfa(); fs.writeFileSync(path.join(out, 'meta.json'), JSON.stringify(await p.evaluate('meta'))); for (const t of a1.split(',')) { const s = Date.now(); fs.writeFileSync(path.join(a2, `k_${(+t).toFixed(2).padStart(5, '0')}.jpg`), Buffer.from(await p.evaluate(t => kare(t), +t), 'base64')); console.log(t, Date.now() - s, 'ms'); } await b.close(); }
    else {
      const fps = +(a1 || 30), n = +(a2 || 4), sure = JSON.parse(fs.readFileSync(path.join(out, 'zaman.json'))).sure, F = Math.round(sure * fps); let done = 0;
      await Promise.all([...Array(n).keys()].map(async i => {
        const [b, p] = await sayfa(), f0 = Math.floor(F * i / n), f1 = Math.floor(F * (i + 1) / n);
        const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', fps, '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-threads', '1', '-preset', 'medium', '-crf', '16', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path.join(out, `p${i}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
        for (let f = f0; f < f1; f++) { const j = Buffer.from(await p.evaluate(t => kare(t), f / fps), 'base64'); if (!ff.stdin.write(j)) await new Promise(r => ff.stdin.once('drain', r)); if (++done % 100 === 0) console.log(done, '/', F); }
        ff.stdin.end(); await new Promise((r, x) => ff.on('close', c => c ? x(new Error('ffmpeg ' + c)) : r())); await b.close();
      }));
      fs.writeFileSync(path.join(out, 'liste.txt'), [...Array(n).keys()].map(i => `file p${i}.mp4`).join('\n'));
      execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-i', path.join(out, 'liste.txt'), '-c', 'copy', path.join(out, 'goruntu.mp4')]); console.log('görüntü tamam', F);
    }
  } catch (e) { console.error(e); process.exitCode = 1; } finally { srv.close(); process.exit(); }
});
