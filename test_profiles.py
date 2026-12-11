"""Tests for players, saving and the scoreboard. Run: python3 test_profiles.py"""

import json
import os
import tempfile
import unittest

import profiles


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "players.json")
        self.p = profiles.Profiles(self.path)

    def test_create_and_password(self):
        self.assertIsNone(self.p.validate_new("Ann", "", ""))
        self.assertIn("at least", self.p.validate_new("Ann", "ab", "ab"))
        self.assertIn("not the same", self.p.validate_new("Ann", "abcd", "abce"))
        self.p.create("Ann", "abcd")
        self.assertIn("already", self.p.validate_new("ann", "", ""))
        self.assertTrue(self.p.check("Ann", "abcd"))
        self.assertFalse(self.p.check("Ann", "abce"))
        with open(self.path) as f:
            raw = f.read()
        self.assertNotIn("abcd", raw)
        self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)

    def test_save_load_and_reload(self):
        self.p.create("Ben")
        self.assertTrue(self.p.check("Ben", "anything"))
        self.p.save("Ben", {"place": "quiz", "gate": 2, "question": 1, "steps": 9}, {"CornMaze": 3, "RhymeRace": 0})
        again = profiles.Profiles(self.path)
        progress, best = again.load("Ben")
        self.assertEqual(progress["gate"], 2)
        self.assertEqual(best, {"CornMaze": 3})
        self.assertEqual(again.last(), "Ben")

    def test_scoreboard_order(self):
        for name in ("Cy", "Di", "Ed"):
            self.p.create(name)
        self.p.save("Cy", {"gate": 1}, {"CornMaze": 2})
        self.p.save("Di", {"gate": 3}, {"CornMaze": 2})
        self.p.save("Ed", {"finished": True, "rescued": True, "gate": 4}, {"CornMaze": 3, "RhymeRace": 1})
        self.assertEqual([r[0] for r in self.p.overall()], ["Ed", "Di", "Cy"])
        self.assertEqual(self.p.overall()[0][2], "finished the whole story")
        self.assertEqual(self.p.for_game("CornMaze")[0], ("Ed", 3))
        self.assertEqual(self.p.for_game("DragonGems"), [])

    def test_broken_file_is_survived(self):
        with open(self.path, "w") as f:
            f.write("{not json")
        self.assertEqual(profiles.Profiles(self.path).names(), [])

    def test_manual_covers_every_game(self):
        import minigames
        here = os.path.dirname(os.path.abspath(__file__))
        text = open(os.path.join(here, "www", "manual.js"), encoding="utf-8").read()
        manual = json.loads(text[text.index("{"):text.rindex("}") + 1])
        self.assertEqual(set(manual["games"]), {g.__name__ for g in minigames.GAMES})
        for page in manual["games"].values():
            self.assertTrue(page["how"] and page["stars"] and page["tip"])


if __name__ == "__main__":
    unittest.main()
