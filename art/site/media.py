# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "numpy"]
# ///
"""Makes the website's pictures and looping clips from filmed shots (see Film.Shots.cs, shots W and R).

  uv run art/site/media.py"""
import os, subprocess, tempfile

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILM, SITE = f'{ROOT}/build/trailer/film', f'{ROOT}/site'


def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)


def loop(shot, name, start, length, fade, w, crf):
    """The end of the clip fades into what comes just before its start, so it can repeat without a jump."""
    src, h = f'{FILM}/{shot}.mp4', w * 9 // 16
    f = (f'[0]trim={start + fade}:{start + fade + length},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,fps=30,settb=1/30[a];'
         f'[0]trim={start}:{start + fade},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,fps=30,settb=1/30[b];'
         f'[a][b]xfade=duration={fade}:offset={length - fade},format=yuv420p')
    ff('-i', src, '-filter_complex', f, '-an', '-c:v', 'libx264', '-preset', 'veryslow', '-crf', crf, '-movflags', '+faststart', f'{SITE}/media/{name}.mp4')
    ff('-i', f'{SITE}/media/{name}.mp4', '-frames:v', 1, '-q:v', 4, f'{SITE}/media/{name}.jpg')


loop('W0', 'gus', 1.5, 8, 1, 1600, 27)
loop('W1', 'petty', 0, 2.7, .3, 1120, 29)
loop('W2', 'savings', 0, 5.6, .5, 1120, 30)
loop('W3', 'bonds', 0, 5.6, .5, 1120, 29)
loop('W4', 'offshore', 1.2, 4.4, .7, 1120, 29)
loop('W5', 'door', 0, 5, 1, 1120, 27)

ff('-ss', 26.7, '-i', f'{ROOT}/build/trailer/trailer.mp4', '-frames:v', 1, '-vf', 'scale=1280:-1', '-q:v', 4, f'{SITE}/media/trailer.jpg')

# The walls of the five floors. A tile is two metres wide.
TILE = 702
for i, x in enumerate([440, 675, 0, 1000, 1500]):
    with tempfile.NamedTemporaryFile(suffix='.png') as t:
        ff('-i', f'{FILM}/R{i}.mp4', '-frames:v', 1, t.name)
        a = np.asarray(Image.open(t.name).convert('RGB')).astype(float)[16:1424, x:x + TILE]
    # even out the light, so the edges meet
    l, r = a[:, :40].mean(), a[:, -40:].mean()
    a *= (np.linspace(r, l, TILE) / ((l + r) / 2))[None, :, None]
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).resize((240, 481), Image.LANCZOS).save(f'{SITE}/img/wall{i}.webp', quality=82, method=6)

logo = Image.open(f'{ROOT}/art/logo/logo.png').convert('RGBA')
logo.resize((1300, 1300 * logo.height // logo.width), Image.LANCZOS).save(f'{SITE}/img/logo.webp', quality=88, method=6)
Image.open(f'{ROOT}/art/logo/icon.png').convert('RGBA').resize((256, 256), Image.LANCZOS).save(f'{SITE}/img/icon.png', optimize=True)

# The picture shown when someone shares a link.
card = Image.open(f'{ROOT}/art/logo/keyart.png').convert('RGB')
w = 1200
card = card.resize((w, w * card.height // card.width), Image.LANCZOS).crop((0, 45, 1200, 675))
mark = logo.resize((560, 560 * logo.height // logo.width), Image.LANCZOS)
card.paste(mark, (320, 8), mark)
card.save(f'{SITE}/img/card.jpg', quality=88)
