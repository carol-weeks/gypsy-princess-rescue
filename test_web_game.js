/* Plays the whole web version (story and all twenty mini games) with a stand-in page.
   Run: node test_web_game.js */
"use strict";
const fs = require("fs"), vm = require("vm");
let focused = null;
function el(tag = "div") {
  const e = {tagName: tag.toUpperCase(), textContent: "", children: [], listeners: {}, checked: false, value: "35",
    addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
    attrs: {}, setAttribute(k, v) { this.attrs[k] = v; },
    append(...c) { this.children.push(...c); }, replaceChildren() { this.children = []; },
    querySelector(q) { return this.children.find(c => c.tagName === q.toUpperCase()) || null; },
    focus() { focused = this; }, click() { return Promise.all((this.listeners.click || []).map(f => f())); }};
  return e;
}
const makeInput = () => Object.assign(el("input"), {value: ""});
const nodes = {"#status": el("p"), "#story": el("p"), "#choices": el("nav"), "#sounds-enabled": el("input"),
  "#voice-enabled": el("input"), "#volume": el("input"), "#read-aloud": el("button"), "#stop-speaking": el("button")};
const docListeners = {};
const store = {};
let spoken = 0;
const ctx = {console, Math, JSON, Set, Object, Array, String, Number, Date, Promise, Uint8Array, parseInt,
  crypto: globalThis.crypto, TextEncoder,
  document: {querySelector: q => nodes[q], createElement: t => (t === "input" ? makeInput() : el(t)), addEventListener: (t, f) => (docListeners[t] = f)},
  localStorage: {getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }},
  speechSynthesis: {cancel() {}, speak() { spoken++; }}, SpeechSynthesisUtterance: function () {}, Audio: function () {}};
ctx.window = ctx;
vm.createContext(ctx);
const code = fs.readFileSync(__dirname + "/www/manual.js", "utf8") + "\n" + fs.readFileSync(__dirname + "/www/minigames.js", "utf8").replace('if (typeof module !== "undefined")', "if (false)")
  + "\n" + fs.readFileSync(__dirname + "/www/game.js", "utf8")
  + "\nthis.__s = state; this.__G = MINI_GAMES; this.__play = playGame; this.__inputs = () => formInputs; this.__best = () => best; this.__signOut = signOut; this.__intro = intro;";
vm.runInContext(code, ctx);

const errors = [];
const check = (c, m) => { if (!c) errors.push(m); };
const buttons = () => nodes["#choices"].children.filter(c => c.tagName === "BUTTON");
const labels = () => buttons().map(b => b.textContent);
function click(text) {
  const b = buttons().find(b => b.textContent.includes(text));
  if (!b) throw new Error(`no ${text} in ${labels()}`);
  return b.click();
}
const S = () => ctx.__s;
(async () => {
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
  while (!labels().some(l => l.includes("Finish"))) { buttons()[0].click(); click("Choose the next chapter"); }
  click("Finish");
  check(nodes["#story"].textContent.startsWith("You have lived a full life in Bellflower. At 100"), "ending text");
  click("Play the mini games");
  check(buttons().length === 23, "menu size");
  let seed = 1;
  for (let i = 0; i < 20; i++) {
    ctx.__play(i);
    let n = 0;
    while (S().stage === "mini_game" && n++ < 20000) {
      const k = S().mini.options().length;
      seed = (seed * 1103515245 + 12345) % 2147483648;
      buttons()[Math.floor(seed / 65536) % k].click();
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
  check(!("gypsy-princess-rescue-players" in store) || !Object.keys(JSON.parse(store["gypsy-princess-rescue-players"]).players).length, "guest was saved");

  // Sign in, save and continue.
  ctx.__intro();
  await click("Sign in and save progress");
  await click("Create a new player");
  check(focused === ctx.__inputs()[0], "name box focus");
  const [nameBox, pw1, pw2] = ctx.__inputs();
  nameBox.value = "Ann"; pw1.value = "ab"; pw2.value = "ab";
  await click("Create player");
  check(nodes["#story"].textContent.includes("at least"), "short password accepted");
  ctx.__inputs()[1].value = "rose1"; ctx.__inputs()[2].value = "rose1";
  await click("Create player");
  check(S().player === "Ann", "player created");
  const saved = JSON.parse(store["gypsy-princess-rescue-players"]);
  check(saved.players.Ann.hash && !JSON.stringify(saved).includes("rose1"), "password stored in the clear");
  await click("Start a new story");
  await click("Approach");
  await click(S().answer ? "True" : "False");
  check(S().place === "quiz" && S().question === 1, "position");
  ctx.__play(5);
  while (S().stage === "mini_game") await click(`Take ${S().mini.gems % 4 || 1} gem`);
  check(ctx.__best().DragonGems === 3, "gems stars");
  ctx.__signOut();
  check(S().player === null && S().gate === 0 && !Object.keys(ctx.__best()).length, "sign out");
  await click("Sign in and save progress");
  await click("Sign in as Ann (password)");
  ctx.__inputs()[0].value = "nope";
  await click("Sign in");
  check(nodes["#story"].textContent.includes("not right"), "wrong password accepted");
  ctx.__inputs()[0].value = "rose1";
  await click("Sign in");
  check(S().player === "Ann" && S().question === 1 && ctx.__best().DragonGems === 3, "saved progress not loaded");
  await click("Continue my story");
  check(S().stage === "quiz" && nodes["#story"].textContent.startsWith("Welcome back"), "continue at question");
  // Second player and the scoreboard.
  ctx.__signOut();
  await click("Sign in and save progress");
  await click("Create a new player");
  ctx.__inputs()[0].value = "Bo";
  await click("Create player");
  ctx.__intro();
  await click("Scoreboard");
  const board = nodes["#story"].textContent;
  check(/1\. Ann: \d+ stars? of 60/.test(board) && board.indexOf("2. Bo") > board.indexOf("1. Ann"), "overall board " + board);
  await click("Scoreboard for The Dragon's Gems");
  check(nodes["#story"].textContent.includes("1. Ann: 3 stars."), "game board");
  await click("Back to the scoreboard");
  await click("My scores");
  check(nodes["#status"].textContent.startsWith("My scores: Bo") && nodes["#story"].textContent.includes("20. Queen Sweetpea's Card Pairs: no stars yet."), "my scores");
  await click("Back to the scoreboard");
  await click("Back");
  // Manual.
  await click("Instruction manual");
  check(buttons().length === 26, "manual contents size");
  await click("Welcome and the story");
  for (let i = 0; i < 25; i++) { check(nodes["#story"].textContent.trim().length > 50, "short manual page"); await click("Next page"); }
  check(nodes["#status"].textContent.includes("page 1 of 25"), "manual paging");
  await click("Close the manual");
  ctx.__play(10);
  await click("Read the manual page for this game");
  check(nodes["#status"].textContent.includes("The Bell Tower Code"), "manual page for game");
  await click("Close the manual");
  check(S().stage === "mini_game", "manual back to game");
} catch (e) { errors.push(String(e.stack || e)); }
console.log(errors.length ? "ERRORS: " + errors.join("\n") : "web game test passed");
process.exit(errors.length ? 1 : 0);
})();
