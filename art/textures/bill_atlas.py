#!/usr/bin/env python3
"""Generates the bundle atlas (R=ink ramp, G=band mask) as an SVG rendered by headless Chrome.
Layout (2048x2048): top face 0..892, long edge 900..1196, short edge 1204..1500, loose-bill 1508..2048 spare."""
import math, random, subprocess, sys, pathlib
random.seed(7)
W, H = 2048, 892
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
def guilloche(cx, cy, rx, ry, n, k, amp, phase=0, steps=720):
    pts = []
    for i in range(steps + 1):
        t = 2 * math.pi * i / steps
        r = 1 + amp * math.sin(k * t + phase)
        pts.append(f"{cx + rx * r * math.cos(t):.1f},{cy + ry * r * math.sin(t):.1f}")
    return f'<polyline points="{" ".join(pts)}" fill="none"/>'
def wave(x0, x1, y, amp, lam, ph):
    pts = [f"{x:.0f},{y + amp*math.sin(2*math.pi*x/lam+ph):.1f}" for x in range(int(x0), int(x1)+1, 12)]
    return f'<polyline points="{" ".join(pts)}" fill="none"/>'
# gray values: 255 = paper highlight, 0 = deepest ink
def face(band=True):
    s = [f'<rect width="{W}" height="{H}" fill="rgb(206,0,0)"/>']
    # broad soft paper gradient blocks for toy-like readability
    s.append(f'<rect x="26" y="26" width="{W-52}" height="{H-52}" rx="34" fill="rgb(150,0,0)"/>')
    s.append(f'<rect x="46" y="46" width="{W-92}" height="{H-92}" rx="26" fill="rgb(198,0,0)"/>')
    s.append('<g stroke="rgb(168,0,0)" stroke-width="5">')
    for i in range(26):
        s.append(wave(60, W-60, 70 + i*30.5, 15, 300, i*0.55))
    s.append('</g>')
    # inner frame
    s.append(f'<rect x="78" y="78" width="{W-156}" height="{H-156}" rx="18" fill="none" stroke="rgb(60,0,0)" stroke-width="14"/>')
    s.append(f'<rect x="104" y="104" width="{W-208}" height="{H-208}" rx="10" fill="none" stroke="rgb(96,0,0)" stroke-width="5"/>')
    # corner rosettes with stars
    for cx in (238, W-238):
        for cy in (230, H-230):
            s.append(f'<circle cx="{cx}" cy="{cy}" r="112" fill="rgb(58,0,0)"/>')
            s.append('<g stroke="rgb(150,0,0)" stroke-width="5">')
            for j in range(3): s.append(guilloche(cx, cy, 92-j*12, 92-j*12, 1, 12, .09, j*1.05))
            s.append('</g>')
            star = " ".join(f"{cx+ (52 if i%2==0 else 24)*math.sin(i*math.pi/5):.1f},{cy-(52 if i%2==0 else 24)*math.cos(i*math.pi/5):.1f}" for i in range(10))
            s.append(f'<polygon points="{star}" fill="rgb(236,0,0)"/>')
    # medallions left & right of band: raccoon mask crest
    for cx in ((560, W-560) if band else (W/2,)):
        cy = H/2
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="246" ry="292" fill="rgb(52,0,0)"/>')
        s.append(f'<g stroke="rgb(140,0,0)" stroke-width="5">')
        for j in range(5): s.append(guilloche(cx, cy, 226-j*5, 270-j*6, 1, 36, .035, j*1.25))
        s.append('</g>')
        s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="186" ry="228" fill="rgb(188,0,0)"/>')
        g = f'<g transform="translate({cx},{cy+12}) scale(1.28)">'
        # ears, head, mask, eyes, nose — simple raccoon crest
        g += '<path d="M-104,-62 L-92,-132 L-34,-100 Z M104,-62 L92,-132 L34,-100 Z" fill="rgb(64,0,0)"/>'
        g += '<path d="M0,-112 C76,-112 118,-62 126,-6 C112,44 60,96 0,112 C-60,96 -112,44 -126,-6 C-118,-62 -76,-112 0,-112Z" fill="rgb(96,0,0)"/>'
        g += '<path d="M0,-58 C14,-30 40,-44 66,-46 C100,-44 118,-18 120,2 C98,38 60,46 34,36 C18,28 8,10 0,10 C-8,10 -18,28 -34,36 C-60,46 -98,38 -120,2 C-118,-18 -100,-44 -66,-46 C-40,-44 -14,-30 0,-58Z" fill="rgb(22,0,0)"/>'
        g += '<circle cx="-56" cy="-4" r="19" fill="rgb(250,0,0)"/><circle cx="56" cy="-4" r="19" fill="rgb(250,0,0)"/>'
        g += '<path d="M-44,62 C-30,30 30,30 44,62 C30,92 12,102 0,104 C-12,102 -30,92 -44,62Z" fill="rgb(226,0,0)"/><ellipse cx="0" cy="56" rx="20" ry="14" fill="rgb(16,0,0)"/></g>'
        s.append(g)
    f = 'font-family="Futura, Avenir Next, Arial" font-weight="900"'
    if not band:
        for tx in (560, W-560): s.append(f'<text x="{tx}" y="{H/2+90}" font-size="250" text-anchor="middle" {f} fill="rgb(40,0,0)">¢</text>')
        return ''.join(s)
    # currency band (G channel = mask, R = print on band)
    bx, bw = W/2-150, 300
    s.append(f'<rect x="{bx-14}" y="0" width="{bw+28}" height="{H}" fill="rgb(70,0,0)" opacity=".55"/>')
    s.append(f'<rect x="{bx}" y="0" width="{bw}" height="{H}" fill="rgb(228,255,0)"/>')
    s.append(f'<rect x="{bx+16}" y="0" width="12" height="{H}" fill="rgb(120,255,0)"/><rect x="{bx+bw-28}" y="0" width="12" height="{H}" fill="rgb(120,255,0)"/>')
    s.append(f'<circle cx="{W/2}" cy="{H/2}" r="104" fill="rgb(70,255,0)"/><circle cx="{W/2}" cy="{H/2}" r="84" fill="rgb(236,255,0)"/>')
    s.append(f'<text x="{W/2}" y="{H/2+50}" font-size="142" text-anchor="middle" {f} fill="rgb(50,255,0)">¢</text>')
    for yy in (120, H-120):
        s.append(f'<g transform="translate({W/2},{yy})"><rect x="-84" y="-9" width="168" height="18" rx="9" fill="rgb(130,255,0)"/><rect x="-50" y="-42" width="100" height="14" rx="7" fill="rgb(130,255,0)"/><rect x="-50" y="28" width="100" height="14" rx="7" fill="rgb(130,255,0)"/></g>')
    return "".join(s)
def edges(w, h, band):
    s = [f'<rect width="{w}" height="{h}" fill="rgb(150,0,0)"/>']
    y = 0
    while y < h:
        t = random.choice([8, 10, 12, 14]); v = random.randint(96, 232)
        s.append(f'<path d="M0,{y} C{w*.3:.0f},{y+random.randint(-5,5)} {w*.7:.0f},{y+random.randint(-5,5)} {w},{y} L{w},{y+t} L0,{y+t}Z" fill="rgb({v},0,0)"/>'); y += t
    s.append(f'<rect width="{w}" height="20" fill="rgb(214,0,0)"/><rect y="{h-20}" width="{w}" height="20" fill="rgb(80,0,0)"/>')
    if band:
        s.append(f'<rect x="{w/2-164}" width="328" height="{h}" fill="rgb(60,0,0)" opacity=".5"/><rect x="{w/2-150}" width="300" height="{h}" fill="rgb(214,255,0)"/><rect x="{w/2-134}" width="12" height="{h}" fill="rgb(120,255,0)"/><rect x="{w/2+122}" width="12" height="{h}" fill="rgb(120,255,0)"/>')
    return "".join(s)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="0 0 2048 2048">
<rect width="2048" height="2048" fill="rgb(180,0,0)"/>{face()}
<svg x="0" y="900" width="2048" height="296">{edges(2048,296,True)}</svg>
<svg x="0" y="1204" width="892" height="296">{edges(892,296,False)}</svg>
<svg x="0" y="1508" width="1232" height="536" viewBox="0 0 2048 892">{face(False)}</svg></svg>'''
html = OUT / 'bill_atlas.html'
html.write_text(f'<style>*{{margin:0}}body{{background:#000}}</style>{svg}')
