import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('playwright');
import http from 'http';
import fs from 'fs';
import path from 'path';

const PORT = 9876;
const DIR = path.resolve('3d');
const OUT = '/mnt/project-files/good-night-river/3d-screens';

const MIME = { '.html':'text/html','.js':'application/javascript','.mjs':'application/javascript',
  '.css':'text/css','.json':'application/json','.wav':'audio/wav','.mp3':'audio/mpeg','.webp':'image/webp','.png':'image/png' };

const server = http.createServer((req,res) => {
  let fp = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (fp.endsWith('/')) fp += 'index.html';
  if (!fs.existsSync(fp)) { res.writeHead(404); return res.end(); }
  const ext = path.extname(fp);
  res.writeHead(200, {'Content-Type': MIME[ext]||'application/octet-stream'});
  fs.createReadStream(fp).pipe(res);
});

server.listen(PORT, async () => {
  console.log(`Server on ${PORT}`);
  const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
  const ctx = await browser.newContext({ viewport: { width: 1180, height: 820 } });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('ERR:', m.text()); });

  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'networkidle', timeout: 30000 });
  await page.waitForTimeout(3000);

  // Click Matyusha to start
  await page.evaluate(() => {
    document.querySelectorAll('.heroBtn')[0]?.click();
  });
  await page.waitForTimeout(2000);

  // Screenshot menu
  await page.screenshot({ path: `${OUT}/v33-menu.png` });
  console.log('menu screenshot taken');

  // Start game
  await page.evaluate(() => { if (window.startGame) window.startGame(); });
  await page.waitForTimeout(2000);

  // Valley screenshot
  await page.screenshot({ path: `${OUT}/v33-valley-summer.png` });
  console.log('valley screenshot taken');

  // Test all rooms
  const animals = ['dog','cat','bear','pig','frog','hedgehog','fish','carp','cow','stork','duck','beaver'];
  for (const id of animals) {
    try {
      // Reset state to allow entering next house
      await page.evaluate(() => {
        const st = window.__st;
        if (!st) return;
        // Reset phase to map (lowercase!) so enterHouse guard passes
        st.phase = 'map';
        st.currentAnimal = null;
        // Hide room group and clear animals
        const rg = window.__roomGroup;
        if (rg) rg.visible = false;
      });
      await page.waitForTimeout(300);

      // Enter the house
      await page.evaluate(id => window.__enterHouse(id), id);
      await page.waitForTimeout(2500);

      // Take screenshot
      await page.screenshot({ path: `${OUT}/v33-${id}-room.png` });
      console.log(`${id} room screenshot taken`);
    } catch (e) {
      console.log(`${id} failed:`, e.message);
    }
  }

  // Winter mode
  await page.evaluate(() => {
    const st = window.__st;
    if (st) {
      st.phase = 'map';
      st.currentAnimal = null;
      st.winter = true;
    }
    const rg = window.__roomGroup;
    if (rg) rg.visible = false;
    if (window.applyWinter) window.applyWinter();
  });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${OUT}/v33-valley-winter.png` });
  console.log('winter valley screenshot taken');

  await browser.close();
  server.close();
  console.log('Done!');
});
