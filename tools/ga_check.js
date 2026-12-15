// Live check of GA4 + Google Ads hits on brenthel.com (run by .github/workflows/ga-check.yml).
// Loads the home page, switches pages, optionally submits ONE contact form marked TEST, and lists
// every GA4 /g/collect hit for the site's G- id (event name, page, transaction id).
const { chromium } = require('playwright');
const GA = 'G-0X3DSTZJYJ', BASE = process.env.BASE || 'https://brenthel.com', LEAD = process.env.SEND_TEST_LEAD === 'yes';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 BrenthelGACheck' });
  const hits = [], errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('request', r => {
    const u = r.url(); if (!/\/g\/collect|googleadservices|google\.com\/pagead|doubleclick/.test(u)) return;
    const q = new URL(u).searchParams, body = r.postData() || '';
    const lines = body ? body.split('\r\n').filter(Boolean) : [''];
    for (const l of lines) {
      const all = new URLSearchParams(q.toString() + (l ? '&' + l : ''));
      hits.push({ kind: /g\/collect/.test(u) ? 'GA4' : 'Ads', tid: all.get('tid') || '', en: all.get('en') || all.get('label') || '', dl: (all.get('dl') || '').replace(BASE, ''), tr: all.get('ep.transaction_id') || all.get('oid') || '' });
    }
  });
  p.on('response', r => { if (/hub\.brenthel\.com\/api\/lead/.test(r.url())) r.text().then(t => console.log('Hub replied', r.status(), t.slice(0, 120))).catch(() => {}); });
  await p.goto(BASE + '/', { waitUntil: 'load' }); await p.waitForTimeout(4000);
  console.log('Live page GA4_ID:', await p.evaluate(() => window.GA4_ID), '| dataLayer:', await p.evaluate(() => JSON.stringify((window.dataLayer||[]).map(a => Array.from(a).slice(0,2))).slice(0, 300)));
  try { const r = await p.request.get(BASE + '/server-status.txt'); console.log('Server status:', r.status(), (await r.text()).slice(0, 200)); } catch (e) { console.log('Server status: n/a'); }
  for (const u of [BASE + '/', BASE + '/?nc=' + Date.now(), BASE + '/contact', 'https://test.brenthelindustries.com/server-status.txt']) {
    try { const r = await p.request.get(u); const t = await r.text(); const h = r.headers();
      console.log('Fetch', u.replace(/\?nc=\d+/, '?nc=…'), r.status(), 'cf-cache:', h['cf-cache-status'] || '-', 'age:', h['age'] || '-', 'cache-control:', h['cache-control'] || '-', 'new go():', t.includes('function go(page,anchor,route)'), u.endsWith('.txt') ? t.slice(0, 160).replace(/\n/g, ' | ') : '');
    } catch (e) { console.log('Fetch', u, 'failed', e.message.slice(0, 80)); }
  }
  console.log('Live go() takes route arg:', await p.evaluate(() => go.length === 3));
  for (const js of ["go('vehicles')", "openVehicle('luxury-prerunner')", "go('contact')"]) { await p.evaluate(js); await p.waitForTimeout(2500); console.log('  after', js, '->', await p.evaluate(() => location.pathname + location.hash)); }
  console.log('Address after page changes:', await p.evaluate(() => location.pathname));
  if (LEAD) {
    await p.check('#contactForm input[name=interest] >> nth=0', { force: true });
    await p.fill('#contactForm [name=name]', 'TEST Claude Code - GA4 check, please ignore');
    await p.fill('#contactForm [name=email]', 'info@brenthel.com');
    await p.fill('#contactForm [name=phone]', '(951) 555-0100');
    await p.fill('#contactForm [name=message]', 'TEST - website GA4/Ads lead check, please ignore.');
    await p.click('#contactForm [type=submit]');
    await p.waitForTimeout(20000);
    console.log('Form note:', (await p.evaluate(() => (document.getElementById('formNote') || {}).innerText || '')).slice(0, 160));
  }
  // GA4 batches events; leaving the page flushes the queue (like a real visitor closing the tab).
  await p.waitForTimeout(6000); await p.goto('about:blank'); await p.waitForTimeout(3000);
  console.log('GA4 hits for', GA + ':');
  for (const h of hits.filter(h => h.kind === 'GA4' && h.tid === GA)) console.log(' ', h.en.padEnd(16), h.dl, h.tr ? 'transaction_id=' + h.tr : '');
  console.log('Other Google hits:', hits.filter(h => !(h.kind === 'GA4' && h.tid === GA)).map(h => h.kind + ':' + (h.en || h.tid)).join(', ') || 'none');
  console.log('Page errors:', errs.length ? errs : 'none');
  await b.close();
})();
