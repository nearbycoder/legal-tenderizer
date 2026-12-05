"""Draws the banknote engraving used across the interface. Run: uv run --with pillow --with numpy art/ui/engrave.py"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "../../game/Assets/Resources/UI")
SS = 4


def white(alpha: np.ndarray, name: str) -> None:
    a = np.clip(alpha * 255, 0, 255).astype("uint8")
    im = Image.new("RGBA", (a.shape[1], a.shape[0]), (255, 255, 255, 0))
    im.putalpha(Image.fromarray(a))
    im.save(f"{OUT}/{name}.png")


def lines(w: int, h: int, curves, width: float) -> np.ndarray:
    im = Image.new("L", (w * SS, h * SS), 0)
    d = ImageDraw.Draw(im)
    for c in curves:
        d.line([(x * SS, y * SS) for x, y in c], fill=255, width=max(1, round(width * SS)), joint="curve")
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255


def rosette(size: int = 1024) -> None:
    """The big spirograph flower you find in the middle of a note."""
    c, curves = size / 2, []
    for ring, (r0, r1, lobes, n) in enumerate([(0.10, 0.22, 8, 9), (0.23, 0.36, 12, 12), (0.37, 0.485, 18, 14)]):
        for k in range(n):
            pts = []
            for i in range(1441):
                t = i / 1440 * 2 * math.pi
                m = 0.5 + 0.5 * math.sin(lobes * t + k / n * 2 * math.pi + ring)
                r = (r0 + (r1 - r0) * m) * size
                pts.append((c + math.cos(t) * r, c + math.sin(t) * r))
            curves.append(pts)
    white(lines(size, size, curves, 1.1), "rosette")


def weave(w: int = 512, h: int = 48) -> None:
    """A tiling band of crossing waves for borders."""
    curves = []
    for k in range(6):
        for s in (1, -1):
            curves.append([(x, h / 2 + s * math.sin(x / w * 2 * math.pi * 4 + k * 0.5) * (h / 2 - 5) * (1 - k * 0.13)) for x in range(-4, w + 5)])
    a = lines(w, h, curves, 1.2)
    white(a, "weave")


def band(w: int = 1024, h: int = 64) -> None:
    """A dark strip that fades out at both ends. Sits behind big announcements."""
    x = np.linspace(-1, 1, w)
    a = np.clip((1 - np.abs(x)) / 0.55, 0, 1)
    a = a * a * (3 - 2 * a)
    white(np.tile(a, (h, 1)), "band")


def glow(size: int = 256) -> None:
    y, x = np.mgrid[-1 : 1 : size * 1j, -1 : 1 : size * 1j]
    white(np.clip(1 - np.hypot(x, y), 0, 1) ** 2, "glow")


def rays(size: int = 1024) -> None:
    """Sunburst behind big icons."""
    y, x = np.mgrid[-1 : 1 : size * 1j, -1 : 1 : size * 1j]
    r, t = np.hypot(x, y), np.arctan2(y, x)
    s = np.clip((np.sin(t * 14) + 0.1) * 12, 0, 1)
    white(s * np.clip(1 - r, 0, 1) * np.clip((r - 0.12) * 8, 0, 1), "rays")


def left(w: int = 512, h: int = 32) -> None:
    """Fades from solid on the left to nothing on the right."""
    a = np.linspace(1, 0, w)
    white(np.tile(a * a * (3 - 2 * a), (h, 1)), "side")


for f in (rosette, weave, band, glow, rays, left):
    f()
