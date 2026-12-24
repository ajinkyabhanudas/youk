/* Learns from an owner's records what each action really adds, and picks the best use of the week. No packages, sends nothing anywhere.

In a page: paste this file into a <script>, then
  Payoff.week({past, open, actions, minutes_per_week}) -> {week: [{id, action, gain, why}], worth, weak, trying}
  Call it again whenever something new is in `past`: it learns from every row, so the build gets better on its own.
On the command line: node payoff.js records.json [--plan plan.json] [--check week.json] [--per field]

past:    what was done and what came of it: {id, ...facts, done: action name or "nothing", result: number}. Rows left alone matter as much as the others.
open:    this week's items: {id, ...the same facts}
actions: [{name, minutes}]
per:     field that names the person, when several items belong to one: at most one action each.
--check scores a week somebody chose ([["item id", "action"], ...]) against the best one: run it after every change to a build, to see whether it still earns.

With under 40 rows, or none left alone, `trying` is true: the week is an even spread of the actions, so that there is soon something to learn from. An empty `past` is a fine start.
It bets on no single explanation. It tries every split of the records by one or two facts, for all actions together and for each action apart, weighs each by how well it explains what happened, starts from the assumption that most actions do nothing, and adds up.
It shows what went with better results, not proof of cause. */
const Payoff = (() => {
  const NOTHING = "nothing";
  const IDLE = 0.6; // before looking: the chance that an action changes nothing for a group
  const PRIOR = [0.2, 0.3, 0.5]; // before looking: no fact matters, one does, two together do
  const DOUBT = 0.6; // evidence counts for this much, since real records are never as tidy as the arithmetic assumes
  const ENOUGH = 40; // rows before it says anything
  const SMALL = 0.5; // a week worth less than this, against how much results vary anyway, is called weak

  const number = (v) => typeof v === "number" && isFinite(v);
  const known = (v) => v !== null && v !== undefined && v !== "";
  const sum = (x) => x.reduce((a, b) => a + b, 0);
  const middle = (x) => [...x].sort((a, b) => a - b)[Math.floor(x.length / 2)];
  const addLogs = (x) => {
    const m = x.reduce((a, b) => Math.max(a, b), -Infinity);
    return m + Math.log(sum(x.map((v) => Math.exp(v - m))));
  };

  /* Which group of a split a row falls in. A split is {field, how, at}. */
  const side = (s, row) => {
    const v = row[s.field];
    if (s.how === "each") return known(v) ? String(v) : "unknown";
    return known(v) && (s.how === "from" ? v >= s.at : String(v) === s.at) ? "yes" : "no";
  };
  const place = (h, row) => h.map((s) => side(s, row)).join("|");

  /* The ways to divide the rows by one fact: numbers at a few cut points, words one against the rest or each apart. */
  function splits(rows, field) {
    const vals = rows.map((r) => r[field]).filter(known), few = Math.max(8, 0.08 * rows.length);
    const kinds = [...new Set(vals.map(String))].sort();
    if (kinds.length < 2) return [];
    let found, apart = [];
    if (vals.every(number)) {
      const s = [...vals].sort((a, b) => a - b), u = [...new Set(s)];
      found = (u.length <= 8 ? u.slice(1) : [...new Set([1, 2, 3, 4, 5, 6, 7].map((i) => s[Math.floor((s.length * i) / 8)]))].filter((c) => c !== u[0])).map((at) => ({ field, how: "from", at }));
    } else {
      if (kinds.length > 12) return [];
      found = kinds.length > 2 ? kinds.map((at) => ({ field, how: "is", at })) : [];
      if (kinds.length <= 6 && (kinds.length > 2 || kinds.every((k) => vals.filter((v) => String(v) === k).length >= few))) apart = [{ field, how: "each" }];
    }
    return apart.concat(found.filter((s) => { const n = rows.filter((r) => side(s, r) === "yes").length; return n >= few && n <= rows.length - few; }));
  }

  /* Every explanation worth trying, with its chance before looking and the group of every row under it. */
  function explanations(rows, fields) {
    const single = fields.flatMap((f) => splits(rows, f)), share = {};
    single.forEach((s) => (share[s.field] = (share[s.field] || 0) + 1));
    const ones = single.map((s) => ({ h: [s], p: 1 / share[s.field] })), twos = [];
    single.forEach((a, i) => single.slice(i + 1).forEach((b) => a.field !== b.field && twos.push({ h: [a, b], p: 1 / share[a.field] / share[b.field] })));
    const scaled = (list, prior) => { const t = sum(list.map((w) => w.p)); return list.map((w) => ({ h: w.h, log: Math.log((prior * w.p) / t) })); };
    const sides = new Map(single.map((s) => [s, rows.map((r) => side(s, r))]));
    return [{ h: [], log: Math.log(PRIOR[0]) }, ...scaled(ones, PRIOR[1]), ...scaled(twos, PRIOR[2])].map((w) => ({ ...w, at: rows.map((_, i) => w.h.map((s) => sides.get(s)[i]).join("|")) }));
  }

  /* One group of rows: how well "each action does nothing, or something" explains it, and the expected effect of each action there. */
  function group(cells, levels, noise, wide) {
    const logs = [], effects = [];
    for (const [level, prior] of levels) {
      let log = prior;
      const effect = {};
      for (const [act, [n, total, squares]] of cells) {
        const idle = (-n / 2) * Math.log(2 * Math.PI * noise) - (squares - 2 * level * total + n * level * level) / 2 / noise;
        if (act === NOTHING) { log += idle; continue; }
        const v = 1 / (n / noise + 1 / wide), shift = ((total - n * level) / noise) * v;
        const a = Math.log(IDLE) + idle, b = Math.log(1 - IDLE) + idle + 0.5 * Math.log(v / wide) + (shift * shift) / 2 / v, both = addLogs([a, b]);
        log += both;
        effect[act] = Math.exp(b - both) * shift;
      }
      logs.push(log);
      effects.push(effect);
    }
    const whole = addLogs(logs), out = {};
    for (const act of Object.keys(effects[0])) out[act] = sum(logs.map((l, i) => Math.exp(l - whole) * effects[i][act]));
    return [whole, out];
  }

  /* Weigh every explanation of the results y, given what was done. */
  function weigh(ways, y, done, rounds) {
    const mean = sum(y) / y.length, wide = sum(y.map((v) => (v - mean) ** 2)) / y.length || 1, steps = [...Array(17).keys()].map((k) => 0.3 * k - 2.4);
    const norm = addLogs(steps.map((s) => (-s * s) / 2)), levels = steps.map((s) => [mean + Math.sqrt(wide) * s, (-s * s) / 2 - norm]);
    const tables = ways.map((w) => {
      const t = new Map();
      y.forEach((v, i) => {
        if (!t.has(w.at[i])) t.set(w.at[i], new Map());
        const g = t.get(w.at[i]);
        if (!g.has(done[i])) g.set(done[i], [0, 0, 0]);
        const c = g.get(done[i]);
        c[0]++; c[1] += v; c[2] += v * v;
      });
      return t;
    });
    let noise = 0.75 * wide, out, whole;
    for (let round = 0; round < rounds; round++) {
      const seen = new Map();
      out = ways.map((w, i) => {
        let log = w.log;
        const effect = {};
        for (const [g, cells] of tables[i]) {
          const list = [...cells].sort((a, b) => (a[0] < b[0] ? -1 : 1)), key = list.map(([a, c]) => a + c.map((x) => x.toFixed(6))).join();
          if (!seen.has(key)) seen.set(key, group(list, levels, noise, wide));
          const [l, e] = seen.get(key);
          log += DOUBT * l;
          effect[g] = e;
        }
        return { h: w.h, at: w.at, log, effect };
      });
      const best = out.reduce((a, b) => (b.log > a.log ? b : a)), cells = [...tables[out.indexOf(best)].values()].flatMap((g) => [...g.values()]);
      noise = Math.max(wide / 16, sum(cells.map((c) => c[2] - (c[1] * c[1]) / c[0])) / Math.max(1, y.length - cells.length));
      whole = addLogs(out.map((w) => w.log));
    }
    out.forEach((w) => (w.weight = Math.exp(w.log - whole)));
    return { whole, ways: out.filter((w) => w.weight > 1e-4).sort((a, b) => b.weight - a.weight) };
  }
  const effectOf = (ways, act, at) => sum(ways.map((w) => w.weight * ((w.effect[at(w)] || {})[act] || 0)));

  /* What the results depend on. */
  function learn(past, fields) {
    const enough = {};
    for (const f of fields) {
      const rows = past.filter((r) => number(r[f]) && r[f] > 0);
      if (rows.length >= 0.9 * past.length && new Set(rows.map((r) => r[f])).size > 1) enough[f] = rows;
    }
    const over = (rows, scale) => { const y = rows.map((r) => r.result / (scale ? r[scale] : 1)); return weigh(explanations(rows, fields), y, rows.map((r) => r.done), 2); };
    // Does the result go in proportion to an amount (money owed, value of the order)?
    let scale = Object.keys(enough).find((f) => enough[f].filter((r) => r.result === 0 || r.result === r[f]).length >= 0.97 * enough[f].length) || null, better = 0;
    if (!scale) for (const f of Object.keys(enough)) {
      const rows = enough[f];
      if (new Set(rows.map((r) => r[f])).size <= 8) continue;
      const gain = over(rows, f).whole - DOUBT * sum(rows.map((r) => Math.log(r[f]))) - over(rows, null).whole;
      if (gain > better) [scale, better] = [f, gain];
    }
    const rows = scale ? enough[scale] : past, y = rows.map((r) => r.result / (scale ? r[scale] : 1)), done = rows.map((r) => r.done);
    const ways = explanations(rows, fields), together = weigh(ways, y, done, 2).ways, acts = [...new Set(done)].filter((d) => d !== NOTHING), apart = {}, guess = {};
    // Each action by itself, with what the others did taken out first.
    for (let round = 0; round < 2; round++) for (const act of acts) {
      apart[act] = weigh(ways, y.map((v, i) => (done[i] === act || done[i] === NOTHING || !guess[done[i]] ? v : v - guess[done[i]][i])), done.map((d) => (d === act ? act : NOTHING)), 1).ways;
      guess[act] = y.map((_, i) => effectOf(apart[act], act, (w) => w.at[i]));
    }
    const mean = sum(y) / y.length;
    return { scale, usual: scale ? middle(rows.map((r) => r[scale])) : 1, together, apart, acts, vary: Math.sqrt(sum(y.map((v) => (v - mean) ** 2)) / y.length) };
  }

  const size = (m, row) => (m.scale ? (number(row[m.scale]) && row[m.scale] > 0 ? row[m.scale] : m.usual) : 1); // an unknown amount counts as a usual one
  function gain(m, row, act) {
    if (!m.acts.includes(act)) return 0; // never tried: the records cannot say
    const at = (w) => place(w.h, row);
    return size(m, row) * (effectOf(m.together, act, at) + effectOf(m.apart[act], act, at)) / 2;
  }
  const named = (s, row) => (!known(row[s.field]) ? "" : s.how === "from" ? `${s.field} ${side(s, row) === "yes" ? `${s.at} or more` : `under ${s.at}`}` : `${s.field} ${row[s.field]}`);
  function why(m, row, act) {
    const w = [...m.apart[act], ...m.together].filter((x) => x.h.length && ((x.effect[place(x.h, row)] || {})[act] || 0) > 0).sort((a, b) => b.weight - a.weight)[0];
    return w ? w.h.map((s) => named(s, row)).filter(Boolean).join(", ") : "";
  }

  /* Too little to learn from: share the week's minutes evenly between the actions over items picked without a pattern, and leave the rest alone, so that there soon is. */
  function spread(data, open, short) {
    const actions = data.actions || [], minutes = data.minutes_per_week, picked = [], people = new Set(), used = actions.map(() => 0);
    const mixed = (v) => [...String(v)].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261) * 0.6180339887 % 1;
    let left = minutes;
    for (const r of [...open].sort((a, b) => mixed(a.id) - mixed(b.id))) {
      const who = data.per ? r[data.per] : r.id, i = actions.map((_, k) => k).filter((k) => actions[k].minutes <= left).sort((a, b) => used[a] - used[b])[0];
      if (i === undefined || people.has(who)) continue;
      people.add(who);
      used[i] += actions[i].minutes;
      left -= actions[i].minutes;
      picked.push({ id: r.id, action: actions[i].name, gain: 0, why: "" });
    }
    return { week: picked, worth: 0, minutes, actions, weak: true, trying: true, short };
  }

  function week(data) {
    const past = data.past.filter((r) => known(r.done) && number(r.result)), open = data.open || [];
    const short = past.length < ENOUGH ? `only ${past.length} past rows with an action and a result` : past.some((r) => r.done === NOTHING) ? "" : 'no past row where nothing was done ("nothing"), so no way to tell what an action added';
    if (short) return spread(data, open, short);
    const seen = new Set((open.length ? open : past).flatMap(Object.keys));
    const fields = [...new Set(past.flatMap(Object.keys))].filter((f) => seen.has(f) && !["done", "result", "id", "week"].includes(f));
    const m = learn(past, fields), actions = data.actions || m.acts.map((name) => ({ name, minutes: 1 })), minutes = data.minutes_per_week || sum(actions.map((a) => a.minutes)) * open.length;
    const worthOf = (row, act) => gain(m, row, act), people = new Map();
    for (const r of open) { const who = data.per ? r[data.per] : r.id; people.set(who, [...(people.get(who) || []), r]); }
    let top = Array(minutes + 1).fill([0, null]);
    for (const rows of people.values()) {
      const next = [...top];
      for (const r of rows) for (const a of actions) {
        const g = worthOf(r, a.name);
        if (g > 0) for (let t = a.minutes; t <= minutes; t++) if (top[t - a.minutes][0] + g > next[t][0]) next[t] = [top[t - a.minutes][0] + g, { r, a, g, before: top[t - a.minutes][1] }];
      }
      top = next;
    }
    const chosen = [];
    for (let c = top[minutes][1]; c; c = c.before) chosen.push(c);
    const worth = top[minutes][0], typical = m.scale ? middle(open.length ? open.map((r) => size(m, r)) : [m.usual]) : 1;
    return {
      week: chosen.sort((a, b) => b.g / b.a.minutes - a.g / a.a.minutes).map(({ r, a, g }) => ({ id: r.id, action: a.name, gain: g, why: why(m, r, a.name) })),
      worth, minutes, actions, model: m, worthOf, weak: worth <= SMALL * m.vary * typical * Math.sqrt(Math.max(1, chosen.length)),
    };
  }
  return { week, place };
})();

if (typeof module !== "undefined") {
  module.exports = Payoff;
  if (require.main === module) {
    const fs = require("fs"), [file, ...rest] = process.argv.slice(2), option = (n) => (rest.includes(n) ? rest[rest.indexOf(n) + 1] : null), read = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
    const show = (x) => String(+x.toPrecision(4));
    try {
      if (!file) throw new Error("node payoff.js records.json [--plan plan.json] [--check week.json] [--per field]");
      const data = read(file), past = data.past.filter((r) => r.done && typeof r.result === "number");
      if (option("--per")) data.per = option("--per");
      const w = Payoff.week(data), m = w.model;
      if (w.trying) {
        if (option("--plan")) fs.writeFileSync(option("--plan"), JSON.stringify(w.week.map((x) => [x.id, x.action, 0, ""])));
        console.log(`TOO FEW: ${w.short}. Nothing can be said about what earns; do not guess. The week is an even spread of tries, so the build can learn from what comes of them.`);
        process.exit(option("--check") ? 1 : 0);
      }
      console.log(`${past.length} past rows${m.scale ? `; the result goes in proportion to ${m.scale}` : ""}.\nWhat each action adds over doing nothing for ${m.scale ? "a usual one" : "one item"}, by its likeliest explanation (times tried):`);
      for (const a of w.actions) {
        const best = (m.apart[a.name] || [])[0];
        console.log(`  ${a.name}, ${a.minutes} min${best ? ` (${Math.round(best.weight * 100)}% sure of this split)` : ": never tried, so unknown"}`);
        const groups = {};
        if (best) past.forEach((r) => (groups[Payoff.place(best.h, r)] ||= []).push(r));
        for (const [g, rows] of Object.entries(groups).sort()) console.log(`    ${best.h.map((s, i) => `${s.field} ${s.how === "each" ? g.split("|")[i] : s.how === "from" ? (g.split("|")[i] === "yes" ? `${s.at} or more` : `under ${s.at}`) : (g.split("|")[i] === "yes" ? "" : "not ") + s.at}`).join(" and ") || "all"}: ${show(rows.reduce((t, r) => t + w.worthOf(m.scale ? { ...r, [m.scale]: m.usual } : r, a.name), 0) / rows.length)} (${rows.filter((r) => r.done === a.name).length})`);
      }
      if (w.weak && data.open) console.log("\nWEAK: the records hint at most; this could be chance. Tell the owner so, offer the week below only as something to try, and make the build record what comes of it.");
      if (option("--plan")) {
        fs.writeFileSync(option("--plan"), JSON.stringify(w.week.map((x) => [x.id, x.action, +x.gain.toFixed(2), x.why])));
        console.log(`\nBest use of ${w.minutes} minutes on the ${data.open.length} open items: ${w.week.length} actions, expected to add ${show(w.worth)}. Written to ${option("--plan")}.`);
      }
      if (option("--check")) {
        const rows = new Map(data.open.map((r) => [r.id, r])), cost = new Map(w.actions.map((a) => [a.name, a.minutes])), did = new Set();
        let used = 0, got = 0;
        for (const [id, act] of read(option("--check"))) {
          if (!rows.has(id) || !cost.has(act)) throw new Error(`--check: unknown item or action: ${id} / ${act}`);
          const who = data.per ? rows.get(id)[data.per] : id;
          if (used + cost.get(act) <= w.minutes && !did.has(who)) { did.add(who); used += cost.get(act); got += w.worthOf(rows.get(id), act); }
        }
        if (w.weak) console.log(`\nThe records are too weak to say whether this build earns (it uses ${used} of ${w.minutes} minutes).`);
        else console.log(`\nThe chosen week uses ${used} of ${w.minutes} minutes and is expected to add ${show(got)} of a possible ${show(w.worth)}: ${Math.round((100 * got) / w.worth)}%.\n${got >= 0.8 * w.worth ? "The build still earns." : "The build LOSES THE MONEY: what earns is not where the person looks. Fix that before anything else."}`);
      }
    } catch (e) {
      console.error(e.message);
      process.exit(1);
    }
  }
}
