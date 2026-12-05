"""Cuts the app icon to a rounded tile. Run: uv run --with pillow python art/ui/appicon.py"""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
N, TILE, ROUND = 1024, 840, 188

art = Image.open(f'{ROOT}/art/logo/icon.png').convert('RGB').resize((TILE, TILE), Image.LANCZOS)
mask = Image.new('L', (TILE * 4, TILE * 4), 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, TILE * 4 - 1, TILE * 4 - 1), ROUND * 4, fill=255)
mask = mask.resize((TILE, TILE), Image.LANCZOS)
at = ((N - TILE) // 2, (N - TILE) // 2)
shadow = Image.new('L', (N, N), 0)
shadow.paste(mask.point(lambda v: v * 90 // 255), (at[0], at[1] + 12))
icon = Image.new('RGBA', (N, N), (20, 8, 32, 0))
icon.putalpha(shadow.filter(ImageFilter.GaussianBlur(14)))
icon.paste(art, at, mask)
a = icon.getchannel('A'); a.paste(255, at, mask); icon.putalpha(a)
icon.save(f'{ROOT}/game/Assets/Art/AppIcon.png')
