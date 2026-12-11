#!/usr/bin/env python3
"""Worldwide scoreboard server for The Gypsy Princess Rescue.

Copyright (C) 2026 Carol.
This program is free software under the GNU General Public License,
version 3 or (at your option) any later version. See LICENSE.

Only the Python standard library is used. Scores are kept in SQLite.

    python3 scoreboard_server.py --port 8080 --db scores.sqlite

Put it behind HTTPS (for example Caddy or nginx) and set the address in
www/online.js. The apps then share a player's name, best mini game stars and
story progress, but only after that player turns sharing on.

API
  GET  /api/scores           top players overall and for every game
  POST /api/scores           {"id", "name", "best": {game: stars}, "rank", "story"}
  POST /api/scores/delete    {"id"} removes that player from the board
The id is a long random secret made by the app; only its holder can change
or remove that row. Scores come from the players' own devices, so a
determined person could send made-up scores; the server only checks that
they are possible (0 to 3 stars per known game).
"""

import argparse
import json
import re
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GAMES = ["BellTowerEcho", "CarrotCount", "RhymeRace", "CompassTrail", "WizardNumber", "DragonGems",
         "CornMaze", "LetterLantern", "PatternPath", "OgrePockets", "BellTowerLock", "OddOneOut",
         "LibraryShelf", "CaveRiddles", "DragonHoard", "GardenShapes", "Clockmaker", "HotAndCold",
         "PotionMeasure", "MemoryPairs"]
MAX_BODY = 4096
MAX_NAME = 24
TOP = 10
POSTS_PER_MINUTE = 30
ID_PATTERN = re.compile(r"^[0-9a-f]{32,64}$")
STORY_PATTERN = re.compile(r"^[A-Za-z0-9 ,.]{0,60}$")


def clean_name(name):
    if not isinstance(name, str):
        return None
    name = " ".join(name.split())
    name = "".join(ch for ch in name if ch.isprintable())
    if not name or len(name) > MAX_NAME:
        return None
    return name


class Board:
    def __init__(self, path):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("""CREATE TABLE IF NOT EXISTS players (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, best TEXT NOT NULL,
            total INTEGER NOT NULL, rank REAL NOT NULL, story TEXT NOT NULL, updated REAL NOT NULL)""")
        self.db.commit()

    def submit(self, data):
        if not isinstance(data, dict):
            return "Expected a JSON object."
        pid = data.get("id")
        if not isinstance(pid, str) or not ID_PATTERN.match(pid):
            return "Bad player id."
        name = clean_name(data.get("name"))
        if not name:
            return f"A name needs 1 to {MAX_NAME} characters."
        best_in = data.get("best") or {}
        if not isinstance(best_in, dict):
            return "Bad stars."
        best = {}
        for key, stars in best_in.items():
            if key not in GAMES or not isinstance(stars, int) or isinstance(stars, bool) or not 0 <= stars <= 3:
                return "Bad stars."
            if stars:
                best[key] = stars
        rank = data.get("rank", 0)
        if not isinstance(rank, (int, float)) or isinstance(rank, bool) or not 0 <= rank <= 7:
            return "Bad story progress."
        story = data.get("story", "")
        if not isinstance(story, str) or not STORY_PATTERN.match(story):
            return "Bad story progress."
        with self.lock:
            self.db.execute("INSERT OR REPLACE INTO players VALUES (?, ?, ?, ?, ?, ?, ?)",
                            (pid, name, json.dumps(best), sum(best.values()), float(rank), story, time.time()))
            self.db.commit()
        return None

    def delete(self, data):
        pid = data.get("id") if isinstance(data, dict) else None
        if not isinstance(pid, str) or not ID_PATTERN.match(pid):
            return "Bad player id."
        with self.lock:
            self.db.execute("DELETE FROM players WHERE id = ?", (pid,))
            self.db.commit()
        return None

    def scores(self):
        with self.lock:
            rows = self.db.execute("SELECT name, best, total, rank, story FROM players").fetchall()
        rows.sort(key=lambda r: (-r[2], -r[3], r[0].casefold()))
        overall = [{"name": r[0], "stars": r[2], "story": r[4]} for r in rows[:TOP]]
        games = {}
        for key in GAMES:
            scored = [(r[0], json.loads(r[1]).get(key, 0)) for r in rows]
            scored = sorted((s for s in scored if s[1]), key=lambda s: (-s[1], s[0].casefold()))
            games[key] = [{"name": n, "stars": s} for n, s in scored[:TOP]]
        return {"players": len(rows), "overall": overall, "games": games}


class Handler(BaseHTTPRequestHandler):
    board = None
    recent = {}
    recent_lock = threading.Lock()

    def log_message(self, fmt, *args):  # keep player names out of logs
        pass

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def do_GET(self):
        if self.path.split("?")[0] != "/api/scores":
            return self.send_json(404, {"error": "Not found."})
        self.send_json(200, self.board.scores())

    def too_many(self):
        ip = self.client_address[0]
        now = time.time()
        with self.recent_lock:
            times = [t for t in self.recent.get(ip, []) if now - t < 60]
            times.append(now)
            self.recent[ip] = times
            return len(times) > POSTS_PER_MINUTE

    def do_POST(self):
        path = self.path.split("?")[0]
        if path not in ("/api/scores", "/api/scores/delete"):
            return self.send_json(404, {"error": "Not found."})
        if self.too_many():
            return self.send_json(429, {"error": "Too many updates. Please wait a minute."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if not 0 < length <= MAX_BODY:
            return self.send_json(413, {"error": "Request too large."})
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return self.send_json(400, {"error": "Bad JSON."})
        error = self.board.delete(data) if path.endswith("delete") else self.board.submit(data)
        if error:
            return self.send_json(400, {"error": error})
        self.send_json(200, {"ok": True})


def make_server(host, port, db_path):
    handler = type("BoundHandler", (Handler,), {"board": Board(db_path), "recent": {}})
    return ThreadingHTTPServer((host, port), handler)


def main():
    parser = argparse.ArgumentParser(description="Worldwide scoreboard for The Gypsy Princess Rescue")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--db", default="scores.sqlite")
    args = parser.parse_args()
    server = make_server(args.host, args.port, args.db)
    print(f"Scoreboard listening on http://{args.host}:{args.port}/api/scores")
    server.serve_forever()


if __name__ == "__main__":
    main()
