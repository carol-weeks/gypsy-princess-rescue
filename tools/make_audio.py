#!/usr/bin/env python3
"""Compose the music and sound cues for The Gypsy Princess Rescue.

Copyright (C) 2026 Carol. GPL-3.0-or-later. See LICENSE.

Every tune is written here by rules (scales, chords and a few rhythm patterns)
and played by simple made-up instruments: a harp, a flute, soft strings, bells,
a bass and a small drum. Nothing is recorded or copied, so the music is
original and free to share under the game's license. The same seed always gives
the same tune.

Run:  nix-shell -p python3Packages.numpy vorbis-tools --run "python3 tools/make_audio.py"
It writes assets/audio/music/*.wav and assets/audio/cues/*.wav (24-bit, 48 kHz, stereo; since 3.3.1).
"""

import os
import random
import sys
import wave

import numpy as np

SR = 48000      # 3.3.1: 48000 Hz (was 44100)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "audio")

MODES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------------------------------------------------------------- instruments
def _t(dur):
    return np.arange(int(dur * SR)) / SR


def harp(f, dur, vel=1.0):
    """A plucked string: bright at first, then soft and round."""
    dur = max(dur, 0.6) + 0.8
    t = _t(dur)
    out = np.zeros_like(t)
    for n in range(1, 9):
        if f * n > 9000:
            break
        out += np.sin(2 * np.pi * f * n * t) * (1 / n ** 1.6) * np.exp(-t * (1.6 + n * 0.9))
    out *= np.minimum(1, t / 0.004)
    return out * vel * 0.6


def flute(f, dur, vel=1.0):
    """A soft breathy flute with a little vibrato."""
    t = _t(dur + 0.12)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.35)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    out = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    rng = np.random.default_rng(int(f))
    breath = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, "same") * 0.05
    out = out + breath
    env = np.minimum(1, t / 0.06) * np.clip((dur + 0.12 - t) / 0.12, 0, 1)
    return out * env * vel * 0.4


def strings(f, dur, vel=1.0):
    """Soft strings for long chords: slow to start, slow to fade."""
    t = _t(dur + 0.5)
    out = np.zeros_like(t)
    for d in (-0.15, 0.0, 0.17):
        ph = 2 * np.pi * (f * (1 + d / 100)) * t
        out += np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph) + 0.07 * np.sin(4 * ph)
    env = np.minimum(1, t / 0.4) * np.clip((dur + 0.5 - t) / 0.5, 0, 1)
    return out * env * vel * 0.12


def bell(f, dur, vel=1.0):
    """A small glass bell."""
    t = _t(max(dur, 1.2) + 1.0)
    out = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
           + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)
           + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 7))
    return out * np.minimum(1, t / 0.002) * vel * 0.35


def bass(f, dur, vel=1.0):
    t = _t(dur + 0.2)
    out = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t * 1.2) * np.clip((dur + 0.2 - t) / 0.2, 0, 1)
    return out * env * vel * 0.5


def tabor(vel=1.0, seed=1):
    """A small hand drum."""
    t = _t(0.35)
    body = np.sin(2 * np.pi * (150 * np.exp(-t * 9) + 70) * t) * np.exp(-t * 14)
    rng = np.random.default_rng(seed)
    skin = rng.standard_normal(len(t)) * np.exp(-t * 40) * 0.3
    return (body + skin) * vel * 0.5


INSTRUMENTS = {"harp": harp, "flute": flute, "strings": strings, "bell": bell, "bass": bass}


def mix(buf, sound, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(sound), len(buf) - i)
    buf[i:i + n] += sound[:n]


def reverb(x, seconds=1.4, wet=0.22, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / seconds))
    ir[: int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x) + n]
    out = np.zeros(len(x) + n)
    out[: len(x)] += x * (1 - wet)
    return out + y * wet


# ---------------------------------------------------------------- composing
RHYTHMS = {
    4: [[1, 1, 1, 1], [2, 1, 1], [1, 1, 2], [1.5, 0.5, 1, 1], [2, 2], [1, 0.5, 0.5, 2], [0.5, 0.5, 1, 2]],
    3: [[1, 1, 1], [2, 1], [1, 2], [1.5, 0.5, 1], [1, 0.5, 0.5, 1]],
}


class Tune:
    def __init__(self, name, bpm, meter, root, mode, chords, lead, accomp, seed,
                 bars=16, drum=None, lead_octave=0, bell_sparkle=False, quiet=1.0):
        self.__dict__.update(locals())
        del self.__dict__["self"]

    def scale_note(self, idx, base):
        steps = MODES[self.mode]
        return base + 12 * (idx // 7) + steps[idx % 7]

    def chord_notes(self, degree, base):
        return [self.scale_note(degree + k, base) for k in (0, 2, 4)]

    def phrase(self, rng, bar0, nbars, beat, end_on_tonic):
        """Melody for nbars bars, as (start_beat, length, midi) notes."""
        notes = []
        pos = rng.choice([7, 9, 11])
        base = self.root + 12 + 12 * self.lead_octave
        for b in range(nbars):
            degree = self.chords[(bar0 + b) % len(self.chords)]
            tones = [degree + k for k in (0, 2, 4, 7, 9, 11)]
            pattern = list(rng.choice(RHYTHMS[self.meter]))
            last_bar = end_on_tonic and b == nbars - 1
            if last_bar:
                pattern = [self.meter]
            at = 0
            for k, length in enumerate(pattern):
                if last_bar:
                    pos = min((7, 14), key=lambda p: abs(p - pos))
                elif at == 0 or length >= 2:
                    pos = min(tones, key=lambda p: (abs(p - pos), rng.random()))
                else:
                    pos += rng.choice([-2, -1, -1, 1, 1, 2])
                pos = max(4, min(15, pos))
                if not (k > 0 and rng.random() < 0.08):
                    notes.append(((bar0 + b) * self.meter + at, length, self.scale_note(pos, base)))
                at += length
        return notes

    def render(self):
        rng = random.Random(self.seed)
        beat = 60 / self.bpm
        bar = beat * self.meter
        total = bar * self.bars
        buf = np.zeros(int((total + 4) * SR))
        # melody: A B A B' so it is easy to remember
        a = self.phrase(rng, 0, 4, beat, False)
        b = self.phrase(rng, 4, 4, beat, False)
        b2 = self.phrase(rng, 4, 4, beat, True)
        melody = []
        for start, part in ((0, a), (4, b), (8, a), (12, b2)):
            for s, length, m in part:
                off = (start - (0 if part is a else 4)) * self.meter
                melody.append((s + off, length, m))
        lead = INSTRUMENTS[self.lead]
        for s, length, m in melody:
            if s < self.bars * self.meter:
                mix(buf, lead(hz(m), length * beat * 0.95, 0.9), s * beat)
        # accompaniment
        low = self.root - 12
        for i in range(self.bars):
            degree = self.chords[i % len(self.chords)]
            ch = self.chord_notes(degree, low)
            t0 = i * bar
            mix(buf, bass(hz(ch[0] - 12), bar * 0.9, 0.8), t0)
            if self.accomp == "arp":
                order = [ch[0], ch[1], ch[2], ch[0] + 12, ch[2], ch[1]] * 2
                for k in range(self.meter * 2):
                    mix(buf, harp(hz(order[k] + 12), beat, 0.45), t0 + k * beat / 2)
            elif self.accomp == "pad":
                for m in ch:
                    mix(buf, strings(hz(m + 12), bar, 1.0), t0)
            elif self.accomp == "waltz":
                for k in (1, 2):
                    for m in ch:
                        mix(buf, harp(hz(m + 12), beat, 0.3), t0 + k * beat)
            elif self.accomp == "pulse":
                for k in range(self.meter):
                    for m in ch:
                        mix(buf, harp(hz(m + 12), beat, 0.25 if k else 0.35), t0 + k * beat)
            if self.accomp in ("arp", "waltz", "pulse") and i % 2 == 0:
                for m in ch:
                    mix(buf, strings(hz(m + 12), bar * 2, 0.5), t0)
            if self.bell_sparkle and i % 2 == 1:
                mix(buf, bell(hz(ch[2] + 36), beat, 0.25), t0 + (self.meter - 1) * beat)
            if self.drum == "march":
                for k in range(self.meter):
                    mix(buf, tabor(0.6 if k == 0 else 0.35, k), t0 + k * beat)
                mix(buf, tabor(0.25, 9), t0 + (self.meter - 0.5) * beat)
            elif self.drum == "heart":
                mix(buf, tabor(0.5, 1), t0)
                mix(buf, tabor(0.35, 2), t0 + beat * 0.6)
            elif self.drum == "soft":
                mix(buf, tabor(0.3, 3), t0)
        wet = reverb(buf)
        out = wet[: int(total * SR)].copy()
        tail = wet[int(total * SR):]
        n = min(len(tail), len(out))
        out[:n] += tail[:n]          # wrap the echo round, so the loop joins without a gap
        return out


TUNES = [
    Tune("castle", 96, 4, 62, "major", [0, 4, 5, 3, 0, 3, 4, 0], "flute", "arp", 11, drum="march", bell_sparkle=True),
    Tune("archive", 72, 4, 65, "major", [0, 5, 3, 4], "harp", "pad", 22, quiet=0.85),
    Tune("cave", 70, 4, 62, "dorian", [0, 6, 0, 3], "flute", "pad", 33, lead_octave=-1, bell_sparkle=True),
    Tune("dungeon", 66, 4, 57, "minor", [0, 5, 3, 4], "harp", "pad", 44, drum="soft"),
    Tune("bridge", 112, 3, 67, "major", [0, 3, 4, 0, 5, 3, 4, 0], "harp", "waltz", 55, lead_octave=-1),
    Tune("forest", 84, 4, 64, "dorian", [0, 3, 0, 6], "flute", "arp", 66),
    Tune("maze", 100, 4, 60, "mixolydian", [0, 6, 3, 0], "harp", "pulse", 77, drum="march"),
    Tune("meadow", 90, 3, 69, "major", [0, 3, 0, 4], "flute", "waltz", 88, bell_sparkle=True, lead_octave=-1),
    Tune("vines", 76, 4, 59, "minor", [0, 5, 2, 6], "harp", "pad", 99, drum="heart", quiet=0.9),
    Tune("ball", 132, 3, 58, "major", [0, 0, 3, 4, 4, 4, 0, 0], "flute", "waltz", 110, bars=16, bell_sparkle=True),
    Tune("guardian", 80, 4, 62, "minor", [0, 5, 6, 4], "strings", "pulse", 121, drum="heart", quiet=0.8),
    Tune("hall", 112, 4, 65, "major", [0, 5, 1, 4], "bell", "pulse", 132, drum="soft", lead_octave=1),
    Tune("life", 76, 4, 67, "major", [0, 2, 3, 4], "harp", "arp", 143, lead_octave=-1),
    Tune("ending", 70, 4, 60, "major", [0, 4, 5, 3, 0, 3, 4, 0], "flute", "pad", 154, bell_sparkle=True),
]


# ---------------------------------------------------------------- cues
def cue(name):
    buf = np.zeros(int(3 * SR))
    if name == "correct":
        mix(buf, harp(hz(72), 0.2, 0.9), 0)
        mix(buf, harp(hz(79), 0.4, 0.9), 0.12)
    elif name == "again":
        mix(buf, harp(hz(64), 0.3, 0.6), 0)
        mix(buf, harp(hz(62), 0.5, 0.6), 0.18)
    elif name == "page":
        rng = np.random.default_rng(5)
        t = _t(0.35)
        swish = rng.standard_normal(len(t)) * np.sin(np.pi * t / 0.35) ** 2
        swish = np.convolve(swish, np.ones(6) / 6, "same") * 0.25
        mix(buf, swish, 0)
    elif name == "stars":
        for k, m in enumerate([76, 79, 84]):
            mix(buf, bell(hz(m), 0.4, 0.7), k * 0.13)
    elif name == "fanfare":
        for k, m in enumerate([67, 72, 76, 79]):
            mix(buf, flute(hz(m), 0.16 if k < 3 else 0.6, 0.9), k * 0.16)
            mix(buf, harp(hz(m - 12), 0.3, 0.5), k * 0.16)
        for m in (60, 64, 67):
            mix(buf, strings(hz(m), 1.0, 1.2), 0.48)
    elif name == "sparkle":
        for k, m in enumerate([84, 88, 91, 96, 100]):
            mix(buf, bell(hz(m), 0.3, 0.4), k * 0.07)
    elif name == "hint":
        mix(buf, bell(hz(81), 0.5, 0.5), 0)
        mix(buf, bell(hz(88), 0.5, 0.35), 0.2)
    elif name == "hum":
        # Lilac the unicorn hums: three soft rising notes
        for k, m in enumerate([67, 71, 74]):
            mix(buf, flute(hz(m), 0.22, 0.6), k * 0.22)
    out = reverb(buf, 1.0, 0.18)
    nz = np.nonzero(np.abs(out) > 1e-4)[0]
    return out[: (nz[-1] + 1 if len(nz) else 1)]


CUES = ["correct", "again", "page", "stars", "fanfare", "sparkle", "hint", "hum"]


# ---------------------------------------------------------------- files
def write_wav(samples, path, peak):
    """3.3.1: 24-bit, 48000 Hz, stereo PCM WAV (the same mono tune on both sides)."""
    samples = samples / max(1e-9, np.max(np.abs(samples))) * peak
    s32 = (np.clip(samples, -1, 1) * 8388607).astype("<i4")
    stereo = np.repeat(s32, 2)
    pcm = stereo.view(np.uint8).reshape(-1, 4)[:, :3].tobytes()      # low three bytes, little-endian
    tmp = path + ".part"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(pcm)
    os.replace(tmp, path)


def main(only=None):
    os.makedirs(os.path.join(OUT, "music"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "cues"), exist_ok=True)
    for tune in TUNES:
        if only and tune.name not in only:
            continue
        write_wav(tune.render(), os.path.join(OUT, "music", tune.name + ".wav"), 0.7 * tune.quiet)
        print("music", tune.name, flush=True)
    for name in CUES:
        if only and name not in only:
            continue
        write_wav(cue(name), os.path.join(OUT, "cues", name + ".wav"), 0.8)
        print("cue", name, flush=True)


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
