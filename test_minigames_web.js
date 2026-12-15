const {MINI_GAMES, Rng, QuizGame} = require("./www/minigames.js");
let fails = 0; const fail = m => { fails++; if (fails < 10) console.log("FAIL", m); };
if (MINI_GAMES.length !== 20 || new Set(MINI_GAMES.map(g => g.title)).size !== 20) fail("not 20");
function play(g, pick) {
  for (let n = 0; n < 20000; n++) {
    if (g.done) return;
    const o = g.options();
    if (!o.length) return fail(`${g.constructor.title} no options`);
    if (!g.prompt()) fail("empty prompt");
    const i = pick(g, o);
    const t = g.choose(i);
    if (typeof t !== "string" || !t.trim()) fail(`${g.constructor.title} empty feedback`);
    if (/undefined|NaN/.test(t + g.prompt() + o.join())) fail(`${g.constructor.title} bad text: ${t} | ${g.done ? "" : g.prompt()} | ${o}`);
  }
  fail(`${g.constructor.title} never finished`);
}
for (let seed = 0; seed < 300; seed++) for (const G of MINI_GAMES) {
  const r = new Rng(seed * 7 + 1); const g = new G(new Rng(seed));
  play(g, (g, o) => r.randrange(o.length));
  if (![0, 1, 2, 3].includes(g.stars())) fail("stars");
  if (g instanceof QuizGame) { const c = new G(new Rng(seed)).current; if (new Set(c[1]).size !== c[1].length || c[2] < 0) fail(`${G.title} options ${c[1]} ans ${c[2]}`); }
}
for (const G of MINI_GAMES) if (G.prototype instanceof QuizGame) { const g = new G(new Rng(1)); play(g, g => g.current[2]); if (g.stars() !== 3) fail(`${G.title} perfect`); }
for (let s = 0; s < 200; s++) { const g = new MINI_GAMES[5](new Rng(s)); play(g, g => (g.gems % 4 || 1) - 1); if (g.stars() !== 3) fail("gems"); }
for (let s = 0; s < 200; s++) { const g = new MINI_GAMES[4](new Rng(s)); play(g, (g, o) => { const c = g.candidates(); return c.includes(g.secret) && o.length <= 5 && c.length <= 5 && g.high - g.low < 5 ? c.indexOf(g.secret) : Math.floor(o.length / 2); }); if (!g.found) fail("wizard " + s); }
const e = new MINI_GAMES[0](new Rng(3)); play(e, g => g.showing ? 0 : MINI_GAMES[0].SOUNDS.indexOf(g.sequence[g.position])); if (e.stars() !== 3) fail("echo");
const lock = new MINI_GAMES[10](new Rng(0)); lock.code = [1, 2, 2]; let t; for (const n of [2, 2, 1]) t = lock.choose(n - 1); if (!t.includes("1 bell and 2 chimes")) fail("lock " + t);
const p = new MINI_GAMES[19](new Rng(5)); play(p, g => { const h = g.hidden(); return g.first === null ? 0 : h.indexOf(h.find(k => g.cards[k] === g.cards[g.first])); }); if (p.turns !== 4) fail("pairs");
for (let s = 0; s < 200; s++) { const g = new MINI_GAMES[7](new Rng(s)); play(g, g => g.offer.findIndex(ch => g.word.includes(ch))); if (g.stars() !== 3) fail("letters"); }
for (const level of [1, 2, 3]) for (let seed = 0; seed < 100; seed++) for (const G of MINI_GAMES) {
  const r = new Rng(seed * 5 + 3); const g = new G(new Rng(seed), level);
  if (!g.rules || /[{}]|undefined/.test(g.rules)) fail(`${G.title} rules at level ${level}: ${g.rules}`);
  if (level === 2 && g.rules !== G.rules) fail(`${G.title} level 2 rules changed: ${g.rules}`);
  play(g, (g, o) => r.randrange(o.length));
  if (![0, 1, 2, 3].includes(g.stars())) fail("stars at level " + level);
}
if (new MINI_GAMES[6](new Rng(1), 1).size !== 3 || new MINI_GAMES[6](new Rng(1), 3).size !== 5) fail("maze sizes");
if (new MINI_GAMES[10](new Rng(1), 3).code.length !== 4) fail("lock level 3");
for (let s = 0; s < 100; s++) for (const level of [1, 3]) { const g = new MINI_GAMES[5](new Rng(s), level); play(g, g => (g.gems % 4 || 1) - 1); if (g.stars() !== 3) fail("gems level " + level); }
console.log(fails ? `${fails} failures` : "all JS mini game tests passed");
