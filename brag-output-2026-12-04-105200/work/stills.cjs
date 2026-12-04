// Gera quadros do vídeo: node stills.js <saida> <t1,t2,...>  ou  node stills.js frames all
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [out, quais] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const erros = []; page.on('pageerror', (e) => erros.push(String(e))); page.on('console', (m) => { if (m.type() === 'error') erros.push(m.text()); });
  await page.goto('file://' + path.resolve(__dirname, 'video.html'));
  await page.evaluate(() => window.pronto);
  const tempos = quais === 'all' ? Array.from({ length: 600 }, (_, i) => i / 30) : quais.split(',').map(Number);
  require('fs').mkdirSync(out, { recursive: true });
  for (let i = 0; i < tempos.length; i++) {
    await page.evaluate((t) => window.render(t), tempos[i]);
    const nome = quais === 'all' ? `f${String(i).padStart(4, '0')}.png` : `t${tempos[i].toFixed(2)}.png`;
    await page.screenshot({ path: path.join(out, nome) });
  }
  if (erros.length) console.log('ERROS:', erros);
  await browser.close();
})();
