# Worldwide scoreboard server

This small server keeps the worldwide scoreboard for The Gypsy Princess Rescue. It uses only Python 3 and SQLite. License: GPL-3.0-or-later.

## What it stores

The server stores scores only for players who turn on "Share my scores on the worldwide scoreboard" in the game. For each of those players it keeps:

- their player name
- their best stars in each mini game
- a short line about their story progress
- a random id

Passwords and saves never leave the player's device. Turning sharing off removes the player from the server. The server does not log names.

## Run it

```sh
python3 scoreboard_server.py --host 127.0.0.1 --port 8080 --db /var/lib/gypsy-scores/scores.sqlite
```

Put it behind HTTPS, for example with Caddy:

```
scores.example.org {
    reverse_proxy 127.0.0.1:8080
}
```

## Point the games at it

Set the address in `www/online.js`:

```js
const ONLINE_SCOREBOARD_URL = "https://scores.example.org";
```

Then rebuild the Linux app, the Windows zip and the Android app. The apps accept only an `https://` address. For testing on one computer, `http://127.0.0.1` also works. The Android app is allowed to reach this one address and nothing else.

## Limits

Scores are sent by the players' own devices, so someone who knows how could send made-up scores. The server checks that every score is possible: names of 1 to 24 characters, 0 to 3 stars per known game. It also limits each address to 30 updates a minute and each request to 4 KB.

Test it with `python3 test_online.py` from the main folder.
