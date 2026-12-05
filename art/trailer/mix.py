# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "scipy", "soundfile", "pillow", "opencv-python-headless"]
# ///
"""Mixes the trailer's sound (voices, music, the game's own sound, impacts) and joins it to the pictures.

  uv run art/trailer/mix.py draft
  uv run art/trailer/mix.py"""
import os, re, subprocess, sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit

T, ROOT = edit.T, edit.ROOT
R = 48000
N = int((edit.END + .3) * R)
rng = np.random.default_rng(3)
time = np.arange(N) / R


def db(x): return 10 ** (x / 20)


def load(f, *filters):
    args = ['-af', ','.join(filters)] if filters else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *args, '-ar', str(R), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def cut(a, start, stop): return a[int(start * R):int(stop * R)]


def add(bus, a, t, gain=1, fade_in=.004, fade_out=.02):
    i = int(t * R)
    if i < 0: a, i = a[-i:], 0
    a = a[:max(0, N - i)].copy()
    n = len(a)
    if n < 10: return
    f, e = min(n // 2, int(fade_in * R)), min(n // 2, int(fade_out * R))
    a[:f] *= np.linspace(0, 1, f)[:, None]
    a[n - e:] *= np.linspace(1, 0, e)[:, None]
    bus[i:i + n] += a * gain


def loud(a):
    """How loud the loud parts are."""
    return np.percentile(np.sqrt(np.convolve((a ** 2).mean(1), np.ones(4800) / 4800, 'same')), 90) + 1e-6


def curve(points): return db(np.interp(time, [p[0] for p in points], [p[1] for p in points]))[:, None]


# ---------------- music: eight seconds come out of the middle, and the quiet before the door is stretched ----------------
score = load(f'{T}/music/1.mp3')
music = np.zeros((N, 2), np.float32)
add(music, cut(score, 0, 46.05), 0, fade_out=.01)
add(music, cut(score, 54.05, 61.8), 46.05, fade_in=.01, fade_out=1)
add(music, cut(score, 61.98, 82), 59.54, fade_out=3)
add(music, cut(score, 74.05, 82), 81.3 - .0, db(-1), fade_out=1)
music *= curve([(0, 5), (12, 5), (17, 7), (25.9, 6), (26.05, 0), (49.5, 0), (53, 6), (59.4, 5), (63.4, 4), (63.6, 0), (99, 0)])
deep = load(f'{ROOT}/build/score/temple_1.mp3')
add(music, cut(deep, 8, 19), 49.6, db(-13), fade_in=2, fade_out=1.4)

# ---------------- voices ----------------
voice = np.zeros((N, 2), np.float32)
room = rng.standard_normal((int(.9 * R), 2)) * np.exp(-np.arange(int(.9 * R)) / R * 6.5)[:, None]
room = sosfilt(butter(2, [300, 5200], 'band', fs=R, output='sos'), room, axis=0)
room /= np.sqrt((room ** 2).sum(0))
BROADCAST = ['highpass=f=62', 'equalizer=f=125:t=q:w=1:g=3', 'equalizer=f=320:t=q:w=1.2:g=-2', 'equalizer=f=3600:t=q:w=1:g=2.5',
             'acompressor=threshold=-22dB:ratio=3.2:attack=6:release=110:makeup=3']


def say(take, t, gain=0, start=0, stop=99, wet=.1):
    v = cut(load(f'{T}/takes/{take}.mp3', *BROADCAST), start, stop)
    v = v * (.2 / loud(v))
    add(voice, v, t, db(gain))
    add(voice, fftconvolve(v, room, axes=0)[:len(v) + R].astype(np.float32), t + .02, db(gain) * wet, fade_out=.4)


say('01_0_2', 1.2, -1, wet=.2)
say('02_5_3', 6.2, -.5, wet=.14)
say('03_0_1', 12.6)
say('04_5_4', 17.1, 1)
say('05_5_4', 22.65, -.5, wet=.16)
say('06_0_1', 24.79, 2, wet=.14)
say('07_0_2', 28.05, 2.5, wet=.2)
for start, stop, t in ((0, 1.2, 32.0), (1.22, 2.1, 33.02), (2.1, 2.9, 34.03), (2.88, 99, 35.04)): say('08_5_4', t, 2, start, stop)
say('09_5_3', 38.2, 1)
say('10_0_2', 43.3, 1)
say('11_0_1', 50.1, 0, wet=.24)
say('12_5_4', 51.75, 0, wet=.24)
say('13_0_1', 54.2, 0, wet=.16)
say('14_5_3', 60.05, 1.5, wet=.14)
say('15_5_3', 63.07, 4.5, wet=.18)
say('16_5_3', 67.5, 4, wet=.2)
say('17_0_2', 70.25, 1.5)
say('18_0_2', 76.5, .5, 0, 2.15, wet=.2)
say('18_0_2', 78.75, .5, 3.82, 99, wet=.2)

# ---------------- the game, from the list of sounds it made while it was filmed ----------------
game = np.zeros((N, 2), np.float32)
sounds = {}


def sound(name):
    if name not in sounds: sounds[name] = load(f'{ROOT}/game/Assets/Resources/Audio/{name}.wav')
    return sounds[name]


def pitched(a, p): return a if abs(p - 1) < .01 else a[np.arange(0, len(a) - 1, p).astype(int)]


LOUD = dict(S01=.4, S05=.3, S06=.7, S08=.8, S15=.6, S18=.5, S22=.6, S26=.5, S30=0, S35=0, S32=1.4, S31=1.2, S17=1.3)
for (t, clip, skip, _), (after, *_) in zip(edit.CUTS, edit.CUTS[1:]):
    if not clip or not os.path.exists(f'{edit.SRC}/{clip}.txt'): continue
    gain, loops = LOUD.get(clip, 1), {}
    for line in open(f'{edit.SRC}/{clip}.txt'):
        at, name, v, p = line.split()
        at, v, p = float(at) - skip, float(v), float(p)
        if name[0] == '~': loops.setdefault(name[1:], []).append((at, v, p))
        elif -.3 < at < after - t - .02: add(game, pitched(sound(name), p), t + at, v * gain * .8, fade_out=.05)
    for name, marks in loops.items():
        if name == 'amb': continue
        n = int((after - t) * R)
        a = pitched(sound(name), np.mean([m[2] for m in marks]))
        a = np.tile(a, (n // len(a) + 1, 1))[:n] * np.interp(np.arange(n) / R, [m[0] for m in marks], [m[1] for m in marks])[:, None].astype(np.float32)
        add(game, a, t, gain, fade_in=.03, fade_out=.05)

# ---------------- impacts and machinery ----------------
fx = np.zeros((N, 2), np.float32)


def hit(name, t, gain, start=0, stop=99, fade=.06, speed=1):
    if name not in sounds:
        a = load(f'{T}/sfx/{name}.mp3')
        sounds[name] = a * (.9 / np.abs(a).max())
    a = sounds[name]
    if start == 0: a = a[max(0, np.argmax(np.abs(a).max(1) > .06) - 200):]  # so that it lands on time
    add(fx, pitched(cut(a, start, stop), speed), t, gain, fade_out=fade)


def lands(name, t, gain):
    """Ends at this moment instead of starting there."""
    sound_, a = name, load(f'{T}/sfx/{name}.mp3')
    peak = int(np.argmax(np.convolve(np.abs(a).max(1), np.ones(2400) / 2400, 'same')))
    sounds[sound_] = a * (.9 / np.abs(a).max())
    add(fx, sounds[sound_][:peak + int(.1 * R)], t - peak / R, gain, fade_in=.3, fade_out=.1)


hit('rustle', .6, .25, fade=.5)
hit('counting', 2.9, .32, 0, 1.2)
hit('boom', 4.05, .34, fade=1)
hit('whoosh', 5.9, .3)
hit('hit', 6.05, .3)
for i in range(5): hit('rustle', 9.45 + i * .6, .34, 0, .6, speed=1 + i * .05)
hit('whoosh', 12.4, .25)
hit('stamp', 16.05, .75)
lands('riser', 26.0, .32)
hit('start', 22.7, .5, 0, 3.3, fade=.1)
hit('boom', 26.05, .9, fade=1)
hit('hit', 26.05, .7)
hit('shred', 26.05, .6, 0, 2.05, fade=.2)
for t in (28.05, 29.35, 30.55): hit('hit', t, .5)
hit('boom', 30.55, .5, fade=1)
for t in (31.85, 32.85, 33.85, 34.85): hit('whoosh', t, .3, speed=1.3)
for t in (32.05, 33.05, 34.05, 35.05): hit('hit', t, .5)
hit('thrown', 35.3, .5, 0, 1.3, fade=.2)
hit('coins', 36.85, .55)
hit('boom', 36.85, .55, fade=1)
hit('birds', 38.0, .65, 0, 3.5, fade=.6)
hit('shred', 41.55, .4, 1, 2.5, fade=.1)
hit('rain', 43.05, .6, 0, 1.5, fade=.15)
hit('coins', 44.55, .4)
hit('boom', 46.6, .5, fade=1)
hit('coins', 47.35, .5)
hit('shred', 48.05, .4, 1, 2, fade=.1)
for t in (39.4, 42.9, 44.4, 45.9, 46.9, 47.9, 48.9): hit('whoosh', t, .24, speed=1.25)
hit('cave', 49.8, .5, fade=2)
hit('door', 57.8, .75, 0, 6, fade=.6)
hit('boom', 59.6, .5, fade=1)
lands('light', 63.45, .4)
hit('boom', 63.61, .75, fade=1)
hit('hit', 63.61, .7)
hit('shred', 63.61, .4, 1, 2.1, fade=.1)
for t in (64.5, 65.0, 65.5, 66.0, 66.5): hit('whoosh', t, .26, speed=1.3)
hit('coins', 66.15, .45)
lands('whoosh2', 67.58, .5)
hit('boom', 67.61, .85, fade=1)
hit('hit', 67.61, .8)
hit('braam', 67.61, .22, fade=1)
hit('hit', 70.25, .45)
hit('flash', 76.08, .8)
hit('flash', 80.48, .8)
hit('boom', 81.3, .4, fade=1)

# ---------------- everything makes room for the voices ----------------
envelope = np.convolve(np.abs(voice).max(1), np.ones(int(.09 * R)) / int(.09 * R), 'same')
smooth = np.hanning(int(.16 * R))
talk = np.convolve(np.clip(envelope / .045, 0, 1), smooth / smooth.sum(), 'same')[:, None]
music *= db(-6.5 * talk)
game *= db(-5 * talk)
fx *= db(-7 * talk)
rest = music * .95 + game * .75 + fx * .42
out = voice + rest
out *= np.clip((edit.END - time) / .7, 0, 1)[:, None]
out *= 1 - np.clip((time - 75.2) / .4, 0, 1)[:, None] * np.clip((76 - time) / .01, 0, 1)[:, None]  # silence before the photograph
for name, bus in (('voice', voice), ('music', music), ('game', game), ('fx', fx)):
    print(f'{name:6}', ' '.join(f'{20 * np.log10(np.sqrt((bus[int(x * R):int((x + 4) * R)] ** 2).mean()) + 1e-6):4.0f}' for x in range(0, 84, 4)))
speaking = envelope > .03
for x in range(0, 84, 4):  # how far each voice stands above everything else, in dB
    a, b = int(x * R), int((x + 4) * R)
    if speaking[a:b].sum() > .4 * R: over = 20 * np.log10(np.sqrt((voice[a:b][speaking[a:b]] ** 2).mean() / (rest[a:b][speaking[a:b]] ** 2).mean())); print(f'{x}s {over:+.0f}', end='  ')
print()
raw = f'{T}/cut/raw.wav'
sf.write(raw, out, R, subtype='FLOAT')
heard = subprocess.run(['ffmpeg', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
gain = -13.8 - float(re.findall(r'I: +(-?[\d.]+) LUFS', heard)[-1])
name = f'{T}/cut/{"draft" if edit.DRAFT else "full"}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.86:attack=4:release=80:level=0', f'{T}/cut/mix.wav'])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{name}.mp4', '-i', f'{T}/cut/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest',
                f'{T}/{"draft" if edit.DRAFT else "trailer"}.mp4'])
print('gain', round(gain, 1))
