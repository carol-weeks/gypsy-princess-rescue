"""Twenty mini games for The Gypsy Princess Rescue.

Copyright (C) 2026 Carol.
This program is free software under the GNU General Public License,
version 3 or (at your option) any later version. See LICENSE.

Every game is plain text plus a short list of choices, so it works the same
with a screen reader, with the keyboard, or with a mouse. Nothing here uses
GTK, which keeps the rules easy to test.

Each game is made with GameClass(rng, level). The level is 1 (Little Princess,
ages 5 to 7), 2 (Brave Princess, ages 8 to 12, the classic games) or 3 (Royal
Princess, ages 13 to adult). Level 2 plays exactly as the games always have.

Each game offers:
  rules         the rules for this level
  prompt()      the text to show or read now
  options()     the labels of the choices
  choose(i)     play choice i; returns feedback text
  done          True when the game is over
  stars()       0 to 3 stars once the game is over
"""

import random
from collections import deque

DIRECTIONS = ["North", "East", "South", "West"]
STEP = {"North": (-1, 0), "East": (0, 1), "South": (1, 0), "West": (0, -1)}


def spoken_list(items):
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def number_choices(rng, answer, spread=2, low=0):
    """The answer plus two nearby wrong numbers, shuffled."""
    pool = [answer + d for d in range(-spread, spread + 1) if d != 0 and answer + d >= low]
    picks = rng.sample(pool, 2) + [answer]
    rng.shuffle(picks)
    return [str(p) for p in picks], picks.index(answer)


class MiniGame:
    title = ""
    kind = ""
    rules = ""

    def __init__(self, rng=None, level=2):
        self.rng = rng or random.Random()
        self.difficulty = level if level in (1, 2, 3) else 2
        self.done = False
        self.final = ""

    def stars(self):
        return 0

    def finish(self, text):
        self.done = True
        self.final = text
        return text


class QuizGame(MiniGame):
    """Several rounds of one question each, made fresh every time."""

    rounds_total = 5
    ROUNDS = {1: 4, 2: 5, 3: 6}
    NUMBER_WORDS = {4: "four", 5: "five", 6: "six"}

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.rounds_total = self.ROUNDS[self.difficulty]
        word = self.NUMBER_WORDS[self.rounds_total]
        self.rules = type(self).rules.replace("Five", word.capitalize()).replace("five", word)
        self.round = 0
        self.score = 0
        self.current = self.make_round()

    def make_round(self):
        raise NotImplementedError

    def prompt(self):
        question = self.current[0]
        return f"Round {self.round + 1} of {self.rounds_total}. {question}"

    def options(self):
        return list(self.current[1])

    def choose(self, i):
        question, options, answer, why = self.current
        if i == answer:
            self.score += 1
            text = f"Correct. {why}"
        else:
            text = f"Not this time. The answer is {options[answer]}. {why}"
        self.round += 1
        if self.round >= self.rounds_total:
            return self.finish(f"{text} Game over. You got {self.score} of {self.rounds_total} right.")
        self.current = self.make_round()
        return text

    def stars(self):
        part = self.score / self.rounds_total
        return 3 if part == 1 else 2 if part >= 0.75 else 1 if part >= 0.4 else 0


# 1 ---------------------------------------------------------------------------
class BellTowerEcho(MiniGame):
    title = "Tweety's Echo"
    kind = "Memory sequence"
    rules = ("Tweety Bird sings back a list of sounds. Remember them, choose I am ready, "
             "then choose the sounds in the same order. The list grows from three to five sounds.")
    SOUNDS = ["Bell", "Bird", "Drum", "Harp"]

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.first_length = 1 + self.difficulty
        words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
        self.rules = type(self).rules.replace(
            "from three to five", f"from {words[self.first_length]} to {words[self.first_length + 2]}")
        self.level = 0
        self.score = 0
        self.new_level()

    def new_level(self):
        self.sequence = [self.rng.choice(self.SOUNDS) for _ in range(self.first_length + self.level)]
        self.showing = True
        self.position = 0

    def prompt(self):
        if self.showing:
            return (f"Level {self.level + 1} of 3. Remember these {len(self.sequence)} sounds in order: "
                    f"{spoken_list(s.lower() for s in self.sequence)}. Choose I am ready when you have them.")
        return f"Which sound was number {self.position + 1} of {len(self.sequence)}?"

    def options(self):
        return ["I am ready"] if self.showing else list(self.SOUNDS)

    def choose(self, i):
        if self.showing:
            self.showing = False
            return "The sounds fade away."
        if self.SOUNDS[i] == self.sequence[self.position]:
            self.position += 1
            if self.position < len(self.sequence):
                return f"Yes, {self.SOUNDS[i].lower()}."
            self.score += 1
            text = "You repeated the whole echo."
        else:
            text = (f"That was not it. Sound {self.position + 1} was {self.sequence[self.position].lower()}. "
                    f"The whole list was {spoken_list(s.lower() for s in self.sequence)}.")
        self.level += 1
        if self.level == 3:
            return self.finish(f"{text} Game over. You finished {self.score} of 3 levels.")
        self.new_level()
        return text

    def stars(self):
        return self.score


# 2 ---------------------------------------------------------------------------
class CarrotCount(QuizGame):
    title = "Bugs Bunny's Carrot Count"
    kind = "Adding and taking away"
    rules = "Bugs Bunny counts his carrots five times. Choose the right number."

    def make_round(self):
        a = self.rng.randint(*{1: (1, 6), 2: (3, 15), 3: (10, 40)}[self.difficulty])
        b = self.rng.randint(*{1: (1, 4), 2: (1, 9), 3: (5, 20)}[self.difficulty])
        if self.rng.random() < 0.5:
            q = f"Bugs Bunny has {a} carrots and finds {b} more. How many carrots does he have?"
            ans, why = a + b, f"{a} plus {b} is {a + b}."
        else:
            a += b
            q = f"Bugs Bunny has {a} carrots. Daffy Duck takes {b}. How many are left?"
            ans, why = a - b, f"{a} take away {b} is {a - b}."
        opts, idx = number_choices(self.rng, ans)
        return q, opts, idx, why


# 3 ---------------------------------------------------------------------------
class RhymeRace(QuizGame):
    title = "Daffy's Rhyme Race"
    kind = "Word game"
    rules = "Daffy Duck says a word. Choose the word that rhymes with it. Five rounds."
    PAIRS = [("moon", "spoon"), ("cat", "hat"), ("king", "ring"), ("bell", "shell"),
             ("tree", "bee"), ("light", "night"), ("cake", "lake"), ("rose", "nose"),
             ("boat", "coat"), ("star", "jar"), ("gold", "cold"), ("crown", "town"),
             ("frog", "log"), ("rain", "train")]

    def make_round(self):
        word, rhyme = self.rng.choice(self.PAIRS)
        others = [p[0] for p in self.PAIRS if p[0] != word]
        opts = self.rng.sample(others, 2) + [rhyme]
        self.rng.shuffle(opts)
        return (f"Which word rhymes with {word}?", [o.capitalize() for o in opts],
                opts.index(rhyme), f"{word.capitalize()} and {rhyme} rhyme.")


# 4 ---------------------------------------------------------------------------
class CompassTrail(QuizGame):
    title = "The Compass Trail"
    kind = "Directions"
    rules = ("You start facing one direction and make some turns. "
             "Work out which way you face at the end. Five rounds.")
    TURNS = {"turn right": 1, "turn left": -1, "turn around": 2}

    def make_round(self):
        start = self.rng.randrange(4)
        lo, hi = {1: (1, 2), 2: (2, 3), 3: (3, 4)}[self.difficulty]
        turns = [self.rng.choice(list(self.TURNS)) for _ in range(self.rng.randint(lo, hi))]
        end = (start + sum(self.TURNS[t] for t in turns)) % 4
        q = (f"You face {DIRECTIONS[start].lower()}. You {spoken_list(turns)}. "
             "Which way do you face now?")
        return q, list(DIRECTIONS), end, f"You end facing {DIRECTIONS[end].lower()}."


# 5 ---------------------------------------------------------------------------
class WizardNumber(MiniGame):
    title = "The Wizard's Number"
    kind = "Higher or lower"
    rules = ("The wizard thinks of a number from 1 to 50. Pick a guess; he tells you "
             "higher or lower. You have 7 guesses. Picking from the middle is a good plan.")
    LIMIT = 7

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        top = {1: 20, 2: 50, 3: 100}[self.difficulty]
        self.LIMIT = {1: 6, 2: 7, 3: 8}[self.difficulty]
        self.rules = (f"The wizard thinks of a number from 1 to {top}. Pick a guess; he tells you "
                      f"higher or lower. You have {self.LIMIT} guesses. Picking from the middle is a good plan.")
        self.secret = self.rng.randint(1, top)
        self.low, self.high = 1, top
        self.guesses = 0
        self.found = False

    def prompt(self):
        return (f"The number is from {self.low} to {self.high}. "
                f"Guesses left: {self.LIMIT - self.guesses}. Choose a guess.")

    def candidates(self):
        span = self.high - self.low
        if span < 5:
            return list(range(self.low, self.high + 1))
        return sorted({self.low + round(span * k / 4) for k in range(5)})

    def options(self):
        return [str(n) for n in self.candidates()]

    def choose(self, i):
        guess = self.candidates()[i]
        self.guesses += 1
        if guess == self.secret:
            self.found = True
            return self.finish(f"{guess} is right! You found it in {self.guesses} guesses.")
        if guess < self.secret:
            self.low = guess + 1
            text = f"{guess} is too low. Go higher."
        else:
            self.high = guess - 1
            text = f"{guess} is too high. Go lower."
        if self.guesses >= self.LIMIT:
            return self.finish(f"{text} No guesses left. The number was {self.secret}.")
        return text

    def stars(self):
        if not self.found:
            return 0
        return 3 if self.guesses <= self.LIMIT - 3 else 2 if self.guesses <= self.LIMIT - 1 else 1


# 6 ---------------------------------------------------------------------------
class DragonGems(MiniGame):
    title = "The Dragon's Gems"
    kind = "Strategy against the dragon"
    rules = ("Fifteen gems lie on the table. You and the dragon take turns taking 1, 2 or 3 gems. "
             "Whoever takes the last gem wins. You go first.")

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.gems = {1: 13, 2: 15, 3: 17}[self.difficulty]
        self.careless = {1: 0.6, 2: 0.25, 3: 0.0}[self.difficulty]
        words = {13: "Thirteen", 15: "Fifteen", 17: "Seventeen"}
        self.rules = type(self).rules.replace("Fifteen", words[self.gems])
        self.won = False

    def prompt(self):
        return f"{self.gems} gems are left. How many will you take?"

    def options(self):
        return [f"Take {n} gem" + ("s" if n > 1 else "") for n in range(1, min(3, self.gems) + 1)]

    def choose(self, i):
        take = i + 1
        self.gems -= take
        if self.gems == 0:
            self.won = True
            return self.finish(f"You take {take} and grab the last gem. You beat the dragon!")
        best = self.gems % 4
        if best == 0 or self.rng.random() < self.careless:
            dragon = self.rng.randint(1, min(3, self.gems))
        else:
            dragon = best
        self.gems -= dragon
        text = f"You take {take}. The dragon takes {dragon}."
        if self.gems == 0:
            return self.finish(f"{text} The dragon took the last gem and wins. "
                               "Tip: try to leave the dragon a number of gems that divides by four.")
        return text

    def stars(self):
        return 3 if self.won else 0


# 7 ---------------------------------------------------------------------------
class CornMaze(MiniGame):
    title = "The Corn Maze"
    kind = "Maze walk"
    rules = ("You start in the north-west corner of a four by four corn maze. The exit is in the "
             "south-east corner. Each step, you hear which ways are open. Find the exit.")
    SIZE = 4

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.SIZE = n = {1: 3, 2: 4, 3: 5}[self.difficulty]
        words = {3: "three by three", 4: "four by four", 5: "five by five"}
        self.rules = type(self).rules.replace("four by four", words[n])
        self.open = {(r, c): set() for r in range(n) for c in range(n)}
        stack, seen = [(0, 0)], {(0, 0)}
        while stack:
            r, c = stack[-1]
            nexts = [(d, (r + dr, c + dc)) for d, (dr, dc) in STEP.items()
                     if 0 <= r + dr < n and 0 <= c + dc < n and (r + dr, c + dc) not in seen]
            if not nexts:
                stack.pop()
                continue
            d, cell = self.rng.choice(nexts)
            back = DIRECTIONS[(DIRECTIONS.index(d) + 2) % 4]
            self.open[(r, c)].add(d)
            self.open[cell].add(back)
            seen.add(cell)
            stack.append(cell)
        self.pos = (0, 0)
        self.steps = 0
        self.best = self.shortest()

    def shortest(self):
        goal = (self.SIZE - 1, self.SIZE - 1)
        dist = {(0, 0): 0}
        queue = deque([(0, 0)])
        while queue:
            cell = queue.popleft()
            for d in self.open[cell]:
                nxt = (cell[0] + STEP[d][0], cell[1] + STEP[d][1])
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
        return dist[goal]

    def ways(self):
        return [d for d in DIRECTIONS if d in self.open[self.pos]]

    def prompt(self):
        r, c = self.pos
        return (f"You are in row {r + 1}, column {c + 1}. Steps taken: {self.steps}. "
                f"Paths open to the {spoken_list(w.lower() for w in self.ways())}.")

    def options(self):
        return [f"Walk {w.lower()}" for w in self.ways()]

    def choose(self, i):
        d = self.ways()[i]
        self.pos = (self.pos[0] + STEP[d][0], self.pos[1] + STEP[d][1])
        self.steps += 1
        if self.pos == (self.SIZE - 1, self.SIZE - 1):
            return self.finish(f"You walk {d.lower()} and step out of the maze in {self.steps} steps. "
                               f"The shortest way was {self.best} steps.")
        if len(self.open[self.pos]) == 1:
            return f"You walk {d.lower()}. It is a dead end."
        return f"You walk {d.lower()}."

    def stars(self):
        if not self.done:
            return 0
        return 3 if self.steps <= self.best + 2 else 2 if self.steps <= self.best * 2 else 1


# 8 ---------------------------------------------------------------------------
class LetterLantern(MiniGame):
    title = "Letter Lanterns"
    kind = "Guess the word"
    rules = ("A hidden word lights up one letter at a time. Each turn, choose a letter. "
             "Six wrong letters and the lanterns go out.")
    WORDS = [("castle", "a place where a king lives"), ("dragon", "a creature with wings"),
             ("garden", "a place where flowers grow"), ("lantern", "it gives light"),
             ("forest", "many trees together"), ("unicorn", "a horse with one horn"),
             ("potion", "a magic drink"), ("meadow", "a grassy field"),
             ("bridge", "you cross a river on it"), ("crown", "a queen wears it")]
    LETTERS = "abcdefghijklmnopqrstuvwxyz"

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.allowed = {1: 8, 2: 6, 3: 5}[self.difficulty]
        words = {8: "Eight", 6: "Six", 5: "Five"}
        self.rules = type(self).rules.replace("Six wrong", f"{words[self.allowed]} wrong")
        self.word, self.hint = self.rng.choice(self.WORDS)
        self.guessed = set()
        self.misses = 0
        self.new_offer()

    def new_offer(self):
        unused = [ch for ch in self.LETTERS if ch not in self.guessed]
        good = [ch for ch in unused if ch in self.word]
        bad = [ch for ch in unused if ch not in self.word]
        offer = self.rng.sample(good, 1) if good else []
        rest = [ch for ch in unused if ch not in offer]
        offer += self.rng.sample(rest, min(4, len(rest)))
        if not good and bad:
            offer = self.rng.sample(bad, min(5, len(bad)))
        self.offer = sorted(offer)

    def shown(self):
        return ", ".join(ch.upper() if ch in self.guessed else "blank" for ch in self.word)

    def prompt(self):
        return (f"Clue: {self.hint}. The word has {len(self.word)} letters: {self.shown()}. "
                f"Wrong letters left: {self.allowed - self.misses}. Choose a letter.")

    def options(self):
        return [ch.upper() for ch in self.offer]

    def choose(self, i):
        ch = self.offer[i]
        self.guessed.add(ch)
        if ch in self.word:
            text = f"Yes, {ch.upper()} is in the word."
            if all(c in self.guessed for c in self.word):
                return self.finish(f"{text} The word is {self.word.upper()}. You solved it!")
        else:
            self.misses += 1
            text = f"No {ch.upper()} in this word."
            if self.misses >= self.allowed:
                return self.finish(f"{text} The lanterns went out. The word was {self.word.upper()}.")
        self.new_offer()
        return text

    def stars(self):
        if not self.done or self.misses >= self.allowed:
            return 0
        return 3 if self.misses <= 1 else 2 if self.misses <= 3 else 1


# 9 ---------------------------------------------------------------------------
class PatternPath(QuizGame):
    title = "Unicorn Hoofbeat"
    kind = "Patterns"
    rules = "The unicorns step in a pattern. Choose what comes next. Five rounds."
    WORDS = [["red", "blue"], ["sun", "moon", "star"], ["soft", "loud"], ["oak", "elm", "ash"]]

    def make_round(self):
        kind = self.rng.randrange(3)
        if kind == 0:
            start, step = self.rng.randint(1, 10), self.rng.choice([2, 3, 5, 10])
            seq = [start + step * k for k in range(4)]
            ans = start + step * 4
            opts, idx = number_choices(self.rng, ans, spread=step, low=1)
            if len(set(opts)) < 3:
                opts, idx = number_choices(self.rng, ans)
            return (f"What comes next: {', '.join(map(str, seq))}?", opts, idx,
                    f"Each step adds {step}, so {ans} is next.")
        if kind == 1:
            start = self.rng.randint(1, 3)
            seq = [start * 2 ** k for k in range(4)]
            ans = start * 16
            opts = [str(ans), str(seq[-1] + start * 4), str(ans + start * 2)]
            order = list(range(3))
            self.rng.shuffle(order)
            return (f"What comes next: {', '.join(map(str, seq))}?", [opts[o] for o in order],
                    order.index(0), f"Each number doubles, so {ans} is next.")
        words = self.rng.choice(self.WORDS)
        length = len(words) * 2 + self.rng.randint(0, len(words) - 1)
        seq = [words[k % len(words)] for k in range(length)]
        ans = words[length % len(words)]
        opts = [w.capitalize() for w in words] + (["Rain"] if len(words) == 2 else [])
        return (f"What comes next: {', '.join(seq)}?", opts,
                [w.lower() for w in opts].index(ans), f"The pattern repeats, so {ans} is next.")


# 10 --------------------------------------------------------------------------
class OgrePockets(QuizGame):
    title = "Ogre's Heavy Pockets"
    kind = "Coin puzzles"
    rules = "The ogre counts his coins in two steps. Work out how many he has. Five rounds."

    def make_round(self):
        (a0, a1), (b0, b1) = {1: ((2, 6), (1, 4)), 2: ((2, 12), (2, 9)), 3: ((10, 30), (5, 15))}[self.difficulty]
        a, b = self.rng.randint(a0, a1), self.rng.randint(b0, b1)
        c = self.rng.randint(1, a + b - 1)
        item = self.rng.choice(["a turnip", "a loaf of bread", "a lantern", "a rope", "a pie"])
        q = f"The ogre has {a} coins. He finds {b} more, then spends {c} on {item}. How many coins now?"
        ans = a + b - c
        opts, idx = number_choices(self.rng, ans)
        return q, opts, idx, f"{a} plus {b} is {a + b}, take away {c} is {ans}."


# 11 --------------------------------------------------------------------------
class BellTowerLock(MiniGame):
    title = "The Bell Tower Code"
    kind = "Code breaker"
    rules = ("The lock has a secret code of three numbers, each from 1 to 4. Enter a code one "
             "number at a time. A bell rings for each number in the right place. A chime sounds "
             "for each right number in the wrong place. You have 8 tries.")
    LIMIT = 8

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.length, self.top, self.LIMIT = {1: (3, 3, 10), 2: (3, 4, 8), 3: (4, 4, 10)}[self.difficulty]
        words = {3: "three", 4: "four"}
        self.rules = (f"The lock has a secret code of {words[self.length]} numbers, each from 1 to {self.top}. "
                      "Enter a code one number at a time. A bell rings for each number in the right place. "
                      f"A chime sounds for each right number in the wrong place. You have {self.LIMIT} tries.")
        self.code = [self.rng.randint(1, self.top) for _ in range(self.length)]
        self.entry = []
        self.tries = 0
        self.history = []
        self.opened = False

    def prompt(self):
        so_far = " ".join(map(str, self.entry)) if self.entry else "nothing yet"
        past = (" Earlier tries: " + "; ".join(self.history) + ".") if self.history else ""
        return (f"Try {self.tries + 1} of {self.LIMIT}. Number {len(self.entry) + 1} of {self.length}. "
                f"Entered so far: {so_far}.{past}")

    def options(self):
        return [str(n) for n in range(1, self.top + 1)] + (["Erase last number"] if self.entry else [])

    def choose(self, i):
        if i == self.top:
            self.entry.pop()
            return "Erased."
        self.entry.append(i + 1)
        if len(self.entry) < self.length:
            return f"{i + 1}."
        guess, self.entry = self.entry, []
        self.tries += 1
        bells = sum(g == c for g, c in zip(guess, self.code))
        common = sum(min(guess.count(n), self.code.count(n)) for n in range(1, self.top + 1))
        chimes = common - bells
        said = " ".join(map(str, guess))
        if bells == self.length:
            self.opened = True
            return self.finish(f"{said}: {'three' if self.length == 3 else 'four'} bells! The lock opens after {self.tries} tries.")
        text = (f"{said}: {bells} bell" + ("" if bells == 1 else "s") +
                f" and {chimes} chime" + ("" if chimes == 1 else "s") + ".")
        self.history.append(text.rstrip("."))
        if self.tries >= self.LIMIT:
            return self.finish(f"{text} The lock stays shut. The code was {' '.join(map(str, self.code))}.")
        return text

    def stars(self):
        if not self.opened:
            return 0
        return 3 if self.tries <= self.LIMIT // 2 else 2 if self.tries <= self.LIMIT * 3 // 4 else 1


# 12 --------------------------------------------------------------------------
class OddOneOut(QuizGame):
    title = "Odd One Out at the Fair"
    kind = "Sorting into groups"
    rules = "Four things are on the fair table. Three belong together. Choose the odd one out. Five rounds."
    GROUPS = {
        "animals": ["fox", "deer", "owl", "rabbit", "badger", "horse"],
        "tools": ["hammer", "saw", "chisel", "shovel", "rake"],
        "fruits": ["apple", "pear", "plum", "cherry", "grape"],
        "colors": ["red", "green", "purple", "yellow", "blue"],
        "instruments": ["harp", "flute", "drum", "lute", "fiddle"],
        "weather": ["rain", "snow", "fog", "wind", "hail"],
    }

    def make_round(self):
        same, odd = self.rng.sample(list(self.GROUPS), 2)
        three = self.rng.sample(self.GROUPS[same], 3)
        odd_one = self.rng.choice(self.GROUPS[odd])
        opts = three + [odd_one]
        self.rng.shuffle(opts)
        return ("Which one does not belong?", [o.capitalize() for o in opts], opts.index(odd_one),
                f"The others are {same}. {odd_one.capitalize()} is one of the {odd}.")


# 13 --------------------------------------------------------------------------
class LibraryShelf(MiniGame):
    title = "Marigold's Book Sort"
    kind = "Alphabetical order"
    rules = ("Help Marigold put four books on the shelf in alphabetical order. Each turn, choose the book that "
             "comes next. Three shelves to fill.")
    BOOKS = ["Apples", "Bees", "Castles", "Dragons", "Eagles", "Ferns", "Giants", "Harps",
             "Islands", "Jewels", "Knights", "Lanterns", "Maps", "Nests", "Owls", "Ponies",
             "Queens", "Rivers", "Stars", "Towers", "Unicorns", "Violets", "Wolves"]

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.per_shelf = {1: 3, 2: 4, 3: 5}[self.difficulty]
        words = {3: "three", 4: "four", 5: "five"}
        self.rules = type(self).rules.replace("four books", f"{words[self.per_shelf]} books")
        self.shelf_no = 0
        self.mistakes = 0
        self.new_shelf()

    def new_shelf(self):
        self.left = self.rng.sample(self.BOOKS, self.per_shelf)
        self.placed = []

    def prompt(self):
        on = ("On the shelf: " + ", ".join(self.placed) + ". ") if self.placed else ""
        return (f"Shelf {self.shelf_no + 1} of 3. {on}Which book comes next in alphabetical order?")

    def options(self):
        return list(self.left)

    def choose(self, i):
        pick = self.left[i]
        right = min(self.left)
        if pick == right:
            text = f"{pick} goes on the shelf."
        else:
            self.mistakes += 1
            text = f"Not yet. {right} comes before {pick}, so {right} goes on the shelf."
        self.left.remove(right)
        self.placed.append(right)
        if len(self.left) == 1:
            self.placed.append(self.left.pop())
            text += f" {self.placed[-1]} goes last. Shelf done: {', '.join(self.placed)}."
            self.shelf_no += 1
            if self.shelf_no == 3:
                return self.finish(f"{text} All shelves filled with {self.mistakes} mistakes.")
            self.new_shelf()
        return text

    def stars(self):
        if not self.done:
            return 0
        return 3 if self.mistakes == 0 else 2 if self.mistakes <= 2 else 1 if self.mistakes <= 4 else 0


# 14 --------------------------------------------------------------------------
class CaveRiddles(QuizGame):
    title = "Dragon's Cave Riddles"
    kind = "Riddles"
    rules = "A sleepy dragon asks five riddles. Choose the answer."
    RIDDLES = [
        ("I have pages but I am not a tree. I tell stories. What am I?", "A book"),
        ("I have hands but cannot clap. What am I?", "A clock"),
        ("The more you take of me, the more you leave behind. What am I?", "Footsteps"),
        ("I have keys but open no locks. What am I?", "A piano"),
        ("I am full of holes but still hold water. What am I?", "A sponge"),
        ("I go up but never come down. What am I?", "Your age"),
        ("I have a neck but no head. What am I?", "A bottle"),
        ("I can fill a room but take up no space. What am I?", "Light"),
        ("I have a ring but no finger. What am I?", "A bell"),
        ("I run but have no legs, and I have a bed but never sleep. What am I?", "A river"),
        ("What has one eye but cannot see?", "A needle"),
        ("What gets wetter the more it dries?", "A towel"),
    ]

    def make_round(self):
        used = getattr(self, "used", set())
        self.used = used
        q, ans = self.rng.choice([r for r in self.RIDDLES if r[0] not in used])
        used.add(q)
        others = self.rng.sample([r[1] for r in self.RIDDLES if r[1] != ans], 2)
        opts = others + [ans]
        self.rng.shuffle(opts)
        return q, opts, opts.index(ans), f"The answer is {ans.lower()}."


# 15 --------------------------------------------------------------------------
class DragonHoard(MiniGame):
    title = "The Sleeping Dragon's Hoard"
    kind = "Push your luck"
    rules = ("Five nights. Each night you sneak into the dragon's cave and grab gold, a handful at a "
             "time. Sneak home to keep it. But each grab may wake the dragon, and then you drop "
             "everything from that night. Bring home 25 gold for three stars.")

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.wake = {1: 0.12, 2: 0.2, 3: 0.25}[self.difficulty]
        self.night = 1
        self.bag = 0
        self.total = 0

    def prompt(self):
        return (f"Night {self.night} of 5. Gold in your bag tonight: {self.bag}. "
                f"Gold safe at home: {self.total}.")

    def options(self):
        return ["Grab more gold"] + ([f"Sneak home with {self.bag} gold"] if self.bag else [])

    def end_night(self, text):
        self.night += 1
        self.bag = 0
        if self.night > 5:
            return self.finish(f"{text} The five nights are over. You brought home {self.total} gold.")
        return text

    def choose(self, i):
        if i == 1:
            self.total += self.bag
            return self.end_night(f"You tiptoe home with {self.bag} gold.")
        if self.rng.random() < self.wake:
            return self.end_night(f"The dragon wakes up and roars! You drop {self.bag} gold and run.")
        grab = self.rng.randint(1, 6)
        self.bag += grab
        return f"You grab {grab} gold. The dragon is still snoring."

    def stars(self):
        if not self.done:
            return 0
        return 3 if self.total >= 25 else 2 if self.total >= 15 else 1 if self.total >= 8 else 0


# 16 --------------------------------------------------------------------------
class GardenShapes(QuizGame):
    title = "Garden Shape Hunt"
    kind = "Shapes"
    rules = "The palace gardener shaped the flower beds. Answer five shape questions."
    SHAPES = {"Triangle": 3, "Square": 4, "Pentagon": 5, "Hexagon": 6, "Octagon": 8}

    def make_round(self):
        name = self.rng.choice(list(self.SHAPES))
        sides = self.SHAPES[name]
        if self.rng.random() < 0.5:
            others = self.rng.sample([s for s in self.SHAPES if s != name], 2)
            opts = others + [name]
            self.rng.shuffle(opts)
            return (f"A flower bed has {sides} straight sides and {sides} corners. What shape is it?",
                    opts, opts.index(name), f"A {name.lower()} has {sides} sides.")
        wrong = self.rng.sample([v for v in self.SHAPES.values() if v != sides], 2)
        opts = wrong + [sides]
        self.rng.shuffle(opts)
        return (f"How many corners does a {name.lower()} have?", [str(o) for o in opts],
                opts.index(sides), f"A {name.lower()} has {sides} corners.")


# 17 --------------------------------------------------------------------------
class Clockmaker(QuizGame):
    title = "Clockmaker's Minute"
    kind = "Telling time"
    rules = "The clockmaker moves the hands of a twelve hour clock. Answer five time puzzles."

    @staticmethod
    def say(h):
        return f"{h} o'clock"

    def make_round(self):
        start = self.rng.randint(1, 12)
        hours = self.rng.randint(1, {1: 3, 2: 6, 3: 11}[self.difficulty])
        later = self.rng.random() < 0.6
        end = (start - 1 + (hours if later else -hours)) % 12 + 1
        q = (f"The clock shows {self.say(start)}. What time is it {hours} hour"
             f"{'' if hours == 1 else 's'} {'later' if later else 'earlier'}?")
        near = sorted({(end - 1 + d) % 12 + 1 for d in (-2, -1, 1, 2)} - {end})
        opts = self.rng.sample(near, 2) + [end]
        self.rng.shuffle(opts)
        return q, [self.say(o) for o in opts], opts.index(end), f"It is {self.say(end)}."


# 18 --------------------------------------------------------------------------
class HotAndCold(MiniGame):
    title = "Hot and Cold Treasure"
    kind = "Search the field"
    rules = ("A treasure is buried in a five by five field. You start in the north-west corner. "
             "Walk and listen: warmer means closer, colder means farther. Dig when you think you "
             "are on it. You have 14 turns.")
    SIZE = 5
    LIMIT = 14

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.SIZE, self.LIMIT = {1: (4, 12), 2: (5, 14), 3: (6, 18)}[self.difficulty]
        words = {4: "four by four", 5: "five by five", 6: "six by six"}
        self.rules = (type(self).rules.replace("five by five", words[self.SIZE])
                      .replace("14 turns", f"{self.LIMIT} turns"))
        cells = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE) if (r, c) != (0, 0)]
        self.treasure = self.rng.choice(cells)
        self.pos = (0, 0)
        self.turns = 0
        self.found = False

    def distance(self, p):
        return abs(p[0] - self.treasure[0]) + abs(p[1] - self.treasure[1])

    def ways(self):
        r, c = self.pos
        return [d for d in DIRECTIONS
                if 0 <= r + STEP[d][0] < self.SIZE and 0 <= c + STEP[d][1] < self.SIZE]

    def prompt(self):
        r, c = self.pos
        return (f"You stand in row {r + 1}, column {c + 1}. Turns left: {self.LIMIT - self.turns}.")

    def options(self):
        return [f"Walk {w.lower()}" for w in self.ways()] + ["Dig here"]

    def choose(self, i):
        self.turns += 1
        ways = self.ways()
        if i == len(ways):
            if self.pos == self.treasure:
                self.found = True
                return self.finish(f"Your spade hits a chest! Treasure found in {self.turns} turns.")
            text = "Only dirt here."
        else:
            d = ways[i]
            before = self.distance(self.pos)
            self.pos = (self.pos[0] + STEP[d][0], self.pos[1] + STEP[d][1])
            after = self.distance(self.pos)
            feel = "Warmer!" if after < before else "Colder."
            if after == 0:
                feel = "Very hot! You feel something under your feet."
            text = f"You walk {d.lower()}. {feel}"
        if self.turns >= self.LIMIT:
            r, c = self.treasure
            return self.finish(f"{text} Out of turns. The treasure was in row {r + 1}, column {c + 1}.")
        return text

    def stars(self):
        if not self.found:
            return 0
        return 3 if self.turns <= self.LIMIT - 5 else 2 if self.turns <= self.LIMIT - 2 else 1


# 19 --------------------------------------------------------------------------
class PotionMeasure(MiniGame):
    title = "The Helpful Potion"
    kind = "Exact amounts"
    rules = ("Fill the cauldron to exactly the right number of drops using three spoons of different "
             "sizes. If you go over, the potion spoils. Fewer spoonfuls earn more points. Three potions.")

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.target_range = {1: (5, 10), 2: (8, 15), 3: (12, 22)}[self.difficulty]
        self.potion = 0
        self.points = 0
        self.new_potion()

    def new_potion(self):
        self.spoons = self.rng.choice([[1, 3, 4], [1, 4, 5], [2, 3, 5], [1, 2, 5], [1, 5, 6]])
        self.target = self.rng.randint(*self.target_range)
        self.level = 0
        self.used = 0
        best = [0] + [99] * self.target
        for t in range(1, self.target + 1):
            for s in self.spoons:
                if s <= t:
                    best[t] = min(best[t], best[t - s] + 1)
        if best[self.target] >= 99:
            self.target += 1
            return self.new_potion()
        self.best = best[self.target]

    def prompt(self):
        return (f"Potion {self.potion + 1} of 3. The recipe needs exactly {self.target} drops. "
                f"The cauldron holds {self.level}. Spoonfuls used: {self.used}.")

    def options(self):
        return [f"Add {s} drop" + ("s" if s > 1 else "") for s in self.spoons]

    def next_potion(self, text):
        self.potion += 1
        if self.potion == 3:
            return self.finish(f"{text} All three potions are done. Points: {self.points} of 6.")
        self.new_potion()
        return text

    def choose(self, i):
        self.level += self.spoons[i]
        self.used += 1
        if self.level > self.target:
            return self.next_potion(f"Too much! {self.level} drops is over {self.target}. The potion fizzles.")
        if self.level == self.target:
            if self.used <= self.best:
                self.points += 2
                return self.next_potion(f"Exactly {self.target} drops in only {self.used} spoonfuls. Perfect potion, 2 points.")
            self.points += 1
            return self.next_potion(f"Exactly {self.target} drops in {self.used} spoonfuls. Good potion, 1 point. "
                                    f"It could be done in {self.best}.")
        return f"The cauldron now holds {self.level} drops."

    def stars(self):
        if not self.done:
            return 0
        return 3 if self.points == 6 else 2 if self.points >= 4 else 1 if self.points >= 2 else 0


# 20 --------------------------------------------------------------------------
class MemoryPairs(MiniGame):
    title = "Queen Sweetpea's Card Pairs"
    kind = "Matching pairs"
    rules = ("Eight cards lie face down, numbered 1 to 8. Turn over two cards each turn. If they "
             "match, they stay face up. Find all four pairs in as few turns as you can.")
    PICTURES = ["crown", "rose", "key", "dragon", "harp", "moon"]

    def __init__(self, rng=None, level=2):
        super().__init__(rng, level)
        self.pairs = {1: 3, 2: 4, 3: 5}[self.difficulty]
        n = self.pairs * 2
        words = {3: "three", 4: "four", 5: "five", 6: "Six", 8: "Eight", 10: "Ten"}
        self.rules = (f"{words[n]} cards lie face down, numbered 1 to {n}. Turn over two cards each turn. If they "
                      f"match, they stay face up. Find all {words[self.pairs]} pairs in as few turns as you can.")
        pics = self.rng.sample(self.PICTURES, self.pairs) * 2
        self.rng.shuffle(pics)
        self.cards = pics
        self.matched = set()
        self.first = None
        self.turns = 0

    def hidden(self):
        return [k for k in range(self.pairs * 2) if k not in self.matched and k != self.first]

    def prompt(self):
        pairs = len(self.matched) // 2
        if self.first is None:
            return f"Turn {self.turns + 1}. Pairs found: {pairs} of {self.pairs}. Choose the first card."
        return f"Card {self.first + 1} shows a {self.cards[self.first]}. Choose the second card."

    def options(self):
        return [f"Card {k + 1}" for k in self.hidden()]

    def choose(self, i):
        k = self.hidden()[i]
        if self.first is None:
            self.first = k
            return f"Card {k + 1} is a {self.cards[k]}."
        a, self.first = self.first, None
        self.turns += 1
        if self.cards[a] == self.cards[k]:
            self.matched |= {a, k}
            text = f"Card {k + 1} is also a {self.cards[k]}. A match!"
            if len(self.matched) == self.pairs * 2:
                return self.finish(f"{text} All pairs found in {self.turns} turns.")
            return text
        return (f"Card {k + 1} is a {self.cards[k]}. No match. "
                f"Card {a + 1} was a {self.cards[a]}. Both turn face down.")

    def stars(self):
        if not self.done:
            return 0
        return 3 if self.turns <= self.pairs + 2 else 2 if self.turns <= self.pairs + 5 else 1


GAMES = [BellTowerEcho, CarrotCount, RhymeRace, CompassTrail, WizardNumber,
         DragonGems, CornMaze, LetterLantern, PatternPath, OgrePockets,
         BellTowerLock, OddOneOut, LibraryShelf, CaveRiddles, DragonHoard,
         GardenShapes, Clockmaker, HotAndCold, PotionMeasure, MemoryPairs]
