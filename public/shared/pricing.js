/* Wegroom: price calculator and breed search, same rules as bot/wegroom_bot/pricing.py
   (checked by bot/tests/test_js_pricing.py). Needs data/data.js (window.WG = config.json). */
(function (root) {
  'use strict';
  const norm = t => ' ' + String(t || '').toLowerCase().replace(/ё/g, 'е').replace(/-/g, ' ')
    .replace(/[^\p{L}\p{N}_\s]/gu, ' ').replace(/\s+/g, ' ').trim() + ' ';
  const round5 = x => Math.floor(x / 5 + 0.5) * 5;

  function findBreeds(raw, text, limit){
    const t = norm(text), found = [];
    raw.breeds.forEach((b, i) => {
      const ks = b.keys.map(k => norm(k).trim()).filter(k => t.includes(k));
      if (ks.length) found.push([i, b.id, ks]);
    });
    const all = found.flatMap(f => f[2]);
    const keep = found.filter(([, , ks]) => !ks.every(k => all.some(o => k !== o && o.includes(k))));
    const len = ks => Math.max(...ks.map(k => k.length));
    keep.sort((a, b) => len(b[2]) - len(a[2]) || a[0] - b[0]);
    return keep.map(f => f[1]).slice(0, limit || 6);
  }

  function quote(raw, service, breed, size, coat, extras){
    const b = raw.breeds.find(x => x.id === breed) || {};
    size = size || b.size || 's';
    coat = coat || b.coat || 'long';
    const svc = raw.services.find(s => s.id === service);
    const co = raw.coats.find(c => c.id === coat);
    const k = svc.coat ? co.k : 1.0;
    let [lo, hi] = svc.price[size];
    lo = round5(lo * k); hi = round5(hi * k);
    const lines = [{label: svc.name, min: lo, max: hi}];
    (extras || []).forEach(id => {
      const e = raw.extras.find(x => x.id === id); if (!e) return;
      const [a, z] = e.price[size];
      lines.push({label: e.name, min: a, max: z}); lo += a; hi += z;
    });
    return {service, breed: b.id || null, size, coat, k, min: lo, max: hi, lines,
      applicable: !(svc.not_for || []).includes(coat), weeks: b.weeks || raw.reminder.default_weeks};
  }
  const fmtRange = (lo, hi, cur) => (lo === hi ? lo : lo + '-' + hi) + ' ' + (cur || 'BYN');

  const api = {norm, round5, findBreeds, quote, fmtRange};
  root.WGPrice = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
