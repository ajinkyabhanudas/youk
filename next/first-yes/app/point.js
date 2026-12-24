(() => {
  let on = false, last;
  addEventListener('message', e => {
    if (e.source !== parent || !e.data || !('point' in e.data)) return;
    on = e.data.point; document.documentElement.style.cursor = on ? 'crosshair' : ''; if (!on) out();
  });
  const out = () => { if (last) { last.style.outline = last._was || ''; last = null } };
  addEventListener('pointerover', e => {
    if (!on) return; out(); last = e.target; last._was = last.style.outline; last.style.outline = '3px solid #ff6f59';
  }, true);
  for (const type of ['pointerdown', 'mousedown', 'mouseup', 'click', 'submit']) addEventListener(type, e => {
    if (!on) return; e.preventDefault(); e.stopImmediatePropagation(); if (type !== 'click') return;
    const x = e.target;
    parent.postMessage({ picked: (x.innerText || x.getAttribute('aria-label') || x.placeholder || x.value || x.tagName).trim().slice(0, 120), html: x.outerHTML.slice(0, 400) }, '*');
    out();
  }, true);
})()
