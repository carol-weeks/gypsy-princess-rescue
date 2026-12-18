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


def load_storybook():
    """The new chapters, levels and hints live in www/storybook.js, shared by every version."""
    with open(os.path.join(HERE, "www", "storybook.js"), encoding="utf-8") as f:
        text = f.read()
    start = text.index("const STORYBOOK = ") + len("const STORYBOOK = ")
    return json.loads(text[start:text.index("\n};", start) + 2])


STORYBOOK = load_storybook()


def load_look():
    """Titles, pictures and colors for each screen, in the Thunder Ridge Heroes style (www/look.js, shared by every version)."""
    with open(os.path.join(HERE, "www", "look.js"), encoding="utf-8") as f:
        text = f.read()
    start = text.index("const LOOK = ") + len("const LOOK = ")
    return json.loads(text[start:text.index("\n};", start) + 2])


LOOK = load_look()


def load_fairy_tale():
    """The fairy tale (Grandmother Rosa's pages, three levels) lives in www/fairytale.js, shared by every version."""
    with open(os.path.join(HERE, "www", "fairytale.js"), encoding="utf-8") as f:
        text = f.read()
    start = text.index("const FAIRY_TALE = ") + len("const FAIRY_TALE = ")
    return json.loads(text[start:text.index("\n};", start) + 2])


FAIRY_TALE = load_fairy_tale()


def screen_reader_running():
    """True when Linda or Orca is running, so the game's own voice stays quiet (it only reads the process list)."""
    for args in (["pgrep", "-f", "--", "-linda-"], ["pgrep", "-x", "orca"]):
        try:
            if subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3).returncode == 0:
                return True
        except (OSError, subprocess.SubprocessError):
            pass
    return False
CHAPTERS = STORYBOOK["chapters"]
LEVELS = {int(k): v for k, v in STORYBOOK["levels"].items()}
GAME_INDEX = {cls.__name__: i for i, cls in enumerate(minigames.GAMES)}
SETTINGS_FILE = os.path.join(SAVE_DIR, "settings.json")
SETTINGS_DEFAULTS = {"music": False, "music_volume": 30, "sounds": False, "sound_volume": 35,
                     "large": False, "contrast": False}

CSS = b"""
window, label, button { font-size: 15pt; }
button { padding: 6px 12px; }
button:focus, label:focus, scale:focus, checkbutton:focus {
    outline: 3px solid #e8a400; outline-offset: 2px;
}
.status { font-weight: bold; }
"""
# The Thunder Ridge Heroes look: white text on a color for each screen, big white rounded buttons.
THEME_CSS = """
@define-color bg {bg};
window, scrolledwindow, viewport {{ background-color: @bg; }}
label {{ color: #ffffff; }}
.title {{ font-size: 22pt; font-weight: bold; }}
.art {{ font-size: 36pt; }}
button {{ background-image: none; background-color: #ffffff; color: #111111; border: 2px solid #ffffff;
         border-radius: 10px; padding: 10px 12px; box-shadow: none; text-shadow: none; }}
button label {{ color: #111111; }}
button:hover {{ background-color: #f3e5f5; }}
button:focus {{ outline: 4px solid #ffd600; outline-offset: 2px; }}
.bar button {{ background-color: rgba(255, 255, 255, 0.85); }}
entry {{ background-color: #ffffff; color: #111111; }}
"""
LARGE_CSS = b"""
window, label, button, entry { font-size: 21pt; }
"""
CONTRAST_CSS = b"""
window, scrolledwindow, viewport, box { background-color: #000000; }
label, checkbutton, checkbutton label { color: #ffffff; }
button { background-image: none; background-color: #000000; color: #ffff00; border: 2px solid #ffffff; }
button label { color: #ffff00; }
button:focus, label:focus, scale:focus, checkbutton:focus { outline: 4px solid #00ffff; }
entry { background-color: #000000; color: #ffffff; border: 2px solid #ffffff; }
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
    """Optional GStreamer playback; sound starts only after user opt-in.

    Sound effects and the forest ambience share one switch and volume. The music
    has its own switch and volume, and plays one looping tune at a time.
    """

    FILES = {
        "forest": "forest-ambience.ogg",
        "footsteps": "forest-footsteps.ogg",
        "door": "cottage-door.ogg",
        "dragon": "dragon-roar.ogg",
    }
    CUES = ("correct", "again", "page", "stars", "fanfare", "sparkle", "hint", "hum")

    def __init__(self):
        import os
        self.enabled = False
        self.volume = 0.35
        self.ambience = None
        self.effects = []
        self.directory = os.path.join(os.path.dirname(__file__), "assets", "audio")
        for name in self.CUES:
            self.FILES = dict(self.FILES, **{name: os.path.join("cues", name + ".ogg")})
        self.music_enabled = False
        self.music_volume = 0.3
        self.music = None
        self.song = None

    def _player(self, path, volume):
        player = Gst.ElementFactory.make("playbin", None)
        if player is None:
            return None
        player.set_property("uri", GLib.filename_to_uri(path))
        player.set_property("volume", volume)
        return player

    def play_music(self, name):
        """Loop the tune called name; keep it going if it is already playing."""
        import os
        self.song = name
        if not self.music_enabled or Gst is None or not name:
            self.stop_music()
            return
        if self.music is not None and getattr(self.music, "song", None) == name:
            return
        self.stop_music()
        path = os.path.join(self.directory, "music", name + ".ogg")
        if not os.path.isfile(path):
            return
        player = self._player(path, self.music_volume)
        if player is None:
            return
        player.song = name
        bus = player.get_bus()
        bus.add_signal_watch()
        bus.connect("message::eos", self._music_loop, player)
        self.music = player
        player.set_state(Gst.State.PLAYING)

    def _music_loop(self, bus, message, player):
        if player is self.music and self.music_enabled:
            player.seek_simple(Gst.Format.TIME, Gst.SeekFlags.FLUSH | Gst.SeekFlags.KEY_UNIT, 0)

    def stop_music(self):
        player, self.music = self.music, None
        if player is not None:
            player.get_bus().remove_signal_watch()
            player.set_state(Gst.State.NULL)

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, volume))
        if self.music is not None:
            self.music.set_property("volume", self.music_volume)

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
        self.stop_music()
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
        self.form_entries = []
        self.sound_player = SoundPlayer()
        self.choice_buttons = []
        self.chapter = 0
        self.chapter_played = []
        self.level = None
        self.tale_opening_done = False
        self.tales_heard = []
        self.tale_page = 0
        self.settings = self.load_settings()

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.large_css = Gtk.CssProvider()
        self.large_css.load_from_data(LARGE_CSS)
        self.contrast_css = Gtk.CssProvider()
        self.contrast_css.load_from_data(CONTRAST_CSS)
        self.theme_css = Gtk.CssProvider()
        self.theme_color = None
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), self.theme_css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        # Focusing the story should not select all of its text.
        Gtk.Settings.get_default().set_property("gtk-label-select-on-focus", False)

        self.window = Gtk.Window(title="The Gypsy Princess Rescue")
        self.window.set_default_size(820, 700)
        self.window.set_border_width(18)
        self.window.connect("destroy", self.quit)
        self.window.connect("key-press-event", self.on_key)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.window.add(outer)
        self.title_label = Gtk.Label(label=LOOK["home"]["title"])
        self.title_label.set_xalign(0)
        self.title_label.set_line_wrap(True)
        self.title_label.get_style_context().add_class("title")
        outer.pack_start(self.title_label, False, False, 0)
        self.art_label = Gtk.Label()
        self.art_label.get_style_context().add_class("art")
        self.name_of(self.art_label, "Picture")
        outer.pack_start(self.art_label, False, False, 0)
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

        # The button bar, like Thunder Ridge Heroes: Read aloud, Stop speaking, Menu, Help and Settings.
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        bar.get_style_context().add_class("bar")
        self.name_of(bar, "Game buttons")
        self.say_button = Gtk.Button.new_with_mnemonic("_Read story aloud")
        self.say_button.set_tooltip_text("Speak the story once with the computer voice.")
        self.say_button.connect("clicked", lambda *_: self.speak(self.story.get_text(), force=True))
        self.stop_button = Gtk.Button.new_with_mnemonic("_Stop speaking (Escape)")
        self.stop_button.connect("clicked", lambda *_: self.stop_speaking())
        self.menu_button = Gtk.Button.new_with_mnemonic("_Menu")
        self.menu_button.connect("clicked", lambda *_: (self.stop_speaking(), self.render_intro()))
        self.help_button = Gtk.Button.new_with_mnemonic("_Help (F1)")
        self.help_button.connect("clicked", lambda *_: self.keyboard_help())
        self.settings_button = Gtk.Button.new_with_mnemonic("Se_ttings")
        self.settings_button.connect("clicked", lambda *_: self.settings_menu(self.render_intro))
        for b in (self.say_button, self.stop_button, self.menu_button, self.help_button, self.settings_button):
            bar.pack_start(b, False, False, 0)
        outer.pack_start(bar, False, False, 0)
        # The switches live in the Settings screen, like Thunder Ridge Heroes. These hidden ones keep the same settings.
        settings = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        settings.set_no_show_all(True)
        self.voice_toggle = Gtk.CheckButton(label="Read aloud: the game reads every story and choice (F5; for players without a screen reader)")
        self.voice_toggle.set_tooltip_text("On by itself when no screen reader is running, off when Linda or Orca is running. "
                                           "The game remembers your choice.")
        self.voice_toggle.set_active(self.settings["voice"])
        self.voice_toggle.connect("toggled", self.toggle_voice)
        settings.pack_start(self.voice_toggle, False, False, 0)
        outer.pack_start(settings, False, False, 0)
        self.music_toggle = Gtk.CheckButton(label="Play music (F3)")
        self.music_toggle.set_tooltip_text("Each chapter has its own tune. Off until you turn it on; the game remembers.")
        self.music_toggle.set_active(self.settings["music"])
        self.music_toggle.connect("toggled", self.toggle_music)
        settings.pack_start(self.music_toggle, False, False, 0)
        self.music_volume = self.volume_slider(settings, "Music volume", self.settings["music_volume"], self.music_volume_changed)
        self.sound_toggle = Gtk.CheckButton(label="Play sound effects and forest sounds (F4)")
        self.sound_toggle.set_active(self.settings["sounds"])
        self.sound_toggle.connect("toggled", self.toggle_sounds)
        settings.pack_start(self.sound_toggle, False, False, 0)
        self.volume = self.volume_slider(settings, "Sound effects volume", self.settings["sound_volume"], self.sound_volume_changed)
        self.sound_player.enabled = self.settings["sounds"]
        self.sound_player.music_enabled = self.settings["music"]
        self.sound_player.set_volume(self.settings["sound_volume"] / 100)
        self.sound_player.set_music_volume(self.settings["music_volume"] / 100)
        self.apply_look()

        self.window.show_all()
        self.render_intro()
        # Give the window and the story the focus once the window is really on screen, so a screen reader
        # (Linda, Orca) reads the opening at once, and the game's own voice starts if it is on.
        self.window.connect("map-event", self.on_first_map)
        self.window.present()

    def on_first_map(self, *_):
        if getattr(self, "_mapped_once", False):
            return False
        self._mapped_once = True

        def focus_story():
            self.window.present()
            self.story.grab_focus()
            self.story.select_region(0, 0)
            self.speak(f"{self.status.get_text()} {self.story.get_text()} {getattr(self, 'spoken_choices', '')}")
            return False
        GLib.timeout_add(250, focus_story)
        return False

    def toggle_voice(self, button):
        self.settings["voice"] = button.get_active()
        self.save_settings()
        if not button.get_active():
            try:
                subprocess.run(["spd-say", "-C"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
            except (OSError, subprocess.SubprocessError):
                pass
        self.speak("Reading aloud on." if button.get_active() else "", force=button.get_active())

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
        if not force and not getattr(self, "_mapped_once", False):
            return False      # the opening is read once the window is on screen
        if not text.strip():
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
        self.apply_scene_look()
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
        self.spoken_choices = " ".join(f"{n}, {label}." for n, (label, _cb) in enumerate(choices, start=1))
        # Read aloud, like Thunder Ridge Heroes: the story, then every choice with its number.
        self.speak(f"{status} {text} {self.spoken_choices}")
        self.autosave()

    # ----- settings, music and sound ------------------------------------
    def volume_slider(self, outer, name, value, callback):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        label = Gtk.Label(label=name)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 5)
        scale.set_value(value)
        scale.set_hexpand(True)
        self.name_of(scale, name)
        label.set_mnemonic_widget(scale)
        scale.connect("value-changed", callback)
        row.pack_start(label, False, False, 0)
        row.pack_start(scale, True, True, 0)
        outer.pack_start(row, False, False, 0)
        return scale

    def load_settings(self):
        settings = dict(SETTINGS_DEFAULTS)
        try:
            with open(SETTINGS_FILE) as f:
                saved = json.load(f)
            for key, default in SETTINGS_DEFAULTS.items():
                if isinstance(saved.get(key), type(default)):
                    settings[key] = saved[key]
            if isinstance(saved.get("voice"), bool):
                settings["voice"] = saved["voice"]
        except (OSError, ValueError, AttributeError):
            pass
        if "voice" not in settings:
            # The game reads aloud by itself unless a screen reader is running (like Thunder Ridge Heroes).
            settings["voice"] = not screen_reader_running()
        return settings

    def save_settings(self):
        try:
            os.makedirs(SAVE_DIR, exist_ok=True)
            tmp = SETTINGS_FILE + ".tmp"
            with open(tmp, "w") as f:
                json.dump(self.settings, f, indent=1)
            os.replace(tmp, SETTINGS_FILE)
        except OSError:
            pass

    def music_volume_changed(self, scale):
        self.settings["music_volume"] = int(scale.get_value())
        self.sound_player.set_music_volume(scale.get_value() / 100)
        self.save_settings()

    def sound_volume_changed(self, scale):
        self.settings["sound_volume"] = int(scale.get_value())
        self.sound_player.set_volume(scale.get_value() / 100)
        self.save_settings()

    def toggle_music(self, button):
        self.settings["music"] = button.get_active()
        self.sound_player.music_enabled = button.get_active()
        self.sound_player.play_music(self.sound_player.song)
        self.save_settings()

    def toggle_sounds(self, button):
        self.settings["sounds"] = button.get_active()
        self.sound_player.enabled = button.get_active()
        self.save_settings()
        if not self.sound_player.enabled:
            self.sound_player.stop_ambience()
            for player in list(self.sound_player.effects):
                self.sound_player._stop(player)
        elif self.stage == "route" and self.gate >= 1:
            self.sound_player.play("forest", loop=True)

    def scene_look(self):
        """The title, pictures and color for this screen (www/look.js), like Thunder Ridge Heroes."""
        base = LOOK["stages"].get(self.stage, LOOK["home"])
        if self.stage in LOOK["chapter_stages"]:
            index = self.chapter - 1 if self.stage == "chapter_end" else self.chapter
            index = max(0, min(len(CHAPTERS) - 1, index))
            ch = CHAPTERS[index]
            look = LOOK["chapters"].get(ch["id"], {})
            return {"title": f"Chapter {index + 1}: {ch['title']}", "art": look.get("art", base["art"]),
                    "color": look.get("color", base["color"])}
        if self.stage == "mini_game" and self.mini is not None:
            return dict(base, title=self.mini.title)
        if self.stage == "mini_result" and self.mini is not None:
            stars = self.mini.stars()
            return dict(base, title=f"{self.mini.title}: {stars} star{'' if stars == 1 else 's'}",
                        art="⭐" * stars or "🌼")
        return base

    def apply_scene_look(self):
        look = self.scene_look()
        self.title_label.set_text(look["title"])
        self.art_label.set_text(look["art"])
        title = LOOK["home"]["title"]
        self.window.set_title(title if look["title"] == title else f"{look['title']} - {title}")
        if look["color"] != self.theme_color:
            self.theme_color = look["color"]
            self.theme_css.load_from_data(THEME_CSS.format(bg=look["color"]).encode())

    def stop_speaking(self):
        if getattr(self, "spoke", False):
            try:
                subprocess.run(["spd-say", "-C"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2)
            except (OSError, subprocess.SubprocessError):
                pass

    def keyboard_help(self):
        help_text = ("Keyboard help. Tab and Shift Tab move between the story and the choices. "
                     "Enter or Space chooses. Number keys 1 to 9 and 0 pick choices 1 to 10. "
                     "F2 moves back to the story text. F3 turns music on or off. F4 turns sound effects on or off. "
                     "F5 turns reading aloud on or off. Escape stops the computer voice. "
                     "After the choices come the game buttons: Read story aloud, Stop speaking, Menu, Help and Settings. "
                     "Press F2 now to return.")
        self.status.set_text(help_text)
        self.story.set_text(help_text + "\n\n" + self.current_text)
        self.story.grab_focus()
        self.story.select_region(0, 0)
        self.speak(help_text)

    def apply_look(self):
        screen = Gdk.Screen.get_default()
        for provider, on in ((self.large_css, self.settings["large"]), (self.contrast_css, self.settings["contrast"])):
            Gtk.StyleContext.remove_provider_for_screen(screen, provider)
            if on:
                Gtk.StyleContext.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)

    def cue(self, name):
        self.sound_player.play(name)

    def music(self, name):
        self.sound_player.play_music(name)

    def level_name(self):
        return LEVELS[self.level or 2]["name"]

    def fill(self, text):
        return text.replace("{name}", self.player or STORYBOOK["guest_name"])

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
        self.music("castle")
        who = (f"Signed in as {self.player}; your progress saves by itself."
               if self.player else "Playing as a guest; progress is not saved. Choose Sign in and save progress to keep it.")
        choices = []
        if self.has_story():
            choices.append(("Continue my story", self.continue_story))
            choices.append(("Start a new story (replaces the story in progress)", self.new_story))
        else:
            choices.append(("Begin the adventure", self.start))
        if not (self.settings["music"] or self.settings["sounds"]):
            choices.append(("Turn on music and sound effects", self.turn_on_audio))
        choices += [("Play the twenty mini games", self.open_mini_games),
                    (f"Player: {self.player}. Save, switch player or sign out" if self.player
                     else "Sign in and save progress", self.account_menu),
                    ("Scoreboard", lambda: self.scoreboard(self.render_intro)),
                    ("Instruction manual", lambda: self.manual_contents(self.render_intro)),
                    (f"Settings: level ({self.level_name()}), music, sound and text size",
                     lambda: self.settings_menu(self.render_intro))]
        self.show(
            "Alternate realm, 1600s. Tab moves; Enter or Space chooses; number keys pick a choice. "
            "F1 help, F2 back to the story text, F3 music, F4 sound effects, F5 reading aloud, Escape stops the computer voice. " + who,
            STORY_INTRO, choices)

    def start(self):
        if self.level is None:
            self.choose_level(self.begin_journey, first=True)
        else:
            self.begin_journey()

    def begin_journey(self):
        if not self.tale_opening_done:
            self.tale_opening(0)
            return
        self.stage = "route"
        self.route_scene()

    # ----- the fairy tale: Grandmother Rosa's pages -----------------------------
    def tale_level(self):
        return str(self.level or 2)

    def tale_opening(self, page):
        self.stage = "tale"
        self.place = "tale_opening"
        self.tale_page = page
        pages = FAIRY_TALE["opening"][self.tale_level()]
        if page == 0:
            self.cue("page")
        self.music("castle")
        last = page >= len(pages) - 1
        choices = [("Begin the adventure" if last else "Next page of the fairy tale",
                    self.end_tale_opening if last else (lambda: self.tale_opening(page + 1)))]
        if page > 0:
            choices.append(("Previous page", lambda: self.tale_opening(page - 1)))
        choices.append(("Skip the fairy tale and begin the adventure", self.end_tale_opening))
        self.show(f"{FAIRY_TALE['title']}, told by {FAIRY_TALE['teller']}. Page {page + 1} of {len(pages)}. "
                  f"Level: {self.level_name()}.", self.fill(pages[page]), choices)

    def end_tale_opening(self):
        self.tale_opening_done = True
        self.place = "start"
        self.begin_journey()

    def tale_chapter_due(self):
        ch = CHAPTERS[self.chapter]
        return ch["id"] in FAIRY_TALE["chapters"] and ch["id"] not in self.tales_heard

    def tale_chapter(self):
        ch = CHAPTERS[self.chapter]
        self.stage = "tale"
        self.place = "chapter"
        self.cue("page")
        self.music(ch["music"])
        text = self.fill(FAIRY_TALE["chapters"][ch["id"]][self.tale_level()])

        def go_on():
            self.tales_heard.append(ch["id"])
            self.chapter_scene(before="")
        self.show(f"{FAIRY_TALE['title']}, before chapter {self.chapter + 1}: {ch['title']}.", text,
                  [(f"Go on to chapter {self.chapter + 1}: {ch['title']}", go_on),
                   ("Hear the whole fairy tale so far", lambda: self.tale_so_far(self.tale_chapter))])

    def tale_so_far(self, back):
        lvl = self.tale_level()
        parts = [self.fill(p) for p in FAIRY_TALE["opening"][lvl]]
        parts += [self.fill(FAIRY_TALE["chapters"][c["id"]][lvl]) for c in CHAPTERS
                  if c["id"] in self.tales_heard or (c is CHAPTERS[min(self.chapter, len(CHAPTERS) - 1)])]
        self.show(f"{FAIRY_TALE['title']}: the tale so far.", "\n\n".join(parts), [("Back", back)])

    def tale_ending(self, page):
        self.stage = "ending"
        self.music("ending")
        pages = FAIRY_TALE["ending"][self.tale_level()]
        last = page >= len(pages) - 1
        choices = [("Hear the storybook ending" if last else "Next page of the fairy tale",
                    self.epilogue if last else (lambda: self.tale_ending(page + 1)))]
        if page > 0:
            choices.append(("Previous page", lambda: self.tale_ending(page - 1)))
        choices.append(("Return to the ending", self.ending))
        if page == 0:
            self.cue("sparkle")
        self.show(f"The end of {FAIRY_TALE['title']}. Page {page + 1} of {len(pages)}.", self.fill(pages[page]), choices)

    def route_scene(self):
        if self.gate < len(GATES) and self.chapter_due(self.gate):
            self.chapter_scene()
            return
        self.stage = "route"
        self.place = "route"
        self.music(CHAPTERS[self.chapter - 1]["music"] if self.chapter else "castle")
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
            choices.append(("Reach Marigold's cottage", self.reach_cottage))
        choices.append(("Play the mini games", self.open_mini_games))
        choices += self.story_tools(self.route_scene)
        self.show(f"Guardians passed: {self.gate} of {len(GATES)}. Correct answers: {self.steps} of 16. "
                  f"Chapters finished: {self.chapter} of {len(CHAPTERS)}.",
                  scenes[min(self.gate, 4)], choices)

    def begin_gate(self):
        self.question = 0
        self.ask_question()

    def ask_question(self, before="", hint=False):
        name, kind, questions = GATES[self.gate]
        self.stage = "quiz"
        self.music("guardian")
        statement, answer = questions[self.question]
        if self.question == 0 and not before:
            self.sound_player.play("dragon" if kind == "Dragon" else "footsteps")
        self.correct_answer = answer
        self.place = "quiz"
        after = ""
        if hint:
            self.cue("hint")
            after = f"\n\nLilac hums softly and whispers a hint: {STORYBOOK['hints'][self.gate][self.question]}"
        self.show(f"Guardian {self.gate + 1} of 4: {name}, the {kind.lower()}. Question {self.question + 1} of 4.",
                  f"{before}{name} blocks the path. True or false: {statement}{after}",
                  [("True", lambda: self.answer(True)), ("False", lambda: self.answer(False)),
                   ("Ask Lilac for a hint", lambda: self.ask_question(before, hint=True)),
                   ("Take a break in the mini game hall", self.open_mini_games)])

    def answer(self, answer):
        if answer != self.correct_answer:
            self.cue("again")
            self.ask_question("That answer is not correct. The guardian waits patiently. Try this question again; you do not lose progress. ")
            return
        self.cue("correct")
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
        self.music("castle")
        self.sound_player.stop_ambience()
        self.sound_player.play("door")
        self.show("Cottage reached. Marigold is safe and free to choose what happens next.",
                  "You reach the cottage. Tweety and Bugs help you loosen the vines while Daffy and the unicorns draw the dragons away. Marigold steps outside, carrying her books. She thanks you for listening to her message. Queen Sweetpea and King Teddy Bear welcome her back to the castle. They offer you a place at court and say that Marigold may accept or decline any courtship. Marigold says she would like time to travel and learn more about the realm before making any promises. You agree. The rescue is only the beginning of a long life together in Bellflower.",
                  [("Begin life after the rescue", self.begin_life)])

    def life_scene(self):
        self.stage = "life"
        self.place = "life"
        self.music("life")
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
        choices += self.story_tools(self.life_scene)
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
        self.music("ending")
        self.show(f"The end of your life story. Age {self.years}. Chapters recorded: {len(self.journal)}.",
                  f"You have lived a full life in Bellflower. At {self.years}, you look back on {len(self.journal)} chapters. The realm remembers the day the cottage gates opened, and Marigold's books and gardens flourish for generations. Thank you for playing The Gypsy Princess Rescue. Press Start a new story to play again, or Read my journal to hear your life chapters.",
                  [(f"Hear the end of {FAIRY_TALE['title']}", lambda: self.tale_ending(0)),
                   ("Hear the storybook ending", self.epilogue),
                   ("Read my journal", self.read_journal), ("Start a new story", self.reset),
                   ("Play the mini games", self.open_mini_games)] + self.story_tools(self.ending))

    # ----- the storybook chapters ---------------------------------------
    def chapter_due(self, point):
        return self.chapter < len(CHAPTERS) and CHAPTERS[self.chapter]["before"] <= point

    def chapter_scene(self, full=False, before=None):
        if before is None:
            if self.tale_chapter_due():
                self.tale_chapter()
                return
            before = ""
        self.stage = "chapter"
        self.place = "chapter"
        ch = CHAPTERS[self.chapter]
        if not before and not full:
            self.cue("page")
        self.music(ch["music"])
        self.sound_player.stop_ambience()
        short = self.level == 1 and not full
        text = self.fill(ch["simple"] if short else ch["intro"])
        lines = []
        choices = []
        for task, key in zip(ch["tasks"], ch["games"]):
            cls = minigames.GAMES[GAME_INDEX[key]]
            done = key in self.chapter_played
            mark = f" Played. Best: {self.stars_text(self.best.get(key, 0))}." if done else ""
            lines.append(f"{task} ({cls.title}.){mark}")
            choices.append((f"{'Play again' if done else 'Play'}: {cls.title}. {task}",
                            lambda k=key: self.play_chapter_game(k)))
        all_done = all(k in self.chapter_played for k in ch["games"])
        choices.append(("Finish this chapter and continue the story" if all_done else
                        "Continue the story now (you can play these games later in the mini game hall)",
                        self.finish_chapter))
        if short:
            choices.append(("Hear the whole chapter, with more story", lambda: self.chapter_scene(full=True)))
        choices.append(("Play the mini games", self.open_mini_games))
        choices += self.story_tools(lambda: self.chapter_scene(full=full))
        self.show(f"Chapter {self.chapter + 1} of {len(CHAPTERS)}: {ch['title']}. Level: {self.level_name()}.",
                  f"{before}{text}\n\nYour tasks in this chapter:\n" + "\n".join(
                      f"{i}. {line}" for i, line in enumerate(lines, start=1)), choices)

    def play_chapter_game(self, key):
        self.mini_return_stage = "chapter"
        self.play_mini_game(GAME_INDEX[key])

    def finish_chapter(self):
        ch = CHAPTERS[self.chapter]
        self.chapter += 1
        self.chapter_played = []
        self.stage = "chapter_end"
        self.place = "chapter_end"
        self.cue("fanfare")
        GLib.timeout_add(1400, lambda: self.cue("sparkle") and False)
        self.show(f"Chapter {self.chapter} of {len(CHAPTERS)} finished: {ch['title']}.",
                  f"{self.fill(ch['outro'])}\n\nA keepsake goes into your treasure chest: {ch['keepsake']}. "
                  f"Keepsakes found: {self.chapter} of {len(CHAPTERS)}.",
                  [("Continue the journey", self.continue_after_chapter)]
                  + self.story_tools(self.continue_after_chapter)[:2])

    def continue_after_chapter(self):
        if self.rescued:
            self.life_scene()
        elif self.gate >= len(GATES):
            self.reach_cottage()
        else:
            self.route_scene()

    def reach_cottage(self):
        if self.chapter_due(len(GATES)):
            self.chapter_scene()
        else:
            self.rescue_scene()

    def begin_life(self):
        if self.chapter_due(len(GATES) + 1):
            self.chapter_scene()
        else:
            self.life_scene()

    def story_tools(self, back):
        return [("Hear the story so far", lambda: self.story_so_far(back)),
                ("My treasure chest", lambda: self.treasure_chest(back)),
                ("Settings: level, music, sound and text size", lambda: self.settings_menu(back))]

    def story_so_far(self, back):
        self.stage = "recap"
        parts = [f"Here is your story so far, {self.fill('{name}')}."]
        parts += [self.fill(c["recap"]) for c in CHAPTERS[:self.chapter]]
        if not self.chapter:
            parts.append("Your adventure has only just begun. Queen Sweetpea is waiting for you in the castle.")
        if self.rescued:
            parts.append("You passed all four guardians and helped Marigold leave the vine-covered cottage.")
        else:
            parts.append(f"You have passed {self.gate} of {len(GATES)} guardians on the way to Marigold's cottage.")
        if self.journal:
            parts.append(f"Your life journal has {len(self.journal)} chapters, and you are {self.years} years old.")
        if self.finished:
            parts.append("You have finished the whole story.")
        self.show(f"The story so far. Chapters finished: {self.chapter} of {len(CHAPTERS)}.",
                  "\n".join(parts), [("Back", back)])

    def treasure_chest(self, back):
        self.stage = "chest"
        self.cue("sparkle")
        found = [f"{i}. {c['keepsake']}, from {c['title']}." for i, c in enumerate(CHAPTERS[:self.chapter], start=1)]
        text = ("Your treasure chest holds:\n" + "\n".join(found)) if found else (
            "Your treasure chest is empty for now. Finish a chapter of the story to find your first keepsake.")
        text += (f"\n\nKeepsakes: {self.chapter} of {len(CHAPTERS)}. "
                 f"Mini game stars: {self.stars_text(sum(self.best.values()))} of 60.")
        self.show(f"My treasure chest. {self.chapter} of {len(CHAPTERS)} keepsakes.", text, [("Back", back)])

    def epilogue(self):
        self.stage = "ending"
        self.music("ending")
        self.show("The storybook ending.", self.fill(STORYBOOK["epilogue"]),
                  [("Return to the ending", self.ending), ("Start a new story", self.reset)])

    # ----- levels and settings -------------------------------------------
    def choose_level(self, then, first=False):
        self.stage = "level"
        choices = [(f"{LEVELS[n]['name']}, {LEVELS[n]['ages']}. {LEVELS[n]['about']}"
                    + (" (your level now)" if self.level == n else ""),
                    lambda n=n: self.set_level(n, then)) for n in (1, 2, 3)]
        if not first:
            choices.append(("Back without changing", then))
        self.show("Choose your level.",
                  ("Before the adventure begins, choose your level. " if first else "Choose your level. ")
                  + "It changes how the chapters are told and how hard the mini games are. The guardians' "
                  "questions are the same at every level. You can change the level at any time in Settings, "
                  "and your story and stars are kept.", choices)

    def set_level(self, n, then):
        self.level = n
        self.autosave()
        then()
        self.status.set_text(f"Level set to {LEVELS[n]['name']}. " + self.status.get_text())

    def settings_menu(self, back, note=""):
        self.stage = "settings"
        on = lambda v: "on" if v else "off"
        st = self.settings
        def flip(key, widget=None):
            if widget is not None:
                widget.set_active(not widget.get_active())
            else:
                st[key] = not st[key]
                self.save_settings()
                self.apply_look()
            self.settings_menu(back, f"{key_names[key]} is now {on(st[key])}. ")
        def volume(key, slider, step):
            slider.set_value(max(0, min(100, st[key] + step)))
            self.settings_menu(back, f"{key_names[key]} is now {st[key]} percent. ")
        key_names = {"voice": "Read aloud", "music": "Music", "sounds": "Sound effects", "large": "Large text",
                     "contrast": "High contrast", "music_volume": "Music volume", "sound_volume": "Sound effects volume"}
        choices = [
            (f"Level: {self.level_name()}, {LEVELS[self.level or 2]['ages']}. Change the level",
             lambda: self.choose_level(lambda: self.settings_menu(back))),
            (f"Read aloud (for players without a screen reader): {on(st['voice'])}. Turn it {on(not st['voice'])}",
             lambda: flip("voice", self.voice_toggle)),
            (f"Music: {on(st['music'])}. Turn it {on(not st['music'])}", lambda: flip("music", self.music_toggle)),
            (f"Music louder (now {st['music_volume']} percent)", lambda: volume("music_volume", self.music_volume, 10)),
            (f"Music softer (now {st['music_volume']} percent)", lambda: volume("music_volume", self.music_volume, -10)),
            (f"Sound effects: {on(st['sounds'])}. Turn them {on(not st['sounds'])}",
             lambda: flip("sounds", self.sound_toggle)),
            (f"Sound effects louder (now {st['sound_volume']} percent)",
             lambda: volume("sound_volume", self.volume, 10)),
            (f"Sound effects softer (now {st['sound_volume']} percent)",
             lambda: volume("sound_volume", self.volume, -10)),
            (f"Large text: {on(st['large'])}. Turn it {on(not st['large'])}", lambda: flip("large")),
            (f"High contrast colors: {on(st['contrast'])}. Turn them {on(not st['contrast'])}", lambda: flip("contrast")),
            ("Back", back),
        ]
        self.show("Settings.", f"{note}Choose a setting to change it. Read aloud, music, sound, text size and colors are "
                  "remembered on this computer. The level is saved with your player. F3 turns the music on "
                  "or off, F4 turns sound effects on or off, and F5 turns reading aloud on or off, at any time.", choices)

    def turn_on_audio(self):
        self.music_toggle.set_active(True)
        self.sound_toggle.set_active(True)
        self.render_intro()
        self.status.set_text("Music and sound effects are on. Change them in Settings, or press F3 and F4. "
                             + self.status.get_text())

    def read_journal(self):
        self.show("Your journal.", " ".join(self.journal) if self.journal else "No chapters were recorded.",
                  [("Return to the ending", self.ending)])

    def reset(self):
        self.clear_story()
        self.render_intro()

    # ----- saving --------------------------------------------------------
    def has_story(self):
        return self.place != "start" or self.steps > 0 or self.chapter > 0

    def progress(self):
        return {"place": self.place, "gate": self.gate, "question": self.question, "steps": self.steps,
                "years": self.years, "journal": list(self.journal), "rescued": self.rescued,
                "finished": self.finished, "chapter": self.chapter, "chapter_played": list(self.chapter_played),
                "level": self.level, "tale_opening_done": self.tale_opening_done, "tales_heard": list(self.tales_heard),
                "tale_page": self.tale_page}

    def autosave(self):
        if self.player:
            self.profiles.save(self.player, self.progress(), self.best)

    def clear_story(self):
        self.place, self.gate, self.question, self.steps = "start", 0, 0, 0
        self.years, self.journal, self.rescued, self.finished = 18, [], False, False
        self.chapter, self.chapter_played = 0, []
        self.tale_opening_done, self.tales_heard, self.tale_page = False, [], 0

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
        if saved.get("level") in (1, 2, 3):
            self.level = saved["level"]
        if isinstance(saved.get("chapter"), int):
            self.chapter = max(0, min(len(CHAPTERS), saved["chapter"]))
        else:
            # A story saved before the storybook: skip the chapters it has already gone past.
            point = 5 if self.rescued else self.gate
            self.chapter = sum(1 for c in CHAPTERS if c["before"] < point)
        self.chapter_played = [str(k) for k in saved.get("chapter_played", []) if k in GAME_INDEX]
        # 3.1 fairy tale. A story saved before it: the opening counts as heard once the journey has begun,
        # and Grandmother Rosa's pages for chapters already finished are not repeated.
        self.tale_opening_done = bool(saved.get("tale_opening_done", self.place != "start" or self.gate > 0))
        heard = saved.get("tales_heard")
        self.tales_heard = ([str(h) for h in heard if h in FAIRY_TALE["chapters"]] if isinstance(heard, list)
                            else [c["id"] for c in CHAPTERS[:self.chapter]])
        self.tale_page = max(0, int(saved.get("tale_page", 0)))

    def continue_story(self):
        place = self.place
        if place == "tale_opening":
            self.tale_opening(min(self.tale_page, len(FAIRY_TALE["opening"]["1"]) - 1))
            return
        if place == "quiz" and self.gate < len(GATES):
            self.ask_question("Welcome back. ")
        elif place == "chapter" and self.chapter < len(CHAPTERS):
            self.chapter_scene()
        elif place == "chapter_end":
            self.continue_after_chapter()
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
            choices += [("My scores", self.my_scores_from_account),
                        ("Start a new story (keeps your mini game stars)", self.new_story),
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

    def my_scores_from_account(self):
        self.board_back = self.render_intro
        self.my_scores()

    def save_now(self):
        ok = self.profiles.save(self.player, self.progress(), self.best)
        self.account_menu()
        self.status.set_text("Saved." if ok else "Sorry, the game could not save. Check that the disk is not full.")

    def sign_out(self, then=None):
        if self.player:
            self.profiles.save(self.player, self.progress(), self.best)
        self.player = None
        self.best = {}
        self.level = None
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
        choices = [("My scores", self.my_scores)]
        choices += [(f"Scoreboard for {cls.title}", lambda i=i: self.game_board(i))
                    for i, cls in enumerate(minigames.GAMES)]
        choices.append(("Back", back))
        self.show(f"Scoreboard. {len(rows)} player{'' if len(rows) == 1 else 's'} on this computer.", text, choices)

    def my_scores(self):
        """Your own best stars in every mini game, and your place in the story."""
        self.stage = "scoreboard"
        who = self.player or "Guest"
        lines = [f"{i}. {cls.title}: {self.stars_text(self.best.get(cls.__name__, 0))}."
                 for i, cls in enumerate(minigames.GAMES, start=1)]
        played = sum(1 for cls in minigames.GAMES if self.best.get(cls.__name__))
        note = "" if self.player else ("\n\nYou are playing as a guest. These scores are kept only until you close "
                                       "the game. Sign in to save them.")
        self.show(f"My scores: {who}. {self.stars_text(sum(self.best.values()))} of 60.",
                  f"Total: {self.stars_text(sum(self.best.values()))} of 60, with stars in {played} of 20 games. "
                  f"Story: {profiles.story_summary(self.progress() if self.has_story() else None)}.\n"
                  + "\n".join(lines) + note,
                  [("Back to the scoreboard", lambda: self.scoreboard(self.board_back))])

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
                  f"The manual has {len(pages)} pages: {len(MANUAL['chapters'])} about the game, then one for each of the twenty mini "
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
            self.mini_return_stage = (self.stage if self.stage in ("route", "quiz", "gate_done", "life", "ending", "chapter")
                                      else "intro")
        self.mini_game_menu()

    def stars_text(self, n):
        return "no stars yet" if not n else f"{n} star" + ("" if n == 1 else "s")

    def mini_game_menu(self):
        self.stage = "mini_menu"
        self.music("hall")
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
        self.show(f"Mini game hall. Stars collected: {total} of 60. Level: {self.level_name()}.",
                  "Welcome to the mini game hall. There are twenty different games: memory, numbers, "
                  "words, mazes, strategy, luck and logic. Each game can earn up to three stars, and your "
                  "best result is saved when you are signed in. Choose a game. The scoreboard, the instruction manual and the way back to the story are at the end of the list.", choices)

    def return_from_mini_games(self):
        destination = self.mini_return_stage
        if destination == "quiz":
            self.ask_question("You return to the gate. ")
        elif destination == "chapter" and self.chapter < len(CHAPTERS):
            self.chapter_scene(before="You are back in the story. ")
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
        self.mini = minigames.GAMES[index](random.Random(), self.level or 2)
        self.mini_turn(f"{self.mini.title}. {self.mini.rules}")

    def mini_turn(self, before):
        self.stage = "mini_game"
        game = self.mini
        choices = [(label, lambda i=i: self.mini_choose(i)) for i, label in enumerate(game.options())]
        choices.append(("Hear the rules again", lambda: self.mini_turn(game.rules)))
        choices.append(("Read the manual page for this game", self.manual_for_current_game))
        choices.append(("Leave this game", self.mini_game_menu))
        self.show(f"Mini game {self.mini_index + 1} of 20: {game.title}. Level: {self.level_name()}.",
                  f"{before}\n\n{game.prompt()}", choices)

    def mini_choose(self, i):
        game = self.mini
        feedback = game.choose(i)
        if not game.done:
            self.mini_turn(feedback)
            return
        stars = game.stars()
        key = type(game).__name__
        if self.mini_return_stage == "chapter" and key not in self.chapter_played:
            self.chapter_played.append(key)
        self.cue("stars" if stars else "again")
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
                   ("Back to the chapter" if self.mini_return_stage == "chapter" else "Return to the story",
                    self.return_from_mini_games)])

    # ----- keyboard ------------------------------------------------------
    def on_key(self, _widget, event):
        key = event.keyval
        if key == Gdk.KEY_F1:
            self.keyboard_help()
            return True
        if key == Gdk.KEY_F5:
            self.voice_toggle.set_active(not self.voice_toggle.get_active())
            on = self.voice_toggle.get_active()
            self.status.set_text("Reading aloud on." if on else "Reading aloud off. Your screen reader still reads everything.")
            return True
        if key == Gdk.KEY_F2:
            self.story.set_text(self.current_text)
            self.story.grab_focus()
            self.story.select_region(0, 0)
            return True
        if key == Gdk.KEY_F3:
            self.music_toggle.set_active(not self.music_toggle.get_active())
            self.status.set_text("Music " + ("on." if self.settings["music"] else "off."))
            return True
        if key == Gdk.KEY_F4:
            self.sound_toggle.set_active(not self.sound_toggle.get_active())
            self.status.set_text("Sound effects " + ("on." if self.settings["sounds"] else "off."))
            return True
        if key == Gdk.KEY_Escape:
            self.stop_speaking()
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
