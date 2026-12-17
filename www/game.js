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
const titleEl = document.querySelector("#title");
const artEl = document.querySelector("#art");
const story = document.querySelector("#story");
const choices = document.querySelector("#choices");
const soundToggle = document.querySelector("#sounds-enabled");
const voiceToggle = document.querySelector("#voice-enabled");
const volumeControl = document.querySelector("#volume");
const musicToggle = document.querySelector("#music-enabled");
const musicVolumeControl = document.querySelector("#music-volume");
const soundFiles = {
  forest: "../assets/audio/forest-ambience.ogg",
  footsteps: "../assets/audio/forest-footsteps.ogg",
  door: "../assets/audio/cottage-door.ogg",
  dragon: "../assets/audio/dragon-roar.ogg"
};
for (const cue of ["correct", "again", "page", "stars", "fanfare", "sparkle", "hint", "hum"]) soundFiles[cue] = `../assets/audio/cues/${cue}.ogg`;
const CHAPTERS = STORYBOOK.chapters;
const LEVELS = STORYBOOK.levels;
const soundPlayer = {
  enabled: false, volume: 0.35, ambience: null, effects: new Set(),
  musicEnabled: false, musicVolume: 0.3, music: null, song: null,
  stopAmbience() { if (this.ambience) { this.ambience.pause(); this.ambience.currentTime = 0; this.ambience = null; } },
  stopAll() { this.stopAmbience(); for (const audio of this.effects) audio.pause(); this.effects.clear(); },
  stopMusic() { if (this.music) { this.music.pause(); this.music = null; } },
  playMusic(name) {
    this.song = name;
    if (!this.musicEnabled || !name) return this.stopMusic();
    if (this.music && this.music.song === name) {
      // The browser may have blocked the first try until the player pressed something.
      if (this.music.paused && !document.hidden) { const again = this.music.play(); if (again && again.catch) again.catch(() => {}); }
      return;
    }
    this.stopMusic();
    const audio = new Audio(`../assets/audio/music/${name}.ogg`);
    audio.song = name; audio.loop = true; audio.volume = this.musicVolume;
    this.music = audio;
    const started = audio.play();
    if (started && started.catch) started.catch(() => {});
  },
  play(name, loop = false) {
    if (!this.enabled || !soundFiles[name]) return;
    const audio = new Audio(soundFiles[name]);
    audio.volume = this.volume;
    audio.loop = loop;
    if (loop) { this.stopAmbience(); this.ambience = audio; }
    else { this.effects.add(audio); audio.addEventListener("ended", () => this.effects.delete(audio), {once: true}); }
    const started = audio.play();
    if (started && started.catch) started.catch(() => {});
  }
};

/* Music, sound, text size and colors are remembered on this device. */
const SETTINGS_KEY = "gypsy-princess-rescue-settings";
const SETTINGS_DEFAULTS = {music: false, musicVolume: 30, sounds: false, soundVolume: 35, large: false, contrast: false, speak: false};
const settings = Object.assign({}, SETTINGS_DEFAULTS);
/* Like Thunder Ridge Heroes: the first time the game starts, it asks whether you use a screen reader.
   "No" turns on reading aloud, so the game reads every story and every choice by itself. */
let firstRun = true;
try {
  const saved = JSON.parse(localStorage.getItem(SETTINGS_KEY) || "{}");
  firstRun = typeof saved.speak !== "boolean";
  for (const key of Object.keys(SETTINGS_DEFAULTS)) if (typeof saved[key] === typeof SETTINGS_DEFAULTS[key]) settings[key] = saved[key];
} catch (e) { /* broken settings: use the defaults */ }
function saveSettings() { try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)); } catch (e) { /* storage blocked */ } }
function applySettings() {
  if (voiceToggle) voiceToggle.checked = settings.speak;
  soundToggle.checked = settings.sounds; soundPlayer.enabled = settings.sounds;
  musicToggle.checked = settings.music; soundPlayer.musicEnabled = settings.music;
  volumeControl.value = String(settings.soundVolume); soundPlayer.volume = settings.soundVolume / 100;
  musicVolumeControl.value = String(settings.musicVolume); soundPlayer.musicVolume = settings.musicVolume / 100;
  if (soundPlayer.music) soundPlayer.music.volume = soundPlayer.musicVolume;
  if (document.body && document.body.classList) {
    document.body.classList.toggle("large", settings.large);
    document.body.classList.toggle("contrast", settings.contrast);
  }
}
const cue = name => soundPlayer.play(name);
const music = name => soundPlayer.playMusic(name);

/* The computer voice reads aloud only when Read aloud is on (F5), so it never talks over a screen reader. */
function say(text, force = false) {
  if (!force && !settings.speak) return;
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
  chapter: 0, chapterPlayed: [], level: null, taleOpeningDone: false, talesHeard: [], talePage: 0, returnStage: "intro", mini: null, miniIndex: 0, player: null, passwordTries: 0};
const levelName = () => LEVELS[state.level || 2].name;
const fill = text => text.split("{name}").join(state.player || STORYBOOK.guest_name);
const gameIndex = key => MINI_GAMES.findIndex(G => G.key === key);
let best = {};
let currentText = "";
let formInputs = [];
const totalStars = () => Object.values(best).reduce((a, b) => a + b, 0);
const starsText = n => !n ? "no stars yet" : `${n} star${n === 1 ? "" : "s"}`;

/* Show one scene. Focus moves to the story so a screen reader reads it at once;
   Tab then reaches the numbered choices. */
/* The Thunder Ridge Heroes look: a title, pictures and a background color for the screen (www/look.js). */
function currentLook() {
  const base = LOOK.stages[state.stage] || LOOK.home;
  if (LOOK.chapter_stages.includes(state.stage)) {
    const ch = CHAPTERS[Math.max(0, Math.min(CHAPTERS.length - 1, state.stage === "chapter_end" ? state.chapter - 1 : state.chapter))];
    const look = LOOK.chapters[ch.id] || {};
    return {title: `Chapter ${CHAPTERS.indexOf(ch) + 1}: ${ch.title}`, art: look.art || base.art, color: look.color || base.color};
  }
  if (state.stage === "mini_game" && state.mini) return Object.assign({}, base, {title: state.mini.constructor.title});
  if (state.stage === "mini_result" && state.mini) {
    const stars = state.mini.stars ? state.mini.stars() : 0;
    return Object.assign({}, base, {title: `${state.mini.constructor.title}: ${starsText(stars)}`, art: "⭐".repeat(stars) || "🌼"});
  }
  return base;
}
function applyLook() {
  const look = currentLook();
  if (titleEl) titleEl.textContent = look.title;
  if (artEl) artEl.textContent = look.art;
  document.title = look.title === LOOK.home.title ? look.title : `${look.title} - ${LOOK.home.title}`;
  if (document.documentElement && document.documentElement.style) document.documentElement.style.setProperty("--bg", look.color);
}

function screen(message, line, buttons, fields = []) {
  currentText = line;
  applyLook();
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
  // Read aloud, like Thunder Ridge Heroes: the story, then every choice with its number.
  say(`${message} ${line} ` + buttons.map(([label], i) => `${i + 1}, ${label}.`).join(" "));
  autosave();
}

function setSounds(on) {
  settings.sounds = on; soundToggle.checked = on; soundPlayer.enabled = on; saveSettings();
  if (!on) soundPlayer.stopAll();
  else if (state.stage === "route" && state.gate >= 1) soundPlayer.play("forest", true);
}
function setMusic(on) {
  settings.music = on; musicToggle.checked = on; soundPlayer.musicEnabled = on; saveSettings();
  soundPlayer.playMusic(soundPlayer.song);
}
function setVolume(key, value) {
  settings[key] = Math.max(0, Math.min(100, Math.round(value)));
  saveSettings();
  applySettings();
  if (key === "soundVolume") {
    if (soundPlayer.ambience) soundPlayer.ambience.volume = soundPlayer.volume;
    for (const audio of soundPlayer.effects) audio.volume = soundPlayer.volume;
  }
}
soundToggle.addEventListener("change", () => setSounds(soundToggle.checked));
musicToggle.addEventListener("change", () => setMusic(musicToggle.checked));
if (voiceToggle) voiceToggle.addEventListener("change", () => setSpeak(voiceToggle.checked));
function setSpeak(on) {
  settings.speak = on;
  saveSettings(); applySettings();
  if (!on) stopSpeaking();
}
volumeControl.addEventListener("input", () => setVolume("soundVolume", Number(volumeControl.value)));
musicVolumeControl.addEventListener("input", () => setVolume("musicVolume", Number(musicVolumeControl.value)));
applySettings();
// Pause the music while the game is hidden (another app or tab), and go on when it comes back.
function pauseGameAudio() { if (soundPlayer.music) soundPlayer.music.pause(); soundPlayer.stopAll(); }
function resumeGameAudio() {
  if (soundPlayer.music) { const again = soundPlayer.music.play(); if (again && again.catch) again.catch(() => {}); }
}
window.pauseGameAudio = pauseGameAudio;    // the Android app calls these when it goes away and comes back
window.resumeGameAudio = resumeGameAudio;
document.addEventListener("visibilitychange", () => (document.hidden ? pauseGameAudio() : resumeGameAudio()));

function intro() {
  state.stage = "intro";
  music("castle");
  const who = state.player ? `Signed in as ${state.player}; your progress saves by itself.`
    : "Playing as a guest; progress is not saved. Choose Sign in and save progress to keep it.";
  const buttons = hasStory()
    ? [["Continue my story", continueStory], ["Start a new story (replaces the story in progress)", newStory]]
    : [["Begin the adventure", startRoute]];
  if (!settings.music && !settings.sounds) buttons.push(["Turn on music and sound effects", turnOnAudio]);
  buttons.push(["Play the twenty mini games", openGames],
    [state.player ? `Player: ${state.player}. Save, switch player or sign out` : "Sign in and save progress", accountMenu],
    ["Scoreboard", () => scoreboard(intro)], ["Instruction manual", () => manualContents(intro)],
    [`Settings: level (${levelName()}), music, sound and text size`, () => settingsMenu(intro)]);
  screen(`Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. F1 help, F2 back to the story, F3 music, F4 sound effects, F5 reading aloud, Escape stops the computer voice. ${who}`,
    STORY.intro, buttons);
}

function startRoute() {
  if (state.level === null) chooseLevel(beginJourney, true);
  else beginJourney();
}
function beginJourney() {
  if (!state.taleOpeningDone) return taleOpening(0);
  route();
}

/* ----- the fairy tale: Grandmother Rosa's pages (www/fairytale.js) ----- */
const taleLevel = () => String(state.level || 2);
function taleOpening(page) {
  state.stage = "tale";
  state.place = "tale_opening";
  state.talePage = page;
  const pages = FAIRY_TALE.opening[taleLevel()];
  if (page === 0) cue("page");
  music("castle");
  const last = page >= pages.length - 1;
  const buttons = [[last ? "Begin the adventure" : "Next page of the fairy tale", last ? endTaleOpening : () => taleOpening(page + 1)]];
  if (page > 0) buttons.push(["Previous page", () => taleOpening(page - 1)]);
  buttons.push(["Skip the fairy tale and begin the adventure", endTaleOpening]);
  screen(`${FAIRY_TALE.title}, told by ${FAIRY_TALE.teller}. Page ${page + 1} of ${pages.length}. Level: ${levelName()}.`,
    fill(pages[page]), buttons);
}
function endTaleOpening() {
  state.taleOpeningDone = true;
  state.place = "start";
  beginJourney();
}
function taleChapterDue() {
  const ch = CHAPTERS[state.chapter];
  return Boolean(FAIRY_TALE.chapters[ch.id]) && !state.talesHeard.includes(ch.id);
}
function taleChapter() {
  const ch = CHAPTERS[state.chapter];
  state.stage = "tale";
  state.place = "chapter";
  cue("page");
  music(ch.music);
  const goOn = () => { state.talesHeard.push(ch.id); chapterScene(false, ""); };
  screen(`${FAIRY_TALE.title}, before chapter ${state.chapter + 1}: ${ch.title}.`, fill(FAIRY_TALE.chapters[ch.id][taleLevel()]),
    [[`Go on to chapter ${state.chapter + 1}: ${ch.title}`, goOn], ["Hear the whole fairy tale so far", () => taleSoFar(taleChapter)]]);
}
function taleSoFar(back) {
  const lvl = taleLevel(), current = CHAPTERS[Math.min(state.chapter, CHAPTERS.length - 1)];
  const parts = FAIRY_TALE.opening[lvl].map(fill).concat(CHAPTERS
    .filter(c => FAIRY_TALE.chapters[c.id] && (state.talesHeard.includes(c.id) || c === current))
    .map(c => fill(FAIRY_TALE.chapters[c.id][lvl])));
  screen(`${FAIRY_TALE.title}: the tale so far.`, parts.join("\n\n"), [["Back", back]]);
}
function taleEnding(page) {
  state.stage = "ending";
  music("ending");
  const pages = FAIRY_TALE.ending[taleLevel()];
  const last = page >= pages.length - 1;
  const buttons = [[last ? "Hear the storybook ending" : "Next page of the fairy tale", last ? epilogue : () => taleEnding(page + 1)]];
  if (page > 0) buttons.push(["Previous page", () => taleEnding(page - 1)]);
  buttons.push(["Return to the ending", ending]);
  if (page === 0) cue("sparkle");
  screen(`The end of ${FAIRY_TALE.title}. Page ${page + 1} of ${pages.length}.`, fill(pages[page]), buttons);
}
function route() {
  if (state.gate < STORY.gates.length && chapterDue(state.gate)) return chapterScene();
  state.stage = "route";
  state.place = "route";
  music(state.chapter ? CHAPTERS[state.chapter - 1].music : "castle");
  if (!soundPlayer.enabled || state.gate < 1) soundPlayer.stopAmbience();
  else { if (!soundPlayer.ambience) soundPlayer.play("forest", true); soundPlayer.play("footsteps"); }
  const buttons = [];
  if (state.gate < STORY.gates.length) buttons.push([`Approach ${STORY.gates[state.gate][0]}`, beginGate]);
  else buttons.push(["Reach Marigold's cottage", reachCottage]);
  buttons.push(["Play the mini games", openGames], ...storyTools(route));
  screen(`Guardians passed: ${state.gate} of 4. Correct answers: ${state.steps} of 16. Chapters finished: ${state.chapter} of ${CHAPTERS.length}.`,
    STORY.scenes[Math.min(state.gate, 4)], buttons);
}

function beginGate() { state.question = 0; askGate(""); }
function askGate(before, hint = false) {
  state.stage = "quiz";
  music("guardian");
  const [name, kind, qs] = STORY.gates[state.gate];
  const [statement, answer] = qs[state.question];
  if (state.question === 0 && !before) soundPlayer.play(kind === "Dragon" ? "dragon" : "footsteps");
  state.answer = answer;
  state.place = "quiz";
  let after = "";
  if (hint) { cue("hint"); after = `\n\nLilac hums softly and whispers a hint: ${STORYBOOK.hints[state.gate][state.question]}`; }
  screen(`Guardian ${state.gate + 1} of 4: ${name}, the ${kind.toLowerCase()}. Question ${state.question + 1} of 4.`,
    `${before}${name} blocks the path. True or false: ${statement}${after}`,
    [["True", () => answerGate(true)], ["False", () => answerGate(false)], ["Ask Lilac for a hint", () => askGate(before, true)],
     ["Take a break in the mini game hall", openGames]]);
}
function answerGate(answer) {
  if (answer !== state.answer) { cue("again"); return askGate("That answer is not correct. The guardian waits patiently. Try this question again; you do not lose progress. "); }
  cue("correct");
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
  music("castle");
  soundPlayer.stopAmbience();
  soundPlayer.play("door");
  screen("Cottage reached. Marigold is safe and free to choose what happens next.", STORY.rescue, [["Begin life after the rescue", beginLife]]);
}
function life() {
  state.stage = "life";
  state.place = "life";
  music("life");
  const buttons = state.age >= 100 ? [["Finish this life's story", ending]]
    : STORY.life.map(([label, outcome]) => [label, () => lifeChoice(label, outcome)]);
  buttons.push(["Play the mini games", openGames], ...storyTools(life));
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
  music("ending");
  screen(`The end of your life story. Age ${state.age}. Chapters recorded: ${state.journal.length}.`, endingText(),
    [[`Hear the end of ${FAIRY_TALE.title}`, () => taleEnding(0)], ["Hear the storybook ending", epilogue], ["Read my journal", readJournal], ["Start a new story", reset],
     ["Play the mini games", openGames], ...storyTools(ending)]);
}
/* ----- the storybook chapters ----- */
const chapterDue = point => state.chapter < CHAPTERS.length && CHAPTERS[state.chapter].before <= point;
function chapterScene(full = false, before = null) {
  if (before === null) {
    if (taleChapterDue()) return taleChapter();
    before = "";
  }
  state.stage = "chapter";
  state.place = "chapter";
  const ch = CHAPTERS[state.chapter];
  if (!before && !full) cue("page");
  music(ch.music);
  soundPlayer.stopAmbience();
  const short = state.level === 1 && !full;
  const lines = [], buttons = [];
  ch.tasks.forEach((task, i) => {
    const key = ch.games[i], G = MINI_GAMES[gameIndex(key)], done = state.chapterPlayed.includes(key);
    lines.push(`${i + 1}. ${task} (${G.title}.)${done ? ` Played. Best: ${starsText(best[key] || 0)}.` : ""}`);
    buttons.push([`${done ? "Play again" : "Play"}: ${G.title}. ${task}`, () => playChapterGame(key)]);
  });
  const allDone = ch.games.every(k => state.chapterPlayed.includes(k));
  buttons.push([allDone ? "Finish this chapter and continue the story"
    : "Continue the story now (you can play these games later in the mini game hall)", finishChapter]);
  if (short) buttons.push(["Hear the whole chapter, with more story", () => chapterScene(true)]);
  buttons.push(["Play the mini games", openGames], ...storyTools(() => chapterScene(full)));
  screen(`Chapter ${state.chapter + 1} of ${CHAPTERS.length}: ${ch.title}. Level: ${levelName()}.`,
    `${before}${fill(short ? ch.simple : ch.intro)}\n\nYour tasks in this chapter:\n${lines.join("\n")}`, buttons);
}
function playChapterGame(key) { state.returnStage = "chapter"; playGame(gameIndex(key)); }
function finishChapter() {
  const ch = CHAPTERS[state.chapter];
  state.chapter++;
  state.chapterPlayed = [];
  state.stage = "chapter_end";
  state.place = "chapter_end";
  cue("fanfare");
  setTimeout(() => cue("sparkle"), 1400);
  screen(`Chapter ${state.chapter} of ${CHAPTERS.length} finished: ${ch.title}.`,
    `${fill(ch.outro)}\n\nA keepsake goes into your treasure chest: ${ch.keepsake}. Keepsakes found: ${state.chapter} of ${CHAPTERS.length}.`,
    [["Continue the journey", continueAfterChapter], ...storyTools(continueAfterChapter).slice(0, 2)]);
}
function continueAfterChapter() {
  if (state.rescued) life();
  else if (state.gate >= STORY.gates.length) reachCottage();
  else route();
}
function reachCottage() { if (chapterDue(STORY.gates.length)) chapterScene(); else rescue(); }
function beginLife() { if (chapterDue(STORY.gates.length + 1)) chapterScene(); else life(); }
function storyTools(back) {
  return [["Hear the story so far", () => storySoFar(back)], ["My treasure chest", () => treasureChest(back)],
    ["Settings: level, music, sound and text size", () => settingsMenu(back)]];
}
function storySoFar(back) {
  state.stage = "recap";
  const parts = [`Here is your story so far, ${fill("{name}")}.`].concat(CHAPTERS.slice(0, state.chapter).map(c => fill(c.recap)));
  if (!state.chapter) parts.push("Your adventure has only just begun. Queen Sweetpea is waiting for you in the castle.");
  parts.push(state.rescued ? "You passed all four guardians and helped Marigold leave the vine-covered cottage."
    : `You have passed ${state.gate} of ${STORY.gates.length} guardians on the way to Marigold's cottage.`);
  if (state.journal.length) parts.push(`Your life journal has ${state.journal.length} chapters, and you are ${state.age} years old.`);
  if (state.finished) parts.push("You have finished the whole story.");
  screen(`The story so far. Chapters finished: ${state.chapter} of ${CHAPTERS.length}.`, parts.join("\n"), [["Back", back]]);
}
function treasureChest(back) {
  state.stage = "chest";
  cue("sparkle");
  const found = CHAPTERS.slice(0, state.chapter).map((c, i) => `${i + 1}. ${c.keepsake}, from ${c.title}.`);
  let text = found.length ? `Your treasure chest holds:\n${found.join("\n")}`
    : "Your treasure chest is empty for now. Finish a chapter of the story to find your first keepsake.";
  text += `\n\nKeepsakes: ${state.chapter} of ${CHAPTERS.length}. Mini game stars: ${starsText(totalStars())} of 60.`;
  screen(`My treasure chest. ${state.chapter} of ${CHAPTERS.length} keepsakes.`, text, [["Back", back]]);
}
function epilogue() {
  state.stage = "ending";
  music("ending");
  screen("The storybook ending.", fill(STORYBOOK.epilogue), [["Return to the ending", ending], ["Start a new story", reset]]);
}

/* ----- levels and settings ----- */
function chooseLevel(then, first = false) {
  state.stage = "level";
  const buttons = [1, 2, 3].map(n => [`${LEVELS[n].name}, ${LEVELS[n].ages}. ${LEVELS[n].about}${state.level === n ? " (your level now)" : ""}`,
    () => setLevel(n, then)]);
  if (!first) buttons.push(["Back without changing", then]);
  screen("Choose your level.", `${first ? "Before the adventure begins, choose your level. " : "Choose your level. "}It changes how the chapters are told and how hard the mini games are. The guardians' questions are the same at every level. You can change the level at any time in Settings, and your story and stars are kept.`, buttons);
}
function setLevel(n, then) {
  state.level = n;
  autosave();
  then();
  statusEl.textContent = `Level set to ${LEVELS[n].name}. ${statusEl.textContent}`;
}
function settingsMenu(back, note = "") {
  state.stage = "settings";
  const on = v => (v ? "on" : "off");
  const names = {speak: "Read aloud", music: "Music", sounds: "Sound effects", large: "Large text", contrast: "High contrast", musicVolume: "Music volume", soundVolume: "Sound effects volume"};
  const flip = key => {
    if (key === "music") setMusic(!settings.music);
    else if (key === "sounds") setSounds(!settings.sounds);
    else if (key === "speak") setSpeak(!settings.speak);
    else { settings[key] = !settings[key]; saveSettings(); applySettings(); }
    settingsMenu(back, `${names[key]} is now ${on(settings[key])}. `);
  };
  const volume = (key, step) => { setVolume(key, settings[key] + step); settingsMenu(back, `${names[key]} is now ${settings[key]} percent. `); };
  screen("Settings.", `${note}Choose a setting to change it. Read aloud, music, sound, text size and colors are remembered on this device. The level is saved with your player. F3 turns the music on or off, F4 turns sound effects on or off, and F5 turns reading aloud on or off, at any time.`, [
    [`Level: ${levelName()}, ${LEVELS[state.level || 2].ages}. Change the level`, () => chooseLevel(() => settingsMenu(back))],
    [`Read aloud (for players without a screen reader): ${on(settings.speak)}. Turn it ${on(!settings.speak)}`, () => flip("speak")],
    [`Music: ${on(settings.music)}. Turn it ${on(!settings.music)}`, () => flip("music")],
    [`Music louder (now ${settings.musicVolume} percent)`, () => volume("musicVolume", 10)],
    [`Music softer (now ${settings.musicVolume} percent)`, () => volume("musicVolume", -10)],
    [`Sound effects: ${on(settings.sounds)}. Turn them ${on(!settings.sounds)}`, () => flip("sounds")],
    [`Sound effects louder (now ${settings.soundVolume} percent)`, () => volume("soundVolume", 10)],
    [`Sound effects softer (now ${settings.soundVolume} percent)`, () => volume("soundVolume", -10)],
    [`Large text: ${on(settings.large)}. Turn it ${on(!settings.large)}`, () => flip("large")],
    [`High contrast colors: ${on(settings.contrast)}. Turn them ${on(!settings.contrast)}`, () => flip("contrast")],
    ["Back", back]]);
}
function turnOnAudio() {
  setMusic(true); setSounds(true);
  intro();
  statusEl.textContent = `Music and sound effects are on. Change them in Settings, or press F3 and F4. ${statusEl.textContent}`;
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
  if (!state.stage.startsWith("mini")) state.returnStage = ["route", "quiz", "gate_done", "life", "ending", "chapter"].includes(state.stage) ? state.stage : "intro";
  gameMenu();
}
function gameMenu() {
  state.stage = "mini_menu";
  music("hall");
  state.mini = null;
  const buttons = MINI_GAMES.map((G, i) => [`${G.title}. ${G.kind}. Best: ${starsText(best[G.key] || 0)}.`, () => playGame(i)]);
  buttons.push(["Scoreboard", () => scoreboard(gameMenu)], ["Instruction manual", () => manualContents(gameMenu)], ["Return to the story", returnFromGames]);
  screen(`Mini game hall. Stars collected: ${totalStars()} of 60. Level: ${levelName()}.`,
    "Welcome to the mini game hall. There are twenty different games: memory, numbers, words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your best result is saved when you are signed in. Choose a game. The scoreboard, the instruction manual and the way back to the story are at the end of the list.",
    buttons);
}
function returnFromGames() {
  const back = state.returnStage;
  if (back === "quiz") askGate("You return to the gate. ");
  else if (back === "chapter" && state.chapter < CHAPTERS.length) chapterScene(false, "You are back in the story. ");
  else if (back === "route" || back === "gate_done") route();
  else if (back === "life") life();
  else if (back === "ending") ending();
  else intro();
}
function playGame(index) {
  state.stage = "mini_game";
  state.miniIndex = index;
  const G = MINI_GAMES[index];
  state.mini = new G(new Rng(), state.level || 2);
  miniTurn(`${G.title}. ${state.mini.rules}`);
}
function miniTurn(before) {
  state.stage = "mini_game";
  const game = state.mini, G = game.constructor;
  const buttons = game.options().map((label, i) => [label, () => miniChoose(i)]);
  buttons.push(["Hear the rules again", () => miniTurn(game.rules)]);
  buttons.push(["Read the manual page for this game", manualForCurrentGame]);
  buttons.push(["Leave this game", gameMenu]);
  screen(`Mini game ${state.miniIndex + 1} of 20: ${G.title}. Level: ${levelName()}.`, `${before}\n\n${game.prompt()}`, buttons);
}
function miniChoose(i) {
  const game = state.mini, G = game.constructor;
  const feedback = game.choose(i);
  if (!game.done) return miniTurn(feedback);
  const stars = game.stars();
  if (state.returnStage === "chapter" && !state.chapterPlayed.includes(G.key)) state.chapterPlayed.push(G.key);
  cue(stars ? "stars" : "again");
  let record = "";
  if (stars > (best[G.key] || 0)) { best[G.key] = stars; record = " That is your new best!"; }
  const index = state.miniIndex, next = (index + 1) % MINI_GAMES.length;
  state.stage = "mini_result";
  screen(`${G.title} finished. You earned ${starsText(stars)}.`,
    `${feedback}\n\nYou earned ${starsText(stars)} out of 3.${record} Stars collected in the hall: ${totalStars()} of 60.`,
    [["Play this game again", () => playGame(index)], [`Next game: ${MINI_GAMES[next].title}`, () => playGame(next)],
     ["Choose another mini game", gameMenu], ["Scoreboard", () => scoreboard(gameMenu)],
     [state.returnStage === "chapter" ? "Back to the chapter" : "Return to the story", returnFromGames]]);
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
  let rank = (p.gate || 0) + (p.chapter || 0) / 20;
  if (p.rescued) rank += 1 + (p.journal || []).length / 100;
  if (p.finished) rank += 1;
  return rank;
}
function storySummary(p) {
  if (!p) return "has not started the story";
  if (p.finished) return "finished the whole story";
  if (p.rescued) return `rescued Marigold and is ${p.age || 18} years old`;
  if (p.chapter) return `finished ${p.chapter} of 10 chapters and passed ${p.gate || 0} of 4 guardians`;
  return `passed ${p.gate || 0} of 4 guardians`;
}
const hasStory = () => state.place !== "start" || state.steps > 0 || state.chapter > 0;
function progress() {
  return {place: state.place, gate: state.gate, question: state.question, steps: state.steps, age: state.age,
    journal: state.journal.slice(), rescued: state.rescued, finished: state.finished,
    chapter: state.chapter, chapterPlayed: state.chapterPlayed.slice(), level: state.level,
    taleOpeningDone: state.taleOpeningDone, talesHeard: state.talesHeard.slice(), talePage: state.talePage};
}
function savePlayer() {
  const p = state.player && playersData.players[state.player];
  if (!p) return false;
  p.progress = progress();
  p.best = Object.fromEntries(Object.entries(best).filter(([, v]) => v > 0));
  p.updated = nowText();
  return writePlayers();
}
function autosave() { if (state.player) savePlayer(); }
function clearStory() {
  Object.assign(state, {place: "start", gate: 0, question: 0, steps: 0, age: 18, journal: [], rescued: false, finished: false,
    chapter: 0, chapterPlayed: [], taleOpeningDone: false, talesHeard: [], talePage: 0});
}
function restore(saved) {
  clearStory();
  if (!saved) return;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, Number(v) || 0));
  Object.assign(state, {place: saved.place || "start", gate: clamp(saved.gate, 0, 4), question: clamp(saved.question, 0, 3),
    steps: Number(saved.steps) || 0, age: clamp(saved.age || 18, 18, 100), journal: (saved.journal || []).map(String),
    rescued: Boolean(saved.rescued), finished: Boolean(saved.finished)});
  if ([1, 2, 3].includes(saved.level)) state.level = saved.level;
  if (Number.isInteger(saved.chapter)) state.chapter = clamp(saved.chapter, 0, CHAPTERS.length);
  else {
    // A story saved before the storybook: skip the chapters it has already gone past.
    const point = state.rescued ? 5 : state.gate;
    state.chapter = CHAPTERS.filter(c => c.before < point).length;
  }
  state.chapterPlayed = (saved.chapterPlayed || []).filter(k => gameIndex(k) >= 0);
  // A story saved before the fairy tale: the opening counts as heard once the journey has begun,
  // and Grandmother Rosa's pages for chapters already finished are not repeated.
  state.taleOpeningDone = typeof saved.taleOpeningDone === "boolean" ? saved.taleOpeningDone : (state.place !== "start" || state.gate > 0);
  state.talesHeard = Array.isArray(saved.talesHeard) ? saved.talesHeard.map(String).filter(h => FAIRY_TALE.chapters[h])
    : CHAPTERS.slice(0, state.chapter).map(c => c.id);
  state.talePage = Math.max(0, Number(saved.talePage) || 0);
}
function continueStory() {
  if (state.place === "tale_opening") taleOpening(Math.min(state.talePage, FAIRY_TALE.opening[taleLevel()].length - 1));
  else if (state.place === "quiz" && state.gate < STORY.gates.length) askGate("Welcome back. ");
  else if (state.place === "chapter" && state.chapter < CHAPTERS.length) chapterScene();
  else if (state.place === "chapter_end") continueAfterChapter();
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
    buttons.push(["My scores", () => { boardBack = intro; myScores(); }],
      ["Start a new story (keeps your mini game stars)", newStory], ["Switch to another player", () => signOut(accountMenu)],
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
  state.level = null;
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
  const buttons = [["My scores", myScores]].concat(MINI_GAMES.map((G, i) => [`Scoreboard for ${G.title}`, () => gameBoard(i)]));
  buttons.push(["Back", back]);
  screen(`Scoreboard. ${rows.length} player${rows.length === 1 ? "" : "s"} on this device.`, text, buttons);
}
/* Your own best stars in every mini game, and your place in the story. */
function myScores() {
  state.stage = "scoreboard";
  const total = totalStars(), played = MINI_GAMES.filter(G => best[G.key]).length;
  const lines = MINI_GAMES.map((G, i) => `${i + 1}. ${G.title}: ${starsText(best[G.key] || 0)}.`);
  const note = state.player ? "" : "\n\nYou are playing as a guest. These scores are kept only until you close the game. Sign in to save them.";
  screen(`My scores: ${state.player || "Guest"}. ${starsText(total)} of 60.`,
    `Total: ${starsText(total)} of 60, with stars in ${played} of 20 games. Story: ${storySummary(hasStory() ? progress() : null)}.\n` + lines.join("\n") + note,
    [["Back to the scoreboard", () => scoreboard(boardBack)]]);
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
    `The manual has ${pages.length} pages: ${MANUAL.chapters.length} about the game, then one for each of the twenty mini games. Choose a page. On every page you can go to the next or previous page, back to these contents, or close the manual.`,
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
/* The button bar, like Thunder Ridge Heroes: Menu, Help and Settings. */
function keyboardHelp() {
  const help = "Keyboard help. Tab and Shift Tab move between the story and the choices. Enter or Space chooses. Number keys 1 to 9 and 0 pick choices 1 to 10. F2 moves back to the story. F3 turns music on or off. F4 turns sound effects on or off. F5 turns reading aloud on or off. Escape stops the computer voice. After the choices come the game buttons: Read story aloud, Stop speaking, Menu, Help and Settings.";
  statusEl.textContent = help;
  story.textContent = `${help}\n\n${currentText}`;
  story.focus();
  say(help);
}
document.querySelector("#menu-button").addEventListener("click", () => { stopSpeaking(); intro(); });
document.querySelector("#help-button").addEventListener("click", keyboardHelp);
document.querySelector("#settings-button").addEventListener("click", () => settingsMenu(intro));
document.addEventListener("keydown", event => {
  if (event.key === "F1") { event.preventDefault(); keyboardHelp(); return; }
  if (event.key === "F2") { event.preventDefault(); story.textContent = currentText; story.focus(); return; }
  if (event.key === "F3") { event.preventDefault(); setMusic(!settings.music); statusEl.textContent = `Music ${settings.music ? "on" : "off"}.`; return; }
  if (event.key === "F5") {
    event.preventDefault();
    setSpeak(!settings.speak);
    statusEl.textContent = settings.speak ? "Reading aloud on." : "Reading aloud off. Your screen reader still reads everything.";
    say("Reading aloud on.");
    return;
  }
  if (event.key === "F4") { event.preventDefault(); setSounds(!settings.sounds); statusEl.textContent = `Sound effects ${settings.sounds ? "on" : "off"}.`; return; }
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
function firstRunQuestion() {
  state.stage = "first_run";
  screen("Welcome to The Gypsy Princess Rescue!", "Welcome to The Gypsy Princess Rescue! Do you use a screen reader, like TalkBack, Narrator or NVDA?", [
    ["Yes, I use a screen reader. The game will not read aloud by itself.", () => { setSpeak(false); intro(); }],
    ["No. Please read everything aloud.", () => { setSpeak(true); intro(); }]]);
}
if (firstRun) firstRunQuestion();
else intro();
