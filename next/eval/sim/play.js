// Use a page the way a person does. Each call opens a real browser, repeats what this visit did so far, does one more thing and shows the result.
//   node play.js VISIT open page.html | click N | type N "text" | look | answer
// VISIT is a path without an extension: VISIT.json keeps the steps, VISIT.png is what the screen looks like now. N is a number from the list that is printed.
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const [visit, act, a, b] = process.argv.slice(2), log = visit + '.json';
const CONTROLS = 'button,a[href],input,select,textarea,[role=button],[role=tab],[onclick],summary';
(async () => {
  const s = act === 'open' ? {page: path.resolve(a), steps: []} : JSON.parse(fs.readFileSync(log));
  if (act === 'click' || act === 'type') s.steps.push([act, +a, b]);
  const br = await chromium.launch(), p = await br.newPage({viewport: {width: 1100, height: 800}}), bad = [];
  p.setDefaultTimeout(4000); p.on('pageerror', e => bad.push(e.message)); p.on('dialog', d => { bad.push('dialog: ' + d.message()); d.accept(); });
  try {
    await p.goto('file://' + s.page); await p.waitForTimeout(250);
    const seen = p.locator(CONTROLS).locator('visible=true');
    for (const [k, n, t] of s.steps) {
      const c = seen.nth(n);
      if (k === 'click') await c.click();
      else if (await c.evaluate(e => e.tagName) === 'SELECT') await c.selectOption({label: t}).catch(() => c.selectOption(t));
      else await c.fill(t);
      await p.waitForTimeout(150);
    }
    await p.waitForTimeout(250); await p.screenshot({path: visit + '.png', fullPage: true});
    if (act === 'answer') { const t = await p.locator('#reply').innerText(); fs.writeFileSync(visit + '.answer.txt', t + '\n'); console.log(t); }
    else {
      console.log((await p.locator('body').innerText()).replace(/\n{2,}/g, '\n').slice(0, 7000), '\n--- you can use:');
      console.log((await seen.evaluateAll(l => l.map((e, i) => `[${i}] ${e.tagName.toLowerCase()}${e.type ? ' ' + e.type : ''} "${(e.getAttribute('aria-label') || e.innerText || e.labels?.[0]?.innerText || e.placeholder || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 70)}"${e.getAttribute('aria-pressed') === 'true' || e.checked ? ' (on)' : ''}`))).join('\n'));
    }
    if (bad.length) console.log('--- the page broke:', bad.join(' | '));
    fs.writeFileSync(log, JSON.stringify(s));
  } catch (e) { console.log('That did not work, and was not kept:', e.message.split('\n')[0]); process.exitCode = 1; }
  await br.close();
})();
