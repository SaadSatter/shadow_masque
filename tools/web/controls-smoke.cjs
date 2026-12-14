// Run against python -m server --lan. Uses the existing browser smoke dependency.
// NODE_PATH=<playwright modules> node tools/web/controls-smoke.cjs URL screenshot-dir
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
(async () => {
  const browser = await chromium.launch({headless: true, ...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {})});
  const url = process.argv[2] || 'http://127.0.0.1:8876/';
  const dir = process.argv[3] || '/tmp/controls-shots';
  fs.mkdirSync(dir, {recursive: true});
  const a = await browser.newPage({viewport: {width: 1440, height: 900}});
  const b = await browser.newPage({viewport: {width: 1280, height: 800}});
  const errors = [], sent = [], incoming = [];
  for (const p of [a,b]) {
    p.on('pageerror', e => errors.push(e.message));
    p.on('websocket', ws => {
      ws.on('framesent', e => sent.push({page:p === a ? 'a':'b', data: JSON.parse(e.payload)}));
      ws.on('framereceived', e => incoming.push({page:p === a ? 'a':'b', data: JSON.parse(e.payload)}));
    });
    await p.goto(url);
    await p.locator('#status:not([data-state="loading"])').waitFor();
    assert(await p.getByRole('button', {name:'Controls',exact:true}).isVisible());
    await p.click('#controls-button');
    assert(await p.locator('#controls-panel').isVisible());
    assert(await p.locator('#controls-close').evaluate(el => el === document.activeElement));
    await p.keyboard.press('Tab');
    await p.keyboard.press('Shift+Tab');
    assert(await p.locator('#controls-close').evaluate(el => el === document.activeElement));
    await p.keyboard.press('Escape');
    assert(!await p.locator('#controls-panel').isVisible());
    assert(await p.locator('#controls-button').evaluate(el => el === document.activeElement));
    await p.locator('[data-mode="human"]').click();
  }
  await a.click('#create-room');
  await a.waitForFunction(() => document.querySelector('#room-code').textContent.length === 4);
  await b.fill('#code-input', await a.textContent('#room-code'));
  await b.click('#join-room');
  for (const p of [a,b]) await p.locator('#status[data-state="playing"]').waitFor();
  await a.screenshot({path: dir+'/controls-closed.png',fullPage:true});
  await a.click('#game');
  await a.keyboard.down('KeyD');
  await a.waitForTimeout(200);
  await a.click('#controls-button');
  assert.deepEqual(sent.filter(x => x.page==='a' && x.data.type==='keys').at(-1).data.keys, []);
  const count = incoming.filter(x => x.page==='b').length;
  const n = sent.length;
  await a.keyboard.press('KeyF');
  await a.keyboard.press('KeyR');
  await a.keyboard.press('Enter'); // Close has focus; Enter should close, never rematch.
  assert(!await a.locator('#controls-panel').isVisible());
  assert.equal(sent.slice(n).filter(x=>x.page==='a').length,0);
  await a.keyboard.up('KeyD');
  await a.click('#controls-button');
  await b.click('#controls-button');
  await b.click('#controls-close');
  assert(await a.locator('#controls-panel').isVisible());
  const ownState = () => incoming.filter(x => x.page==='b' && x.data.type==='state').at(-1)?.data.seat_view.me;
  const before = ownState();
  await b.click('#game');
  await b.keyboard.down('ArrowLeft');
  await b.waitForTimeout(450);
  await b.keyboard.up('ArrowLeft');
  assert(incoming.filter(x => x.page==='b').length > count + 2);
  assert(sent.some(x => x.page==='b' && x.data.keys?.includes('left')));
  const after = ownState();
  assert(before && after && JSON.stringify([before.room,before.row,before.col]) !== JSON.stringify([after.room,after.row,after.col]), 'rival actually moves while the other panel is open');
  assert.equal(await b.getAttribute('#status','data-state'),'playing');
  await a.screenshot({path: dir+'/controls-open.png',fullPage:true});
  for (const [width,height] of [[1280,720],[768,1024],[390,844]]) {
    await a.setViewportSize({width,height});
    const box = await a.locator('#controls-panel').boundingBox();
    assert(box.x>=0 && box.y>=0 && box.x+box.width<=width && box.y+box.height<=height);
    await a.locator('#controls-content').getByText('Rig a trap',{exact:false}).scrollIntoViewIfNeeded();
    await a.screenshot({path:dir+`/controls-${width}-scrolled.png`});
    await a.locator('#controls-panel').evaluate(el => { el.scrollTop = 0; });
    await a.screenshot({path:dir+`/controls-${width}.png`});
  }
  await a.keyboard.press('Escape');
  await a.click('#game');
  await a.keyboard.down('KeyA');
  await a.waitForTimeout(200);
  assert(sent.filter(x=>x.page==='a'&&x.data.type==='keys').at(-1).data.keys.includes('a'));
  await a.keyboard.up('KeyA');
  await a.waitForTimeout(100);
  assert.deepEqual(sent.filter(x=>x.page==='a'&&x.data.type==='keys').at(-1).data.keys,[]);
  assert.deepEqual(errors,[]);
  console.log('PASS: lobby, two seats, modal focus/keyboard, release/suppression/resume, live rival updates, 4 viewport sizes; no page errors');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
