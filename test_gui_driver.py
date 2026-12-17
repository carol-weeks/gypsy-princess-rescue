"""Driver for test_gui.sh: plays the GTK3 game through its buttons."""
import os
import random
import sys

sys.path.insert(0, os.environ["GAME_DIR"])
assert os.environ["HOME"].startswith("/tmp/"), "refusing to run with the real home folder"
import realm_game as rg  # noqa: E402
from gi.repository import GLib, Gtk  # noqa: E402

rg.Gst = None  # never play music or sounds from a test, even if a sound card is reachable
rg.screen_reader_running = lambda: True  # keep the game's own voice off, as it is beside Linda or Orca

errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def labels(g):
    return [b.get_label() for b in g.choice_buttons]


def click(g, text):
    for b in g.choice_buttons:
        if text in b.get_label():
            b.clicked()
            return
    raise AssertionError(f"no button {text!r} in {labels(g)}")


def skip_chapters(g):
    while g.stage in ("chapter", "chapter_end", "tale"):
        if g.stage == "tale":
            click(g, "Skip the fairy tale" if any("Skip the fairy tale" in l for l in labels(g)) else "Go on to chapter")
        else:
            click(g, "Continue the journey" if g.stage == "chapter_end" else "Continue the story now")


def play_story_gate(g):
    skip_chapters(g)
    click(g, "Approach")
    for q in range(4):
        click(g, "False" if g.correct_answer else "True")
        check(g.question == q, "wrong answer moved on")
        click(g, "True" if g.correct_answer else "False")
    click(g, "Continue along the path")


def run():
    try:
        g = rg.RealmGame()
        check("It is the year 1648" in g.story.get_text(), "intro text")
        check(g.window.get_focus() is g.story, "story not focused")
        check(not g.voice_toggle.get_active(), "read aloud on beside a screen reader")
        check(g.spoken_choices.startswith("1, ") and "2, " in g.spoken_choices, "choices not prepared for reading aloud")
        # The Thunder Ridge Heroes look: title, pictures, a color for each screen and the button bar.
        check(g.title_label.get_text() == "The Gypsy Princess Rescue" and "👑" in g.art_label.get_text()
              and g.theme_color == "#6a1b9a", "home look")
        check(g.menu_button.get_visible() and g.help_button.get_visible() and g.settings_button.get_visible(), "button bar")
        check(not g.music_toggle.get_visible() and not g.voice_toggle.get_visible(), "switches should be in Settings")
        g.settings_button.clicked()
        check(g.stage == "settings" and g.title_label.get_text() == "Settings"
              and any("Read aloud (for players without a screen reader): off" in l for l in labels(g)), "settings screen")
        g.menu_button.clicked()
        check(g.stage == "intro", "menu button")
        # Guest play is not saved. A new story asks for the level first.
        click(g, "Begin the adventure")
        check(g.stage == "level" and len(g.choice_buttons) == 3, "level not asked first")
        click(g, "Brave Princess")
        check(g.stage == "tale" and g.place == "tale_opening" and "Page 1 of 5" in g.status.get_text(), "fairy tale opening")
        check(g.story.get_text().startswith("Once upon a time") and "{name}" not in g.story.get_text(), "fairy tale text")
        check(g.title_label.get_text() == "The Tale of the Gypsy Princess" and g.theme_color == "#5d4037", "fairy tale look")
        click(g, "Next page of the fairy tale")
        check("Page 2 of 5" in g.status.get_text(), "fairy tale page 2")
        click(g, "Previous page")
        click(g, "Skip the fairy tale")
        check(g.tale_opening_done and g.stage == "tale" and "before chapter 1" in g.status.get_text(), "fairy tale chapter page")
        click(g, "Hear the whole fairy tale so far")
        check(len(g.story.get_text().split("\n\n")) == 6, "fairy tale so far")
        click(g, "Back")
        click(g, "Go on to chapter 1")
        check(g.stage == "chapter" and "Chapter 1 of 10: The Queen's Lantern" in g.status.get_text(), "chapter 1")
        check("Lantern Knight" in g.story.get_text() and "Your tasks in this chapter" in g.story.get_text(), "chapter text")
        check(g.title_label.get_text() == "Chapter 1: The Queen's Lantern" and "🏮" in g.art_label.get_text()
              and g.theme_color == "#4a148c", "chapter look")
        play_story_gate(g)
        check(g.chapter == 2, f"chapters before gate 1: {g.chapter}")
        check(not os.path.exists(rg.PLAYERS_FILE), "guest progress was saved")
        # Create a player with a password; the guest story carries over.
        g.render_intro()
        click(g, "Sign in and save progress")
        click(g, "Create a new player")
        check(g.window.get_focus() is g.form_entries[0], "name box not focused")
        g.form_entries[0].set_text("Ann")
        g.form_entries[1].set_text("ab")
        g.form_entries[2].set_text("ab")
        click(g, "Create player")
        check("at least" in g.story.get_text(), "short password accepted")
        g.form_entries[1].set_text("rose1")
        g.form_entries[2].set_text("rose1")
        click(g, "Create player")
        check(g.player == "Ann" and g.gate == 1 and g.level == 2, "player not created with story")
        click(g, "Continue my story")
        # Chapter 3 comes after the first guardian: play one of its games from the chapter.
        check(g.stage == "tale" and g.chapter == 2 and g.tale_opening_done, "Grandmother Rosa's page for chapter 3 not shown")
        click(g, "Go on to chapter 3")
        check(g.stage == "chapter" and g.chapter == 2, "chapter 3 not shown after gate 1")
        click(g, "Play: Dragon's Cave Riddles")
        check(g.mini.rounds_total == 5, "level 2 rounds")
        while g.stage == "mini_game":
            g.choice_buttons[g.mini.current[2]].clicked()
        check("CaveRiddles" in g.chapter_played and g.best.get("CaveRiddles") == 3, "chapter game not recorded")
        click(g, "Back to the chapter")
        check(g.stage == "chapter" and "Played. Best: 3 stars" in g.story.get_text(), "chapter game mark")
        click(g, "Hear the story so far")
        check("Queen Sweetpea named you the Lantern Knight" in g.story.get_text(), "story so far")
        click(g, "Back")
        click(g, "My treasure chest")
        check("Queen Sweetpea's silver lantern" in g.story.get_text() and "2 of 10" in g.status.get_text(), "chest")
        click(g, "Back")
        check(g.stage == "chapter", "chest back")
        play_story_gate(g)
        skip_chapters(g)
        click(g, "Approach")
        click(g, "True" if g.correct_answer else "False")
        click(g, "Ask Lilac for a hint")
        check("Lilac hums softly and whispers a hint" in g.story.get_text(), "hint")
        check(g.place == "quiz" and g.gate == 2 and g.question == 1, "position")
        g.open_mini_games()
        g.play_mini_game(5)
        while g.stage == "mini_game":
            click(g, f"Take {g.mini.gems % 4 or 1} gem")
        check(g.best.get("DragonGems") == 3, "gems stars")
        # Sign out, then sign in with a wrong and a right password.
        click(g, "Choose another mini game")
        click(g, "Return to the story")
        g.render_intro()
        click(g, "Player: Ann")
        click(g, "Sign out")
        check(g.player is None and g.gate == 0 and not g.best, "sign out did not clear")
        click(g, "Sign in and save progress")
        click(g, "Sign in as Ann (password)")
        g.form_entries[0].set_text("wrong")
        click(g, "Sign in")
        check("not right" in g.story.get_text(), "wrong password accepted")
        g.form_entries[0].set_text("rose1")
        g.form_entries[0].activate()
        check(g.player == "Ann", "right password refused")
        check(g.gate == 2 and g.question == 1 and g.best.get("DragonGems") == 3, "saved progress not loaded")
        check(g.chapter == 6 and g.level == 2, f"saved chapter and level not loaded: {g.chapter} {g.level}")
        click(g, "Continue my story")
        check(g.stage == "quiz" and "Welcome back" in g.story.get_text(), "did not continue at the question")
        # A second player without a password, for the scoreboard.
        g.sign_out()
        click(g, "Sign in and save progress")
        click(g, "Create a new player")
        g.form_entries[0].set_text("Bo")
        click(g, "Create player")
        g.play_mini_game(6)
        rng = random.Random(4)
        while g.stage == "mini_game":
            g.choice_buttons[rng.randrange(len(g.mini.options()))].clicked()
        g.render_intro()
        click(g, "Scoreboard")
        text = g.story.get_text()
        check(text.find("1. Ann") >= 0 and text.find("2. Bo") > text.find("1. Ann"), "overall board: " + text)
        click(g, "Scoreboard for The Dragon's Gems")
        check("1. Ann: 3 stars" in g.story.get_text(), "gems board")
        click(g, "Back to the scoreboard")
        click(g, "My scores")
        check(g.status.get_text().startswith("My scores: Bo") and "7. The Corn Maze:" in g.story.get_text()
              and "20. Queen Sweetpea's Card Pairs" in g.story.get_text(), "my scores: " + g.story.get_text())
        click(g, "Back to the scoreboard")
        click(g, "Back")
        check(g.stage == "intro", "scoreboard back")
        # The manual: every page, and the page for the game being played.
        click(g, "Instruction manual")
        check(len(g.choice_buttons) == 29, f"manual contents has {len(g.choice_buttons)} choices")
        click(g, "Welcome and the story")
        for _ in range(28):
            check(g.story.get_text().strip(), "empty manual page")
            click(g, "Next page")
        check("page 1 of 28" in g.status.get_text(), "manual paging")
        click(g, "Close the manual")
        g.play_mini_game(10)
        click(g, "Read the manual page for this game")
        check("The Bell Tower Code" in g.status.get_text(), "manual page for game")
        click(g, "Close the manual")
        check(g.stage == "mini_game", "manual did not return to the game")
        # Settings: large text and high contrast are remembered on this computer.
        g.render_intro()
        click(g, "Settings: level")
        click(g, "Large text: off")
        check(g.settings["large"] and "Large text is now on" in g.story.get_text(), "large text")
        click(g, "High contrast colors: off")
        click(g, "Music: off")
        check(g.settings["music"] and g.music_toggle.get_active(), "music switch")
        click(g, "Music louder")
        check(g.settings["music_volume"] == 40, "music volume")
        click(g, "Music: on")
        check(rg.SETTINGS_FILE.startswith("/tmp/") and '"large": true' in open(rg.SETTINGS_FILE).read(), "settings file")
        click(g, "Back")
        # A full story as a guest at the Little Princess level: all ten chapters,
        # four guardians, the rescue, a whole life and the storybook ending.
        g.sign_out()
        click(g, "Begin the adventure")
        click(g, "Little Princess")
        click(g, "Skip the fairy tale")
        click(g, "Go on to chapter 1")
        check("baby unicorn named Lilac" in g.story.get_text(), "little princess story text")
        click(g, "Hear the whole chapter")
        check("Before the sun is up" in g.story.get_text(), "whole chapter")
        click(g, "Play: Queen Sweetpea's Card Pairs")
        check(g.mini.pairs == 3, "little princess card pairs")
        click(g, "Leave this game")
        click(g, "Return to the story")
        check(g.stage == "chapter", "leaving a chapter game returns to the chapter")
        for gate in range(4):
            check(not any("cottage" in l for l in labels(g)), f"cottage offered early at gate {gate}")
            play_story_gate(g)
        click(g, "Reach Marigold's cottage")
        check(g.stage == "tale" and "The Vine Gate" in g.status.get_text(), "vine gate chapter")
        skip_chapters(g)
        check("You reach the cottage. Tweety" in g.story.get_text(), "rescue text")
        click(g, "Begin life after the rescue")
        check(g.stage == "tale" and "The Homecoming Ball" in g.status.get_text(), "ball chapter")
        skip_chapters(g)
        check(g.chapter == 10 and g.stage == "life", "all ten chapters")
        while not any("Finish" in l for l in labels(g)):
            g.choice_buttons[0].clicked()
            click(g, "Choose the next chapter")
        click(g, "Finish")
        check(g.stage == "ending" and "full life in Bellflower" in g.story.get_text(), "ending")
        click(g, "Read my journal")
        click(g, "Return to the ending")
        click(g, "Hear the end of The Tale of the Gypsy Princess")
        check("Page 1 of 4" in g.status.get_text() and "{name}" not in g.story.get_text(), "fairy tale ending")
        for _ in range(3):
            click(g, "Next page of the fairy tale")
        check("The end" in g.story.get_text(), "fairy tale last page")
        click(g, "Hear the storybook ending")
        check("the Lantern Knight" in g.story.get_text() and "The end." in g.story.get_text(), "epilogue")
        click(g, "Return to the ending")
        click(g, "My treasure chest")
        check("10. the golden star of courage" in g.story.get_text(), "full chest")
        click(g, "Back")
        # Number keys must not fire while typing in a text box.
        g.render_intro()
        click(g, "Sign in and save progress")
        click(g, "Create a new player")
        ev = rg.Gdk.Event.new(rg.Gdk.EventType.KEY_PRESS)
        ev.keyval = rg.Gdk.KEY_1
        g.window.set_focus(g.form_entries[0])
        check(g.on_key(g.window, ev) is False and g.stage == "account", "number key fired inside a text box")
        check(rg.PLAYERS_FILE.startswith("/tmp/"), "players file outside the test folder")
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        errors.append(repr(e))
    print("ERRORS:", errors if errors else "none", flush=True)
    sys.stderr.flush()
    Gtk.main_quit()
    if errors:
        os._exit(1)


GLib.idle_add(run)
Gtk.main()
