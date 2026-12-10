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

const state = {stage: "intro", gate: 0, question: 0, steps: 0, age: 18, journal: [], returnStage: "intro", mini: null, miniIndex: 0};
let currentText = "";

function loadBest() {
  try { return JSON.parse(localStorage.getItem("gypsy-princess-rescue-best") || "{}") || {}; } catch (e) { return {}; }
}
const best = loadBest();
function saveBest() { try { localStorage.setItem("gypsy-princess-rescue-best", JSON.stringify(best)); } catch (e) { /* private mode */ } }
const totalStars = () => Object.values(best).reduce((a, b) => a + b, 0);
const starsText = n => !n ? "no stars yet" : `${n} star${n === 1 ? "" : "s"}`;

/* Show one scene. Focus moves to the story so a screen reader reads it at once;
   Tab then reaches the numbered choices. */
function screen(message, line, buttons) {
  currentText = line;
  statusEl.textContent = message;
  story.textContent = line;
  choices.replaceChildren();
  buttons.forEach(([label, action], i) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = i < 10 ? `${i + 1}. ${label}` : label;
    button.addEventListener("click", action);
    choices.append(button);
  });
  story.focus();
  if (typeof window.scrollTo === "function") window.scrollTo(0, 0);
  say(`${message} ${line}`);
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
  screen("Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. F1 help, F2 back to the story, Escape stops the computer voice.",
    STORY.intro, [["Begin the adventure", startRoute], ["Play the twenty mini games", openGames]]);
}

function startRoute() { route(); }
function route() {
  state.stage = "route";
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
  screen(`Guardian passed. Guardians passed: ${state.gate} of 4.`, `Correct. ${name} bows and opens the path. You have moved one step closer to the cottage.`,
    [["Continue along the path", route]]);
}

function rescue() {
  state.stage = "rescue";
  soundPlayer.stopAmbience();
  soundPlayer.play("door");
  screen("Cottage reached. Marigold is safe and free to choose what happens next.", STORY.rescue, [["Begin life after the rescue", life]]);
}
function life() {
  state.stage = "life";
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
  screen(`The end of your life story. Age ${state.age}. Chapters recorded: ${state.journal.length}.`, endingText(),
    [["Read my journal", readJournal], ["Start a new story", reset], ["Play the mini games", openGames]]);
}
function readJournal() {
  screen("Your journal.", state.journal.join(" ") || "No chapters were recorded.", [["Return to the ending", ending]]);
}
function reset() {
  Object.assign(state, {stage: "intro", gate: 0, question: 0, steps: 0, age: 18, journal: [], returnStage: "intro", mini: null});
  intro();
}

/* ----- mini games ----- */
function openGames() {
  if (!state.stage.startsWith("mini")) state.returnStage = state.stage;
  gameMenu();
}
function gameMenu() {
  state.stage = "mini_menu";
  state.mini = null;
  const buttons = MINI_GAMES.map((G, i) => [`${G.title}. ${G.kind}. Best: ${starsText(best[G.key] || 0)}.`, () => playGame(i)]);
  buttons.push(["Return to the story", returnFromGames]);
  screen(`Mini game hall. Stars collected: ${totalStars()} of 60.`,
    "Welcome to the mini game hall. There are twenty different games: memory, numbers, words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your best result is saved. Choose a game. The last choice returns to the story.",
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
  const game = state.mini, G = game.constructor;
  const buttons = game.options().map((label, i) => [label, () => miniChoose(i)]);
  buttons.push(["Hear the rules again", () => miniTurn(G.rules)]);
  buttons.push(["Leave this game", gameMenu]);
  screen(`Mini game ${state.miniIndex + 1} of 20: ${G.title}.`, `${before}\n\n${game.prompt()}`, buttons);
}
function miniChoose(i) {
  const game = state.mini, G = game.constructor;
  const feedback = game.choose(i);
  if (!game.done) return miniTurn(feedback);
  const stars = game.stars();
  let record = "";
  if (stars > (best[G.key] || 0)) { best[G.key] = stars; saveBest(); record = " That is your new best!"; }
  const index = state.miniIndex, next = (index + 1) % MINI_GAMES.length;
  state.stage = "mini_result";
  screen(`${G.title} finished. You earned ${starsText(stars)}.`,
    `${feedback}\n\nYou earned ${starsText(stars)} out of 3.${record} Stars collected in the hall: ${totalStars()} of 60.`,
    [["Play this game again", () => playGame(index)], [`Next game: ${MINI_GAMES[next].title}`, () => playGame(next)],
     ["Choose another mini game", gameMenu], ["Return to the story", returnFromGames]]);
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
