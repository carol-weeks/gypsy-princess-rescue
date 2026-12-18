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
  "#voice-enabled": el("input"), "#volume": el("input"), "#read-aloud": el("button"), "#stop-speaking": el("button"),
  "#music-enabled": el("input"), "#music-volume": el("input"), "#title": el("h1"), "#art": el("div"),
  "#menu-button": el("button"), "#help-button": el("button"), "#settings-button": el("button")};
const bodyClasses = new Set();
const body = {classList: {toggle: (c, on) => (on ? bodyClasses.add(c) : bodyClasses.delete(c))}};
const audioMade = [];
const docListeners = {};
const store = {};
let spoken = 0, lastSpoken = "";
const ctx = {console, Math, JSON, Set, Object, Array, String, Number, Date, Promise, Uint8Array, parseInt,
  crypto: globalThis.crypto, TextEncoder,
  document: {body, documentElement: {style: {setProperty: (k, v) => { ctx.__root = v; }}}, querySelector: q => nodes[q], createElement: t => (t === "input" ? makeInput() : el(t)), addEventListener: (t, f) => (docListeners[t] = f)},
  localStorage: {getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }},
  speechSynthesis: {cancel() {}, speak(u) { spoken++; lastSpoken = u.text; }}, SpeechSynthesisUtterance: function (t) { this.text = t; },
  Audio: function (src) { audioMade.push(src); this.play = () => Promise.resolve(); this.pause = () => {}; this.addEventListener = () => {}; },
  setTimeout: () => 0};
ctx.window = ctx;
vm.createContext(ctx);
const code = fs.readFileSync(__dirname + "/www/manual.js", "utf8") + "\n"
  + fs.readFileSync(__dirname + "/www/storybook.js", "utf8").replace('if (typeof module !== "undefined")', "if (false)") + "\n"
  + fs.readFileSync(__dirname + "/www/fairytale.js", "utf8").replace('if (typeof module !== "undefined")', "if (false)") + "\n"
  + fs.readFileSync(__dirname + "/www/look.js", "utf8") + "\n"
  + fs.readFileSync(__dirname + "/www/minigames.js", "utf8").replace('if (typeof module !== "undefined")', "if (false)")
  + "\n" + fs.readFileSync(__dirname + "/www/game.js", "utf8")
  + "\nthis.__s = state; this.__G = MINI_GAMES; this.__play = playGame; this.__inputs = () => formInputs; this.__best = () => best; this.__signOut = signOut; this.__intro = intro; this.__settings = settings;";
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
const rootColor = () => ctx.__root;
const story = () => nodes["#story"].textContent;
function skipChapters() {
  for (let n = 0; n < 40 && ["chapter", "chapter_end", "tale"].includes(S().stage); n++)
    click(S().stage === "tale" ? (labels().some(l => l.includes("Skip the fairy tale")) ? "Skip the fairy tale" : "Go on to chapter")
      : S().stage === "chapter_end" ? "Continue the journey" : "Continue the story now");
}
(async () => {
try {
  // First start: the Thunder Ridge Heroes question about screen readers.
  check(nodes["#story"].textContent.includes("Do you use a screen reader") && buttons().length === 2, "first run question");
  check(spoken === 0, "spoke before the answer");
  await click("Yes, I use a screen reader");
  check(JSON.parse(store["gypsy-princess-rescue-settings"]).speak === false, "screen reader answer saved");
  check(nodes["#story"].textContent.startsWith("It is the year 1648"), "intro text");
  // The Thunder Ridge Heroes look: title, pictures and a color for each screen.
  check(nodes["#title"].textContent === "The Gypsy Princess Rescue" && nodes["#art"].textContent.includes("👑") && rootColor() === "#6a1b9a", "home look");
  check(focused === nodes["#story"], "story focus");
  click("Begin the adventure");
  check(S().stage === "level" && buttons().length === 3, "level asked first");
  click("Royal Princess");
  check(S().stage === "tale" && S().place === "tale_opening" && nodes["#status"].textContent.includes("Page 1 of 5"), "fairy tale opening");
  check(story().startsWith("Once upon a time") && !story().includes("{name}"), "fairy tale text");
  check(nodes["#title"].textContent === "The Tale of the Gypsy Princess" && rootColor() === "#5d4037", "fairy tale look");
  click("Next page of the fairy tale");
  check(nodes["#status"].textContent.includes("Page 2 of 5"), "fairy tale page 2");
  click("Previous page");
  check(nodes["#status"].textContent.includes("Page 1 of 5"), "fairy tale back");
  for (let i = 0; i < 4; i++) click("Next page of the fairy tale");
  click("Begin the adventure");
  check(S().taleOpeningDone && S().stage === "tale" && nodes["#status"].textContent.includes("before chapter 1"), "fairy tale chapter page");
  click("Hear the whole fairy tale so far");
  check(story().startsWith("Once upon a time") && story().split("\n\n").length === 6, "fairy tale so far");
  click("Back");
  click("Go on to chapter 1");
  check(S().talesHeard.includes("lantern"), "fairy tale page heard");
  check(S().level === 3 && S().stage === "chapter" && nodes["#status"].textContent.includes("Chapter 1 of 10: The Queen's Lantern"), "chapter 1");
  check(story().includes("Before the sun is up, Lantern Knight") && story().includes("Your tasks in this chapter"), "chapter 1 text");
  check(nodes["#title"].textContent === "Chapter 1: The Queen's Lantern" && nodes["#art"].textContent.includes("🏮") && rootColor() === "#4a148c", "chapter look");
  click("Play: Queen Sweetpea's Card Pairs");
  check(S().mini.pairs === 5, "royal princess pairs");
  check(nodes["#title"].textContent === "Queen Sweetpea's Card Pairs" && rootColor() === "#1565c0", "mini game look");
  for (let n = 1, r = 7; S().stage === "mini_game" && n < 5000; n++) {
    r = (r * 1103515245 + 12345) % 2147483648;
    buttons()[Math.floor(r / 65536) % S().mini.options().length].click();
  }
  check(S().chapterPlayed.includes("MemoryPairs"), "chapter game recorded");
  check(nodes["#title"].textContent.startsWith("Queen Sweetpea's Card Pairs: ") && nodes["#title"].textContent.includes("star"), "mini game result title");
  click("Back to the chapter");
  check(S().stage === "chapter" && story().includes("Played. Best:"), "back to chapter");
  click("Hear the story so far");
  check(story().includes("Your adventure has only just begun"), "story so far");
  click("Back");
  click("Continue the story now");
  check(S().stage === "chapter_end" && story().includes("Rise, Lantern Knight") && story().includes("Queen Sweetpea's silver lantern"), "chapter end");
  click("My treasure chest");
  check(story().includes("1. Queen Sweetpea's silver lantern, from The Queen's Lantern."), "treasure chest");
  click("Back");
  for (let g = 0; g < 4; g++) {
    skipChapters();
    check(!labels().some(l => l.includes("cottage")), `cottage early at ${g}`);
    click("Approach");
    if (g === 0) { click("Ask Lilac for a hint"); check(story().includes("Lilac hums softly and whispers a hint: Think of the days"), "hint"); }
    for (let q = 0; q < 4; q++) {
      click(S().answer ? "False" : "True");
      check(S().question === q, "wrong answer moved on");
      click(S().answer ? "True" : "False");
    }
    click("Continue along the path");
  }
  check(S().gate === 4 && S().steps === 16 && S().chapter === 8, "gates " + S().chapter);
  click("Reach Marigold's cottage");
  check(nodes["#status"].textContent.includes("The Vine Gate"), "vine gate chapter");
  skipChapters();
  check(nodes["#story"].textContent.startsWith("You reach the cottage. Tweety and Bugs help you loosen the vines"), "rescue text");
  click("Begin life after the rescue");
  check(nodes["#status"].textContent.includes("The Homecoming Ball"), "ball chapter");
  skipChapters();
  check(S().stage === "life" && S().chapter === 10, "all chapters");
  while (!labels().some(l => l.includes("Finish"))) { buttons()[0].click(); click("Choose the next chapter"); }
  click("Finish");
  check(nodes["#story"].textContent.startsWith("You have lived a full life in Bellflower. At 100"), "ending text");
  click("Hear the end of The Tale of the Gypsy Princess");
  check(nodes["#status"].textContent.includes("Page 1 of 4") && !story().includes("{name}"), "fairy tale ending");
  for (let i = 0; i < 3; i++) click("Next page of the fairy tale");
  check(story().includes("The end."), "fairy tale last page");
  click("Hear the storybook ending");
  check(story().includes("the story of Lantern Knight, the Lantern Knight") || story().includes("Lantern Knight"), "epilogue");
  click("Return to the ending");
  // Settings: music and sound stay off until asked, then are remembered.
  check(!audioMade.length, "sound played without being turned on");
  click("Settings: level");
  click("Music: off");
  check(ctx.__settings.music && nodes["#music-enabled"].checked && audioMade.some(a => a.includes("music/ending.ogg")), "music on");
  click("Music softer");
  check(ctx.__settings.musicVolume === 20, "music volume");
  click("Large text: off");
  check(bodyClasses.has("large"), "large text");
  click("High contrast colors: off");
  check(bodyClasses.has("contrast") && JSON.parse(store["gypsy-princess-rescue-settings"]).contrast, "contrast saved");
  docListeners.keydown({key: "F3", preventDefault() {}, target: nodes["#story"]});
  check(!ctx.__settings.music, "F3 music off");
  click("Back");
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
  // Read aloud on (F5): every screen reads the story, then each choice with its number.
  docListeners.keydown({key: "F5", preventDefault() {}, target: nodes["#story"]});
  check(ctx.__settings.speak === true && nodes["#voice-enabled"].checked, "F5 turns reading on");
  ctx.__intro();
  check(lastSpoken.includes("It is the year 1648") && lastSpoken.includes("1, ") && lastSpoken.includes("Scoreboard."), "reads story and choices: " + lastSpoken.slice(-120));
  await click("Settings");
  check(labels().some(l => l.includes("Read aloud (for players without a screen reader): on")), "read aloud setting");
  await click("Read aloud (for players");
  check(ctx.__settings.speak === false && JSON.parse(store["gypsy-princess-rescue-settings"]).speak === false, "read aloud off saved");
  spoken = 0;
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
  skipChapters();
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
  check(S().level === 3 && S().chapter === 2, "saved level and chapter not loaded");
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
  check(buttons().length === 29, "manual contents size");
  await click("Welcome and the story");
  for (let i = 0; i < 28; i++) { check(nodes["#story"].textContent.trim().length > 50, "short manual page"); await click("Next page"); }
  check(nodes["#status"].textContent.includes("page 1 of 28"), "manual paging");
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
