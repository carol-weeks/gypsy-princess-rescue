# The Gypsy Princess Rescue

An accessible story adventure set in an enchanted 1600s realm. Navigate the dungeon, castle archive, forest and corn maze; answer four true or false questions for each of two dragons and two ogres; then help Marigold leave the vine-covered cottage. Visit the hall of twenty mini games from the opening screen or at any point on the journey. Afterward, make choices across a full life in the realm.

Version 3 adds a storybook, music and levels for girls from 5 years old to adults, and for blind and sighted players alike.

## The storybook

You are the Lantern Knight, a girl from the castle stables, and Lilac, a young unicorn who hums when danger is near, travels with you. Ten new chapters are woven around the original story, which is unchanged:

1. The Queen's Lantern
2. The Castle Archive
3. Ashwing's Cave
4. The Dungeon Stair
5. The Old Bridge
6. The Fern Forest
7. Into the Corn Maze
8. The Unicorn Meadow
9. The Vine Gate
10. The Homecoming Ball

Each chapter tells its part of the story, gives you two tasks (each one is one of the twenty mini games), and ends with a keepsake for your treasure chest. On every story screen you can choose **Hear the story so far** or **My treasure chest**. At the guardian gates you can **Ask Lilac for a hint**. After your whole life story there is a storybook ending. The chapter texts live in `www/storybook.js`, shared by every version.

## The fairy tale

Version 3.3.1: every sound and every song is now 24-bit, 48,000 Hz, stereo WAV (the music and cues are made at that quality by `tools/make_audio.py`; the four recordings were converted with sox). The story did not change.

Version 3.3.0 gives the game **the look of Thunder Ridge Heroes**: every screen has a big title, a row of pictures and its own background color (purple for the castle, green for the forest, rose for the unicorn meadow, and so on), with large white rounded buttons. A bar at the bottom holds Read story aloud, Stop speaking, Menu, Help and Settings, and the music, sound and read aloud switches are in the Settings screen. Titles, pictures and colors are in `www/look.js`, shared by every version.

Version 3.2.0 adds **Read aloud like Thunder Ridge Heroes**: when it is on, the game reads every story and then every choice with its number. The first time the game starts on Windows or Android, it asks whether you use a screen reader. On Linux it turns on by itself only when no screen reader is running.

Version 3.1.0 adds **The Tale of the Gypsy Princess**, told by Grandmother Rosa of the caravans. Five pages open the story before the first chapter: the caravan folk, Queen Zara, and baby Marigold lost in a storm. One page starts each of the ten chapters, and four pages close the story after your life in Bellflower. Every page has three versions, one for each level. You can skip the opening, go back a page, and hear the whole tale so far at any chapter. The tale is new text in `www/fairytale.js`, shared by every version; the original story text is unchanged.

## Levels

Choose a level when you begin; change it any time in Settings. Your level is saved with your player.

- **Little Princess**, ages 5 to 7: each chapter is told first in a few short sentences (with a choice to hear the whole chapter), and the mini games are easier and shorter.
- **Brave Princess**, ages 8 to 12: the whole story and the classic games.
- **Royal Princess**, ages 13 to adult: harder games, such as bigger mazes and fields, four-number bell codes, bigger numbers and more rounds.

## Music and sound

Every chapter has its own tune, and the guardian gates, the mini game hall, life in Bellflower and the ending have theirs: 14 tunes in all. Short sound cues mark a right answer, a try again, a new chapter, stars, a finished chapter and a keepsake. The music was composed for this game by `tools/make_audio.py`, from scales, chords and made-up harp, flute, string and bell sounds, so it is original. Music and sound effects are off until you turn them on, so nothing plays over a screen reader by surprise. Choose **Turn on music and sound effects** on the opening screen, use **Settings**, or press **F3** (music) and **F4** (sound effects). Each has its own volume. The game remembers these choices. Settings also has large text and high contrast colors.

## Sign in, save progress and the scoreboard

Choose **Sign in and save progress** on the opening screen. Pick your name or create a new player; a password is optional and is stored only as a salted PBKDF2 hash. While you are signed in the game saves by itself after every step of the story and every mini game (your place, chapter, keepsakes, level and stars), and **Continue my story** takes you back to the same place, even the same guardian question. Guests can play without saving.

The **Scoreboard** ranks every player on the same computer or phone: overall by mini game stars (out of 60) and story progress, and separately for each of the twenty games. **My scores** lists your own best stars in all twenty games, your total out of 60 and how far you are in the story. Nothing is sent over the internet. Saves stay on the device. Linux keeps them in `~/.local/share/gypsy-princess-rescue/players.json`; Windows and Android keep them in browser storage.

## Instruction manual

Choose **Instruction manual** on the opening screen or in the mini game hall. Its 28 pages explain the story, the levels, the storybook chapters, music and text size, the keys and screen readers, signing in, the scoreboard, the mini game hall, and every one of the twenty games: how to play, how to earn stars, and a tip. While playing a mini game, choose **Read the manual page for this game**. The manual text is in `www/manual.js`, shared by every version.

## The twenty mini games

Each game has its own rules, new puzzles every time, and up to three stars. Your best stars are saved when you are signed in.

1. Tweety's Echo: remember a growing list of sounds.
2. Bugs Bunny's Carrot Count: adding and taking away.
3. Daffy's Rhyme Race: find the rhyming word.
4. The Compass Trail: work out which way you face after turns.
5. The Wizard's Number: higher or lower guessing.
6. The Dragon's Gems: take turns taking gems; take the last one to win.
7. The Corn Maze: walk a new maze to the exit.
8. Letter Lanterns: guess the hidden word letter by letter.
9. Unicorn Hoofbeat: what comes next.
10. Ogre's Heavy Pockets: two-step coin puzzles.
11. The Bell Tower Code: crack a three-number code with bells and chimes.
12. Odd One Out at the Fair: find what does not belong.
13. Marigold's Book Sort: put books in alphabetical order.
14. Dragon's Cave Riddles: answer the dragon's riddles.
15. The Sleeping Dragon's Hoard: push your luck for gold.
16. Garden Shape Hunt: sides and corners.
17. Clockmaker's Minute: hours later and earlier.
18. Hot and Cold Treasure: search a field by warmer and colder.
19. The Helpful Potion: reach an exact amount with the fewest spoonfuls.
20. Queen Sweetpea's Card Pairs: a matching pairs memory game.

Linux (GTK3), Windows and Android all have the same story and the same twenty games.

## Run

From this directory, enter the Nix shell and start the game:

```sh
nix-shell
python3 realm_game.py
```

Or build and run the package with `nix-build` and the resulting `result/bin/gypsy-princess-rescue`.

## Windows

Download `GypsyPrincessRescue-Windows.zip` from the latest release, unzip it, and double-click `Start The Gypsy Princess Rescue.bat`. It runs offline in Edge, Chrome or Firefox. Build the zip with `windows/make-zip.sh`. See [windows/README.md](windows/README.md). To install it as a browser app, host the `www` folder over HTTPS and use the browser's Install app command.

## Android

Download `GypsyPrincessRescue-debug.apk` from the latest release and install it. To build it yourself, use the Android SDK shell:

```sh
cd mobile/android
nix-shell sdk.nix --run ./build.sh
```

The APK is `mobile/android/build/GypsyPrincessRescue-debug.apk`. It is signed with a local debug key for testing or personal installation. TalkBack reads the labeled controls, and the Read story aloud button uses Android text-to-speech.

## Accessibility

Use Tab and Shift+Tab to move between the story and the choices, then Enter or Space to choose. Number keys 1 to 9 and 0 pick choices 1 to 10. After every choice, keyboard focus moves to the new story text so a screen reader reads it at once. F1 gives keyboard help, F2 returns to the story, F3 turns music on or off, F4 turns sound effects on or off, F5 turns the game's own reading voice on or off, and Escape stops the computer voice. The game works with Orca, Linda and other GTK screen readers. Read aloud works like in Thunder Ridge Heroes: when it is on, the game reads every story and then every choice with its number, for players without a screen reader. The first time the game starts on Windows or Android, it asks whether you use a screen reader; No turns reading aloud on. On Linux it turns on by itself only when no screen reader is running, and stays off when Linda or Orca is running. F5 or Settings turn it on or off, and the choice is remembered. The Read story aloud button speaks once. Text is large, and the focused control has a thick outline. Music, recorded forest ambience and sound effects are optional, off until you turn them on, and have their own volume controls. Large text and high contrast colors are in Settings. Sound is not required to play. Text is selectable, controls have visible labels, and incorrect answers can be retried without losing progress.

Tests: `python3 test_minigames.py` (desktop games), `python3 test_profiles.py` (players and saving), `nix-build && ./test_gui.sh` (plays the GTK3 window on a hidden screen, safe with a screen reader running), `node test_minigames_web.js` (web games) and `node test_web_game.js` (plays the whole web version).

## Sound credits

The music and sound cues in `assets/audio/music` and `assets/audio/cues` were made for this game by `tools/make_audio.py` and are under the game's GPL license. Rebuild them with `nix-shell -p python3Packages.numpy vorbis-tools --run "python3 tools/make_audio.py"`. Recorded bird and wind ambience, forest footsteps, a creaking cottage door, and a creature roar are also bundled with the game. The first three recordings are public domain; the roar is CC BY-SA 4.0. See [audio credits](assets/audio/README.md) for creators, source pages, and license details.

## Characters and licensing

Tweety Bird, Bugs Bunny and Daffy Duck appear as text-only story cameos. Their names and characters belong to Warner Bros. Entertainment Inc.; this independent fan-made game is not affiliated with or endorsed by Warner Bros. The GNU GPL covers this game's original code, not third-party character rights.

## License

Copyright (C) 2026 Carol. This program is free software under the GNU General Public License, version 3 or (at your option) any later version. See `LICENSE`.
