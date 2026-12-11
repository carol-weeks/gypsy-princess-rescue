/* Tests the web version's worldwide scoreboard against a private server on this computer.
   Run: node test_web_online.js */
"use strict";
const fs = require("fs"), vm = require("vm"), {spawn} = require("child_process"), os = require("os"), path = require("path");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "gpr-online-"));
const server = spawn("python3", ["-c", `
import sys; sys.path.insert(0, ${JSON.stringify(path.join(__dirname, "server"))})
import scoreboard_server
s = scoreboard_server.make_server("127.0.0.1", 0, ${JSON.stringify(path.join(dir, "s.sqlite"))})
print(s.server_address[1], flush=True)
s.serve_forever()`]);
const errors = [];
const check = (c, m) => { if (!c) errors.push(m); };
const finish = () => { server.kill(); fs.rmSync(dir, {recursive: true, force: true}); console.log(errors.length ? "ERRORS: " + errors.join("\n") : "web online test passed"); process.exit(errors.length ? 1 : 0); };
const wait = ms => new Promise(r => setTimeout(r, ms));

server.stdout.once("data", async chunk => {
  const port = Number(String(chunk).trim());
  const base = `http://127.0.0.1:${port}`;
  try {
    function el(tag = "div") {
      return {tagName: tag.toUpperCase(), textContent: "", children: [], listeners: {}, checked: false, value: "", attrs: {},
        setAttribute(k, v) { this.attrs[k] = v; }, addEventListener(t, f) { (this.listeners[t] = this.listeners[t] || []).push(f); },
        append(...c) { this.children.push(...c); }, replaceChildren() { this.children = []; },
        querySelector(q) { return this.children.find(c => c.tagName === q.toUpperCase()) || null; },
        focus() {}, click() { return Promise.all((this.listeners.click || []).map(f => f())); }};
    }
    const nodes = {"#status": el("p"), "#story": el("p"), "#choices": el("nav"), "#sounds-enabled": el("input"),
      "#voice-enabled": el("input"), "#volume": el("input"), "#read-aloud": el("button"), "#stop-speaking": el("button")};
    const store = {};
    const ctx = {console, Math, JSON, Set, Object, Array, String, Number, Date, Promise, Uint8Array, parseInt, setTimeout,
      fetch, AbortController, crypto: globalThis.crypto, TextEncoder,
      document: {querySelector: q => nodes[q], createElement: t => el(t), addEventListener() {}},
      localStorage: {getItem: k => store[k] ?? null, setItem: (k, v) => { store[k] = String(v); }},
      speechSynthesis: {cancel() {}, speak() {}}, SpeechSynthesisUtterance: function () {}, Audio: function () {}};
    ctx.window = ctx;
    vm.createContext(ctx);
    const read = f => fs.readFileSync(path.join(__dirname, "www", f), "utf8");
    const online = read("online.js");
    check(/ONLINE_SCOREBOARD_URL = "";/.test(online), "the shipped address should stay empty until a server is chosen");
    vm.runInContext(online.replace('ONLINE_SCOREBOARD_URL = ""', `ONLINE_SCOREBOARD_URL = "${base}"`) + "\n" + read("manual.js") + "\n" +
      read("minigames.js").replace('if (typeof module !== "undefined")', "if (false)") + "\n" + read("game.js") +
      "\nthis.__s = state; this.__inputs = () => formInputs; this.__play = playGame; this.__intro = intro;", ctx);
    const S = () => ctx.__s;
    const buttons = () => nodes["#choices"].children.filter(c => c.tagName === "BUTTON");
    const click = text => { const b = buttons().find(b => b.textContent.includes(text)); if (!b) throw new Error(`no ${text} in ${buttons().map(b => b.textContent)}`); return b.click(); };
    const scores = async () => (await (await fetch(base + "/api/scores")).json());

    await click("Sign in and save progress");
    await click("Create a new player");
    ctx.__inputs()[0].value = "Cara";
    await click("Create player");
    ctx.__play(5);
    while (S().stage === "mini_game") await click(`Take ${S().mini.gems % 4 || 1} gem`);
    await wait(300);
    check((await scores()).players === 0, "shared before the player agreed");
    ctx.__intro();
    await click("Player: Cara");
    await click("Share my scores on the worldwide scoreboard: off");
    await click("Yes, share my name and stars");
    await wait(500);
    const board = await scores();
    check(board.players === 1 && board.overall[0].name === "Cara" && board.games.DragonGems[0].stars === 3, "upload " + JSON.stringify(board));
    ctx.__intro();
    await click("Scoreboard");
    await click("Worldwide scoreboard");
    check(nodes["#story"].textContent.includes("1. Cara: 3 stars of 60"), "world board text: " + nodes["#story"].textContent);
    await click("Worldwide: The Dragon's Gems");
    check(nodes["#story"].textContent.includes("1. Cara: 3 stars."), "world game board");
    ctx.__intro();
    await click("Player: Cara");
    await click("Share my scores on the worldwide scoreboard: on");
    await click("Turn sharing off and remove me");
    await wait(500);
    check((await scores()).players === 0, "not removed after turning sharing off");
  } catch (e) { errors.push(String(e.stack || e)); }
  finish();
});
setTimeout(() => { errors.push("timed out"); finish(); }, 30000);
