"""Tests for the twenty mini games. Run: python3 test_minigames.py"""

import random
import unittest

import minigames as mg


def play(game, pick):
    for _ in range(20000):
        if game.done:
            return
        opts = game.options()
        assert opts, f"{game.title}: no choices while not done"
        assert game.prompt().strip(), f"{game.title}: empty prompt"
        text = game.choose(pick(game, opts))
        assert isinstance(text, str) and text.strip(), f"{game.title}: empty feedback"
    raise AssertionError(f"{game.title}: never finished")


class MiniGameTests(unittest.TestCase):
    def test_twenty_distinct_games(self):
        self.assertEqual(len(mg.GAMES), 20)
        self.assertEqual(len({g.title for g in mg.GAMES}), 20)
        for g in mg.GAMES:
            self.assertTrue(g.title and g.kind and g.rules)

    def test_random_play_always_finishes(self):
        for seed in range(300):
            for cls in mg.GAMES:
                rng = random.Random(seed)
                game = cls(random.Random(seed))
                play(game, lambda g, o: rng.randrange(len(o)))
                self.assertIn(game.stars(), (0, 1, 2, 3))
                self.assertTrue(game.final)

    def test_quiz_rounds_have_one_right_answer(self):
        for seed in range(300):
            for cls in mg.GAMES:
                if issubclass(cls, mg.QuizGame):
                    game = cls(random.Random(seed))
                    q, opts, ans, why = game.current
                    self.assertEqual(len(opts), len(set(opts)), (cls.title, opts))
                    self.assertTrue(0 <= ans < len(opts))

    def test_perfect_quiz_play_gets_three_stars(self):
        for cls in mg.GAMES:
            if issubclass(cls, mg.QuizGame):
                game = cls(random.Random(1))
                play(game, lambda g, o: g.current[2])
                self.assertEqual(game.stars(), 3, cls.title)

    def test_echo_perfect(self):
        game = mg.BellTowerEcho(random.Random(3))
        play(game, lambda g, o: 0 if g.showing else g.SOUNDS.index(g.sequence[g.position]))
        self.assertEqual(game.stars(), 3)

    def test_wizard_binary_search_wins(self):
        for seed in range(200):
            game = mg.WizardNumber(random.Random(seed))
            play(game, lambda g, o: len(o) // 2 if len(o) > 2 else
                 g.candidates().index(g.secret) if g.secret in g.candidates() else 0)
            self.assertTrue(game.found, seed)

    def test_gems_perfect_strategy_beats_dragon(self):
        for seed in range(200):
            game = mg.DragonGems(random.Random(seed))
            play(game, lambda g, o: (g.gems % 4 or 1) - 1)
            self.assertEqual(game.stars(), 3, seed)

    def test_maze_is_solvable(self):
        for seed in range(200):
            game = mg.CornMaze(random.Random(seed))
            self.assertGreaterEqual(game.best, 6)

    def test_lock_feedback(self):
        game = mg.BellTowerLock(random.Random(0))
        game.code = [1, 2, 2]
        for n in (2, 2, 1):
            text = game.choose(n - 1)
        self.assertIn("1 bell and 2 chimes", text)
        for n in (1, 2, 2):
            text = game.choose(n - 1)
        self.assertTrue(game.opened)
        self.assertEqual(game.stars(), 3)

    def test_pairs_perfect_memory(self):
        game = mg.MemoryPairs(random.Random(5))
        def pick(g, o):
            hidden = g.hidden()
            if g.first is None:
                return 0
            return hidden.index(next(k for k in hidden if g.cards[k] == g.cards[g.first]))
        play(game, pick)
        self.assertEqual(game.turns, 4)
        self.assertEqual(game.stars(), 3)

    def test_potion_can_be_perfect(self):
        game = mg.PotionMeasure(random.Random(2))
        def pick(g, o):
            for i, s in enumerate(g.spoons):
                rest = g.target - g.level - s
                if rest >= 0 and self.can(rest, g.spoons, g.best - g.used - 1):
                    return i
            return 0
        play(game, pick)
        self.assertEqual(game.points, 6)

    @staticmethod
    def can(amount, spoons, count):
        if amount == 0:
            return count >= 0
        if count <= 0:
            return False
        return any(s <= amount and MiniGameTests.can(amount - s, spoons, count - 1) for s in spoons)

    def test_letters_always_offer_a_good_letter(self):
        for seed in range(200):
            game = mg.LetterLantern(random.Random(seed))
            play(game, lambda g, o: next(i for i, ch in enumerate(g.offer) if ch in g.word))
            self.assertEqual(game.stars(), 3)


    def test_every_level_plays_and_level_two_is_classic(self):
        for level in (1, 2, 3):
            for seed in range(100):
                for cls in mg.GAMES:
                    rng = random.Random(seed)
                    game = cls(random.Random(seed), level)
                    play(game, lambda g, o: rng.randrange(len(o)))
                    self.assertIn(game.stars(), (0, 1, 2, 3))
                    self.assertNotIn("{", game.rules)
        for cls in mg.GAMES:
            self.assertEqual(cls(random.Random(1), 2).rules, cls.rules)
        self.assertEqual(mg.CornMaze(random.Random(1), 1).SIZE, 3)
        self.assertEqual(mg.CornMaze(random.Random(1), 3).SIZE, 5)
        self.assertEqual(mg.CarrotCount(random.Random(1), 1).rounds_total, 4)
        self.assertEqual(len(mg.BellTowerLock(random.Random(1), 3).code), 4)


if __name__ == "__main__":
    unittest.main()
