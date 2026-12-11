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
import online
import profiles

SAVE_DIR = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"),
                        "gypsy-princess-rescue")
PLAYERS_FILE = os.path.join(SAVE_DIR, "players.json")
HERE = os.path.dirname(os.path.abspath(__file__))


def load_manual():
    """The manual lives in www/manual.js so every version shares one copy."""
    with open(os.path.join(HERE, "www", "manual.js"), encoding="utf-8") as f:
        text = f.read()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


MANUAL = load_manual()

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

STORY_INTRO = "It is the year 1648 in the enchanted realm of Bellflower. Queen Sweetpea and King Teddy Bear rule from a moonlit castle. Ogres have crossed the forest, dragons circle the hills, and the roads have become dangerous. Tweety Bird, the little canary, has carried a message from Marigold, an eighteen-year-old scholar held in a cottage behind a maze of vines and corn. Marigold asks for help escaping, and says she will choose her own future once she is free. The royal court promises the rescuing knight a chance to court her, if she wishes. Your journey runs through a dungeon, a castle archive, the forest maze, and four guardian gates. Answer four true or false questions at every dragon and ogre gate. Each correct answer brings you closer to the cottage. You can begin a whole life after the rescue."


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
        self.place = "start"
        self.rescued = False
        self.finished = False
        self.best = {}
        self.profiles = profiles.Profiles(PLAYERS_FILE)
        self.player = None
        self.password_tries = 0
        self.last_upload = None
        self.form_entries = []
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

    def show(self, status, text, choices, fields=()):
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
        self.form_entries = []
        for label_text, secret in fields:
            entry = Gtk.Entry()
            entry.set_activates_default(False)
            if secret:
                entry.set_visibility(False)
                entry.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            label = Gtk.Label.new_with_mnemonic(label_text)
            label.set_xalign(0)
            label.set_mnemonic_widget(entry)
            self.name_of(entry, label_text.replace("_", ""))
            entry.connect("activate", lambda *_: self.choice_buttons and self.choice_buttons[0].clicked())
            self.choices.pack_start(label, False, False, 0)
            self.choices.pack_start(entry, False, False, 0)
            self.form_entries.append(entry)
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
        if self.form_entries:
            acc = self.form_entries[0].get_accessible()
            if acc is not None:
                acc.set_description(f"{status} {text}")
            self.form_entries[0].grab_focus()
        self.speak(f"{status} {text}")
        self.autosave()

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
        who = (f"Signed in as {self.player}; your progress saves by itself."
               if self.player else "Playing as a guest; progress is not saved. Choose Sign in and save progress to keep it.")
        choices = []
        if self.has_story():
            choices.append(("Continue my story", self.continue_story))
            choices.append(("Start a new story (replaces the story in progress)", self.new_story))
        else:
            choices.append(("Begin the adventure", self.start))
        choices += [("Play the twenty mini games", self.open_mini_games),
                    (f"Player: {self.player}. Save, switch player or sign out" if self.player
                     else "Sign in and save progress", self.account_menu),
                    ("Scoreboard", lambda: self.scoreboard(self.render_intro)),
                    ("Instruction manual", lambda: self.manual_contents(self.render_intro))]
        self.show(
            "Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. "
            "F1 help, F2 back to the story text, Escape stops the computer voice. " + who,
            STORY_INTRO, choices)

    def start(self):
        self.stage = "route"
        self.route_scene()

    def route_scene(self):
        self.stage = "route"
        self.place = "route"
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
        self.place = "quiz"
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
        self.place = "route"
        self.show(f"Guardian passed. Guardians passed: {self.gate} of 4.",
                  f"Correct. {name} bows and opens the path. You have moved one step closer to the cottage.",
                  [("Continue along the path", self.route_scene)])

    def rescue_scene(self):
        self.stage = "rescue"
        self.place = "rescue"
        self.rescued = True
        self.sound_player.stop_ambience()
        self.sound_player.play("door")
        self.show("Cottage reached. Marigold is safe and free to choose what happens next.",
                  "You reach the cottage. Tweety and Bugs help you loosen the vines while Daffy and the unicorns draw the dragons away. Marigold steps outside, carrying her books. She thanks you for listening to her message. Queen Sweetpea and King Teddy Bear welcome her back to the castle. They offer you a place at court and say that Marigold may accept or decline any courtship. Marigold says she would like time to travel and learn more about the realm before making any promises. You agree. The rescue is only the beginning of a long life together in Bellflower.",
                  [("Begin life after the rescue", self.life_scene)])

    def life_scene(self):
        self.stage = "life"
        self.place = "life"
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
        self.place = "ending"
        self.finished = True
        self.show(f"The end of your life story. Age {self.years}. Chapters recorded: {len(self.journal)}.",
                  f"You have lived a full life in Bellflower. At {self.years}, you look back on {len(self.journal)} chapters. The realm remembers the day the cottage gates opened, and Marigold's books and gardens flourish for generations. Thank you for playing The Gypsy Princess Rescue. Press Start a new story to play again, or Read my journal to hear your life chapters.",
                  [("Read my journal", self.read_journal), ("Start a new story", self.reset),
                   ("Play the mini games", self.open_mini_games)])

    def read_journal(self):
        self.show("Your journal.", " ".join(self.journal) if self.journal else "No chapters were recorded.",
                  [("Return to the ending", self.ending)])

    def reset(self):
        self.clear_story()
        self.render_intro()

    # ----- saving --------------------------------------------------------
    def has_story(self):
        return self.place != "start" or self.steps > 0

    def progress(self):
        return {"place": self.place, "gate": self.gate, "question": self.question, "steps": self.steps,
                "years": self.years, "journal": list(self.journal), "rescued": self.rescued,
                "finished": self.finished}

    def autosave(self):
        if self.player:
            self.profiles.save(self.player, self.progress(), self.best)
            self.share_scores()

    def share_scores(self):
        """Send name, stars and story progress to the worldwide board, only if this player chose to."""
        url = online.server_url()
        on, pid = self.profiles.sharing(self.player) if self.player else (False, None)
        if not (url and on and pid):
            return
        progress = self.progress()
        payload = {"id": pid, "name": self.player, "best": {k: v for k, v in self.best.items() if v},
                   "rank": profiles.story_rank(progress), "story": profiles.story_summary(progress)}
        if payload == self.last_upload:
            return
        self.last_upload = payload
        online.in_background(lambda: online.submit(url, payload), lambda _result: None)

    def clear_story(self):
        self.place, self.gate, self.question, self.steps = "start", 0, 0, 0
        self.years, self.journal, self.rescued, self.finished = 18, [], False, False

    def restore(self, saved):
        self.clear_story()
        if not saved:
            return
        self.place = saved.get("place", "start")
        self.gate = max(0, min(4, int(saved.get("gate", 0))))
        self.question = max(0, min(3, int(saved.get("question", 0))))
        self.steps = int(saved.get("steps", 0))
        self.years = max(18, min(100, int(saved.get("years", 18))))
        self.journal = [str(j) for j in saved.get("journal", [])]
        self.rescued = bool(saved.get("rescued"))
        self.finished = bool(saved.get("finished"))

    def continue_story(self):
        place = self.place
        if place == "quiz" and self.gate < len(GATES):
            self.ask_question("Welcome back. ")
        elif place == "rescue":
            self.rescue_scene()
        elif place == "life":
            self.life_scene()
        elif place == "ending":
            self.ending()
        else:
            self.route_scene()

    def new_story(self):
        self.clear_story()
        self.start()

    # ----- sign in -------------------------------------------------------
    def account_menu(self):
        self.stage = "account"
        if self.player:
            choices = [("Save my progress now", self.save_now)]
            if self.has_story():
                choices.append(("Continue my story", self.continue_story))
            on, _pid = self.profiles.sharing(self.player)
            choices += [("Start a new story (keeps your mini game stars)", self.new_story),
                        (f"Share my scores on the worldwide scoreboard: {'on' if on else 'off'}", self.sharing_screen),
                        ("Switch to another player", self.sign_out_then_choose),
                        ("Sign out", self.sign_out),
                        ("Back to the opening screen", self.render_intro)]
            self.show(f"Signed in as {self.player}.",
                      f"You are signed in as {self.player}. The game saves by itself after every step of the "
                      "story and after every mini game. Where you are in the story: "
                      f"{profiles.story_summary(self.progress())}. Mini game stars: {sum(self.best.values())} of 60.",
                      choices)
            return
        names = self.profiles.names()
        choices = [(f"Sign in as {name}" + (" (password)" if self.profiles.has_password(name) else ""),
                    lambda n=name: self.choose_player(n)) for name in names]
        choices += [("Create a new player", self.new_player_form),
                    ("Back to the opening screen", self.render_intro)]
        text = ("Sign in to save your story and mini game stars and to appear on the scoreboard. "
                "Saves stay on this computer. ")
        text += (f"There {'is one player' if len(names) == 1 else f'are {len(names)} players'} here. Choose your name, "
                 "or create a new player." if names else "Nobody has signed in here yet. Choose Create a new player.")
        self.show("Sign in and save progress.", text, choices)

    def choose_player(self, name, error=""):
        if not self.profiles.has_password(name):
            self.finish_sign_in(name)
            return
        self.stage = "account"
        self.show(f"Sign in as {name}.",
                  f"{error}Type the password for {name}, then press Enter or choose Sign in.",
                  [("Sign in", lambda: self.check_password(name)), ("Back", self.account_menu)],
                  fields=[("_Password", True)])
        self.form_entries[0].grab_focus()

    def check_password(self, name):
        if self.profiles.check(name, self.form_entries[0].get_text()):
            self.password_tries = 0
            self.finish_sign_in(name)
            return
        self.password_tries += 1
        if self.password_tries >= 5:
            self.password_tries = 0
            self.account_menu()
            self.status.set_text("That password was wrong five times. Please ask the player to sign in.")
            return
        self.choose_player(name, "That password is not right. Please try again. ")

    def new_player_form(self, error="", name=""):
        self.stage = "account"
        self.show("Create a new player.",
                  f"{error}Type your name. A password is optional: leave both password boxes empty for none, or "
                  f"use at least {profiles.MIN_PASSWORD} characters. Then choose Create player.",
                  [("Create player", self.create_player), ("Back", self.account_menu)],
                  fields=[("Your _name", False), ("_Password (optional)", True), ("Password _again", True)])
        self.form_entries[0].set_text(name)
        self.form_entries[0].grab_focus()

    def create_player(self):
        name, password, again = (e.get_text() for e in self.form_entries)
        error = self.profiles.validate_new(name, password, again)
        if error:
            self.new_player_form(error + " ", name)
            return
        self.finish_sign_in(self.profiles.create(name, password), new=True)

    def finish_sign_in(self, name, new=False):
        saved, best = self.profiles.load(name)
        self.player = name
        self.profiles.sign_in(name)
        if saved and (saved.get("place", "start") != "start" or saved.get("steps")):
            self.restore(saved)
            kept = "Your saved story is loaded."
        else:
            kept = "The story you were playing will now be saved for you." if self.has_story() else ""
        # Stars earned as a guest carry over only into a brand-new player.
        if not new:
            self.best = {}
        for key, stars in best.items():
            self.best[key] = max(stars, self.best.get(key, 0))
        greeting = f"Welcome, {name}! Your player is ready." if new else f"Welcome back, {name}!"
        choices = []
        if self.has_story():
            choices.append(("Continue my story", self.continue_story))
            choices.append(("Start a new story (keeps your mini game stars)", self.new_story))
        else:
            choices.append(("Begin the adventure", self.start))
        choices += [("Play the twenty mini games", self.open_mini_games),
                    ("Scoreboard", lambda: self.scoreboard(self.render_intro)),
                    ("Back to the opening screen", self.render_intro)]
        self.show(f"Signed in as {name}.",
                  f"{greeting} {kept} Where you are in the story: {profiles.story_summary(self.progress())}. "
                  f"Mini game stars: {sum(self.best.values())} of 60. From now on the game saves by itself.",
                  choices)

    def sharing_screen(self):
        self.stage = "account"
        on, _pid = self.profiles.sharing(self.player)
        if on:
            self.show("Worldwide sharing is on.",
                      f"Your name, {self.player}, your mini game stars and how far you got in the story are shared on "
                      "the worldwide scoreboard. Turning sharing off also removes you from that board.",
                      [("Turn sharing off and remove me", self.stop_sharing), ("Keep sharing on", self.account_menu)])
            return
        self.show("Share your scores worldwide?",
                  f"The worldwide scoreboard shows players from every computer and phone. If you turn sharing on, "
                  f"your player name, {self.player}, your mini game stars and how far you got in the story are sent "
                  "over the internet and anyone can see them. Nothing else is sent: no password and no other details. "
                  "Use a nickname if you would rather not show your real name. You can turn it off at any time.",
                  [("Yes, share my name and stars", self.start_sharing), ("No, keep my scores on this computer", self.account_menu)])

    def start_sharing(self):
        self.profiles.set_sharing(self.player, True, online.new_id())
        self.last_upload = None
        self.account_menu()
        self.status.set_text("Sharing is on." if online.server_url()
                             else "Sharing is on. The worldwide scoreboard is not set up yet; your scores will be sent once it is.")

    def stop_sharing(self):
        _on, pid = self.profiles.sharing(self.player)
        self.profiles.set_sharing(self.player, False)
        url = online.server_url()
        if url and pid:
            online.in_background(lambda: online.remove(url, pid), lambda _result: None)
        self.last_upload = None
        self.account_menu()
        self.status.set_text("Sharing is off, and you are being removed from the worldwide scoreboard.")

    def save_now(self):
        ok = self.profiles.save(self.player, self.progress(), self.best)
        self.account_menu()
        self.status.set_text("Saved." if ok else "Sorry, the game could not save. Check that the disk is not full.")

    def sign_out(self, then=None):
        if self.player:
            self.profiles.save(self.player, self.progress(), self.best)
        self.player = None
        self.best = {}
        self.clear_story()
        (then or self.render_intro)()

    def sign_out_then_choose(self):
        self.sign_out(self.account_menu)

    # ----- scoreboard ----------------------------------------------------
    def scoreboard(self, back):
        self.stage = "scoreboard"
        self.board_back = back
        rows = self.profiles.overall()
        if rows:
            lines = [f"{i}. {name}: {self.stars_text(total)} of 60, {summary}."
                     for i, (name, total, summary) in enumerate(rows[:10], start=1)]
            text = "Top players overall, by mini game stars and then by how far they got in the story.\n" + "\n".join(lines)
        else:
            text = "Nobody is on the scoreboard yet. Sign in and play to get on it."
        if not self.player:
            text += "\n\nYou are playing as a guest, so your scores are not on the board."
        choices = [("Worldwide scoreboard", self.world_board)]
        choices += [(f"Scoreboard for {cls.title}", lambda i=i: self.game_board(i))
                    for i, cls in enumerate(minigames.GAMES)]
        choices.append(("Back", back))
        self.show(f"Scoreboard. {len(rows)} player{'' if len(rows) == 1 else 's'} on this computer.", text, choices)

    def world_board(self):
        back = lambda: self.scoreboard(self.board_back)  # noqa: E731
        url = online.server_url()
        if not url:
            self.show("Worldwide scoreboard.", "The worldwide scoreboard is not set up yet. Until it is, the scoreboard "
                      "shows players on this computer.", [("Back to the scoreboard", back)])
            return
        self.stage = "world_loading"
        self.show("Worldwide scoreboard.", "Loading the worldwide scoreboard. Please wait.", [("Back to the scoreboard", back)])

        def done(result):
            GLib.idle_add(self.world_loaded, result)
        online.in_background(lambda: online.fetch_scores(url), done)

    def world_loaded(self, result):
        if self.stage != "world_loading":
            return False
        data, error = result
        back = lambda: self.scoreboard(self.board_back)  # noqa: E731
        if error:
            self.show("Worldwide scoreboard.", error, [("Try again", self.world_board), ("Back to the scoreboard", back)])
            return False
        self.world_data = data
        self.world_overall()
        return False

    def world_overall(self):
        self.stage = "world"
        data = self.world_data
        rows = data.get("overall", [])
        text = ("Top players worldwide.\n" + "\n".join(
            f"{i}. {r['name']}: {self.stars_text(r['stars'])} of 60, {r['story']}." for i, r in enumerate(rows, start=1))
            if rows else "Nobody has shared scores yet. Sign in and turn on sharing to be the first.")
        on = self.player and self.profiles.sharing(self.player)[0]
        if not on:
            text += "\n\nYour scores are not shared. To share them, sign in and choose Share my scores."
        choices = [(f"Worldwide: {cls.title}", lambda i=i: self.world_game(i)) for i, cls in enumerate(minigames.GAMES)]
        choices.append(("Back to the scoreboard", lambda: self.scoreboard(self.board_back)))
        self.show(f"Worldwide scoreboard. {data.get('players', 0)} players.", text, choices)

    def world_game(self, index):
        cls = minigames.GAMES[index]
        rows = self.world_data.get("games", {}).get(cls.__name__, [])
        text = (f"Best players worldwide in {cls.title}.\n" + "\n".join(
            f"{i}. {r['name']}: {self.stars_text(r['stars'])}." for i, r in enumerate(rows, start=1))
            if rows else f"Nobody worldwide has a star in {cls.title} yet.")
        nxt = (index + 1) % len(minigames.GAMES)
        self.show(f"Worldwide scoreboard for {cls.title}.", text,
                  [(f"Next: {minigames.GAMES[nxt].title}", lambda: self.world_game(nxt)),
                   ("Back to the worldwide scoreboard", self.world_overall)])

    def game_board(self, index):
        cls = minigames.GAMES[index]
        rows = self.profiles.for_game(cls.__name__)
        if rows:
            text = f"Best players in {cls.title}.\n" + "\n".join(
                f"{i}. {name}: {self.stars_text(stars)}." for i, (name, stars) in enumerate(rows[:10], start=1))
        else:
            text = f"Nobody has earned a star in {cls.title} yet."
        nxt = (index + 1) % len(minigames.GAMES)
        self.show(f"Scoreboard for {cls.title}.", text,
                  [(f"Next: {minigames.GAMES[nxt].title}", lambda: self.game_board(nxt)),
                   (f"Play {cls.title}", lambda: self.play_from_board(index)),
                   ("Back to the scoreboard", lambda: self.scoreboard(self.board_back))])

    def play_from_board(self, index):
        if not self.stage.startswith("mini"):
            self.mini_return_stage = self.place if self.place != "start" else "intro"
        self.play_mini_game(index)

    # ----- instruction manual -------------------------------------------
    def manual_pages(self):
        pages = [(c["title"], c["text"]) for c in MANUAL["chapters"]]
        for i, cls in enumerate(minigames.GAMES, start=1):
            g = MANUAL["games"][cls.__name__]
            pages.append((f"Mini game {i}: {cls.title}",
                          f"{cls.title}. {cls.kind}.\n\nHow to play: {g['how']}\n\nStars: {g['stars']}\n\nTip: {g['tip']}"))
        return pages

    def manual_contents(self, back):
        self.stage = "manual"
        self.manual_back = back
        pages = self.manual_pages()
        choices = [(title, lambda i=i: self.manual_page(i)) for i, (title, _t) in enumerate(pages)]
        choices.append(("Close the manual", back))
        self.show("Instruction manual: contents.",
                  f"The manual has {len(pages)} pages: five about the game, then one for each of the twenty mini "
                  "games. Choose a page. On every page you can go to the next or previous page, back to these "
                  "contents, or close the manual.", choices)

    def manual_page(self, index):
        self.stage = "manual"
        pages = self.manual_pages()
        title, text = pages[index]
        n = len(pages)
        self.show(f"Instruction manual, page {index + 1} of {n}: {title}.", text,
                  [("Next page", lambda: self.manual_page((index + 1) % n)),
                   ("Previous page", lambda: self.manual_page((index - 1) % n)),
                   ("Manual contents", lambda: self.manual_contents(self.manual_back)),
                   ("Close the manual", self.manual_back)])

    def manual_for_current_game(self):
        self.manual_back = lambda: self.mini_turn("Back to the game.")
        self.manual_page(len(MANUAL["chapters"]) + self.mini_index)

    # ----- mini games ----------------------------------------------------
    def open_mini_games(self):
        if not self.stage.startswith("mini"):
            self.mini_return_stage = self.stage if self.stage in ("route", "quiz", "gate_done", "life", "ending") else "intro"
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
        choices.append(("Scoreboard", lambda: self.scoreboard(self.mini_game_menu)))
        choices.append(("Instruction manual", lambda: self.manual_contents(self.mini_game_menu)))
        choices.append(("Return to the story", self.return_from_mini_games))
        self.show(f"Mini game hall. Stars collected: {total} of 60.",
                  "Welcome to the mini game hall. There are twenty different games: memory, numbers, "
                  "words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your "
                  "best result is saved when you are signed in. Choose a game. The scoreboard, the instruction manual and the way back to the story are at the end of the list.", choices)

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
        self.stage = "mini_game"
        game = self.mini
        choices = [(label, lambda i=i: self.mini_choose(i)) for i, label in enumerate(game.options())]
        choices.append(("Hear the rules again", lambda: self.mini_turn(game.rules)))
        choices.append(("Read the manual page for this game", self.manual_for_current_game))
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
            if self.player:
                self.profiles.save(self.player, self.progress(), self.best)
            record = " That is your new best!"
        nxt = (self.mini_index + 1) % len(minigames.GAMES)
        self.stage = "mini_result"
        self.show(f"{game.title} finished. You earned {self.stars_text(stars)}.",
                  f"{feedback}\n\nYou earned {self.stars_text(stars)} out of 3.{record} "
                  f"Stars collected in the hall: {sum(self.best.values())} of 60.",
                  [("Play this game again", lambda: self.play_mini_game(self.mini_index)),
                   (f"Next game: {minigames.GAMES[nxt].title}", lambda: self.play_mini_game(nxt)),
                   ("Choose another mini game", self.mini_game_menu),
                   ("Scoreboard", lambda: self.scoreboard(self.mini_game_menu)),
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
        if isinstance(self.window.get_focus(), (Gtk.Scale, Gtk.Entry)):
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
