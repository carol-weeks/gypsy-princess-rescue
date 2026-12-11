"""Players, saved progress and the scoreboard for The Gypsy Princess Rescue.

Copyright (C) 2026 Carol.
This program is free software under the GNU General Public License,
version 3 or (at your option) any later version. See LICENSE.

Everything is kept in one JSON file on this computer. A password is optional
and is stored only as a salted PBKDF2 hash. It stops family members or
classmates from playing on each other's saves; it is not strong security.
"""

import datetime
import hashlib
import hmac
import json
import os
import secrets

MIN_PASSWORD = 4
MAX_NAME = 24


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000).hex()


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def story_rank(progress):
    """A number for how far a player got in the story, used to break ties."""
    if not progress:
        return 0
    rank = progress.get("gate", 0)
    if progress.get("rescued"):
        rank += 1 + len(progress.get("journal", [])) / 100
    if progress.get("finished"):
        rank += 1
    return rank


def story_summary(progress):
    if not progress:
        return "has not started the story"
    if progress.get("finished"):
        return "finished the whole story"
    if progress.get("rescued"):
        return f"rescued Marigold and is {progress.get('years', 18)} years old"
    gate = progress.get("gate", 0)
    return f"passed {gate} of 4 guardians"


class Profiles:
    def __init__(self, path):
        self.path = path
        self.data = {"version": 1, "last": None, "players": {}}
        try:
            with open(path) as f:
                loaded = json.load(f)
            if isinstance(loaded, dict) and isinstance(loaded.get("players"), dict):
                self.data.update(loaded)
        except (OSError, ValueError):
            pass

    def write(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w") as f:
                json.dump(self.data, f, indent=1)
            os.chmod(tmp, 0o600)
            os.replace(tmp, self.path)
            return True
        except OSError:
            return False

    # ----- players -------------------------------------------------------
    def names(self):
        return sorted(self.data["players"], key=str.casefold)

    def find(self, name):
        for key in self.data["players"]:
            if key.casefold() == name.strip().casefold():
                return key
        return None

    def has_password(self, name):
        player = self.data["players"].get(name)
        return bool(player and player.get("hash"))

    def validate_new(self, name, password, again):
        name = name.strip()
        if not name:
            return "Please type a name."
        if len(name) > MAX_NAME:
            return f"A name can have at most {MAX_NAME} characters."
        if self.find(name):
            return f"There is already a player called {self.find(name)}. Choose that name in the list, or pick another name."
        if password or again:
            if len(password) < MIN_PASSWORD:
                return f"A password needs at least {MIN_PASSWORD} characters, or leave both password boxes empty."
            if password != again:
                return "The two passwords are not the same. Please type them again."
        return None

    def create(self, name, password=""):
        name = name.strip()
        player = {"created": _now(), "updated": _now(), "progress": None, "best": {}}
        if password:
            player["salt"] = secrets.token_hex(16)
            player["hash"] = _hash(password, player["salt"])
        self.data["players"][name] = player
        self.data["last"] = name
        self.write()
        return name

    def check(self, name, password):
        player = self.data["players"].get(name)
        if not player:
            return False
        if not player.get("hash"):
            return True
        return hmac.compare_digest(player["hash"], _hash(password, player["salt"]))

    def sign_in(self, name):
        self.data["last"] = name
        self.write()

    def last(self):
        name = self.data.get("last")
        return name if name in self.data["players"] else None

    # ----- saving --------------------------------------------------------
    def save(self, name, progress=None, best=None):
        player = self.data["players"].get(name)
        if not player:
            return False
        if progress is not None:
            player["progress"] = progress
        if best is not None:
            player["best"] = {k: int(v) for k, v in best.items() if v}
        player["updated"] = _now()
        return self.write()

    def load(self, name):
        player = self.data["players"].get(name) or {}
        return player.get("progress"), dict(player.get("best") or {})

    # ----- worldwide sharing (off until the player turns it on) ----------
    def sharing(self, name):
        player = self.data["players"].get(name) or {}
        return bool(player.get("share")), player.get("online_id")

    def set_sharing(self, name, on, new_id=None):
        player = self.data["players"].get(name)
        if not player:
            return None
        player["share"] = bool(on)
        if on and not player.get("online_id"):
            player["online_id"] = new_id
        self.write()
        return player.get("online_id")

    # ----- scoreboard ----------------------------------------------------
    def overall(self):
        rows = []
        for name, player in self.data["players"].items():
            best = player.get("best") or {}
            progress = player.get("progress")
            rows.append((name, sum(best.values()), story_rank(progress), story_summary(progress)))
        rows.sort(key=lambda r: (-r[1], -r[2], r[0].casefold()))
        return [(name, total, summary) for name, total, _rank, summary in rows]

    def for_game(self, key):
        rows = [(name, (p.get("best") or {}).get(key, 0)) for name, p in self.data["players"].items()]
        rows = [r for r in rows if r[1] > 0]
        rows.sort(key=lambda r: (-r[1], r[0].casefold()))
        return rows
