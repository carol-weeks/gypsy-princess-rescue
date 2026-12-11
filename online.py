"""Talks to the worldwide scoreboard server (see server/). No GTK here.

Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.

Nothing is sent unless a player has turned on sharing and a server address
is set in www/online.js (or in the GPR_SCOREBOARD_URL environment variable).
"""

import json
import os
import re
import secrets
import threading
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 8


def server_url():
    url = os.environ.get("GPR_SCOREBOARD_URL")
    if url is None:
        try:
            with open(os.path.join(HERE, "www", "online.js"), encoding="utf-8") as f:
                m = re.search(r'ONLINE_SCOREBOARD_URL\s*=\s*"([^"]*)"', f.read())
            url = m.group(1) if m else ""
        except OSError:
            url = ""
    url = url.strip().rstrip("/")
    return url if url.startswith(("https://", "http://127.0.0.1", "http://localhost")) else ""


def new_id():
    return secrets.token_hex(16)


def _request(url, data=None):
    body = None if data is None else json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="GET" if data is None else "POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "GypsyPrincessRescue"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.loads(e.read().decode("utf-8")).get("error", f"Server error {e.code}.")
        except (ValueError, UnicodeDecodeError):
            return None, f"Server error {e.code}."
    except (urllib.error.URLError, OSError, ValueError):
        return None, "The worldwide scoreboard could not be reached. Check the internet connection."


def fetch_scores(base):
    return _request(base + "/api/scores")


def submit(base, payload):
    return _request(base + "/api/scores", payload)


def remove(base, pid):
    return _request(base + "/api/scores/delete", {"id": pid})


def in_background(work, done):
    """Run work() in a thread and pass its result to done() (the caller schedules done on the UI thread)."""
    threading.Thread(target=lambda: done(work()), daemon=True).start()
