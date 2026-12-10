#!/usr/bin/env python3
"""The Gypsy Princess Rescue: an accessible GTK adventure game.

Copyright (C) 2026 Carol.
This program is free software under the GNU General Public License, version 3.
"""

import json
import os
import random
import subprocess

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib

try:
    gi.require_version("Gst", "1.0")
    from gi.repository import Gst
    Gst.init(None)
except (ImportError, ValueError):
    Gst = None

import minigames

SAVE_DIR = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"),
                        "gypsy-princess-rescue")
SAVE_FILE = os.path.join(SAVE_DIR, "minigames.json")

CSS = b"""
window, label, button { font-size: 15pt; }
button { padding: 6px 12px; }
button:focus, label:focus, scale:focus, checkbutton:focus {
    outline: 3px solid #e8a400; outline-offset: 2px;
}
.status { font-weight: bold; }
"""


GATES = [
    ("Ashwing, the first dragon", "Dragon", [
        ("In the 1600s, people sometimes used candles to light their homes.", True),
        ("A compass points toward the North Pole, not toward the sun at noon.", True),
        ("A week has eight days.", False),
        ("Water can put out an ordinary wood fire.", True),
    ]),
    ("Brindle, the ogre of the old bridge", "Ogre", [
        ("A map can help a traveler find a route through a maze.", True),
        ("The moon makes its own light like the sun.", False),
        ("A year has twelve months.", True),
        ("A key is usually used to open a lock.", True),
    ]),
    ("Cinderclaw, the second dragon", "Dragon", [
        ("Tweety is a small yellow canary in the Looney Tunes stories.", True),
        ("A dragonfly is a kind of bird.", False),
        ("A triangle has three sides.", True),
        ("Snow is usually warmer than a summer fire.", False),
    ]),
    ("Mossbeard, keeper of the dungeon gate", "Ogre", [
        ("A library is a place where books can be found.", True),
        ("A unicorn is traditionally described as having one horn.", True),
        ("The sun rises in the west.", False),
        ("A castle moat is often filled with water.", True),
    ]),
]

class SoundPlayer:
    """Optional GStreamer playback; sound starts only after user opt-in."""

    FILES = {
        "forest": "forest-ambience.ogg",
        "footsteps": "forest-footsteps.ogg",
        "door": "cottage-door.ogg",
        "dragon": "dragon-roar.ogg",
    }

    def __init__(self):
        import os
        self.enabled = False
        self.volume = 0.35
        self.ambience = None
        self.effects = []
        self.directory = os.path.join(os.path.dirname(__file__), "assets", "audio")

    def play(self, name, loop=False):
        import os
        if not self.enabled or Gst is None or name not in self.FILES:
            return
        path = os.path.join(self.directory, self.FILES[name])
        if not os.path.isfile(path):
            return
        if loop:
            self.stop_ambience()
        player = Gst.ElementFactory.make("playbin", None)
        if player is None:
            return
        player.set_property("uri", GLib.filename_to_uri(path))
        player.set_property("volume", self.volume)
        bus = player.get_bus()
        bus.add_signal_watch()
        bus.connect("message::eos", self._finished, player, loop)
        bus.connect("message::error", self._finished, player, False)
        if loop:
            self.ambience = player
        else:
            self.effects.append(player)
        player.set_state(Gst.State.PLAYING)

    def _finished(self, bus, message, player, loop):
        if loop and self.enabled and player is self.ambience:
            player.seek_simple(Gst.Format.TIME, Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT, 0)
            player.set_state(Gst.State.PLAYING)
            return
        self._stop(player)

    def _stop(self, player):
        if player is None:
            return
        player.get_bus().remove_signal_watch()
        player.set_state(Gst.State.NULL)
        if player is self.ambience:
            self.ambience = None
        if player in self.effects:
            self.effects.remove(player)

    def stop_ambience(self):
        self._stop(self.ambience)

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))
        if self.ambience:
            self.ambience.set_property("volume", self.volume)
        for player in self.effects:
            player.set_property("volume", self.volume)

    def stop_all(self):
        self.enabled = False
        self.stop_ambience()
        for player in list(self.effects):
            self._stop(player)


class RealmGame:
    def __init__(self):
        self.stage = "intro"
        self.gate = 0
        self.question = 0
        self.steps = 0
        self.years = 18
        self.journal = []
        self.mini_return_stage = "intro"
        self.mini = None
        self.mini_index = 0
        self.best = self.load_best()
        self.sound_player = SoundPlayer()
        self.choice_buttons = []

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        # Focusing the story should not select all of its text.
        Gtk.Settings.get_default().set_property("gtk-label-select-on-focus", False)

        self.window = Gtk.Window(title="The Gypsy Princess Rescue")
        self.window.set_default_size(820, 700)
        self.window.set_border_width(18)
        self.window.connect("destroy", self.quit)
        self.window.connect("key-press-event", self.on_key)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.window.add(outer)
        title = Gtk.Label()
        title.set_markup("<span size='xx-large' weight='bold'>The Gypsy Princess Rescue</span>")
        title.set_xalign(0)
        outer.pack_start(title, False, False, 0)
        self.status = Gtk.Label()
        self.status.set_xalign(0)
        self.status.set_line_wrap(True)
        self.status.get_style_context().add_class("status")
        outer.pack_start(self.status, False, False, 0)
        self.story = Gtk.Label()
        self.story.set_xalign(0)
        self.story.set_yalign(0)
        self.story.set_line_wrap(True)
        self.story.set_selectable(True)
        self.story.set_can_focus(True)
        self.name_of(self.story, "Story")
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(170)
        scroll.add(self.story)
        outer.pack_start(scroll, True, True, 0)
        choices_label = Gtk.Label(label="Choices (press Tab, or a number key)")
        choices_label.set_xalign(0)
        outer.pack_start(choices_label, False, False, 0)
        self.choices = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.name_of(self.choices, "Choices")
        choices_scroll = Gtk.ScrolledWindow()
        choices_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        choices_scroll.set_min_content_height(230)
        choices_scroll.add(self.choices)
        self.choices_scroll = choices_scroll
        outer.pack_start(choices_scroll, True, True, 0)

        settings = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.say_button = Gtk.Button(label="Read story aloud")
        self.say_button.set_tooltip_text("Speak the story once with the computer voice.")
        self.say_button.connect("clicked", lambda *_: self.speak(self.story.get_text(), force=True))
        settings.pack_start(self.say_button, False, False, 0)
        self.voice_toggle = Gtk.CheckButton(label="Game reads every new scene (for play without a screen reader)")
        self.voice_toggle.set_tooltip_text("Off by default so it does not talk over your screen reader.")
        settings.pack_start(self.voice_toggle, False, False, 0)
        outer.pack_start(settings, False, False, 0)
        self.sound_toggle = Gtk.CheckButton(label="Play forest ambience and sound effects (off by default)")
        self.sound_toggle.connect("toggled", self.toggle_sounds)
        outer.pack_start(self.sound_toggle, False, False, 0)
        sound_volume = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        volume_label = Gtk.Label(label="Sound volume")
        self.volume = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
        self.volume.set_value(35)
        self.volume.set_hexpand(True)
        self.name_of(self.volume, "Sound volume")
        volume_label.set_mnemonic_widget(self.volume)
        self.volume.connect("value-changed", lambda scale: self.sound_player.set_volume(scale.get_value() / 100))
        sound_volume.pack_start(volume_label, False, False, 0)
        sound_volume.pack_start(self.volume, True, True, 0)
        outer.pack_start(sound_volume, False, False, 0)

        self.window.show_all()
        self.render_intro()

    # ----- helpers -------------------------------------------------------
    @staticmethod
    def name_of(widget, name):
        acc = widget.get_accessible()
        if acc is not None:
            acc.set_name(name)

    def quit(self, *_):
        self.sound_player.stop_all()
        Gtk.main_quit()

    def load_best(self):
        try:
            with open(SAVE_FILE) as f:
                data = json.load(f)
            return {k: int(v) for k, v in data.get("best_stars", {}).items()}
        except (OSError, ValueError, AttributeError):
            return {}

    def save_best(self):
        try:
            os.makedirs(SAVE_DIR, exist_ok=True)
            tmp = SAVE_FILE + ".tmp"
            with open(tmp, "w") as f:
                json.dump({"best_stars": self.best}, f, indent=1)
            os.replace(tmp, SAVE_FILE)
        except OSError:
            pass

    def speak(self, text, force=False):
        """Use the computer voice only when asked, so it never talks over a screen reader."""
        if not (force or self.voice_toggle.get_active()):
            return False
        try:
            subprocess.run(["spd-say", "-C"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=2)
            subprocess.Popen(["spd-say", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.spoke = True
        except (OSError, subprocess.SubprocessError):
            pass
        return False

    def show(self, status, text, choices):
        """Show one scene: a status line, the story text and numbered choice buttons.

        Focus moves to the story so a screen reader reads the new scene at once;
        Tab then moves to the first choice.
        """
        self.current_text = text
        self.status.set_text(status)
        self.story.set_text(text)
        self.story.select_region(0, 0)
        for child in self.choices.get_children():
            self.choices.remove(child)
            child.destroy()
        self.choice_buttons = []
        for number, (label, callback) in enumerate(choices, start=1):
            shown = f"{number}. {label}" if number <= 10 else label
            b = Gtk.Button(label=shown)
            b.set_halign(Gtk.Align.FILL)
            b.get_child().set_xalign(0)
            b.get_child().set_line_wrap(True)
            b.connect("clicked", lambda _b, cb=callback: cb())
            self.choices.pack_start(b, False, False, 0)
            self.choice_buttons.append(b)
        self.choices.show_all()
        self.choices_scroll.get_vadjustment().set_value(0)
        self.story.grab_focus()
        self.story.select_region(0, 0)
        self.speak(f"{status} {text}")

    def toggle_sounds(self, button):
        self.sound_player.enabled = button.get_active()
        if not self.sound_player.enabled:
            self.sound_player.stop_all()
        elif self.stage == "route" and self.gate >= 1:
            self.sound_player.play("forest", loop=True)

    def sync_sounds_for_route(self):
        if not self.sound_player.enabled:
            self.sound_player.stop_ambience()
            return
        if self.gate >= 1:
            if self.sound_player.ambience is None:
                self.sound_player.play("forest", loop=True)
            self.sound_player.play("footsteps")
        else:
            self.sound_player.stop_ambience()

    # ----- story ---------------------------------------------------------
    def render_intro(self):
        self.stage = "intro"
        self.show(
            "Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. "
            "F1 help, F2 back to the story text, Escape stops the computer voice.",
            "It is the year 1648 in the enchanted realm of Bellflower. Queen Sweetpea and King Teddy Bear rule from a moonlit castle. Ogres have crossed the forest, dragons circle the hills, and the roads have become dangerous. Tweety Bird, the little canary, has carried a message from Marigold, an eighteen-year-old scholar held in a cottage behind a maze of vines and corn. Marigold asks for help escaping, and says she will choose her own future once she is free. The royal court promises the rescuing knight a chance to court her, if she wishes. Your journey runs through a dungeon, a castle archive, the forest maze, and four guardian gates. Answer four true or false questions at every dragon and ogre gate. Each correct answer brings you closer to the cottage. You can begin a whole life after the rescue.",
            [("Begin the adventure", self.start),
             ("Play the twenty mini games", self.open_mini_games)])

    def start(self):
        self.stage = "route"
        self.route_scene()

    def route_scene(self):
        self.stage = "route"
        self.sync_sounds_for_route()
        scenes = [
            "The castle scribe gives you a lantern, a compass, and a map. Tweety Bird perches on your shoulder and chirps the route: descend through the dungeon, cross the fern forest, then follow the maze to Marigold's cottage.",
            "You have entered the dungeon beneath Sweetpea's castle. Its old walls hold maps of the forest and a secret stair to the first guardian.",
            "Beyond the dungeon, you meet Bugs Bunny at the forest path. He points out three safe landmarks: a bell tower, a silver stream, and an old oak. The corn maze begins beyond the stream.",
            "You are deep in the maze. Daffy Duck has distracted the ogres while Tweety sings from the treetops. Ahead, dragons guard the last vine gate around Marigold's cottage.",
            "The last guardian steps aside. Marigold's cottage is just ahead.",
        ]
        choices = []
        if self.gate < len(GATES):
            name, kind, _ = GATES[self.gate]
            choices.append((f"Approach {name}", self.begin_gate))
        else:
            choices.append(("Reach Marigold's cottage", self.rescue_scene))
        choices.append(("Play the mini games", self.open_mini_games))
        self.show(f"Guardians passed: {self.gate} of {len(GATES)}. Correct answers: {self.steps} of 16.",
                  scenes[min(self.gate, 4)], choices)

    def begin_gate(self):
        self.question = 0
        self.ask_question()

    def ask_question(self, before=""):
        name, kind, questions = GATES[self.gate]
        self.stage = "quiz"
        statement, answer = questions[self.question]
        if self.question == 0 and not before:
            self.sound_player.play("dragon" if kind == "Dragon" else "footsteps")
        self.correct_answer = answer
        self.show(f"Guardian {self.gate + 1} of 4: {name}, the {kind.lower()}. Question {self.question + 1} of 4.",
                  f"{before}{name} blocks the path. True or false: {statement}",
                  [("True", lambda: self.answer(True)), ("False", lambda: self.answer(False)),
                   ("Take a break in the mini game hall", self.open_mini_games)])

    def answer(self, answer):
        if answer != self.correct_answer:
            self.ask_question("That answer is not correct. The guardian waits patiently. Try this question again; you do not lose progress. ")
            return
        self.steps += 1
        self.question += 1
        if self.question < 4:
            self.ask_question("Correct. You move one step closer to the cottage. ")
            return
        name = GATES[self.gate][0]
        self.gate += 1
        self.stage = "gate_done"
        self.show(f"Guardian passed. Guardians passed: {self.gate} of 4.",
                  f"Correct. {name} bows and opens the path. You have moved one step closer to the cottage.",
                  [("Continue along the path", self.route_scene)])

    def rescue_scene(self):
        self.stage = "rescue"
        self.sound_player.stop_ambience()
        self.sound_player.play("door")
        self.show("Cottage reached. Marigold is safe and free to choose what happens next.",
                  "You reach the cottage. Tweety and Bugs help you loosen the vines while Daffy and the unicorns draw the dragons away. Marigold steps outside, carrying her books. She thanks you for listening to her message. Queen Sweetpea and King Teddy Bear welcome her back to the castle. They offer you a place at court and say that Marigold may accept or decline any courtship. Marigold says she would like time to travel and learn more about the realm before making any promises. You agree. The rescue is only the beginning of a long life together in Bellflower.",
                  [("Begin life after the rescue", self.life_scene)])

    def life_scene(self):
        self.stage = "life"
        options = [
            ("Travel the realm with Marigold and Tweety", "You and Marigold explore the realm as friends and companions. She studies its plants, and Tweety guides you through the woods."),
            ("Build a home near the castle", "You build a welcoming home. Bugs Bunny visits with garden vegetables, and Daffy Duck tells a very long story at supper."),
            ("Serve the realm as a knight and teacher", "You teach young knights to listen carefully and settle disputes peacefully. King Teddy Bear entrusts you with a post at the castle."),
            ("Ask Marigold whether she wants to court you", "You ask Marigold privately and give her room to answer freely. She says she enjoys your friendship and would like to court you. You agree to take things at her pace."),
        ]
        if self.years >= 100:
            choices = [("Finish this life's story", self.ending)]
        else:
            choices = [(label, lambda l=label, o=outcome: self.life_choice(l, o)) for label, outcome in options]
        choices.append(("Play the mini games", self.open_mini_games))
        self.show(f"Life story. You are {self.years}. Chapters so far: {len(self.journal)}.",
                  f"You are {self.years} years old. Choose how you spend this season of life. Your journal "
                  "records each chapter. Marigold makes her own choices alongside you.", choices)

    def life_choice(self, label, outcome):
        self.journal.append(f"Age {self.years}: {label}. {outcome}")
        self.years = min(100, self.years + 10)
        self.show(f"Life story. You are {self.years}.", outcome + f" Time passes. You are now {self.years} years old.",
                  [("Choose the next chapter", self.life_scene)])

    def ending(self):
        self.stage = "ending"
        self.show(f"The end of your life story. Age {self.years}. Chapters recorded: {len(self.journal)}.",
                  f"You have lived a full life in Bellflower. At {self.years}, you look back on {len(self.journal)} chapters. The realm remembers the day the cottage gates opened, and Marigold's books and gardens flourish for generations. Thank you for playing The Gypsy Princess Rescue. Press Start a new story to play again, or Read my journal to hear your life chapters.",
                  [("Read my journal", self.read_journal), ("Start a new story", self.reset),
                   ("Play the mini games", self.open_mini_games)])

    def read_journal(self):
        self.show("Your journal.", " ".join(self.journal) if self.journal else "No chapters were recorded.",
                  [("Return to the ending", self.ending)])

    def reset(self):
        self.gate, self.question, self.steps, self.years, self.journal = 0, 0, 0, 18, []
        self.render_intro()

    # ----- mini games ----------------------------------------------------
    def open_mini_games(self):
        if not self.stage.startswith("mini"):
            self.mini_return_stage = self.stage
        self.mini_game_menu()

    def stars_text(self, n):
        return "no stars yet" if not n else f"{n} star" + ("" if n == 1 else "s")

    def mini_game_menu(self):
        self.stage = "mini_menu"
        self.mini = None
        total = sum(self.best.values())
        choices = []
        for i, cls in enumerate(minigames.GAMES):
            best = self.best.get(cls.__name__, 0)
            choices.append((f"{cls.title}. {cls.kind}. Best: {self.stars_text(best)}.",
                            lambda i=i: self.play_mini_game(i)))
        choices.append(("Return to the story", self.return_from_mini_games))
        self.show(f"Mini game hall. Stars collected: {total} of 60.",
                  "Welcome to the mini game hall. There are twenty different games: memory, numbers, "
                  "words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your "
                  "best result is saved. Choose a game. The last choice returns to the story.", choices)

    def return_from_mini_games(self):
        destination = self.mini_return_stage
        if destination == "quiz":
            self.ask_question("You return to the gate. ")
        elif destination in ("route", "gate_done"):
            self.route_scene()
        elif destination == "life":
            self.life_scene()
        elif destination == "ending":
            self.ending()
        else:
            self.render_intro()

    def play_mini_game(self, index):
        self.stage = "mini_game"
        self.mini_index = index
        self.mini = minigames.GAMES[index](random.Random())
        self.mini_turn(f"{self.mini.title}. {self.mini.rules}")

    def mini_turn(self, before):
        game = self.mini
        choices = [(label, lambda i=i: self.mini_choose(i)) for i, label in enumerate(game.options())]
        choices.append(("Hear the rules again", lambda: self.mini_turn(game.rules)))
        choices.append(("Leave this game", self.mini_game_menu))
        self.show(f"Mini game {self.mini_index + 1} of 20: {game.title}.",
                  f"{before}\n\n{game.prompt()}", choices)

    def mini_choose(self, i):
        game = self.mini
        feedback = game.choose(i)
        if not game.done:
            self.mini_turn(feedback)
            return
        stars = game.stars()
        key = type(game).__name__
        record = ""
        if stars > self.best.get(key, 0):
            self.best[key] = stars
            self.save_best()
            record = " That is your new best!"
        nxt = (self.mini_index + 1) % len(minigames.GAMES)
        self.stage = "mini_result"
        self.show(f"{game.title} finished. You earned {self.stars_text(stars)}.",
                  f"{feedback}\n\nYou earned {self.stars_text(stars)} out of 3.{record} "
                  f"Stars collected in the hall: {sum(self.best.values())} of 60.",
                  [("Play this game again", lambda: self.play_mini_game(self.mini_index)),
                   (f"Next game: {minigames.GAMES[nxt].title}", lambda: self.play_mini_game(nxt)),
                   ("Choose another mini game", self.mini_game_menu),
                   ("Return to the story", self.return_from_mini_games)])

    # ----- keyboard ------------------------------------------------------
    def on_key(self, _widget, event):
        key = event.keyval
        if key == Gdk.KEY_F1:
            help_text = ("Keyboard help. Tab and Shift Tab move between the story and the choices. "
                         "Enter or Space chooses. Number keys 1 to 9 and 0 pick choices 1 to 10. "
                         "F2 moves back to the story text. Escape stops the computer voice. "
                         "Press F2 now to return.")
            self.status.set_text(help_text)
            self.story.set_text(help_text + "\n\n" + self.current_text)
            self.story.grab_focus()
            self.story.select_region(0, 0)
            self.speak(help_text)
            return True
        if key == Gdk.KEY_F2:
            self.story.set_text(self.current_text)
            self.story.grab_focus()
            self.story.select_region(0, 0)
            return True
        if key == Gdk.KEY_Escape:
            if getattr(self, "spoke", False):
                subprocess.run(["spd-say", "-C"], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=2)
            return True
        if event.state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.MOD1_MASK):
            return False
        if isinstance(self.window.get_focus(), Gtk.Scale):
            return False
        digits = {getattr(Gdk, f"KEY_{n}"): n for n in range(10)}
        digits.update({getattr(Gdk, f"KEY_KP_{n}"): n for n in range(10)})
        if key in digits:
            n = digits[key] or 10
            if n <= len(self.choice_buttons):
                self.choice_buttons[n - 1].clicked()
            return True
        return False


if __name__ == "__main__":
    RealmGame()
    Gtk.main()
