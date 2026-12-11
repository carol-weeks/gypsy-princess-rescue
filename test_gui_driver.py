"""Driver for test_gui.sh: plays the GTK3 game through its buttons."""
import os
import random
import sys

sys.path.insert(0, os.environ["GAME_DIR"])
assert os.environ["HOME"].startswith("/tmp/"), "refusing to run with the real home folder"
import realm_game as rg  # noqa: E402
from gi.repository import GLib, Gtk  # noqa: E402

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


def play_story_gate(g):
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
        # Guest play is not saved.
        click(g, "Begin the adventure")
        play_story_gate(g)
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
        check(g.player == "Ann" and g.gate == 1, "player not created with story")
        click(g, "Continue my story")
        play_story_gate(g)
        click(g, "Approach")
        click(g, "True" if g.correct_answer else "False")
        check(g.place == "quiz" and g.gate == 2 and g.question == 1, "position")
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
        click(g, "Back")
        check(g.stage == "intro", "scoreboard back")
        # The manual: every page, and the page for the game being played.
        click(g, "Instruction manual")
        check(len(g.choice_buttons) == 26, f"manual contents has {len(g.choice_buttons)} choices")
        click(g, "Welcome and the story")
        for _ in range(25):
            check(g.story.get_text().strip(), "empty manual page")
            click(g, "Next page")
        check("page 1 of 25" in g.status.get_text(), "manual paging")
        click(g, "Close the manual")
        g.play_mini_game(10)
        click(g, "Read the manual page for this game")
        check("The Bell Tower Code" in g.status.get_text(), "manual page for game")
        click(g, "Close the manual")
        check(g.stage == "mini_game", "manual did not return to the game")
        # Worldwide scoreboard against a private server on this computer.
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "server"))
        import scoreboard_server
        import threading
        srv = scoreboard_server.make_server("127.0.0.1", 0, os.path.join(os.environ["HOME"], "scores.sqlite"))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        g.render_intro()
        click(g, "Scoreboard")
        click(g, "Worldwide scoreboard")
        check("not set up yet" in g.story.get_text(), "worldwide board without a server")
        os.environ["GPR_SCOREBOARD_URL"] = f"http://127.0.0.1:{srv.server_address[1]}"
        g.sign_out()
        click(g, "Sign in and save progress")
        click(g, "Sign in as Ann (password)")
        g.form_entries[0].set_text("rose1")
        click(g, "Sign in")
        check(srv.RequestHandlerClass.board.scores()["players"] == 0, "shared before the player agreed")
        click(g, "Back to the opening screen")
        click(g, "Player: Ann")
        click(g, "Share my scores on the worldwide scoreboard: off")
        click(g, "Yes, share my name and stars")
        g.render_intro()
        for _ in range(200):
            if srv.RequestHandlerClass.board.scores()["players"]:
                break
            GLib.usleep(20000)
        board = srv.RequestHandlerClass.board.scores()
        check(board["players"] == 1 and board["overall"][0]["name"] == "Ann", f"upload: {board}")
        click(g, "Scoreboard")
        click(g, "Worldwide scoreboard")
        for _ in range(300):
            if g.stage != "world_loading":
                break
            while Gtk.events_pending():
                Gtk.main_iteration()
            GLib.usleep(10000)
        check("1. Ann:" in g.story.get_text(), "worldwide board text: " + g.story.get_text())
        click(g, "Worldwide: The Dragon's Gems")
        check("1. Ann: 3 stars." in g.story.get_text(), "worldwide game board")
        g.render_intro()
        click(g, "Player: Ann")
        click(g, "Share my scores on the worldwide scoreboard: on")
        click(g, "Turn sharing off and remove me")
        for _ in range(200):
            if not srv.RequestHandlerClass.board.scores()["players"]:
                break
            GLib.usleep(20000)
        check(srv.RequestHandlerClass.board.scores()["players"] == 0, "not removed after sharing off")
        del os.environ["GPR_SCOREBOARD_URL"]
        srv.shutdown()
        # A full story as a guest: four guardians, the rescue, a whole life and the ending.
        g.sign_out()
        click(g, "Begin the adventure")
        for gate in range(4):
            check(not any("cottage" in l for l in labels(g)), f"cottage offered early at gate {gate}")
            play_story_gate(g)
        click(g, "Reach Marigold's cottage")
        check("You reach the cottage. Tweety" in g.story.get_text(), "rescue text")
        click(g, "Begin life after the rescue")
        while not any("Finish" in l for l in labels(g)):
            g.choice_buttons[0].clicked()
            click(g, "Choose the next chapter")
        click(g, "Finish")
        check(g.stage == "ending" and "full life in Bellflower" in g.story.get_text(), "ending")
        click(g, "Read my journal")
        click(g, "Return to the ending")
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
