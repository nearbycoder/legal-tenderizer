# Original heist-jazz score, fully synthesised. Run: uv run --with numpy --with scipy --with soundfile python art/audio/music.py
import os, wave
from kit import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/Assets/Resources/Audio')
def bass(m, d, v=1):
    f = midi(m); n = int(SR / f); N = int(min(d * 1.1, 1.6) * SR); b = lp(rng.standard_normal(n), 1500); b -= b.mean(); y = np.zeros(N); y[:n] = b
    for i in range(n, N, n): seg = y[i - n:i]; s = .996 * .5 * (seg + np.roll(seg, 1)); y[i:i + n] = s[:min(n, N - i)]
    return v * norm(mix(lp(y, 900), np.sin(2 * np.pi * f * t(N / SR)) * np.exp(-t(N / SR) * 3.2) * .9 * np.abs(b).max(), lp(noise(.02), 1200) * dec(.02, 150) * .4), 1) * env(N / SR, .003, .06)
def rhodes(m, d, v=1): f = midi(m); x = t(d + .25); return v * np.sin(2 * np.pi * f * x + (1.1 * np.exp(-x * 5)) * np.sin(2 * np.pi * f * x) + .25 * np.exp(-x * 22) * np.sin(2 * np.pi * f * 14 * x)) * np.exp(-x * 1.7) * env(d + .25, .003, .22)
def trumpet(m, d, v=1):
    f = midi(m); x = t(d + .05); vb = 1 + .007 * np.sin(2 * np.pi * 5.4 * x) * np.clip((x - .18) * 5, 0, 1); ph = 2 * np.pi * np.cumsum(f * vb * (1 - .02 * np.exp(-x * 30))) / SR; y = sum(np.sin(ph * k) / k ** .8 for k in range(1, 12)); return v * .28 * bp(y + .12 * noise(d + .05)[:len(y)], 700, 3400, 1) * env(d + .05, .03, .07)
def clar(m, d, v=1): f = midi(m); x = t(d + .05); ph = 2 * np.pi * f * x + .04 * np.sin(2 * np.pi * 5 * x); return v * .5 * (np.sin(ph) + .38 * np.sin(3 * ph) + .16 * np.sin(5 * ph) + .06 * np.sin(7 * ph)) * env(d + .05, .035, .08)
def ride(v=1): d = .55; return v * (hp(noise(d), 6500) * dec(d, 9) * .5 + sum(np.sin(2 * np.pi * f * t(d)) for f in (3140, 4270, 5610, 7030)) * dec(d, 12) * .07)
def brush(d, v=1): return v * bp(noise(d), 1600, 7500) * env(d, d * .4, d * .5) * .35
def snap(v=1): return v * rev(bp(noise(.03), 1500, 4200) * dec(.03, 130) + np.sin(2 * np.pi * 1900 * t(.03)) * dec(.03, 140) * .7, .35, .4)
def kick(v=1): return v * sweep(.2, 95, 42, .4) * dec(.2, 17)
def stick(v=1): return v * (np.sin(2 * np.pi * 820 * t(.05)) + .6 * np.sin(2 * np.pi * 1430 * t(.05))) * dec(.05, 75)
CH = {'m6': (0, 3, 7, 9), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 'M7': (0, 4, 7, 11), 'ø': (0, 3, 6, 10), 'o': (0, 3, 6, 9), '6': (0, 4, 7, 9), '7b9': (0, 4, 10, 13)}
def song(name, bpm, form, mel, lead, seed, swing=.64, energy=1., loops=1):
    r = np.random.default_rng(seed); q = 60 / bpm; bars = len(form) * loops; L = np.zeros(int((bars * 4 * q + 3) * SR)); R = L.copy()
    def put(x, beat, pan=0, g=1):
        b, f = int(beat), beat % 1; s = (b + (f if f not in (.5,) else swing)) * q + r.normal(0, .003); o = max(0, int(s * SR)); x = x[:len(L) - o]; L[o:o + len(x)] += x * g * np.sqrt((1 - pan) / 2); R[o:o + len(x)] += x * g * np.sqrt((1 + pan) / 2)
    prev = None
    for b in range(bars):
        root, ty = form[b % len(form)]; nroot = form[(b + 1) % len(form)][0]; c = CH[ty]; B = b * 4; sec = (b // 8) % 4
        # walking bass with chromatic approach
        lo = 36 + (root - 36) % 12; nlo = 36 + (nroot - 36) % 12; line = [lo, lo + c[1] if r.random() < .6 else lo + 12 - 5, lo + c[2], nlo + r.choice([-1, 1]) if nlo != lo else lo + c[3] - 12 * (r.random() < .5)]
        for k, m in enumerate(line): put(bass(m, q * 1.05), B + k, -.05, .62 if k % 2 == 0 else .54)
        if r.random() < .25: put(bass(line[3] - 12 * 0, q * .4), B + 3.5, -.05, .35)
        # kit
        for k in range(4): put(ride(.9 if k % 2 else .7), B + k, .35, .17 * energy); put(brush(q * .9), B + k, -.3, .14 * energy)
        for k in (1, 3): put(ride(.5), B + k + .5, .35, .15 * energy); put(snap(), B + k, -.15, .34)
        if b % 2 == 0: put(kick(), B, 0, .4)
        if sec > 0 and r.random() < .5: put(stick(), B + r.choice([1.5, 2.5, 3.5]), .2, .10)
        if b % 8 == 7: [put(brush(q * .35), B + 2 + k / 3, .1 - k * .1, .4) for k in range(6)]; put(stick(), B + 3.5, .2, .15)
        # comping
        v = [60 + (root + i - 60) % 12 for i in c[1:]]; v = [x if x > 55 else x + 12 for x in v]; pat = [(0, 1.2), (2.5, .5)] if r.random() < .5 else [(.5, .4), (1.5, .5), (3.5, .4)]
        if sec != 2 or name == 'menu':
            for s, d in pat:
                for i, m in enumerate(v): put(rhodes(m, d * q), B + s, -.35 + i * .06, .10)
        else:
            for i, m in enumerate(v): put(vib(midi(m + 12), 2.4 * q), B + i * .5, .3, .10)
    # melody: motifs as (beat, length, scale degree from key) tuples per 8 bars
    for rep in range(loops):
        for (bar, notes, inst) in mel:
            for s, d, m in notes: x = lead[inst](m, d * q); put(x, (rep * len(form) + bar) * 4 + s, .12 if inst == 0 else -.15, .30)
    n = int(bars * 4 * q * SR); out = []
    for X in (L, R): X = X[:n + SR * 2].copy(); w = rev(X, 1.1, .10, 3800)[:n + SR * 2]; w[:SR * 2] += w[n:n + SR * 2]; w = w[:n]; out.append(w)
    y = np.stack(out, 1); y = np.tanh(y / np.abs(y).max() * 1.5) * .72; p = f'/tmp/{name}.wav'; w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
    import soundfile as sf
    with sf.SoundFile(f'{OUT}/music_{name}.ogg', 'w', SR, 2, format='OGG', subtype='VORBIS') as f:
        for k in range(0, len(y), SR): f.write(y[k:k + SR].astype('float32'))
    print(name, round(n / SR, 1), 's')
D, Bb, A, G, E, C, F, Gs = 50, 46, 45, 55, 52, 48, 53, 56
A1 = [(D, 'm6'), (D, 'm6'), (Bb, '7'), (A, '7b9'), (D, 'm6'), (D, 'm7'), (E, 'ø'), (A, '7b9')]; B1 = [(G, 'm7'), (C, '7'), (F, 'M7'), (Bb, 'M7'), (E, 'ø'), (A, '7b9'), (D, 'm6'), (A, '7')]
a = [(0, [(0, .5, 74), (.5, .5, 77), (1, .4, 81), (2.5, .5, 80), (3, 1.2, 81)], 0), (2, [(0, .5, 82), (.5, .5, 81), (1, .5, 77), (1.5, 1.6, 74)], 0), (3, [(2, .5, 73), (2.5, .5, 76), (3, .8, 79)], 1), (4, [(0, .5, 77), (.5, .5, 74), (1, .4, 72), (2.5, .5, 71), (3, 1.2, 74)], 0), (6, [(0, .9, 79), (1, .5, 77), (1.5, .5, 76), (2, 1.6, 73)], 0), (7, [(2.5, .5, 69), (3, .5, 73), (3.5, .5, 76)], 1)]
b2 = [(0, [(0, 1.6, 82), (2, .5, 81), (2.5, 1.2, 79)], 1), (1, [(0, .5, 76), (.5, .5, 79), (1, 2, 82)], 1), (2, [(0, 1.6, 81), (2, .5, 79), (2.5, 1.2, 77)], 1), (3, [(1, .5, 74), (1.5, .5, 77), (2, 1.6, 81)], 1), (4, [(0, .5, 79), (.5, .5, 77), (1, .5, 76), (1.5, 1, 74), (3, .8, 76)], 1), (5, [(0, 2.6, 73)], 1), (6, [(.5, .5, 74), (1, .5, 77), (1.5, .5, 81), (2, 1.6, 86)], 0)]
off = lambda ms, o: [(b + o, n, i) for b, n, i in ms]
song('game', 126, A1 + A1 + B1 + A1 + A1 + B1, off(a, 0) + off(b2, 16) + off(a, 24) + off(b2, 40), (trumpet, clar), 3, energy=1.)
A2 = [(43, 'm7'), (43, 'm7'), (48, '7'), (48, '7'), (43, 'm6'), (51, '7'), (50, '7b9'), (43, 'm6')]; B2 = [(48, 'm7'), (53, '7'), (46, 'M7'), (51, 'M7'), (45, 'ø'), (50, '7b9'), (43, 'm6'), (50, '7')]
c = [(0, [(1, .5, 70), (1.5, .5, 74), (2, .5, 77), (2.5, 1.3, 79)], 1), (1, [(1, .5, 77), (1.5, .5, 74), (2, 1.5, 72)], 1), (2, [(1, .5, 70), (1.5, .5, 72), (2, .5, 76), (2.5, 1.3, 79)], 1), (3, [(1.5, .5, 82), (2, 1.5, 79)], 0), (4, [(0, .5, 74), (.5, .5, 75), (1, .5, 74), (1.5, 1.2, 70)], 1), (5, [(0, .5, 79), (.5, .5, 77), (1, .5, 75), (1.5, 1.2, 73)], 1), (6, [(0, .5, 72), (.5, .5, 74), (1, .5, 78), (1.5, 1.5, 81)], 0), (7, [(0, 2, 79)], 0)]
song('game2', 108, A2 + A2 + B2 + A2 + B2 + A2, off(c, 0) + off(c, 24) + off(c, 40), (trumpet, clar), 9, energy=.8)
song('menu', 92, A2 + B2, off(c, 0), (trumpet, clar), 21, energy=.55, loops=1)
E1 = [(53, 'M7'), (50, 'm7'), (46, 'M7'), (48, '7'), (53, 'M7'), (50, 'm7'), (43, 'm7'), (48, '7')]
e = [(0, [(0, 1.5, 81), (1.5, .5, 79), (2, 1.8, 77)], 1), (1, [(0, 1, 74), (1, 1, 77), (2, 1.8, 81)], 1), (2, [(0, 1.5, 82), (1.5, .5, 81), (2, 1.8, 77)], 1), (3, [(0, 3, 79)], 1), (4, [(0, 1.5, 84), (1.5, .5, 81), (2, 1.8, 77)], 1), (5, [(0, 1, 74), (1, 1, 77), (2, 1.8, 81)], 1), (6, [(0, 1, 79), (1, 1, 77), (2, 1.8, 74)], 1), (7, [(0, 3, 77)], 1)]
song('end', 84, E1 + E1, off(e, 0) + off(e, 8), (trumpet, clar), 5, energy=.5)
