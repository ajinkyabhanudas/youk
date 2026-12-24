{
  const $ = i => document.getElementById(i), esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
  const money = n => Number(n).toLocaleString(undefined, { maximumFractionDigits: 2 });
  const cash = n => { const u = esc(job.unit); return u.length > 1 ? `${money(n)} ${u}` : u + money(n) };
  const link = location.pathname.startsWith('/c/') ? location.pathname.split('/')[2] : '', isClient = !!link;
  const store = (k, v) => { try { if (v === undefined) return localStorage.getItem(k) || ''; v ? localStorage.setItem(k, v) : localStorage.removeItem(k) } catch { return '' } };
  let job = null, id = isClient ? '' : location.hash.slice(1), at = '', shown = '', timer, began = 0, drawn = '', was = '';

  const call = async (path, body) => {
    let r;
    try { r = await fetch(path, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : {}) }
    catch { throw Error('No connection. Nothing was changed. Try again.') }
    const d = await r.json().catch(() => ({ error: 'No usable answer. Try again.' }));
    if (!r.ok) throw Error(d.error);
    return d;
  };
  const mine = (what, body) => call(isClient ? `/api/c/${link}/${what}` : `/api/job/${id}/${what}`, body);
  const say = (where, words) => { $(where).textContent = words };

  const setPoint = on => { $('use').setAttribute('aria-pressed', !on); $('point').setAttribute('aria-pressed', on); $('view').contentWindow.postMessage({ point: on }, '*') };
  $('use').onclick = () => setPoint(false);
  $('point').onclick = () => setPoint(true);
  $('view').onload = () => setPoint(false);
  addEventListener('message', e => {
    if (e.source !== $('view').contentWindow || !e.data?.picked) return;
    at = String(e.data.picked) + ' | ' + String(e.data.html).slice(0, 400);
    say('wordslabel', `What should be different about “${String(e.data.picked).replace(/\s+/g, ' ').slice(0, 60)}”?`);
    setPoint(false); $('words').focus();
  });

  const side = () => {
    const j = job, open = !j.agreed_at, list = j.changes.map(c => {
      const state = c.extra === null ? (isClient ? 'price to follow' : 'needs a price') : c.extra ? `extra, ${cash(c.extra)}` : 'included';
      return `<div class="ch"><p>${esc(c.did)} <span class="dim">(${c.by === 'client' ? (isClient ? 'you' : 'client') : (isClient ? 'them' : 'you')}, ${state})</span></p>` +
        (!isClient && open ? `<div class="row"><button data-inc="${c.id}" aria-pressed="${c.extra === 0}">Included</button><label for="x${c.id}" style="flex:1 1 100px">Extra<input id="x${c.id}" inputmode="decimal" value="${c.extra || ''}"></label><button data-extra="${c.id}">Set</button></div>` : '') + '</div>';
    }).join('');
    const ask = open && j.chose.length ? `<h3 style="margin-top:20px">${isClient ? 'Choices made for you' : 'Settle these before you build'}</h3>` + j.chose.map((c, i) =>
      `<div class="ch"><p>${esc(c.decided)}</p><div class="row"><button data-swap="${i}">Instead: ${esc(c.instead)}</button>${isClient ? '' : `<button data-ok="${i}">That is right</button>`}</div></div>`).join('') : '';
    const price = j.price === null ? '<p>No price yet.</p>' : `<div class="price">${cash(j.total)}</div>${j.total !== j.price ? `<p class="dim">${cash(j.price)} plus ${cash(j.total - j.price)} for changes</p>` : ''}`;
    const agreed = j.agreed_at ? `<div class="box"><h3>Agreed</h3><p>${esc(j.agreed_by)} said yes on ${new Date(j.agreed_at * 1000).toLocaleString()} to version ${j.n}${j.price === null ? '' : ` for ${cash(j.total)}`}. Anything beyond this is agreed and priced before work starts on it.</p></div>` : '';
    const last = !open ? '' : isClient
      ? (j.price !== null && !j.waiting ? `<div class="box"><label for="name">Your name<input id="name" autocomplete="name"></label><button class="main" id="yes" style="margin-top:10px">Yes, go ahead for ${cash(j.total)}</button><p class="dim" style="margin:10px 0 0">You are agreeing to what you see here, finished and set up for real use. If it shows another price, the price here is the one that counts.</p></div>` : '<p class="dim">You can say yes here once the price is settled.</p>')
      : `<div class="box"><h3>Your client's link</h3><input id="copyme" readonly value="${esc(location.origin + '/c/' + j.link)}" aria-label="Client link"><div class="row" style="margin-top:8px"><button class="main" id="copy">Copy link</button><button id="lost">${j.lost ? 'Not lost after all' : 'They said no'}</button></div><p class="dim" style="margin:10px 0 0">${j.opened ? 'They have opened it.' : 'Not opened yet.'}</p></div>
         <div class="row"><label for="newprice">Price for the job<input id="newprice" inputmode="decimal" value="${j.price === null ? '' : cash(j.price)}"></label><button id="setprice">Set price</button></div>`;
    $('side').innerHTML = agreed + price + last + (list ? `<h3 style="margin-top:20px">Changes</h3>${list}` : '') + ask;
  };

  const draw = () => {
    const j = job, busy = j.state === 'busy' || j.state === 'new', turned = !isClient && was !== j.state + j.agreed_at + j.opened, key = JSON.stringify(j);
    was = j.state + j.agreed_at + j.opened; if (turned) score();
    $('job').hidden = false; $('desk').hidden = !j.n; $('stage').classList.toggle('busy', busy); $('react').hidden = !!j.agreed_at;
    say('who', isClient ? 'A first version, made for you. Nothing in it is final. Try it, then change it.' : '');
    say('title', j.title || (busy ? 'Making the first version' : 'No version yet'));
    if (busy) { began ||= Date.now(); say('wait', `${j.n ? 'Making the change' : 'This takes about a minute'}… ${Math.round((Date.now() - began) / 1000)}s`) }
    else { began = 0; say('wait', j.error || '') ; if (j.state === 'failed' && !j.n && !isClient) { $('wait').innerHTML = `${esc(j.error)} <button id="again">Try again</button>` } }
    for (const b of ['fix', 'point']) $(b).disabled = busy || (isClient && !j.left);
    say('left', isClient ? `${j.left} change${j.left === 1 ? '' : 's'} left on this page` : '');
    if (j.n && shown !== j.link + j.n) { shown = j.link + j.n; $('view').src = `/v/${j.link}/${j.n}` }
    // Redrawing would wipe what somebody is typing.
    if (j.n && key !== drawn && !$('side').contains(document.activeElement?.closest('input:not([readonly])'))) { drawn = key; side() }
  };
  const look = async () => {
    clearTimeout(timer);
    if (isClient || id) try { job = await call(isClient ? `/api/c/${link}` : `/api/job/${id}`); draw() }
      catch (e) { if (job) say('says', e.message); else { $('job').hidden = false; $('desk').hidden = true; say('title', e.message) } }
    timer = setTimeout(look, job && (job.state === 'busy' || job.state === 'new') ? 1500 : 8000);
  };
  const act = async (what, body, words = '') => {
    say('says', '');
    try { job = await mine(what, body); drawn = ''; document.activeElement?.blur(); draw(); say('says', words); look(); if (!isClient) score(); return true }
    catch (e) { say('says', e.message); return false }
  };
  const change = async (words, where, decided = '') => act('change', { words, where, decided });

  $('fix').onclick = async () => {
    const w = $('words').value.trim(); if (w.length < 3) return $('words').focus();
    if (await change(w, at)) { $('words').value = at = ''; say('wordslabel', 'What should be different?') }
  };
  $('job').onclick = async e => {
    const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
    if (b.id === 'again') act('again', {});
    else if (b.id === 'yes') { const n = $('name'); if (n.value.trim().length < 2) return n.focus(); act('yes', { name: n.value, total: job.total, n: job.n }) }
    else if (b.id === 'copy') { try { await navigator.clipboard.writeText($('copyme').value); say('says', 'Link copied.') } catch { $('copyme').select(); say('says', 'Copy was blocked. The link is selected.') } }
    else if (b.id === 'lost') act('lost', { lost: !job.lost });
    else if (b.id === 'setprice') act('price', { price: $('newprice').value });
    else if (d.inc) act('extra', { change: d.inc, extra: 0 });
    else if (d.extra) act('extra', { change: d.extra, extra: $('x' + d.extra).value });
    else if (d.ok) act('settle', { decided: job.chose[d.ok].decided });
    else if (d.swap) { const c = job.chose[d.swap]; change(`Not this: ${c.decided}. Instead: ${c.instead}`, '', c.decided) }
  };

  const score = async () => {
    let s; try { s = await call('/api/me') } catch (e) { return say('scoresays', e.message) }
    const done = s.jobs.filter(j => j.agreed_at || j.lost), won = done.filter(j => j.agreed_at).length, n = done.length, pc = (a, b) => b ? Math.round(100 * a / b) + '%' : '–';
    if (s.base && !$('sent').value) { $('sent').value = s.base.sent; $('won').value = s.base.won }
    $('nums').innerHTML = [[s.base ? pc(s.base.won, s.base.sent) : '–', 'said yes before'], [pc(won, n), `say yes now, ${won} of ${n}`], [money(s.extra), 'in extras agreed before starting'], [s.brought, 'clients who started using it too']].map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join('');
    say('rule', n < 10 ? `Decide after ten answers (${n} so far): keep this only if yes comes at least half as often again as before.` : !s.base ? 'Ten answers are in. Enter your starting point to judge them.' : won && won / n >= 1.5 * s.base.won / s.base.sent ? 'Ten answers or more, and yes comes at least half as often again. Keep it.' : 'Ten answers or more, and it has not moved enough. Stop using this.');
    $('jobs').innerHTML = s.jobs.map(j => `<div class="ch"><a href="#${esc(j.id)}" style="color:inherit">${esc(j.title || 'Being made')}</a> <span class="dim">${j.agreed_at ? 'yes, ' + esc(j.agreed_by) : j.lost ? 'no' : j.opened ? 'opened' : 'not opened'}</span></div>`).join('');
  };
  $('base').onclick = async () => { try { await call('/api/base', { sent: $('sent').value, won: $('won').value }); say('scoresays', 'Saved.'); score() } catch (e) { say('scoresays', e.message) } };
  $('make').onclick = async () => {
    $('make').disabled = true; say('topsays', '');
    try { const r = await call('/api/new', { said: $('said').value, offer: $('offer').value, price: $('price').value, from: store('fy-from') }); store('fy-said', ''); store('fy-offer', ''); location.hash = r.id }
    catch (e) { say('topsays', e.message) }
    $('make').disabled = false;
  };
  $('said').addEventListener('input', () => store('fy-said', $('said').value));
  $('offer').addEventListener('input', () => store('fy-offer', $('offer').value));
  addEventListener('hashchange', () => { if (isClient) return; id = location.hash.slice(1); job = null; drawn = shown = ''; $('job').hidden = !id; look(); score(); if (id) $('job').scrollIntoView() });
  if (isClient) { $('foot').hidden = false; $('own').onclick = () => store('fy-from', link); mine('opened', {}).catch(() => {}) }
  else { $('top').hidden = $('score').hidden = false; $('said').value = store('fy-said'); $('offer').value = store('fy-offer'); score() }
  look();
}
