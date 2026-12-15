/* Twenty mini games for The Gypsy Princess Rescue (web, Windows and Android).
   Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.
   The same games and rules as minigames.py in the desktop version.
   Each game has rules, prompt(), options(), choose(i) -> feedback, done and stars().
   Make a game with new G(rng, level). Level 1 is Little Princess (ages 5 to 7),
   2 is Brave Princess (8 to 12, the classic games), 3 is Royal Princess (13 to adult). */
"use strict";

class Rng {
  constructor(seed) {
    this.s = seed === undefined ? Math.floor(Math.random() * 4294967296) : seed >>> 0;
  }
  random() {
    let t = (this.s += 0x6D2B79F5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  randint(a, b) { return a + Math.floor(this.random() * (b - a + 1)); }
  randrange(n) { return Math.floor(this.random() * n); }
  choice(list) { return list[this.randrange(list.length)]; }
  shuffle(list) {
    for (let i = list.length - 1; i > 0; i--) {
      const j = this.randrange(i + 1);
      [list[i], list[j]] = [list[j], list[i]];
    }
    return list;
  }
  sample(list, n) { return this.shuffle(list.slice()).slice(0, n); }
}

const DIRECTIONS = ["North", "East", "South", "West"];
const STEP = {North: [-1, 0], East: [0, 1], South: [1, 0], West: [0, -1]};
const cap = w => w.charAt(0).toUpperCase() + w.slice(1);
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

function spokenList(items) {
  items = items.map(String);
  if (items.length <= 1) return items.join("");
  return items.slice(0, -1).join(", ") + " and " + items[items.length - 1];
}

function numberChoices(rng, answer, spread = 2, low = 0) {
  const pool = [];
  for (let d = -spread; d <= spread; d++) if (d !== 0 && answer + d >= low) pool.push(answer + d);
  const picks = rng.shuffle(rng.sample(pool, 2).concat([answer]));
  return [picks.map(String), picks.indexOf(answer)];
}

class MiniGame {
  constructor(rng, level) {
    this.rng = rng || new Rng(); this.difficulty = [1, 2, 3].includes(level) ? level : 2;
    this.rules = this.constructor.rules; this.done = false; this.final = "";
  }
  stars() { return 0; }
  finish(text) { this.done = true; this.final = text; return text; }
}

class QuizGame extends MiniGame {
  constructor(rng, level) {
    super(rng, level); this.round = 0; this.score = 0; this.total = {1: 4, 2: 5, 3: 6}[this.difficulty];
    const word = {4: "four", 5: "five", 6: "six"}[this.total];
    this.rules = this.constructor.rules.replace("Five", cap(word)).replace("five", word);
    this.current = this.makeRound();
  }
  prompt() { return `Round ${this.round + 1} of ${this.total}. ${this.current[0]}`; }
  options() { return this.current[1].slice(); }
  choose(i) {
    const [, opts, answer, why] = this.current;
    let text;
    if (i === answer) { this.score++; text = `Correct. ${why}`; }
    else text = `Not this time. The answer is ${opts[answer]}. ${why}`;
    this.round++;
    if (this.round >= this.total) return this.finish(`${text} Game over. You got ${this.score} of ${this.total} right.`);
    this.current = this.makeRound();
    return text;
  }
  stars() {
    const part = this.score / this.total;
    return part === 1 ? 3 : part >= 0.75 ? 2 : part >= 0.4 ? 1 : 0;
  }
}

// 1
class TweetyEcho extends MiniGame {
  constructor(rng, level) {
    super(rng, level); this.firstLength = 1 + this.difficulty;
    const words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"};
    this.rules = TweetyEcho.rules.replace("from three to five", `from ${words[this.firstLength]} to ${words[this.firstLength + 2]}`);
    this.level = 0; this.score = 0; this.newLevel();
  }
  newLevel() {
    this.sequence = Array.from({length: this.firstLength + this.level}, () => this.rng.choice(TweetyEcho.SOUNDS));
    this.showing = true; this.position = 0;
  }
  prompt() {
    if (this.showing) return `Level ${this.level + 1} of 3. Remember these ${this.sequence.length} sounds in order: ${spokenList(this.sequence.map(s => s.toLowerCase()))}. Choose I am ready when you have them.`;
    return `Which sound was number ${this.position + 1} of ${this.sequence.length}?`;
  }
  options() { return this.showing ? ["I am ready"] : TweetyEcho.SOUNDS.slice(); }
  choose(i) {
    if (this.showing) { this.showing = false; return "The sounds fade away."; }
    let text;
    if (TweetyEcho.SOUNDS[i] === this.sequence[this.position]) {
      this.position++;
      if (this.position < this.sequence.length) return `Yes, ${TweetyEcho.SOUNDS[i].toLowerCase()}.`;
      this.score++; text = "You repeated the whole echo.";
    } else {
      text = `That was not it. Sound ${this.position + 1} was ${this.sequence[this.position].toLowerCase()}. The whole list was ${spokenList(this.sequence.map(s => s.toLowerCase()))}.`;
    }
    this.level++;
    if (this.level === 3) return this.finish(`${text} Game over. You finished ${this.score} of 3 levels.`);
    this.newLevel();
    return text;
  }
  stars() { return this.score; }
}
Object.assign(TweetyEcho, {key: "BellTowerEcho", title: "Tweety's Echo", kind: "Memory sequence", SOUNDS: ["Bell", "Bird", "Drum", "Harp"],
  rules: "Tweety Bird sings back a list of sounds. Remember them, choose I am ready, then choose the sounds in the same order. The list grows from three to five sounds."});

// 2
class CarrotCount extends QuizGame {
  makeRound() {
    let a = this.rng.randint(...{1: [1, 6], 2: [3, 15], 3: [10, 40]}[this.difficulty]);
    const b = this.rng.randint(...{1: [1, 4], 2: [1, 9], 3: [5, 20]}[this.difficulty]);
    let q, ans, why;
    if (this.rng.random() < 0.5) {
      q = `Bugs Bunny has ${a} carrots and finds ${b} more. How many carrots does he have?`; ans = a + b; why = `${a} plus ${b} is ${a + b}.`;
    } else {
      a += b;
      q = `Bugs Bunny has ${a} carrots. Daffy Duck takes ${b}. How many are left?`; ans = a - b; why = `${a} take away ${b} is ${a - b}.`;
    }
    const [opts, idx] = numberChoices(this.rng, ans);
    return [q, opts, idx, why];
  }
}
Object.assign(CarrotCount, {key: "CarrotCount", title: "Bugs Bunny's Carrot Count", kind: "Adding and taking away",
  rules: "Bugs Bunny counts his carrots five times. Choose the right number."});

// 3
class RhymeRace extends QuizGame {
  makeRound() {
    const [word, rhyme] = this.rng.choice(RhymeRace.PAIRS);
    const others = RhymeRace.PAIRS.filter(p => p[0] !== word).map(p => p[0]);
    const opts = this.rng.shuffle(this.rng.sample(others, 2).concat([rhyme]));
    return [`Which word rhymes with ${word}?`, opts.map(cap), opts.indexOf(rhyme), `${cap(word)} and ${rhyme} rhyme.`];
  }
}
Object.assign(RhymeRace, {key: "RhymeRace", title: "Daffy's Rhyme Race", kind: "Word game",
  rules: "Daffy Duck says a word. Choose the word that rhymes with it. Five rounds.",
  PAIRS: [["moon", "spoon"], ["cat", "hat"], ["king", "ring"], ["bell", "shell"], ["tree", "bee"], ["light", "night"], ["cake", "lake"],
    ["rose", "nose"], ["boat", "coat"], ["star", "jar"], ["gold", "cold"], ["crown", "town"], ["frog", "log"], ["rain", "train"]]});

// 4
class CompassTrail extends QuizGame {
  makeRound() {
    const turnsMap = {"turn right": 1, "turn left": -1, "turn around": 2};
    const start = this.rng.randrange(4);
    const n = this.rng.randint(...{1: [1, 2], 2: [2, 3], 3: [3, 4]}[this.difficulty]);
    const turns = Array.from({length: n}, () => this.rng.choice(Object.keys(turnsMap)));
    const end = (((start + turns.reduce((s, t) => s + turnsMap[t], 0)) % 4) + 4) % 4;
    return [`You face ${DIRECTIONS[start].toLowerCase()}. You ${spokenList(turns)}. Which way do you face now?`,
      DIRECTIONS.slice(), end, `You end facing ${DIRECTIONS[end].toLowerCase()}.`];
  }
}
Object.assign(CompassTrail, {key: "CompassTrail", title: "The Compass Trail", kind: "Directions",
  rules: "You start facing one direction and make some turns. Work out which way you face at the end. Five rounds."});

// 5
class WizardNumber extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    const top = {1: 20, 2: 50, 3: 100}[this.difficulty];
    this.limit = {1: 6, 2: 7, 3: 8}[this.difficulty];
    this.rules = `The wizard thinks of a number from 1 to ${top}. Pick a guess; he tells you higher or lower. You have ${this.limit} guesses. Picking from the middle is a good plan.`;
    this.secret = this.rng.randint(1, top); this.low = 1; this.high = top; this.guesses = 0; this.found = false;
  }
  prompt() { return `The number is from ${this.low} to ${this.high}. Guesses left: ${this.limit - this.guesses}. Choose a guess.`; }
  candidates() {
    const span = this.high - this.low;
    const out = [];
    if (span < 5) { for (let n = this.low; n <= this.high; n++) out.push(n); return out; }
    for (let k = 0; k < 5; k++) { const v = this.low + Math.round(span * k / 4); if (!out.includes(v)) out.push(v); }
    return out.sort((a, b) => a - b);
  }
  options() { return this.candidates().map(String); }
  choose(i) {
    const guess = this.candidates()[i];
    this.guesses++;
    if (guess === this.secret) { this.found = true; return this.finish(`${guess} is right! You found it in ${this.guesses} guesses.`); }
    let text;
    if (guess < this.secret) { this.low = guess + 1; text = `${guess} is too low. Go higher.`; }
    else { this.high = guess - 1; text = `${guess} is too high. Go lower.`; }
    if (this.guesses >= this.limit) return this.finish(`${text} No guesses left. The number was ${this.secret}.`);
    return text;
  }
  stars() { return !this.found ? 0 : this.guesses <= this.limit - 3 ? 3 : this.guesses <= this.limit - 1 ? 2 : 1; }
}
Object.assign(WizardNumber, {key: "WizardNumber", title: "The Wizard's Number", kind: "Higher or lower",
  rules: "The wizard thinks of a number from 1 to 50. Pick a guess; he tells you higher or lower. You have 7 guesses. Picking from the middle is a good plan."});

// 6
class DragonGems extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    this.gems = {1: 13, 2: 15, 3: 17}[this.difficulty];
    this.careless = {1: 0.6, 2: 0.25, 3: 0}[this.difficulty];
    this.rules = DragonGems.rules.replace("Fifteen", {13: "Thirteen", 15: "Fifteen", 17: "Seventeen"}[this.gems]);
    this.won = false;
  }
  prompt() { return `${this.gems} gems are left. How many will you take?`; }
  options() { const o = []; for (let n = 1; n <= Math.min(3, this.gems); n++) o.push(`Take ${plural(n, "gem")}`); return o; }
  choose(i) {
    const take = i + 1;
    this.gems -= take;
    if (this.gems === 0) { this.won = true; return this.finish(`You take ${take} and grab the last gem. You beat the dragon!`); }
    const best = this.gems % 4;
    const dragon = (best === 0 || this.rng.random() < this.careless) ? this.rng.randint(1, Math.min(3, this.gems)) : best;
    this.gems -= dragon;
    const text = `You take ${take}. The dragon takes ${dragon}.`;
    if (this.gems === 0) return this.finish(`${text} The dragon took the last gem and wins. Tip: try to leave the dragon a number of gems that divides by four.`);
    return text;
  }
  stars() { return this.won ? 3 : 0; }
}
Object.assign(DragonGems, {key: "DragonGems", title: "The Dragon's Gems", kind: "Strategy against the dragon",
  rules: "Fifteen gems lie on the table. You and the dragon take turns taking 1, 2 or 3 gems. Whoever takes the last gem wins. You go first."});

// 7
class CornMaze extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    const n = {1: 3, 2: 4, 3: 5}[this.difficulty];
    this.size = n;
    this.rules = CornMaze.rules.replace("four by four", {3: "three by three", 4: "four by four", 5: "five by five"}[n]);
    this.open = {};
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) this.open[`${r},${c}`] = new Set();
    const stack = [[0, 0]], seen = new Set(["0,0"]);
    while (stack.length) {
      const [r, c] = stack[stack.length - 1];
      const nexts = DIRECTIONS.map(d => [d, r + STEP[d][0], c + STEP[d][1]])
        .filter(([, rr, cc]) => rr >= 0 && rr < n && cc >= 0 && cc < n && !seen.has(`${rr},${cc}`));
      if (!nexts.length) { stack.pop(); continue; }
      const [d, rr, cc] = this.rng.choice(nexts);
      this.open[`${r},${c}`].add(d);
      this.open[`${rr},${cc}`].add(DIRECTIONS[(DIRECTIONS.indexOf(d) + 2) % 4]);
      seen.add(`${rr},${cc}`);
      stack.push([rr, cc]);
    }
    this.pos = [0, 0]; this.steps = 0; this.best = this.shortest();
  }
  shortest() {
    const dist = {"0,0": 0}, queue = [[0, 0]];
    while (queue.length) {
      const [r, c] = queue.shift();
      for (const d of this.open[`${r},${c}`]) {
        const k = `${r + STEP[d][0]},${c + STEP[d][1]}`;
        if (!(k in dist)) { dist[k] = dist[`${r},${c}`] + 1; queue.push([r + STEP[d][0], c + STEP[d][1]]); }
      }
    }
    return dist[`${this.size - 1},${this.size - 1}`];
  }
  ways() { return DIRECTIONS.filter(d => this.open[this.pos.join(",")].has(d)); }
  prompt() {
    return `You are in row ${this.pos[0] + 1}, column ${this.pos[1] + 1}. Steps taken: ${this.steps}. Paths open to the ${spokenList(this.ways().map(w => w.toLowerCase()))}.`;
  }
  options() { return this.ways().map(w => `Walk ${w.toLowerCase()}`); }
  choose(i) {
    const d = this.ways()[i];
    this.pos = [this.pos[0] + STEP[d][0], this.pos[1] + STEP[d][1]];
    this.steps++;
    if (this.pos[0] === this.size - 1 && this.pos[1] === this.size - 1)
      return this.finish(`You walk ${d.toLowerCase()} and step out of the maze in ${this.steps} steps. The shortest way was ${this.best} steps.`);
    if (this.open[this.pos.join(",")].size === 1) return `You walk ${d.toLowerCase()}. It is a dead end.`;
    return `You walk ${d.toLowerCase()}.`;
  }
  stars() { return !this.done ? 0 : this.steps <= this.best + 2 ? 3 : this.steps <= this.best * 2 ? 2 : 1; }
}
Object.assign(CornMaze, {key: "CornMaze", title: "The Corn Maze", kind: "Maze walk",
  rules: "You start in the north-west corner of a four by four corn maze. The exit is in the south-east corner. Each step, you hear which ways are open. Find the exit."});

// 8
class LetterLantern extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    this.allowed = {1: 8, 2: 6, 3: 5}[this.difficulty];
    this.rules = LetterLantern.rules.replace("Six wrong", `${{8: "Eight", 6: "Six", 5: "Five"}[this.allowed]} wrong`);
    [this.word, this.hint] = this.rng.choice(LetterLantern.WORDS);
    this.guessed = new Set(); this.misses = 0; this.newOffer();
  }
  newOffer() {
    const unused = [..."abcdefghijklmnopqrstuvwxyz"].filter(ch => !this.guessed.has(ch));
    const good = unused.filter(ch => this.word.includes(ch));
    const offer = good.length ? this.rng.sample(good, 1) : [];
    const rest = unused.filter(ch => !offer.includes(ch));
    this.offer = offer.concat(this.rng.sample(rest, Math.min(4, rest.length))).sort();
  }
  shown() { return [...this.word].map(ch => this.guessed.has(ch) ? ch.toUpperCase() : "blank").join(", "); }
  prompt() { return `Clue: ${this.hint}. The word has ${this.word.length} letters: ${this.shown()}. Wrong letters left: ${this.allowed - this.misses}. Choose a letter.`; }
  options() { return this.offer.map(ch => ch.toUpperCase()); }
  choose(i) {
    const ch = this.offer[i];
    this.guessed.add(ch);
    let text;
    if (this.word.includes(ch)) {
      text = `Yes, ${ch.toUpperCase()} is in the word.`;
      if ([...this.word].every(c => this.guessed.has(c))) return this.finish(`${text} The word is ${this.word.toUpperCase()}. You solved it!`);
    } else {
      this.misses++;
      text = `No ${ch.toUpperCase()} in this word.`;
      if (this.misses >= this.allowed) return this.finish(`${text} The lanterns went out. The word was ${this.word.toUpperCase()}.`);
    }
    this.newOffer();
    return text;
  }
  stars() { return !this.done || this.misses >= this.allowed ? 0 : this.misses <= 1 ? 3 : this.misses <= 3 ? 2 : 1; }
}
Object.assign(LetterLantern, {key: "LetterLantern", title: "Letter Lanterns", kind: "Guess the word",
  rules: "A hidden word lights up one letter at a time. Each turn, choose a letter. Six wrong letters and the lanterns go out.",
  WORDS: [["castle", "a place where a king lives"], ["dragon", "a creature with wings"], ["garden", "a place where flowers grow"],
    ["lantern", "it gives light"], ["forest", "many trees together"], ["unicorn", "a horse with one horn"], ["potion", "a magic drink"],
    ["meadow", "a grassy field"], ["bridge", "you cross a river on it"], ["crown", "a queen wears it"]]});

// 9
class UnicornHoofbeat extends QuizGame {
  makeRound() {
    const kind = this.rng.randrange(3);
    if (kind === 0) {
      const start = this.rng.randint(1, 10), step = this.rng.choice([2, 3, 5, 10]);
      const seq = [0, 1, 2, 3].map(k => start + step * k), ans = start + step * 4;
      const [opts, idx] = numberChoices(this.rng, ans, step, 1);
      return [`What comes next: ${seq.join(", ")}?`, opts, idx, `Each step adds ${step}, so ${ans} is next.`];
    }
    if (kind === 1) {
      const start = this.rng.randint(1, 3);
      const seq = [0, 1, 2, 3].map(k => start * 2 ** k), ans = start * 16;
      const base = [String(ans), String(seq[3] + start * 4), String(ans + start * 2)];
      const order = this.rng.shuffle([0, 1, 2]);
      return [`What comes next: ${seq.join(", ")}?`, order.map(o => base[o]), order.indexOf(0), `Each number doubles, so ${ans} is next.`];
    }
    const words = this.rng.choice(UnicornHoofbeat.WORDS);
    const length = words.length * 2 + this.rng.randint(0, words.length - 1);
    const seq = Array.from({length}, (_, k) => words[k % words.length]);
    const ans = words[length % words.length];
    const opts = words.map(cap).concat(words.length === 2 ? ["Rain"] : []);
    return [`What comes next: ${seq.join(", ")}?`, opts, opts.map(w => w.toLowerCase()).indexOf(ans), `The pattern repeats, so ${ans} is next.`];
  }
}
Object.assign(UnicornHoofbeat, {key: "PatternPath", title: "Unicorn Hoofbeat", kind: "Patterns",
  rules: "The unicorns step in a pattern. Choose what comes next. Five rounds.",
  WORDS: [["red", "blue"], ["sun", "moon", "star"], ["soft", "loud"], ["oak", "elm", "ash"]]});

// 10
class OgrePockets extends QuizGame {
  makeRound() {
    const [[a0, a1], [b0, b1]] = {1: [[2, 6], [1, 4]], 2: [[2, 12], [2, 9]], 3: [[10, 30], [5, 15]]}[this.difficulty];
    const a = this.rng.randint(a0, a1), b = this.rng.randint(b0, b1), c = this.rng.randint(1, a + b - 1);
    const item = this.rng.choice(["a turnip", "a loaf of bread", "a lantern", "a rope", "a pie"]);
    const ans = a + b - c;
    const [opts, idx] = numberChoices(this.rng, ans);
    return [`The ogre has ${a} coins. He finds ${b} more, then spends ${c} on ${item}. How many coins now?`, opts, idx,
      `${a} plus ${b} is ${a + b}, take away ${c} is ${ans}.`];
  }
}
Object.assign(OgrePockets, {key: "OgrePockets", title: "Ogre's Heavy Pockets", kind: "Coin puzzles",
  rules: "The ogre counts his coins in two steps. Work out how many he has. Five rounds."});

// 11
class BellTowerCode extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    [this.length, this.top, this.limit] = {1: [3, 3, 10], 2: [3, 4, 8], 3: [4, 4, 10]}[this.difficulty];
    this.rules = `The lock has a secret code of ${this.length === 3 ? "three" : "four"} numbers, each from 1 to ${this.top}. Enter a code one number at a time. A bell rings for each number in the right place. A chime sounds for each right number in the wrong place. You have ${this.limit} tries.`;
    this.code = Array.from({length: this.length}, () => this.rng.randint(1, this.top));
    this.entry = []; this.tries = 0; this.history = []; this.opened = false;
  }
  prompt() {
    const soFar = this.entry.length ? this.entry.join(" ") : "nothing yet";
    const past = this.history.length ? ` Earlier tries: ${this.history.join("; ")}.` : "";
    return `Try ${this.tries + 1} of ${this.limit}. Number ${this.entry.length + 1} of ${this.length}. Entered so far: ${soFar}.${past}`;
  }
  options() { return Array.from({length: this.top}, (_, k) => String(k + 1)).concat(this.entry.length ? ["Erase last number"] : []); }
  choose(i) {
    if (i === this.top) { this.entry.pop(); return "Erased."; }
    this.entry.push(i + 1);
    if (this.entry.length < this.length) return `${i + 1}.`;
    const guess = this.entry; this.entry = []; this.tries++;
    const bells = guess.filter((g, k) => g === this.code[k]).length;
    let common = 0;
    for (let n = 1; n <= this.top; n++) common += Math.min(guess.filter(g => g === n).length, this.code.filter(c => c === n).length);
    const chimes = common - bells, said = guess.join(" ");
    if (bells === this.length) { this.opened = true; return this.finish(`${said}: ${this.length === 3 ? "three" : "four"} bells! The lock opens after ${this.tries} tries.`); }
    const text = `${said}: ${plural(bells, "bell")} and ${plural(chimes, "chime")}.`;
    this.history.push(text.slice(0, -1));
    if (this.tries >= this.limit) return this.finish(`${text} The lock stays shut. The code was ${this.code.join(" ")}.`);
    return text;
  }
  stars() { return !this.opened ? 0 : this.tries <= Math.floor(this.limit / 2) ? 3 : this.tries <= Math.floor(this.limit * 3 / 4) ? 2 : 1; }
}
Object.assign(BellTowerCode, {key: "BellTowerLock", title: "The Bell Tower Code", kind: "Code breaker",
  rules: "The lock has a secret code of three numbers, each from 1 to 4. Enter a code one number at a time. A bell rings for each number in the right place. A chime sounds for each right number in the wrong place. You have 8 tries."});

// 12
class OddOneOut extends QuizGame {
  makeRound() {
    const [same, odd] = this.rng.sample(Object.keys(OddOneOut.GROUPS), 2);
    const three = this.rng.sample(OddOneOut.GROUPS[same], 3);
    const oddOne = this.rng.choice(OddOneOut.GROUPS[odd]);
    const opts = this.rng.shuffle(three.concat([oddOne]));
    return ["Which one does not belong?", opts.map(cap), opts.indexOf(oddOne), `The others are ${same}. ${cap(oddOne)} is one of the ${odd}.`];
  }
}
Object.assign(OddOneOut, {key: "OddOneOut", title: "Odd One Out at the Fair", kind: "Sorting into groups",
  rules: "Four things are on the fair table. Three belong together. Choose the odd one out. Five rounds.",
  GROUPS: {animals: ["fox", "deer", "owl", "rabbit", "badger", "horse"], tools: ["hammer", "saw", "chisel", "shovel", "rake"],
    fruits: ["apple", "pear", "plum", "cherry", "grape"], colors: ["red", "green", "purple", "yellow", "blue"],
    instruments: ["harp", "flute", "drum", "lute", "fiddle"], weather: ["rain", "snow", "fog", "wind", "hail"]}});

// 13
class BookSort extends MiniGame {
  constructor(rng, level) {
    super(rng, level); this.perShelf = {1: 3, 2: 4, 3: 5}[this.difficulty];
    this.rules = BookSort.rules.replace("four books", `${{3: "three", 4: "four", 5: "five"}[this.perShelf]} books`);
    this.shelf = 0; this.mistakes = 0; this.newShelf();
  }
  newShelf() { this.left = this.rng.sample(BookSort.BOOKS, this.perShelf); this.placed = []; }
  prompt() {
    const on = this.placed.length ? `On the shelf: ${this.placed.join(", ")}. ` : "";
    return `Shelf ${this.shelf + 1} of 3. ${on}Which book comes next in alphabetical order?`;
  }
  options() { return this.left.slice(); }
  choose(i) {
    const pick = this.left[i], right = this.left.slice().sort()[0];
    let text;
    if (pick === right) text = `${pick} goes on the shelf.`;
    else { this.mistakes++; text = `Not yet. ${right} comes before ${pick}, so ${right} goes on the shelf.`; }
    this.left.splice(this.left.indexOf(right), 1);
    this.placed.push(right);
    if (this.left.length === 1) {
      this.placed.push(this.left.pop());
      text += ` ${this.placed[this.placed.length - 1]} goes last. Shelf done: ${this.placed.join(", ")}.`;
      this.shelf++;
      if (this.shelf === 3) return this.finish(`${text} All shelves filled with ${this.mistakes} mistakes.`);
      this.newShelf();
    }
    return text;
  }
  stars() { return !this.done ? 0 : this.mistakes === 0 ? 3 : this.mistakes <= 2 ? 2 : this.mistakes <= 4 ? 1 : 0; }
}
Object.assign(BookSort, {key: "LibraryShelf", title: "Marigold's Book Sort", kind: "Alphabetical order",
  rules: "Help Marigold put four books on the shelf in alphabetical order. Each turn, choose the book that comes next. Three shelves to fill.",
  BOOKS: ["Apples", "Bees", "Castles", "Dragons", "Eagles", "Ferns", "Giants", "Harps", "Islands", "Jewels", "Knights", "Lanterns",
    "Maps", "Nests", "Owls", "Ponies", "Queens", "Rivers", "Stars", "Towers", "Unicorns", "Violets", "Wolves"]});

// 14
class CaveRiddles extends QuizGame {
  makeRound() {
    this.used = this.used || new Set();
    const [q, ans] = this.rng.choice(CaveRiddles.RIDDLES.filter(r => !this.used.has(r[0])));
    this.used.add(q);
    const others = this.rng.sample(CaveRiddles.RIDDLES.filter(r => r[1] !== ans).map(r => r[1]), 2);
    const opts = this.rng.shuffle(others.concat([ans]));
    return [q, opts, opts.indexOf(ans), `The answer is ${ans.toLowerCase()}.`];
  }
}
Object.assign(CaveRiddles, {key: "CaveRiddles", title: "Dragon's Cave Riddles", kind: "Riddles",
  rules: "A sleepy dragon asks five riddles. Choose the answer.",
  RIDDLES: [["I have pages but I am not a tree. I tell stories. What am I?", "A book"], ["I have hands but cannot clap. What am I?", "A clock"],
    ["The more you take of me, the more you leave behind. What am I?", "Footsteps"], ["I have keys but open no locks. What am I?", "A piano"],
    ["I am full of holes but still hold water. What am I?", "A sponge"], ["I go up but never come down. What am I?", "Your age"],
    ["I have a neck but no head. What am I?", "A bottle"], ["I can fill a room but take up no space. What am I?", "Light"],
    ["I have a ring but no finger. What am I?", "A bell"], ["I run but have no legs, and I have a bed but never sleep. What am I?", "A river"],
    ["What has one eye but cannot see?", "A needle"], ["What gets wetter the more it dries?", "A towel"]]});

// 15
class DragonHoard extends MiniGame {
  constructor(rng, level) { super(rng, level); this.wake = {1: 0.12, 2: 0.2, 3: 0.25}[this.difficulty]; this.night = 1; this.bag = 0; this.total = 0; }
  prompt() { return `Night ${this.night} of 5. Gold in your bag tonight: ${this.bag}. Gold safe at home: ${this.total}.`; }
  options() { return ["Grab more gold"].concat(this.bag ? [`Sneak home with ${this.bag} gold`] : []); }
  endNight(text) {
    this.night++; this.bag = 0;
    if (this.night > 5) return this.finish(`${text} The five nights are over. You brought home ${this.total} gold.`);
    return text;
  }
  choose(i) {
    if (i === 1) { this.total += this.bag; return this.endNight(`You tiptoe home with ${this.bag} gold.`); }
    if (this.rng.random() < this.wake) return this.endNight(`The dragon wakes up and roars! You drop ${this.bag} gold and run.`);
    const grab = this.rng.randint(1, 6);
    this.bag += grab;
    return `You grab ${grab} gold. The dragon is still snoring.`;
  }
  stars() { return !this.done ? 0 : this.total >= 25 ? 3 : this.total >= 15 ? 2 : this.total >= 8 ? 1 : 0; }
}
Object.assign(DragonHoard, {key: "DragonHoard", title: "The Sleeping Dragon's Hoard", kind: "Push your luck",
  rules: "Five nights. Each night you sneak into the dragon's cave and grab gold, a handful at a time. Sneak home to keep it. But each grab may wake the dragon, and then you drop everything from that night. Bring home 25 gold for three stars."});

// 16
class GardenShapes extends QuizGame {
  makeRound() {
    const shapes = GardenShapes.SHAPES, names = Object.keys(shapes);
    const name = this.rng.choice(names), sides = shapes[name];
    if (this.rng.random() < 0.5) {
      const opts = this.rng.shuffle(this.rng.sample(names.filter(s => s !== name), 2).concat([name]));
      return [`A flower bed has ${sides} straight sides and ${sides} corners. What shape is it?`, opts, opts.indexOf(name), `A ${name.toLowerCase()} has ${sides} sides.`];
    }
    const opts = this.rng.shuffle(this.rng.sample(Object.values(shapes).filter(v => v !== sides), 2).concat([sides]));
    return [`How many corners does a ${name.toLowerCase()} have?`, opts.map(String), opts.indexOf(sides), `A ${name.toLowerCase()} has ${sides} corners.`];
  }
}
Object.assign(GardenShapes, {key: "GardenShapes", title: "Garden Shape Hunt", kind: "Shapes",
  rules: "The palace gardener shaped the flower beds. Answer five shape questions.",
  SHAPES: {Triangle: 3, Square: 4, Pentagon: 5, Hexagon: 6, Octagon: 8}});

// 17
class Clockmaker extends QuizGame {
  makeRound() {
    const say = h => `${h} o'clock`;
    const start = this.rng.randint(1, 12), hours = this.rng.randint(1, {1: 3, 2: 6, 3: 11}[this.difficulty]), later = this.rng.random() < 0.6;
    const end = ((((start - 1 + (later ? hours : -hours)) % 12) + 12) % 12) + 1;
    const near = [...new Set([-2, -1, 1, 2].map(d => ((((end - 1 + d) % 12) + 12) % 12) + 1))].filter(v => v !== end);
    const opts = this.rng.shuffle(this.rng.sample(near, 2).concat([end]));
    return [`The clock shows ${say(start)}. What time is it ${plural(hours, "hour")} ${later ? "later" : "earlier"}?`,
      opts.map(say), opts.indexOf(end), `It is ${say(end)}.`];
  }
}
Object.assign(Clockmaker, {key: "Clockmaker", title: "Clockmaker's Minute", kind: "Telling time",
  rules: "The clockmaker moves the hands of a twelve hour clock. Answer five time puzzles."});

// 18
class HotAndCold extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    [this.size, this.limit] = {1: [4, 12], 2: [5, 14], 3: [6, 18]}[this.difficulty];
    this.rules = HotAndCold.rules.replace("five by five", {4: "four by four", 5: "five by five", 6: "six by six"}[this.size]).replace("14 turns", `${this.limit} turns`);
    const cells = [];
    for (let r = 0; r < this.size; r++) for (let c = 0; c < this.size; c++) if (r || c) cells.push([r, c]);
    this.treasure = this.rng.choice(cells); this.pos = [0, 0]; this.turns = 0; this.found = false;
  }
  distance(p) { return Math.abs(p[0] - this.treasure[0]) + Math.abs(p[1] - this.treasure[1]); }
  ways() {
    const [r, c] = this.pos;
    return DIRECTIONS.filter(d => r + STEP[d][0] >= 0 && r + STEP[d][0] < this.size && c + STEP[d][1] >= 0 && c + STEP[d][1] < this.size);
  }
  prompt() { return `You stand in row ${this.pos[0] + 1}, column ${this.pos[1] + 1}. Turns left: ${this.limit - this.turns}.`; }
  options() { return this.ways().map(w => `Walk ${w.toLowerCase()}`).concat(["Dig here"]); }
  choose(i) {
    this.turns++;
    const ways = this.ways();
    let text;
    if (i === ways.length) {
      if (this.distance(this.pos) === 0) { this.found = true; return this.finish(`Your spade hits a chest! Treasure found in ${this.turns} turns.`); }
      text = "Only dirt here.";
    } else {
      const d = ways[i], before = this.distance(this.pos);
      this.pos = [this.pos[0] + STEP[d][0], this.pos[1] + STEP[d][1]];
      const after = this.distance(this.pos);
      const feel = after === 0 ? "Very hot! You feel something under your feet." : after < before ? "Warmer!" : "Colder.";
      text = `You walk ${d.toLowerCase()}. ${feel}`;
    }
    if (this.turns >= this.limit) return this.finish(`${text} Out of turns. The treasure was in row ${this.treasure[0] + 1}, column ${this.treasure[1] + 1}.`);
    return text;
  }
  stars() { return !this.found ? 0 : this.turns <= this.limit - 5 ? 3 : this.turns <= this.limit - 2 ? 2 : 1; }
}
Object.assign(HotAndCold, {key: "HotAndCold", title: "Hot and Cold Treasure", kind: "Search the field",
  rules: "A treasure is buried in a five by five field. You start in the north-west corner. Walk and listen: warmer means closer, colder means farther. Dig when you think you are on it. You have 14 turns."});

// 19
class HelpfulPotion extends MiniGame {
  constructor(rng, level) { super(rng, level); this.targetRange = {1: [5, 10], 2: [8, 15], 3: [12, 22]}[this.difficulty]; this.potion = 0; this.points = 0; this.newPotion(); }
  newPotion() {
    this.spoons = this.rng.choice([[1, 3, 4], [1, 4, 5], [2, 3, 5], [1, 2, 5], [1, 5, 6]]);
    this.target = this.rng.randint(...this.targetRange); this.level = 0; this.used = 0;
    const best = [0];
    for (let t = 1; t <= this.target; t++) {
      best[t] = 99;
      for (const s of this.spoons) if (s <= t) best[t] = Math.min(best[t], best[t - s] + 1);
    }
    this.best = best[this.target];
  }
  prompt() { return `Potion ${this.potion + 1} of 3. The recipe needs exactly ${this.target} drops. The cauldron holds ${this.level}. Spoonfuls used: ${this.used}.`; }
  options() { return this.spoons.map(s => `Add ${plural(s, "drop")}`); }
  nextPotion(text) {
    this.potion++;
    if (this.potion === 3) return this.finish(`${text} All three potions are done. Points: ${this.points} of 6.`);
    this.newPotion();
    return text;
  }
  choose(i) {
    this.level += this.spoons[i]; this.used++;
    if (this.level > this.target) return this.nextPotion(`Too much! ${this.level} drops is over ${this.target}. The potion fizzles.`);
    if (this.level === this.target) {
      if (this.used <= this.best) { this.points += 2; return this.nextPotion(`Exactly ${this.target} drops in only ${this.used} spoonfuls. Perfect potion, 2 points.`); }
      this.points += 1;
      return this.nextPotion(`Exactly ${this.target} drops in ${this.used} spoonfuls. Good potion, 1 point. It could be done in ${this.best}.`);
    }
    return `The cauldron now holds ${this.level} drops.`;
  }
  stars() { return !this.done ? 0 : this.points === 6 ? 3 : this.points >= 4 ? 2 : this.points >= 2 ? 1 : 0; }
}
Object.assign(HelpfulPotion, {key: "PotionMeasure", title: "The Helpful Potion", kind: "Exact amounts",
  rules: "Fill the cauldron to exactly the right number of drops using three spoons of different sizes. If you go over, the potion spoils. Fewer spoonfuls earn more points. Three potions."});

// 20
class CardPairs extends MiniGame {
  constructor(rng, level) {
    super(rng, level);
    this.pairs = {1: 3, 2: 4, 3: 5}[this.difficulty];
    const n = this.pairs * 2, words = {3: "three", 4: "four", 5: "five", 6: "Six", 8: "Eight", 10: "Ten"};
    this.rules = `${words[n]} cards lie face down, numbered 1 to ${n}. Turn over two cards each turn. If they match, they stay face up. Find all ${words[this.pairs]} pairs in as few turns as you can.`;
    const pics = this.rng.sample(["crown", "rose", "key", "dragon", "harp", "moon"], this.pairs);
    this.cards = this.rng.shuffle(pics.concat(pics)); this.matched = new Set(); this.first = null; this.turns = 0;
  }
  hidden() { const h = []; for (let k = 0; k < this.pairs * 2; k++) if (!this.matched.has(k) && k !== this.first) h.push(k); return h; }
  prompt() {
    if (this.first === null) return `Turn ${this.turns + 1}. Pairs found: ${this.matched.size / 2} of ${this.pairs}. Choose the first card.`;
    return `Card ${this.first + 1} shows a ${this.cards[this.first]}. Choose the second card.`;
  }
  options() { return this.hidden().map(k => `Card ${k + 1}`); }
  choose(i) {
    const k = this.hidden()[i];
    if (this.first === null) { this.first = k; return `Card ${k + 1} is a ${this.cards[k]}.`; }
    const a = this.first; this.first = null; this.turns++;
    if (this.cards[a] === this.cards[k]) {
      this.matched.add(a); this.matched.add(k);
      const text = `Card ${k + 1} is also a ${this.cards[k]}. A match!`;
      if (this.matched.size === this.pairs * 2) return this.finish(`${text} All pairs found in ${this.turns} turns.`);
      return text;
    }
    return `Card ${k + 1} is a ${this.cards[k]}. No match. Card ${a + 1} was a ${this.cards[a]}. Both turn face down.`;
  }
  stars() { return !this.done ? 0 : this.turns <= this.pairs + 2 ? 3 : this.turns <= this.pairs + 5 ? 2 : 1; }
}
Object.assign(CardPairs, {key: "MemoryPairs", title: "Queen Sweetpea's Card Pairs", kind: "Matching pairs",
  rules: "Eight cards lie face down, numbered 1 to 8. Turn over two cards each turn. If they match, they stay face up. Find all four pairs in as few turns as you can."});

const MINI_GAMES = [TweetyEcho, CarrotCount, RhymeRace, CompassTrail, WizardNumber, DragonGems, CornMaze, LetterLantern,
  UnicornHoofbeat, OgrePockets, BellTowerCode, OddOneOut, BookSort, CaveRiddles, DragonHoard, GardenShapes, Clockmaker,
  HotAndCold, HelpfulPotion, CardPairs];

if (typeof module !== "undefined") module.exports = {MINI_GAMES, Rng, QuizGame};
