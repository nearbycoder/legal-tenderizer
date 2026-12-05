# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["numpy", "pillow", "opencv-python-headless"]
# ///
"""Cuts the trailer together: footage, lettering, logo and grade.

  uv run art/trailer/edit.py draft           quick version from build/trailer/draft
  uv run art/trailer/edit.py                 full version from build/trailer/film
  uv run art/trailer/edit.py draft 26 38     only these seconds

The pictures go to build/trailer/cut. mix.py makes the sound and joins the two."""
import math, os, subprocess, sys
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = f'{ROOT}/build/trailer'
FONTS = f'{ROOT}/game/Assets/Resources/Fonts'
DRAFT = 'draft' in sys.argv
SPAN = [float(a) for a in sys.argv[1:] if a.replace('.', '').isdigit()]
W, H = (1280, 720) if DRAFT else (2560, 1440)
U = H / 1440
FPS = 30
END = 85.4
SRC = f'{T}/{"draft" if DRAFT else "film"}'

# When it starts, which clip, how far into the clip, and extras: z = punch in, flash = white flash, fade = fade in.
CUTS = [
    (0, 'S01', .75, {}), (6.05, 'S02', 0, {}), (9.35, 'S03', .1, {}), (12.55, 'S04', 0, {}),
    (17.1, 'S05', 0, {}), (22.6, 'S06', .1, {}),
    # the drop
    (26.05, 'S07', 0, dict(z=.12, flash=1)), (28.05, 'S08', 0, dict(z=.06)),
    (32.05, 'S09', .5, dict(z=.12)), (33.05, 'S10', .3, dict(z=.12)), (34.05, 'S11', .6, dict(z=.12)), (35.05, 'S12', 0, dict(z=.1)),
    (36.3, 'S13', .3, dict(z=.04)),
    (38.05, 'S14', .55, dict(z=.08)), (39.55, 'S15', .2, {}), (41.55, 'S16', .4, dict(z=.06)),
    (43.05, 'S19', .6, dict(z=.06)), (44.55, 'S21', .3, dict(z=.08)), (46.05, 'S17', .1, dict(z=.06)), (47.05, 'S32', .2, dict(z=.08)),
    (48.05, 'S31', .6, dict(z=.08)), (49.05, 'S20', .7, {}),
    # deeper
    (50.0, 'S22', .4, dict(fade=.35)), (52.3, 'S24', .1, {}), (53.2, 'S25', .1, {}), (54.2, 'S26', 0, dict(fade=.3)), (59.6, 'S27', .95, {}),
    # it shreds
    (63.61, 'S29', .5, dict(z=.12, flash=1)), (64.61, 'S09', 1, dict(z=.1)), (65.11, 'S33', .5, dict(z=.08)), (65.61, 'S17', .45, dict(z=.06)),
    (66.11, 'S32', .3, dict(z=.08)), (66.61, 'S34', .9, dict(z=.06)),
    (67.61, 'S35', 0, dict(flash=1.2)),
    (75.6, None, 0, {}), (76.1, 'S30', 0, dict(flash=1)), (81.0, None, 0, {}), (81.3, 'S35', 4, dict(flash=.5)), (END, None, 0, {}),
]
# Cinema bars: how far closed at this time.
BARS = [(0, 1), (26.0, 1), (26.2, 0), (49.9, 0), (51.2, 1), (63.55, 1), (63.75, 0), (99, 0)]
# Lettering that slams in: from, to, text, size, x, y, tilt
WORDS = [
    (26.05, 27.6, 'SHRED IT!', 400, .5, .42, -4),
    (32.05, 33.03, 'GRAB IT!', 290, .5, .24, -4), (33.05, 34.03, 'SCOOP IT!', 290, .5, .24, 3),
    (34.05, 35.03, 'SUCK IT UP!', 290, .5, .24, -3), (35.05, 36.28, 'THROW IT!', 290, .42, .8, 3),
    (63.61, 64.6, 'SHREDS!', 420, .5, .5, -3),
]
# Camera kicks: time, strength
KICKS = [(16.05, .5), (26.05, 1.2), (28.1, .6), (29.35, .6), (30.55, 1), (32.05, .6), (33.05, .6), (34.05, .6), (35.05, .6), (36.9, 1), (46.6, 1),
         (47.35, .5), (59.6, .8), (63.61, 1.3), (67.61, 1.6), (81.3, .7)]
GOLD, AMBER, PLUM = (255, 246, 214), (255, 190, 62), (74, 10, 44)


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def out(k, p=3):
    return 1 - (1 - min(1, max(0, k))) ** p


def curve(points, t):
    for (a, x), (b, y) in zip(points, points[1:]):
        if a <= t <= b: return x + (y - x) * ease((t - a) / max(1e-6, b - a))
    return points[-1][1]


# ---------------- lettering ----------------
def big(text, size):
    """Chunky gold letters with a plum edge, to match the logo."""
    s = int(size * U)
    font = ImageFont.truetype(f'{FONTS}/LilitaOne.ttf', s)
    edge, pad = max(2, s // 11), s // 2
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), text, font=font, stroke_width=edge)
    w, h = x1 - x0 + pad * 2, y1 - y0 + pad * 2

    def mask(stroke, down=0):
        m = Image.new('L', (w, h))
        ImageDraw.Draw(m).text((pad - x0, pad - y0 + down), text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
        return m

    im = Image.new('RGBA', (w, h))
    shadow = mask(edge, s // 9).filter(ImageFilter.GaussianBlur(s / 14))
    im.paste((24, 0, 14, 255), (0, 0), shadow.point(lambda v: int(v * .62)))
    for k in range(s // 12, -1, -1): im.paste((*[int(c * (.6 if k else 1)) for c in PLUM], 255), (0, 0), mask(edge, k))
    im.paste((196, 120, 22, 255), (0, 0), mask(edge // 3))
    y = np.clip((np.arange(h) - pad) / max(1, h - 2 * pad), 0, 1)[:, None, None]
    fill = np.array(GOLD) * (1 - y) + np.array(AMBER) * y
    im.paste(Image.fromarray(np.broadcast_to(fill, (h, w, 3)).astype(np.uint8)), (0, 0), mask(0))
    face = np.array(mask(0)).astype(float)
    shine = np.clip(face - np.roll(face, max(1, s // 40), 0), 0, 255) * .8
    im.paste((255, 255, 255, 255), (0, 0), Image.fromarray(shine.astype(np.uint8)))
    return np.array(im).astype(np.float32) / 255


def small(text, size, colour=(255, 240, 216), track=0):
    font = ImageFont.truetype(f'{FONTS}/Nunito-Black.ttf', int(size * U))
    gap = track * U
    w, h = int(sum(font.getlength(c) + gap for c in text)) + 80, int(size * U * 1.9)
    im, shadow = Image.new('RGBA', (w, h)), Image.new('L', (w, h))

    def write(on, down, fill):
        x = 40
        for c in text:
            ImageDraw.Draw(on).text((x, h * .2 + down), c, font=font, fill=fill)
            x += font.getlength(c) + gap

    write(shadow, 4 * U, 255)
    im.paste((20, 0, 16, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(7 * U)).point(lambda v: min(255, int(v * 1.6))))
    write(im, 0, (*colour, 255))
    return np.array(im).astype(np.float32) / 255


def put(fr, im, x, y, scale=1, tilt=0, a=1):
    """Lays a picture over the frame, centred, scaled and tilted."""
    if a <= 0: return fr
    h, w = im.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), tilt, scale)
    m[0, 2] += x * W - w / 2
    m[1, 2] += y * H - h / 2
    pre = im.copy()
    pre[..., :3] *= pre[..., 3:]
    q = cv2.warpAffine(pre, m, (W, H), flags=cv2.INTER_AREA if scale < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return fr * (1 - q[..., 3:] * a) + q[..., :3] * a


cache = {}


def art(key, make):
    if key not in cache: cache[key] = make()
    return cache[key]


def logo():
    im = Image.open(f'{ROOT}/art/logo/logo.png').convert('RGBA')
    w = int(1560 * U)
    return np.array(im.resize((w, w * im.height // im.width), Image.LANCZOS)).astype(np.float32) / 255


# ---------------- look ----------------
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = np.clip(1.06 - .46 * (((XX / W - .5) * 1.12) ** 2 + ((YY / H - .5) * 1.05) ** 2) * 1.9, 0, 1)[..., None]


def pool(x, y, rx, ry):
    """A soft dark pool behind lettering."""
    return np.exp(-(((XX / W - x) / rx) ** 2 + ((YY / H - y) / ry) ** 2))[..., None]


def look(fr):
    """A little contrast, glow, and a wide streak from the brightest lights."""
    s = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    b = np.clip(s.max(2, keepdims=True) - .88, 0, 1) * s * 5
    glow = cv2.GaussianBlur(b, (0, 0), 18 * U) * .15
    streak = cv2.GaussianBlur(b, (0, 0), sigmaX=124 * U, sigmaY=.8) * np.array([1, .78, .5], np.float32) * .3
    fr = np.clip(fr + cv2.resize((glow + streak).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), 0, 1)
    fr = fr * .84 + (fr * fr * (3 - 2 * fr)) * .16
    grey = fr.mean(2, keepdims=True)
    return (grey + (fr - grey) * 1.05) * VIGNETTE


def counter(fr, t):
    """The bundles being counted, up to a billion."""
    if not 2.9 < t < 5.9: return fr
    k = out((t - 2.9) / 1.15, 2)
    n = 10 ** (9 * k) if k < 1 else 1e9
    text = f'{int(n):,}'
    a = min(1, (t - 2.9) / .15) * (1 - ease((t - 5.5) / .35))
    fr = fr * (1 - .4 * a * pool(.5, .5, .34, .2))
    size = 1 + .14 * math.exp(-(t - 4.05) * 9) if t > 4.05 else 1
    fr = put(fr, art(text, lambda: big(text, 250)), .5, .47, size, 0, a)
    return put(fr, art('bundles', lambda: small('BUNDLES OF CASH', 62, track=16)), .5, .6, 1, 0, a * ease((t - 4) / .3))


def title(fr, t):
    """The logo lands, then what it costs and where it runs."""
    dt = t - 67.61
    fr = fr * (1 - .5 * ease(dt / .6) * pool(.5, .45, .42, .4))
    mark = art('logo', logo)
    k = out(dt / .22, 4)
    size = 2.6 - 1.6 * k + dt * .008
    y = .43 - .05 * ease((t - 69.9) / .5)
    if dt < .2:
        for q in range(5): fr = put(fr, mark, .5, y, size * (1 + (4 - q) * .05 * (1 - k)), 0, .4)
    else: fr = put(fr, mark, .5, y, size)
    g = (dt - .8) / .9
    if 0 < g < 1:  # a shine runs over the letters
        h, w = mark.shape[:2]
        x = np.linspace(0, 1, w)[None, :] + np.linspace(0, .28, h)[:, None]
        shine = np.zeros_like(mark)
        shine[..., :3] = 1
        shine[..., 3] = np.exp(-((x - g * 1.5) / .045) ** 2) * mark[..., 3] * .6
        fr = put(fr, shine, .5, y, size)
    a = t - 70.25
    if a > 0: fr = put(fr, art('free', lambda: big('FREE FOR EVERYONE', 124)), .5, .78, 1.5 - .5 * out(a / .18, 4), 0, min(1, a / .06))
    a = t - 71.9
    if a > 0: fr = put(fr, art('where', lambda: small('Web browser     Windows     Mac     Linux', 56)), .5, .89, 1, 0, ease(a / .25))
    return fr * (1 - ease((t - 75.2) / .35))


def goodbye(fr, t):
    dt = t - 81.3
    fr = fr * (1 - .55 * pool(.5, .5, .46, .46))
    fr = put(fr, art('logo', logo), .5, .4, .84 + dt * .006)
    fr = put(fr, art('now', lambda: big('PLAY IT NOW', 112)), .5, .735, 1.4 - .4 * out(dt / .18, 4), 0, min(1, dt / .06))
    fr = put(fr, art('url', lambda: small('nearbycoder.github.io/legal-tenderizer', 54)), .5, .86, 1, 0, ease((dt - .2) / .3))
    return fr * (1 - ease((t - (END - .7)) / .6))


def frame(fr, t, start, stop, clip, o):
    dt = t - start
    kick = sum(a * math.exp(-(t - k) * 7) for k, a in KICKS if 0 <= t - k < 1)
    zoom = 1 + o.get('z', 0) * (1 - out(dt / .35)) + kick * .012
    if zoom > 1.001:
        n = lambda k: math.sin(t * 71 * (1 + k * .31) + k * 2) * kick * 13 * U
        m = np.float32([[zoom, 0, W / 2 * (1 - zoom) + n(1)], [0, zoom, H / 2 * (1 - zoom) + n(2)]])
        fr = cv2.warpAffine(fr, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if clip: fr = look(fr)
    if clip == 'S35': fr = title(fr, t) if t < 76 else goodbye(fr, t)
    fr = counter(fr, t)
    for a, b, text, size, x, y, tilt in WORDS:
        if a <= t < b:
            k = out((t - a) / .16, 4)
            scale = 1.9 - .9 * k + (t - a) * .05
            fr = put(fr, art(text, lambda: big(text, size)), x, y, scale, tilt * (.4 + .6 * k), min(1, (t - a) / .05 + .34) * min(1, (b - t) / .06))
    if clip and t < 2: fr = fr * ease((t - .1) / 1.5)
    if 'fade' in o: fr = fr * ease(dt / o['fade'])
    if clip == 'S27': fr = fr + ease((t - 62.5) / 1.05) ** 2 * 1.1  # the light behind the door takes over
    flash = o.get('flash', 0) * math.exp(-dt * 8)
    if clip == 'S30' and t > 80.5: flash = 1.2 * math.exp(-(t - 80.5) * 6)
    if flash > .01: fr = fr + flash * np.array([1, .95, .88], np.float32)
    if clip == 'S20' and stop - t < .5: fr = fr * (1 - ease(1 - (stop - t) / .5) * .9)
    bar = int(curve(BARS, t) * H * (1 - 16 / 9 / 2.39) / 2)
    if bar > 0: fr[:bar] = fr[H - bar:] = 0
    return np.clip(fr, 0, 1)


def part(i): return f'{T}/cut/{"d" if DRAFT else "f"}{i:02d}.mp4'


def render(i):
    start, clip, skip, o = CUTS[i]
    stop = CUTS[i + 1][0]
    if SPAN and (stop < SPAN[0] or start > SPAN[1]): return
    cv2.setNumThreads(2)
    first, last = round(start * FPS), round(stop * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                           '-preset', 'veryfast', '-crf', '20' if DRAFT else '8', '-pix_fmt', 'yuv420p', part(i)], stdin=subprocess.PIPE)
    tape = cv2.VideoCapture(f'{SRC}/{clip}.mp4') if clip else None
    for _ in range(round(skip * FPS) if tape else 0): tape.grab()
    now = np.zeros((H, W, 3), np.float32)
    for f in range(first, last):
        if tape:
            ok, im = tape.read()
            if ok:
                if im.shape[0] != H: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
                now = im[..., ::-1].astype(np.float32) / 255
            elif f == last - 1: print(f'{clip} is too short for {start}')
        fr = frame(now.copy(), f / FPS, start, stop, clip, o)
        ff.stdin.write((fr[..., ::-1] * 255 + np.random.rand(H, W, 1) * .9).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == '__main__':
    os.makedirs(f'{T}/cut', exist_ok=True)
    with Pool(6) as p: p.map(render, range(len(CUTS) - 1), chunksize=1)
    name = f'{T}/cut/{"draft" if DRAFT else "full"}'
    open(f'{name}.txt', 'w').write(''.join(f"file '{part(i)}'\n" for i in range(len(CUTS) - 1)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{name}.txt', '-c', 'copy', f'{name}.mp4'])
    print(f'{name}.mp4')
