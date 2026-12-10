/* Plays the whole web version (story and all twenty mini games) with a stand-in page.
   Run: node test_web_game.js */
"use strict";
const fs = require("fs"), vm = require("vm");
let focused = null;
function el(tag = "div") {
  const e = {tagName: tag.toUpperCase(), textContent: "", children: [], listeners: {}, checked: false, value: "35",
    addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
    append(c) { this.children.push(c); }, replaceChildren() { this.children = []; },
    focus() { focused = this; }, click() { (this.listeners.click || []).forEach(f => f()); }};
  return e;
}
const nodes = {"#status": el("p"), "#story": el("p"), "#choices": el("nav"), "#sounds-enabled": el("input"),
  "#voice-enabled": el("input"), "#volume": el("input"), "#read-aloud": el("button"), "#stop-speaking": el("button")};
const docListeners = {};
const store = {};
let spoken = 0;
const ctx = {console, Math, JSON, Set, Object, Array, String, Number,
  document: {querySelector: q => nodes[q], createElement: t => el(t), addEventListener: (t, f) => (docListeners[t] = f)},
  localStorage: {getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }},
  speechSynthesis: {cancel() {}, speak() { spoken++; }}, SpeechSynthesisUtterance: function () {}, Audio: function () {}};
ctx.window = ctx;
vm.createContext(ctx);
const code = fs.readFileSync(__dirname + "/www/minigames.js", "utf8").replace('if (typeof module !== "undefined")', "if (false)")
  + "\n" + fs.readFileSync(__dirname + "/www/game.js", "utf8")
  + "\nthis.__s = state; this.__G = MINI_GAMES; this.__play = playGame;";
vm.runInContext(code, ctx);

const errors = [];
const check = (c, m) => { if (!c) errors.push(m); };
const labels = () => nodes["#choices"].children.map(b => b.textContent);
function click(text) {
  const b = nodes["#choices"].children.find(b => b.textContent.includes(text));
  if (!b) throw new Error(`no ${text} in ${labels()}`);
  b.click();
}
const S = () => ctx.__s;
try {
  check(nodes["#story"].textContent.startsWith("It is the year 1648"), "intro text");
  check(focused === nodes["#story"], "story focus");
  click("Begin the adventure");
  for (let g = 0; g < 4; g++) {
    check(!labels().some(l => l.includes("cottage")), `cottage early at ${g}`);
    click("Approach");
    for (let q = 0; q < 4; q++) {
      click(S().answer ? "False" : "True");
      check(S().question === q, "wrong answer moved on");
      click(S().answer ? "True" : "False");
    }
    click("Continue along the path");
  }
  check(S().gate === 4 && S().steps === 16, "gates");
  click("Reach Marigold's cottage");
  check(nodes["#story"].textContent.startsWith("You reach the cottage. Tweety and Bugs help you loosen the vines"), "rescue text");
  click("Begin life after the rescue");
  while (!labels().some(l => l.includes("Finish"))) { nodes["#choices"].children[0].click(); click("Choose the next chapter"); }
  click("Finish");
  check(nodes["#story"].textContent.startsWith("You have lived a full life in Bellflower. At 100"), "ending text");
  click("Play the mini games");
  check(nodes["#choices"].children.length === 21, "menu size");
  let seed = 1;
  for (let i = 0; i < 20; i++) {
    ctx.__play(i);
    let n = 0;
    while (S().stage === "mini_game" && n++ < 20000) {
      const k = S().mini.options().length;
      seed = (seed * 1103515245 + 12345) % 2147483648;
      nodes["#choices"].children[Math.floor(seed / 65536) % k].click();
      check(focused === nodes["#story"], "focus lost");
    }
    check(S().stage === "mini_result", `game ${i} result`);
    check(!/undefined|NaN/.test(nodes["#story"].textContent), `game ${i} text`);
  }
  click("Choose another mini game");
  docListeners.keydown({key: "3", preventDefault() {}, target: nodes["#story"]});
  check(S().stage === "mini_game" && S().miniIndex === 2, "number key");
  click("Leave this game"); click("Return to the story");
  check(S().stage === "ending", "return to ending");
  check(spoken === 0, "spoke without being asked");
  check("gypsy-princess-rescue-best" in store, "best saved");
} catch (e) { errors.push(String(e.stack || e)); }
console.log(errors.length ? "ERRORS: " + errors.join("\n") : "web game test passed");
process.exit(errors.length ? 1 : 0);
