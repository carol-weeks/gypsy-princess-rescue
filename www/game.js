/* The Gypsy Princess Rescue: web, Windows and Android version.
   Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.
   Same story and the same twenty mini games as the desktop (GTK3) version. */
"use strict";

const STORY = {
 "gates": [
  [
   "Ashwing, the first dragon",
   "Dragon",
   [
    [
     "In the 1600s, people sometimes used candles to light their homes.",
     true
    ],
    [
     "A compass points toward the North Pole, not toward the sun at noon.",
     true
    ],
    [
     "A week has eight days.",
     false
    ],
    [
     "Water can put out an ordinary wood fire.",
     true
    ]
   ]
  ],
  [
   "Brindle, the ogre of the old bridge",
   "Ogre",
   [
    [
     "A map can help a traveler find a route through a maze.",
     true
    ],
    [
     "The moon makes its own light like the sun.",
     false
    ],
    [
     "A year has twelve months.",
     true
    ],
    [
     "A key is usually used to open a lock.",
     true
    ]
   ]
  ],
  [
   "Cinderclaw, the second dragon",
   "Dragon",
   [
    [
     "Tweety is a small yellow canary in the Looney Tunes stories.",
     true
    ],
    [
     "A dragonfly is a kind of bird.",
     false
    ],
    [
     "A triangle has three sides.",
     true
    ],
    [
     "Snow is usually warmer than a summer fire.",
     false
    ]
   ]
  ],
  [
   "Mossbeard, keeper of the dungeon gate",
   "Ogre",
   [
    [
     "A library is a place where books can be found.",
     true
    ],
    [
     "A unicorn is traditionally described as having one horn.",
     true
    ],
    [
     "The sun rises in the west.",
     false
    ],
    [
     "A castle moat is often filled with water.",
     true
    ]
   ]
  ]
 ],
 "intro": "It is the year 1648 in the enchanted realm of Bellflower. Queen Sweetpea and King Teddy Bear rule from a moonlit castle. Ogres have crossed the forest, dragons circle the hills, and the roads have become dangerous. Tweety Bird, the little canary, has carried a message from Marigold, an eighteen-year-old scholar held in a cottage behind a maze of vines and corn. Marigold asks for help escaping, and says she will choose her own future once she is free. The royal court promises the rescuing knight a chance to court her, if she wishes. Your journey runs through a dungeon, a castle archive, the forest maze, and four guardian gates. Answer four true or false questions at every dragon and ogre gate. Each correct answer brings you closer to the cottage. You can begin a whole life after the rescue.",
 "scenes": [
  "The castle scribe gives you a lantern, a compass, and a map. Tweety Bird perches on your shoulder and chirps the route: descend through the dungeon, cross the fern forest, then follow the maze to Marigold's cottage.",
  "You have entered the dungeon beneath Sweetpea's castle. Its old walls hold maps of the forest and a secret stair to the first guardian.",
  "Beyond the dungeon, you meet Bugs Bunny at the forest path. He points out three safe landmarks: a bell tower, a silver stream, and an old oak. The corn maze begins beyond the stream.",
  "You are deep in the maze. Daffy Duck has distracted the ogres while Tweety sings from the treetops. Ahead, dragons guard the last vine gate around Marigold's cottage.",
  "The last guardian steps aside. Marigold's cottage is just ahead."
 ],
 "rescue": "You reach the cottage. Tweety and Bugs help you loosen the vines while Daffy and the unicorns draw the dragons away. Marigold steps outside, carrying her books. She thanks you for listening to her message. Queen Sweetpea and King Teddy Bear welcome her back to the castle. They offer you a place at court and say that Marigold may accept or decline any courtship. Marigold says she would like time to travel and learn more about the realm before making any promises. You agree. The rescue is only the beginning of a long life together in Bellflower.",
 "life": [
  [
   "Travel the realm with Marigold and Tweety",
   "You and Marigold explore the realm as friends and companions. She studies its plants, and Tweety guides you through the woods."
  ],
  [
   "Build a home near the castle",
   "You build a welcoming home. Bugs Bunny visits with garden vegetables, and Daffy Duck tells a very long story at supper."
  ],
  [
   "Serve the realm as a knight and teacher",
   "You teach young knights to listen carefully and settle disputes peacefully. King Teddy Bear entrusts you with a post at the castle."
  ],
  [
   "Ask Marigold whether she wants to court you",
   "You ask Marigold privately and give her room to answer freely. She says she enjoys your friendship and would like to court you. You agree to take things at her pace."
  ]
 ]
};
const endingText = () => `You have lived a full life in Bellflower. At ${state.age}, you look back on ${state.journal.length} chapters. The realm remembers the day the cottage gates opened, and Marigold's books and gardens flourish for generations. Thank you for playing The Gypsy Princess Rescue. Press Start a new story to play again, or Read my journal to hear your life chapters.`;

const statusEl = document.querySelector("#status");
const story = document.querySelector("#story");
const choices = document.querySelector("#choices");
const soundToggle = document.querySelector("#sounds-enabled");
const voiceToggle = document.querySelector("#voice-enabled");
const volumeControl = document.querySelector("#volume");
const soundFiles = {
  forest: "../assets/audio/forest-ambience.ogg",
  footsteps: "../assets/audio/forest-footsteps.ogg",
  door: "../assets/audio/cottage-door.ogg",
  dragon: "../assets/audio/dragon-roar.ogg"
};
const soundPlayer = {
  enabled: false, volume: 0.35, ambience: null, effects: new Set(),
  stopAmbience() { if (this.ambience) { this.ambience.pause(); this.ambience.currentTime = 0; this.ambience = null; } },
  stopAll() { this.stopAmbience(); for (const audio of this.effects) audio.pause(); this.effects.clear(); },
  play(name, loop = false) {
    if (!this.enabled) return;
    const audio = new Audio(soundFiles[name]);
    audio.volume = this.volume;
    audio.loop = loop;
    if (loop) { this.stopAmbience(); this.ambience = audio; }
    else { this.effects.add(audio); audio.addEventListener("ended", () => this.effects.delete(audio), {once: true}); }
    audio.play().catch(() => {});
  }
};

/* The computer voice speaks only when asked, so it never talks over a screen reader. */
function say(text, force = false) {
  if (!force && !(voiceToggle && voiceToggle.checked)) return;
  if (window.AppNative && AppNative.speak) AppNative.speak(text, 1, true);
  else if ("speechSynthesis" in window) {
    speechSynthesis.cancel();
    speechSynthesis.speak(new SpeechSynthesisUtterance(text));
  }
}
function stopSpeaking() {
  if (window.AppNative && AppNative.stop) AppNative.stop();
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}

const state = {stage: "intro", place: "start", gate: 0, question: 0, steps: 0, age: 18, journal: [], rescued: false, finished: false,
  returnStage: "intro", mini: null, miniIndex: 0, player: null, passwordTries: 0};
let best = {};
let currentText = "";
let formInputs = [];
const totalStars = () => Object.values(best).reduce((a, b) => a + b, 0);
const starsText = n => !n ? "no stars yet" : `${n} star${n === 1 ? "" : "s"}`;

/* Show one scene. Focus moves to the story so a screen reader reads it at once;
   Tab then reaches the numbered choices. */
function screen(message, line, buttons, fields = []) {
  currentText = line;
  statusEl.textContent = message;
  story.textContent = line;
  choices.replaceChildren();
  formInputs = fields.map(([labelText, secret], i) => {
    const input = document.createElement("input");
    input.id = `form-field-${i}`;
    input.type = secret ? "password" : "text";
    input.autocomplete = secret ? "current-password" : "username";
    input.setAttribute("aria-describedby", "story");
    const label = document.createElement("label");
    label.htmlFor = input.id;
    label.textContent = labelText;
    input.addEventListener("keydown", event => {
      if (event.key === "Enter") { event.preventDefault(); const first = choices.querySelector("button"); if (first) first.click(); }
    });
    choices.append(label, input);
    return input;
  });
  buttons.forEach(([label, action], i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = i < 10 ? `${i + 1}. ${label}` : label;
    button.addEventListener("click", action);
    choices.append(button);
  });
  if (formInputs.length) formInputs[0].focus();
  else story.focus();
  if (typeof window.scrollTo === "function") window.scrollTo(0, 0);
  say(`${message} ${line}`);
  autosave();
}

soundToggle.addEventListener("change", () => {
  soundPlayer.enabled = soundToggle.checked;
  if (!soundPlayer.enabled) soundPlayer.stopAll();
  else if (state.stage === "route" && state.gate >= 1) soundPlayer.play("forest", true);
});
volumeControl.addEventListener("input", () => {
  soundPlayer.volume = Number(volumeControl.value) / 100;
  if (soundPlayer.ambience) soundPlayer.ambience.volume = soundPlayer.volume;
  for (const audio of soundPlayer.effects) audio.volume = soundPlayer.volume;
});

function intro() {
  state.stage = "intro";
  const who = state.player ? `Signed in as ${state.player}; your progress saves by itself.`
    : "Playing as a guest; progress is not saved. Choose Sign in and save progress to keep it.";
  const buttons = hasStory()
    ? [["Continue my story", continueStory], ["Start a new story (replaces the story in progress)", newStory]]
    : [["Begin the adventure", startRoute]];
  buttons.push(["Play the twenty mini games", openGames],
    [state.player ? `Player: ${state.player}. Save, switch player or sign out` : "Sign in and save progress", accountMenu],
    ["Scoreboard", () => scoreboard(intro)], ["Instruction manual", () => manualContents(intro)]);
  screen(`Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. F1 help, F2 back to the story, Escape stops the computer voice. ${who}`,
    STORY.intro, buttons);
}

function startRoute() { route(); }
function route() {
  state.stage = "route";
  state.place = "route";
  if (!soundPlayer.enabled || state.gate < 1) soundPlayer.stopAmbience();
  else { if (!soundPlayer.ambience) soundPlayer.play("forest", true); soundPlayer.play("footsteps"); }
  const buttons = [];
  if (state.gate < STORY.gates.length) buttons.push([`Approach ${STORY.gates[state.gate][0]}`, beginGate]);
  else buttons.push(["Reach Marigold's cottage", rescue]);
  buttons.push(["Play the mini games", openGames]);
  screen(`Guardians passed: ${state.gate} of 4. Correct answers: ${state.steps} of 16.`, STORY.scenes[Math.min(state.gate, 4)], buttons);
}

function beginGate() { state.question = 0; askGate(""); }
function askGate(before) {
  state.stage = "quiz";
  const [name, kind, qs] = STORY.gates[state.gate];
  const [statement, answer] = qs[state.question];
  if (state.question === 0 && !before) soundPlayer.play(kind === "Dragon" ? "dragon" : "footsteps");
  state.answer = answer;
  state.place = "quiz";
  screen(`Guardian ${state.gate + 1} of 4: ${name}, the ${kind.toLowerCase()}. Question ${state.question + 1} of 4.`,
    `${before}${name} blocks the path. True or false: ${statement}`,
    [["True", () => answerGate(true)], ["False", () => answerGate(false)], ["Take a break in the mini game hall", openGames]]);
}
function answerGate(answer) {
  if (answer !== state.answer) return askGate("That answer is not correct. The guardian waits patiently. Try this question again; you do not lose progress. ");
  state.steps++; state.question++;
  if (state.question < 4) return askGate("Correct. You move one step closer to the cottage. ");
  const name = STORY.gates[state.gate][0];
  state.gate++;
  state.stage = "gate_done";
  state.place = "route";
  screen(`Guardian passed. Guardians passed: ${state.gate} of 4.`, `Correct. ${name} bows and opens the path. You have moved one step closer to the cottage.`,
    [["Continue along the path", route]]);
}

function rescue() {
  state.stage = "rescue";
  state.place = "rescue";
  state.rescued = true;
  soundPlayer.stopAmbience();
  soundPlayer.play("door");
  screen("Cottage reached. Marigold is safe and free to choose what happens next.", STORY.rescue, [["Begin life after the rescue", life]]);
}
function life() {
  state.stage = "life";
  state.place = "life";
  const buttons = state.age >= 100 ? [["Finish this life's story", ending]]
    : STORY.life.map(([label, outcome]) => [label, () => lifeChoice(label, outcome)]);
  buttons.push(["Play the mini games", openGames]);
  screen(`Life story. You are ${state.age}. Chapters so far: ${state.journal.length}.`,
    `You are ${state.age} years old. Choose how you spend this season of life. Your journal records each chapter. Marigold makes her own choices alongside you.`, buttons);
}
function lifeChoice(label, outcome) {
  state.journal.push(`Age ${state.age}: ${label}. ${outcome}`);
  state.age = Math.min(100, state.age + 10);
  screen(`Life story. You are ${state.age}.`, `${outcome} Time passes. You are now ${state.age} years old.`, [["Choose the next chapter", life]]);
}
function ending() {
  state.stage = "ending";
  state.place = "ending";
  state.finished = true;
  screen(`The end of your life story. Age ${state.age}. Chapters recorded: ${state.journal.length}.`, endingText(),
    [["Read my journal", readJournal], ["Start a new story", reset], ["Play the mini games", openGames]]);
}
function readJournal() {
  screen("Your journal.", state.journal.join(" ") || "No chapters were recorded.", [["Return to the ending", ending]]);
}
function reset() {
  clearStory();
  intro();
}

/* ----- mini games ----- */
function openGames() {
  if (!state.stage.startsWith("mini")) state.returnStage = ["route", "quiz", "gate_done", "life", "ending"].includes(state.stage) ? state.stage : "intro";
  gameMenu();
}
function gameMenu() {
  state.stage = "mini_menu";
  state.mini = null;
  const buttons = MINI_GAMES.map((G, i) => [`${G.title}. ${G.kind}. Best: ${starsText(best[G.key] || 0)}.`, () => playGame(i)]);
  buttons.push(["Scoreboard", () => scoreboard(gameMenu)], ["Instruction manual", () => manualContents(gameMenu)], ["Return to the story", returnFromGames]);
  screen(`Mini game hall. Stars collected: ${totalStars()} of 60.`,
    "Welcome to the mini game hall. There are twenty different games: memory, numbers, words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your best result is saved when you are signed in. Choose a game. The scoreboard, the instruction manual and the way back to the story are at the end of the list.",
    buttons);
}
function returnFromGames() {
  const back = state.returnStage;
  if (back === "quiz") askGate("You return to the gate. ");
  else if (back === "route" || back === "gate_done") route();
  else if (back === "life") life();
  else if (back === "ending") ending();
  else intro();
}
function playGame(index) {
  state.stage = "mini_game";
  state.miniIndex = index;
  const G = MINI_GAMES[index];
  state.mini = new G(new Rng());
  miniTurn(`${G.title}. ${G.rules}`);
}
function miniTurn(before) {
  state.stage = "mini_game";
  const game = state.mini, G = game.constructor;
  const buttons = game.options().map((label, i) => [label, () => miniChoose(i)]);
  buttons.push(["Hear the rules again", () => miniTurn(G.rules)]);
  buttons.push(["Read the manual page for this game", manualForCurrentGame]);
  buttons.push(["Leave this game", gameMenu]);
  screen(`Mini game ${state.miniIndex + 1} of 20: ${G.title}.`, `${before}\n\n${game.prompt()}`, buttons);
}
function miniChoose(i) {
  const game = state.mini, G = game.constructor;
  const feedback = game.choose(i);
  if (!game.done) return miniTurn(feedback);
  const stars = game.stars();
  let record = "";
  if (stars > (best[G.key] || 0)) { best[G.key] = stars; record = " That is your new best!"; }
  const index = state.miniIndex, next = (index + 1) % MINI_GAMES.length;
  state.stage = "mini_result";
  screen(`${G.title} finished. You earned ${starsText(stars)}.`,
    `${feedback}\n\nYou earned ${starsText(stars)} out of 3.${record} Stars collected in the hall: ${totalStars()} of 60.`,
    [["Play this game again", () => playGame(index)], [`Next game: ${MINI_GAMES[next].title}`, () => playGame(next)],
     ["Choose another mini game", gameMenu], ["Scoreboard", () => scoreboard(gameMenu)], ["Return to the story", returnFromGames]]);
}

/* ----- players and saving (kept in this browser or phone only) ----- */
const PLAYERS_KEY = "gypsy-princess-rescue-players";
const MIN_PASSWORD = 4, MAX_NAME = 24;
function loadPlayers() {
  try {
    const data = JSON.parse(localStorage.getItem(PLAYERS_KEY) || "null");
    if (data && typeof data.players === "object") return data;
  } catch (e) { /* broken save: start fresh */ }
  return {version: 1, last: null, players: {}};
}
const playersData = loadPlayers();
function writePlayers() {
  try { localStorage.setItem(PLAYERS_KEY, JSON.stringify(playersData)); return true; } catch (e) { return false; }
}
const nowText = () => new Date().toISOString().slice(0, 19);
const playerNames = () => Object.keys(playersData.players).sort((a, b) => a.toLowerCase().localeCompare(b.toLowerCase()));
const findPlayer = name => playerNames().find(n => n.toLowerCase() === name.trim().toLowerCase()) || null;
const hasPassword = name => Boolean(playersData.players[name] && playersData.players[name].hash);

const hex = bytes => Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");
const canHash = () => Boolean(window.crypto && crypto.subtle && window.TextEncoder);
async function hashPassword(password, salt) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, ["deriveBits"]);
  const saltBytes = new Uint8Array(salt.match(/../g).map(h => parseInt(h, 16)));
  return hex(await crypto.subtle.deriveBits({name: "PBKDF2", hash: "SHA-256", salt: saltBytes, iterations: 200000}, key, 256));
}

function storyRank(p) {
  if (!p) return 0;
  let rank = p.gate || 0;
  if (p.rescued) rank += 1 + (p.journal || []).length / 100;
  if (p.finished) rank += 1;
  return rank;
}
function storySummary(p) {
  if (!p) return "has not started the story";
  if (p.finished) return "finished the whole story";
  if (p.rescued) return `rescued Marigold and is ${p.age || 18} years old`;
  return `passed ${p.gate || 0} of 4 guardians`;
}
const hasStory = () => state.place !== "start" || state.steps > 0;
function progress() {
  return {place: state.place, gate: state.gate, question: state.question, steps: state.steps, age: state.age,
    journal: state.journal.slice(), rescued: state.rescued, finished: state.finished};
}
function savePlayer() {
  const p = state.player && playersData.players[state.player];
  if (!p) return false;
  p.progress = progress();
  p.best = Object.fromEntries(Object.entries(best).filter(([, v]) => v > 0));
  p.updated = nowText();
  return writePlayers();
}
function autosave() { if (state.player) { savePlayer(); shareScores(); } }
function clearStory() {
  Object.assign(state, {place: "start", gate: 0, question: 0, steps: 0, age: 18, journal: [], rescued: false, finished: false});
}
function restore(saved) {
  clearStory();
  if (!saved) return;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, Number(v) || 0));
  Object.assign(state, {place: saved.place || "start", gate: clamp(saved.gate, 0, 4), question: clamp(saved.question, 0, 3),
    steps: Number(saved.steps) || 0, age: clamp(saved.age || 18, 18, 100), journal: (saved.journal || []).map(String),
    rescued: Boolean(saved.rescued), finished: Boolean(saved.finished)});
}
function continueStory() {
  if (state.place === "quiz" && state.gate < STORY.gates.length) askGate("Welcome back. ");
  else if (state.place === "rescue") rescue();
  else if (state.place === "life") life();
  else if (state.place === "ending") ending();
  else route();
}
function newStory() { clearStory(); startRoute(); }

/* ----- sign in ----- */
function accountMenu() {
  state.stage = "account";
  if (state.player) {
    const buttons = [["Save my progress now", saveNow]];
    if (hasStory()) buttons.push(["Continue my story", continueStory]);
    buttons.push(["Start a new story (keeps your mini game stars)", newStory],
      [`Share my scores on the worldwide scoreboard: ${sharing()[0] ? "on" : "off"}`, sharingScreen],
      ["Switch to another player", () => signOut(accountMenu)],
      ["Sign out", () => signOut(intro)], ["Back to the opening screen", intro]);
    return screen(`Signed in as ${state.player}.`,
      `You are signed in as ${state.player}. The game saves by itself after every step of the story and after every mini game. Where you are in the story: ${storySummary(progress())}. Mini game stars: ${totalStars()} of 60.`,
      buttons);
  }
  const names = playerNames();
  const buttons = names.map(name => [`Sign in as ${name}${hasPassword(name) ? " (password)" : ""}`, () => choosePlayer(name)]);
  buttons.push(["Create a new player", () => newPlayerForm()], ["Back to the opening screen", intro]);
  let text = "Sign in to save your story and mini game stars and to appear on the scoreboard. Saves stay on this device. ";
  text += names.length ? `There ${names.length === 1 ? "is one player" : `are ${names.length} players`} here. Choose your name, or create a new player.`
    : "Nobody has signed in here yet. Choose Create a new player.";
  screen("Sign in and save progress.", text, buttons);
}
function choosePlayer(name, error = "") {
  if (!hasPassword(name)) return finishSignIn(name, false);
  state.stage = "account";
  screen(`Sign in as ${name}.`, `${error}Type the password for ${name}, then press Enter or choose Sign in.`,
    [["Sign in", () => checkPassword(name)], ["Back", accountMenu]], [["Password", true]]);
}
async function checkPassword(name) {
  const p = playersData.players[name];
  let ok = false;
  if (canHash()) ok = (await hashPassword(formInputs[0].value, p.salt)) === p.hash;
  if (ok) { state.passwordTries = 0; return finishSignIn(name, false); }
  if (!canHash()) return choosePlayer(name, "Passwords cannot be checked in this browser. ");
  state.passwordTries++;
  if (state.passwordTries >= 5) {
    state.passwordTries = 0;
    accountMenu();
    statusEl.textContent = "That password was wrong five times. Please ask the player to sign in.";
    return;
  }
  choosePlayer(name, "That password is not right. Please try again. ");
}
function newPlayerForm(error = "", name = "") {
  state.stage = "account";
  screen("Create a new player.",
    `${error}Type your name. A password is optional: leave both password boxes empty for none, or use at least ${MIN_PASSWORD} characters. Then choose Create player.`,
    [["Create player", createPlayer], ["Back", accountMenu]], [["Your name", false], ["Password (optional)", true], ["Password again", true]]);
  formInputs[0].value = name;
}
function validateNew(name, password, again) {
  name = name.trim();
  if (!name) return "Please type a name.";
  if (name.length > MAX_NAME) return `A name can have at most ${MAX_NAME} characters.`;
  if (findPlayer(name)) return `There is already a player called ${findPlayer(name)}. Choose that name in the list, or pick another name.`;
  if (password || again) {
    if (!canHash()) return "Passwords cannot be used in this browser. Leave both password boxes empty.";
    if (password.length < MIN_PASSWORD) return `A password needs at least ${MIN_PASSWORD} characters, or leave both password boxes empty.`;
    if (password !== again) return "The two passwords are not the same. Please type them again.";
  }
  return null;
}
async function createPlayer() {
  const [name, password, again] = formInputs.map(i => i.value);
  const error = validateNew(name, password, again);
  if (error) return newPlayerForm(error + " ", name);
  const clean = name.trim();
  const player = {created: nowText(), updated: nowText(), progress: null, best: {}};
  if (password) {
    player.salt = hex(crypto.getRandomValues(new Uint8Array(16)));
    player.hash = await hashPassword(password, player.salt);
  }
  playersData.players[clean] = player;
  writePlayers();
  finishSignIn(clean, true);
}
function finishSignIn(name, isNew) {
  const p = playersData.players[name];
  state.player = name;
  playersData.last = name;
  let kept = "";
  if (p.progress && (p.progress.place !== "start" || p.progress.steps)) { restore(p.progress); kept = "Your saved story is loaded."; }
  else if (hasStory()) kept = "The story you were playing will now be saved for you.";
  // Stars earned as a guest carry over only into a brand-new player.
  if (!isNew) best = {};
  for (const [key, stars] of Object.entries(p.best || {})) best[key] = Math.max(stars, best[key] || 0);
  writePlayers();
  const buttons = hasStory()
    ? [["Continue my story", continueStory], ["Start a new story (keeps your mini game stars)", newStory]]
    : [["Begin the adventure", startRoute]];
  buttons.push(["Play the twenty mini games", openGames], ["Scoreboard", () => scoreboard(intro)], ["Back to the opening screen", intro]);
  screen(`Signed in as ${name}.`,
    `${isNew ? `Welcome, ${name}! Your player is ready.` : `Welcome back, ${name}!`} ${kept} Where you are in the story: ${storySummary(progress())}. Mini game stars: ${totalStars()} of 60. From now on the game saves by itself.`,
    buttons);
}
function saveNow() {
  const ok = savePlayer();
  accountMenu();
  statusEl.textContent = ok ? "Saved." : "Sorry, the game could not save on this device.";
}
function signOut(then) {
  savePlayer();
  state.player = null;
  best = {};
  clearStory();
  (then || intro)();
}

/* ----- scoreboard ----- */
let boardBack = intro;
function overallRows() {
  return Object.entries(playersData.players).map(([name, p]) => {
    const total = Object.values(p.best || {}).reduce((a, b) => a + b, 0);
    return [name, total, storyRank(p.progress), storySummary(p.progress)];
  }).sort((a, b) => b[1] - a[1] || b[2] - a[2] || a[0].toLowerCase().localeCompare(b[0].toLowerCase()));
}
function gameRows(key) {
  return Object.entries(playersData.players).map(([name, p]) => [name, (p.best || {})[key] || 0])
    .filter(r => r[1] > 0).sort((a, b) => b[1] - a[1] || a[0].toLowerCase().localeCompare(b[0].toLowerCase()));
}
function scoreboard(back) {
  state.stage = "scoreboard";
  boardBack = back;
  const rows = overallRows();
  let text = rows.length
    ? "Top players overall, by mini game stars and then by how far they got in the story.\n" +
      rows.slice(0, 10).map(([name, total, , summary], i) => `${i + 1}. ${name}: ${starsText(total)} of 60, ${summary}.`).join("\n")
    : "Nobody is on the scoreboard yet. Sign in and play to get on it.";
  if (!state.player) text += "\n\nYou are playing as a guest, so your scores are not on the board.";
  const buttons = [["Worldwide scoreboard", worldBoard]].concat(MINI_GAMES.map((G, i) => [`Scoreboard for ${G.title}`, () => gameBoard(i)]));
  buttons.push(["Back", back]);
  screen(`Scoreboard. ${rows.length} player${rows.length === 1 ? "" : "s"} on this device.`, text, buttons);
}
function gameBoard(index) {
  const G = MINI_GAMES[index], rows = gameRows(G.key), next = (index + 1) % MINI_GAMES.length;
  const text = rows.length ? `Best players in ${G.title}.\n` + rows.slice(0, 10).map(([name, stars], i) => `${i + 1}. ${name}: ${starsText(stars)}.`).join("\n")
    : `Nobody has earned a star in ${G.title} yet.`;
  screen(`Scoreboard for ${G.title}.`, text,
    [[`Next: ${MINI_GAMES[next].title}`, () => gameBoard(next)], [`Play ${G.title}`, () => playFromBoard(index)],
     ["Back to the scoreboard", () => scoreboard(boardBack)]]);
}
function playFromBoard(index) {
  if (!state.stage.startsWith("mini")) state.returnStage = state.place !== "start" ? state.place : "intro";
  playGame(index);
}

/* ----- worldwide scoreboard (only for players who turn sharing on) ----- */
let lastUpload = "";
let worldData = null;
function onlineUrl() {
  const url = (typeof ONLINE_SCOREBOARD_URL === "string" ? ONLINE_SCOREBOARD_URL : "").trim().replace(/\/+$/, "");
  return /^(https:\/\/|http:\/\/(127\.0\.0\.1|localhost)[:/])/.test(url + "/") ? url : "";
}
async function onlineRequest(path, data) {
  const options = data === undefined ? {} : {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)};
  try {
    const controller = typeof AbortController === "function" ? new AbortController() : null;
    if (controller) { options.signal = controller.signal; setTimeout(() => controller.abort(), 8000); }
    const response = await fetch(onlineUrl() + path, options);
    const body = await response.json().catch(() => ({}));
    if (!response.ok) return [null, body.error || `Server error ${response.status}.`];
    return [body, null];
  } catch (e) {
    return [null, "The worldwide scoreboard could not be reached. Check the internet connection."];
  }
}
const sharing = () => { const p = state.player && playersData.players[state.player]; return p ? [Boolean(p.share), p.online_id || null] : [false, null]; };
function shareScores() {
  const [on, id] = sharing();
  if (!onlineUrl() || !on || !id) return;
  const p = progress();
  const payload = {id, name: state.player, best: Object.fromEntries(Object.entries(best).filter(([, v]) => v > 0)),
    rank: storyRank(p), story: storySummary(p)};
  const text = JSON.stringify(payload);
  if (text === lastUpload) return;
  lastUpload = text;
  onlineRequest("/api/scores", payload);
}
function sharingScreen() {
  state.stage = "account";
  const [on] = sharing();
  if (on) {
    return screen("Worldwide sharing is on.",
      `Your name, ${state.player}, your mini game stars and how far you got in the story are shared on the worldwide scoreboard. Turning sharing off also removes you from that board.`,
      [["Turn sharing off and remove me", stopSharing], ["Keep sharing on", accountMenu]]);
  }
  screen("Share your scores worldwide?",
    `The worldwide scoreboard shows players from every computer and phone. If you turn sharing on, your player name, ${state.player}, your mini game stars and how far you got in the story are sent over the internet and anyone can see them. Nothing else is sent: no password and no other details. Use a nickname if you would rather not show your real name. You can turn it off at any time.`,
    [["Yes, share my name and stars", startSharing], ["No, keep my scores on this device", accountMenu]]);
}
function startSharing() {
  const p = playersData.players[state.player];
  p.share = true;
  if (!p.online_id) p.online_id = hex(crypto.getRandomValues(new Uint8Array(16)));
  writePlayers();
  lastUpload = "";
  accountMenu();
  statusEl.textContent = onlineUrl() ? "Sharing is on." : "Sharing is on. The worldwide scoreboard is not set up yet; your scores will be sent once it is.";
}
function stopSharing() {
  const p = playersData.players[state.player];
  p.share = false;
  writePlayers();
  if (onlineUrl() && p.online_id) onlineRequest("/api/scores/delete", {id: p.online_id});
  lastUpload = "";
  accountMenu();
  statusEl.textContent = "Sharing is off, and you are being removed from the worldwide scoreboard.";
}
async function worldBoard() {
  const back = () => scoreboard(boardBack);
  if (!onlineUrl()) {
    return screen("Worldwide scoreboard.", "The worldwide scoreboard is not set up yet. Until it is, the scoreboard shows players on this device.",
      [["Back to the scoreboard", back]]);
  }
  state.stage = "world_loading";
  screen("Worldwide scoreboard.", "Loading the worldwide scoreboard. Please wait.", [["Back to the scoreboard", back]]);
  const [data, error] = await onlineRequest("/api/scores");
  if (state.stage !== "world_loading") return;
  if (error) return screen("Worldwide scoreboard.", error, [["Try again", worldBoard], ["Back to the scoreboard", back]]);
  worldData = data;
  worldOverall();
}
function worldOverall() {
  state.stage = "world";
  const rows = worldData.overall || [];
  let text = rows.length ? "Top players worldwide.\n" + rows.map((r, i) => `${i + 1}. ${r.name}: ${starsText(r.stars)} of 60, ${r.story}.`).join("\n")
    : "Nobody has shared scores yet. Sign in and turn on sharing to be the first.";
  if (!sharing()[0]) text += "\n\nYour scores are not shared. To share them, sign in and choose Share my scores.";
  const buttons = MINI_GAMES.map((G, i) => [`Worldwide: ${G.title}`, () => worldGame(i)]);
  buttons.push(["Back to the scoreboard", () => scoreboard(boardBack)]);
  screen(`Worldwide scoreboard. ${worldData.players || 0} players.`, text, buttons);
}
function worldGame(index) {
  const G = MINI_GAMES[index], rows = (worldData.games || {})[G.key] || [], next = (index + 1) % MINI_GAMES.length;
  screen(`Worldwide scoreboard for ${G.title}.`,
    rows.length ? `Best players worldwide in ${G.title}.\n` + rows.map((r, i) => `${i + 1}. ${r.name}: ${starsText(r.stars)}.`).join("\n")
      : `Nobody worldwide has a star in ${G.title} yet.`,
    [[`Next: ${MINI_GAMES[next].title}`, () => worldGame(next)], ["Back to the worldwide scoreboard", worldOverall]]);
}

/* ----- instruction manual ----- */
let manualBack = intro;
function manualPages() {
  const pages = MANUAL.chapters.map(c => [c.title, c.text]);
  MINI_GAMES.forEach((G, i) => {
    const g = MANUAL.games[G.key];
    pages.push([`Mini game ${i + 1}: ${G.title}`, `${G.title}. ${G.kind}.\n\nHow to play: ${g.how}\n\nStars: ${g.stars}\n\nTip: ${g.tip}`]);
  });
  return pages;
}
function manualContents(back) {
  state.stage = "manual";
  manualBack = back;
  const pages = manualPages();
  const buttons = pages.map(([title], i) => [title, () => manualPage(i)]);
  buttons.push(["Close the manual", back]);
  screen("Instruction manual: contents.",
    `The manual has ${pages.length} pages: five about the game, then one for each of the twenty mini games. Choose a page. On every page you can go to the next or previous page, back to these contents, or close the manual.`,
    buttons);
}
function manualPage(index) {
  state.stage = "manual";
  const pages = manualPages(), n = pages.length, [title, text] = pages[index];
  screen(`Instruction manual, page ${index + 1} of ${n}: ${title}.`, text,
    [["Next page", () => manualPage((index + 1) % n)], ["Previous page", () => manualPage((index + n - 1) % n)],
     ["Manual contents", () => manualContents(manualBack)], ["Close the manual", () => manualBack()]]);
}
function manualForCurrentGame() {
  manualBack = () => miniTurn("Back to the game.");
  manualPage(MANUAL.chapters.length + state.miniIndex);
}

/* ----- keyboard ----- */
document.querySelector("#read-aloud").addEventListener("click", () => say(`${statusEl.textContent}. ${story.textContent}`, true));
document.querySelector("#stop-speaking").addEventListener("click", stopSpeaking);
document.addEventListener("keydown", event => {
  if (event.key === "F1") {
    event.preventDefault();
    const help = "Keyboard help. Tab and Shift Tab move between the story and the choices. Enter or Space chooses. Number keys 1 to 9 and 0 pick choices 1 to 10. F2 moves back to the story. Escape stops the computer voice.";
    statusEl.textContent = help;
    story.textContent = `${help}\n\n${currentText}`;
    story.focus();
    say(help);
    return;
  }
  if (event.key === "F2") { event.preventDefault(); story.textContent = currentText; story.focus(); return; }
  if (event.key === "Escape") { stopSpeaking(); return; }
  if (event.ctrlKey || event.altKey || event.metaKey) return;
  const target = event.target;
  if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) return;
  if (/^[0-9]$/.test(event.key)) {
    const n = Number(event.key) || 10;
    const button = choices.children[n - 1];
    if (button) { event.preventDefault(); button.click(); }
  }
});
intro();
