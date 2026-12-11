"""Tests for the worldwide scoreboard server and the desktop client.

Runs a private server on this computer only. Run: python3 test_online.py"""

import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "server"))
import scoreboard_server  # noqa: E402
import online  # noqa: E402
import profiles  # noqa: E402


class OnlineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.server = scoreboard_server.make_server("127.0.0.1", 0, os.path.join(cls.dir, "s.sqlite"))
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_submit_rank_update_and_delete(self):
        a, b = online.new_id(), online.new_id()
        ok, err = online.submit(self.url, {"id": a, "name": "Ann", "best": {"CornMaze": 3, "DragonGems": 3},
                                           "rank": 2, "story": "passed 2 of 4 guardians"})
        self.assertIsNone(err)
        online.submit(self.url, {"id": b, "name": "Bo", "best": {"CornMaze": 2}, "rank": 6, "story": "finished the whole story"})
        data, err = online.fetch_scores(self.url)
        self.assertIsNone(err)
        self.assertEqual([p["name"] for p in data["overall"]][:2], ["Ann", "Bo"])
        self.assertEqual(data["games"]["CornMaze"][0], {"name": "Ann", "stars": 3})
        # Updating with the same id replaces the row instead of adding one.
        online.submit(self.url, {"id": b, "name": "Bo", "best": {"CornMaze": 3, "RhymeRace": 3, "OddOneOut": 1},
                                 "rank": 6, "story": "finished the whole story"})
        data, _ = online.fetch_scores(self.url)
        self.assertEqual(data["overall"][0]["name"], "Bo")
        self.assertEqual(data["players"], 2)
        online.remove(self.url, b)
        data, _ = online.fetch_scores(self.url)
        self.assertNotIn("Bo", [p["name"] for p in data["overall"]])

    def test_bad_input_is_refused(self):
        pid = online.new_id()
        for bad in ({"id": "short", "name": "X"},
                    {"id": pid, "name": ""},
                    {"id": pid, "name": "N" * 40},
                    {"id": pid, "name": "Cy", "best": {"CornMaze": 9}},
                    {"id": pid, "name": "Cy", "best": {"NotAGame": 1}},
                    {"id": pid, "name": "Cy", "rank": 99},
                    {"id": pid, "name": "Cy", "story": "<script>"}):
            _, err = online.submit(self.url, bad)
            self.assertTrue(err, bad)
        req = urllib.request.Request(self.url + "/api/scores", data=b"x" * 5000, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(caught.exception.code, 413)

    def test_unreachable_server_gives_a_plain_message(self):
        _, err = online.fetch_scores("http://127.0.0.1:9")
        self.assertIn("could not be reached", err)

    def test_server_url_needs_https(self):
        os.environ["GPR_SCOREBOARD_URL"] = "http://example.org"
        self.assertEqual(online.server_url(), "")
        os.environ["GPR_SCOREBOARD_URL"] = "https://scores.example.org/"
        self.assertEqual(online.server_url(), "https://scores.example.org")
        del os.environ["GPR_SCOREBOARD_URL"]

    def test_sharing_is_off_until_chosen(self):
        p = profiles.Profiles(os.path.join(tempfile.mkdtemp(), "players.json"))
        p.create("Dee")
        self.assertEqual(p.sharing("Dee"), (False, None))
        pid = p.set_sharing("Dee", True, online.new_id())
        self.assertEqual(p.sharing("Dee"), (True, pid))
        p.set_sharing("Dee", False)
        self.assertEqual(p.sharing("Dee"), (False, pid))

    def test_cors_for_browser_and_phone(self):
        with urllib.request.urlopen(self.url + "/api/scores", timeout=5) as resp:
            self.assertEqual(resp.headers["Access-Control-Allow-Origin"], "*")
            json.loads(resp.read())


if __name__ == "__main__":
    unittest.main()
