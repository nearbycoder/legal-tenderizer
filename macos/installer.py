# /// script
# requires-python = ">=3.10"
# dependencies = ["dmgbuild==1.6.7", "Pillow>=11,<13"]
# ///
"""Builds the installer window. You install the game by dragging it into Gus's mouth, where the Applications folder is.

  uv run macos/installer.py "Builds/LegalTenderizer.app" out.dmg      or a .png, to see only the picture"""
import argparse, plistlib, tempfile
from pathlib import Path

import dmgbuild
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WINDOW = (820, 520)
GAME, MOUTH = (148, 302), (540, 302)
CREAM, PLUM = '#fff0cf', '#3a1226'


def font(size): return ImageFont.truetype(str(ROOT / 'game/Assets/Resources/Fonts/LilitaOne.ttf'), size * 2)


def plate(canvas, x, y, w, h=26, colour=CREAM):
    """A label holder, so the name under an icon can be read in light and dark mode."""
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([2 * (x - w / 2) - 5, 2 * (y - h / 2) - 5, 2 * (x + w / 2) + 5, 2 * (y + h / 2) + 5], 30, fill='#8a5312')
    d.rounded_rectangle([2 * (x - w / 2), 2 * (y - h / 2), 2 * (x + w / 2), 2 * (y + h / 2)], 26, fill=colour)


def picture():
    im = Image.open(Path(__file__).with_name('gus.jpg')).convert('RGBA').resize((WINDOW[0] * 2, WINDOW[1] * 2), Image.LANCZOS)
    # a darker wall behind the game's icon
    shade = Image.new('L', im.size)
    ImageDraw.Draw(shade).rectangle([0, 0, 560, im.height], fill=170)
    im.paste((24, 7, 25, 255), (0, 0), shade.filter(ImageFilter.GaussianBlur(120)))
    logo = Image.open(ROOT / 'art/logo/logo.png').convert('RGBA')
    logo.thumbnail((520, 300), Image.LANCZOS)
    im.alpha_composite(logo, (32, 30))
    # cash flying from the icon into his mouth
    for i, (x, y, size, turn) in enumerate([(222, 262, 46, 18), (270, 232, 52, -14), (324, 222, 58, 22), (380, 232, 62, -8)]):
        b = Image.open(ROOT / f'site/img/cash{i % 3}.webp').convert('RGBA')
        b = b.resize((size * 2, size * 2 * b.height // b.width), Image.LANCZOS).rotate(turn, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(b, (x * 2 - b.width // 2, y * 2 - b.height // 2))
    d = ImageDraw.Draw(im)
    d.text((296, 2 * 182), 'Feed it to Gus', font=font(24), anchor='mm', fill='#ffd75e', stroke_width=6, stroke_fill=PLUM)
    plate(im, GAME[0], GAME[1] + 65, 136)
    plate(im, MOUTH[0], MOUTH[1] + 65, 112)
    return im.convert('RGB')


def build(app, output):
    with (app / 'Contents/Info.plist').open('rb') as file: icon = plistlib.load(file)['CFBundleIconFile']
    with tempfile.TemporaryDirectory() as tmp:
        im = picture()
        im.resize(WINDOW, Image.LANCZOS).save(f'{tmp}/gus.png', dpi=(72, 72))
        im.save(f'{tmp}/gus@2x.png', dpi=(144, 144))
        dmgbuild.build_dmg(str(output), 'Legal Tenderizer', settings={
            'format': 'UDZO', 'filesystem': 'HFS+', 'files': [str(app)], 'symlinks': {'Applications': '/Applications'},
            'icon': str(app / 'Contents/Resources' / icon), 'icon_locations': {app.name: GAME, 'Applications': MOUTH},
            'window_rect': ((180, 120), WINDOW), 'background': f'{tmp}/gus.png', 'default_view': 'icon-view', 'icon_size': 92,
            'text_size': 13, 'show_toolbar': False, 'show_sidebar': False})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.suffix == '.png': picture().save(args.output)
    else: build(args.app.resolve(), args.output.resolve())
