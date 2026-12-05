"""The vault's architecture. Modular pieces: sizes, origins and file names are fixed by SceneBuilder.Env.cs.
Scheme: the hall is plum, black marble, burgundy and brass so the green money is the brightest thing in it; the lobby is green marble
so Gus is; every level down gets older, richer and stranger. Check changes with hall.py, which rebuilds the vault from the exports."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from deco import *
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
def want(n): return ONLY is None or n in ONLY
def done(name, parts, dist=.6, rays=28, tile=(), **kw): o = join(parts, name); bake([o], dist, rays, tile=tile, **kw); export(name, [o], 'Env')
def both(f): return [p for s in (-1, 1) for p in f(s)]
def half(prof, s): return [(x, y) for x, y in prof if x*s <= 1e-6]      # s=1: the half that ends a module on its right
def flat(o, z=0): return xform(o, (0, 0, z), (-90, 0, 0))               # stand a -Y piece on its back, face up

# ---------------------------------------------------------------- hall wall, 8 m wide, 13 m tall
CORN = [(.12, 8.50), (.02, 8.50), (-.05, 8.57), (-.05, 8.68), (-.13, 8.76), (-.21, 8.80), (-.21, 8.92), (-.15, 8.96), (-.15, 9.06), (.40, 9.06)]
PIL = [(-.80, .14), (-.80, -.05), (-.66, -.05), (-.66, -.14), (-.54, -.14)] + [q for i in range(4) for q in ((-.54+i*.27, -.21), (-.54+i*.27+.055, -.26), (-.54+i*.27+.215, -.26), (-.54+i*.27+.27, -.21))] + [(.54, -.14), (.66, -.14), (.66, -.05), (.80, -.05), (.80, .14)]
AZ, TOP = 9.06, 13.0
def spandrel(hw, R, m, y=.03, az=AZ, top=TOP, N=28):
    V = []
    for k in range(N+1):
        a = math.pi*k/N; c, s = math.cos(a), math.sin(a); t = min(hw/abs(c) if abs(c) > 1e-6 else 99, (top-az)/s if s > 1e-6 else 99); V += [(R*c, y, az+R*s), (t*c, y, az+t*s)]
    V += [(hw, y, top), (-hw, y, top)]; F = [(2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(N)]
    r = next(k for k in range(N) if V[2*k+1][2] < top-1e-4 <= V[2*k+3][2]+1e-3); l = N-1-r; F += [(2*r+1, 2*N+2, 2*r+3), (2*l+1, 2*N+3, 2*l+3)]; return raw(V, F, m)
def pilaster(s, x=4):
    P = [post(half(PIL, s), 1.0, 8.1, 'Stone_Warm', (s*x, 0, 0)), raw([(s*x, -.21, 1), (s*x, .14, 1), (s*x, .14, 8.1), (s*x, -.21, 8.1)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'Stone_Warm')]
    blk = lambda w, d, z0, z1, m, c=.02: cb((w, d+.1, z1-z0), m, (s*(x-w/2), .1-(d+.1)/2, (z0+z1)/2), c=c, hide='+y', sharp='+x' if s > 0 else '-x')
    P += [blk(.86, .28, 0, .84, 'Marble_Black', .04), blk(.82, .24, .84, 1.02, 'Brass')]
    P += [blk(.66, .28, 7.98, 8.14, 'Brass'), blk(.74, .22, 8.14, 8.36, 'Marble_Black'), blk(.80, .31, 8.36, 8.56, 'Brass')]
    P += [post([(-.62, .1), (-.62, -.14), (0, -.14)] if s > 0 else [(0, -.14), (.62, -.14), (.62, .1)], 9.0, TOP, 'Stone_Warm', (s*x, 0, 0)), blk(.70, .24, 9.04, 9.40, 'Marble_Black'), blk(.74, .26, 9.40, 9.50, 'Brass')]
    P += [blk(w, d, z0, z1, 'Brass', .025) for w, d, z0, z1 in ((.10, .20, 9.5, 11.9), (.70, .26, 12.16, 12.34))] + [blk(.80, .36, 12.34, 12.8, 'Wood_Walnut', .04)]
    P.append(cb((.07, .12, 1.5), 'Brass', (s*(x-.30), -.13, 10.25), c=.02, hide='+y -z')); return P
def torch(x, z, k=1.0, y=.06):
    P = []
    for i, (w, h, d) in enumerate(((.66, .66, .10), (.46, .88, .17), (.24, 1.1, .24))): P.append(plate([(-w*.28*k, 0), (w*.28*k, 0), (w/2*k, h*.84*k), (0, h*k), (-w/2*k, h*.84*k)], d*k, ('Glow_Warm', 'Brass', 'Glow_Warm')[i], (x, y, z), c=.03*k))
    return P+[lathe('b', [(0, -.30*k), (.06*k, -.27*k), (.10*k, -.14*k), (.27*k, .0), (.29*k, .06*k), (.0, .06*k)], 'Brass', (x, y-.12*k, z), n=12)]
if want('WallBay'):
    reset(); R = 3.0; P = [field(6.6, 5.6, 'Iron_Cast', (0, .12, 1.0))] + caps(CORN, 8, 'Brass', .4); n, rows = 8, 7; bw, bh = 6.32/n, 5.46/rows
    for i in range(n):
        for j in range(rows):
            x, z = -3.16+bw*(i+.5), 1.08+bh*(j+.5); P += [panel(bw-.06, bh-.06, .07, 'Enamel_Plum', (x, .12, z), c=.035), stud(.085, 'Brass', (x+bw*.20, .05, z), n=6), panel(.20, .085, .012, 'Brass', (x-bw*.14, .05, z+.17), c=.006)]
    P += [mould([(.12, 0), (-.10, 0), (-.10, .62), (-.04, .74), (.02, .78), (.02, .98), (.12, .98)], 8, 'Marble_Black'), mould([(.02, .80), (-.06, .82), (-.06, .89), (.02, .91)], 8, 'Brass')]
    P += [mould([(.12, 6.56), (.0, 6.56), (-.06, 6.62), (-.06, 6.72), (.0, 6.78), (.06, 6.78)], 6.39, 'Brass'), field(6.6, 1.75, 'Marble_Black', (0, .06, 6.76), edge=.2), mould(CORN, 8, 'Brass')]
    P += [panel(2.2, .05, .02, 'Brass', (0, .06, 7.66+dz), c=.01) for dz in (-.14, 0, .14)] + [plate([(0, -.34), (.34, 0), (0, .34), (-.34, 0)], .06, 'Brass', (0, .06, 7.66), c=.03), plate([(0, -.2), (.2, 0), (0, .2), (-.2, 0)], .08, 'Enamel_CoralDark', (0, .06, 7.66), c=.03)]
    P.append(arc([(R-.14, .42), (R-.14, .06), (R-.08, 0), (R, 0), (R+.05, -.08), (R+.16, -.08), (R+.2, 0), (R+.2, .06)], 'Brass', 0, 180, 28, (0, 0, AZ))); P.append(spandrel(4, R+.18, 'Enamel_Plum'))
    for k in range(9): P.append(wedge(.95, R-.13, k*20, k*20+20, .10 if k % 2 else .16, 'Enamel_CoralDark' if k % 2 else 'Enamel_Plum', 3, (0, .42, AZ), c=.05))
    for k in range(1, 9): a = 90-k*20; P.append(cb((.08, .12, R-1.0), 'Brass', ((R+.8)/2*math.sin(math.radians(a)), .25, AZ+(R+.8)/2*math.cos(math.radians(a))), (0, a, 0), .02, '+y +z -z'))
    P += [arc([(.60, .2), (.60, .12), (.64, .08), (.92, .08), (.97, .13), (.97, .42)], 'Brass', 0, 180, 16, (0, 0, AZ)), wedge(.01, .60, 0, 180, .30, 'Glow_Amber', 10, (0, .42, AZ))]
    done('WallBay', P+both(pilaster)+torch(-1.8, 7.2)+torch(1.8, 7.2), .8, 24, tile=((8, 0, 0), (-8, 0, 0)))

if want('Header'):    # 4 m wide, over the lobby opening, y 6.5 up to 13: a theatre marquee that turns the opening into a proscenium
    reset(); P = [mould([(.66, 6.95), (.66, 6.47), (.10, 6.47), (.06, 6.50), (-.16, 6.50)], 4, 'Stone_Warm'), mould([(-.16, 6.50), (-.20, 6.49), (-.24, 6.54), (-.24, 6.66), (-.14, 6.72)], 4, 'Brass'), mould([(-.14, 6.72), (-.10, 6.74), (-.10, 7.34), (-.14, 7.36)], 4, 'Marble_Black'), mould([(-.14, 7.36), (-.24, 7.42), (-.24, 7.54), (-.18, 7.60), (.03, 7.60)], 4, 'Brass'), field(4, .92, 'Enamel_CoralDark', (0, .03, 7.6), edge=.18), mould(CORN, 4, 'Brass')]
    P += [stud(.075, 'Glow_Warm', (-1.75+i*.5, -.10, 7.04), n=8, h=1) for i in range(8)] + [plate([(-.12, 0), (.12, 0), (.20, .42), (0, .56), (-.20, .42)], .05, 'Brass', (x, .03, 7.78), c=.02) for x in (-1.5, -.5, .5, 1.5)]
    P += [field(4, TOP-AZ, 'Enamel_Plum', (0, .03, AZ), edge=.3)]
    for x, w, h in ((-1.28, .9, 2.6), (0, 1.22, 3.3), (1.28, .9, 2.6)):
        o = [(-w/2, 0), (w/2, 0), (w/2, h-.3), (w*.28, h-.3), (w*.28, h), (-w*.28, h), (-w*.28, h-.3), (-w/2, h-.3)]; P += [plate(o, .05, 'Brass', (x, .03, AZ+.12), c=.02), plate([(a*.86, .08+b*.95) for a, b in o], .075, 'Enamel_CoralDark' if x == 0 else 'Marble_Black', (x, .03, AZ+.12), c=.03)]
    done('Header', P, .8, 24, tile=((4, 0, 0), (-4, 0, 0)))

# ---------------------------------------------------------------- ceilings
if want('Ceiling'):   # 4x4 m. Built only from lines parallel to one diagonal, so the alternating 90 degree turns join up into 8 m diamonds springing from the pilasters
    reset(); P = []
    def lines(prof, m):   # prof: (distance from the diagonal, height)
        for sg in (1, -1):
            V = []
            for s, z in prof: V += [Vector((2, 2-s, z)), Vector((-2+s, -2, z))] if sg > 0 else [Vector((2-s, 2, z)), Vector((-2, -2+s, z))]
            F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]; P.append(raw(V, F if sg < 0 else [f[::-1] for f in F], m, 30))
    lines([(0, -.10), (.26, -.10), (.32, -.04), (.32, .02)], 'Wood_Walnut'); lines([(.32, .02), (.44, .02), (.47, .06), (.47, .12)], 'Brass'); lines([(.47, .12), (.95, .12), (.95, .30)], 'Wood_Walnut'); lines([(.95, .30), (2.55, .30), (2.55, .36)], 'Ink')
    lines([(2.55, .36), (2.62, .28), (2.72, .28), (2.75, .34), (2.75, .46)], 'Brass'); lines([(2.75, .46), (3.35, .46)], 'Enamel_CoralDark'); lines([(3.35, .46), (3.40, .30), (3.52, .24), (3.60, .26)], 'Brass'); lines([(3.60, .26), (3.998, .18)], 'Glow_Warm')
    for s in (-1, 1): P.append(plate([(0, 0), (.42, 0), (.30, .30), (0, .42)], .10, 'Brass', (-2*s, -2*s, -.10), (-90, 0, 0) if s > 0 else (-90, 0, 180), .04))
    done('Ceiling', P, .5, 20, tile=((4, 0, 0, 90), (-4, 0, 0, 90), (0, 4, 0, 90), (0, -4, 0, 90)))
def square(prof, m, n=1):   # (half width, height) from the edge of a 4 m tile inwards, as concentric squares seen from below
    V = []; F = []
    for h, z in prof: V += [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]
    for i in range(len(prof)-1): F += [(4*i+k, 4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4) for k in range(4)]
    return raw(V, F, m, 30)
if want('LobbyCeil'):
    reset(); P = [square([(2, 0), (1.78, 0), (1.74, .04)], 'Stone_Warm'), square([(1.74, .04), (1.70, .02), (1.62, .02), (1.60, .06), (1.60, .20)], 'Brass'), square([(1.60, .20), (1.30, .20), (1.30, .34), (.9, .34), (.5, .34), (0, .34)], 'Ink')]
    down = lambda o, z: xform(o, (0, 0, z), (90, 0, 0)); e = lambda r, n=16, p=.5: [(r*math.cos(2*math.pi*(i+p)/n), r*math.sin(2*math.pi*(i+p)/n)) for i in range(n)]
    P += [down(plate(e(.94, 8), .09, 'Marble_Black', c=.05), .34), down(plate(e(.80, 8), .14, 'Brass', c=.05), .34), down(plate(e(.62, 8), .22, 'Glow_Warm', c=.12), .34), down(plate(e(.20, 8), .26, 'Brass', c=.05), .34)] + [xform(plate([(.16, -.022), (.70, -.04), (.70, .04), (.16, .022)], .245, 'Brass', c=.01), (0, 0, .34), (90, 0, 22.5+45*k)) for k in range(8)]
    P += [xform(plate([(.86, -.05), (1.22, -.10), (1.42, 0), (1.22, .10), (.86, .05)], .07, 'Brass', c=.02), (0, 0, .34), (90, 0, 45*k)) for k in range(8)] + [plate([(0, 0), (.30, 0), (.22, .22), (0, .30)], .03, 'Brass', loc, (90, 0, r), .015) for loc, r in (((-2, 2, 0), 0), ((-2, -2, 0), 90), ((2, -2, 0), 180), ((2, 2, 0), 270))]
    done('LobbyCeil', P, .5, 20, tile=((4, 0, 0), (-4, 0, 0), (0, 4, 0), (0, -4, 0)))

# ---------------------------------------------------------------- lobby
if want('LobbyWall'):  # 4 m wide, 6.5 m tall
    reset(); P = [mould([(.1, 0), (-.12, 0), (-.12, .20), (-.08, .24), (0, .24)], 4, 'Marble_Black'), field(4, .92, 'WoodDark', (0, 0, .24), edge=.12), mould([(0, 1.10), (-.10, 1.12), (-.13, 1.17), (-.13, 1.24), (-.08, 1.28), (.03, 1.28)], 4, 'Brass')]
    P += [plate(cut(.80, .70, .10), .07, 'Wood_Walnut', (x, 0, .68), c=.045) for x in (-1.0, 0, 1.0)] + [plate([(0, -.11), (.11, 0), (0, .11), (-.11, 0)], .09, 'Brass', (x, 0, .68), c=.03) for x in (-1.0, 0, 1.0)]
    P += [field(4, 3.85, 'Brass', (0, .03, 1.26))] + [plate(rect(w-.03, h-.03), .03, 'Marble_Green', (x, .03, z), c=.008, side=False) for x, w, z, h in ((-.86, 1.72, 2.18, 1.74), (.86, 1.72, 2.18, 1.74), (-.86, 1.72, 4.04, 1.92), (.86, 1.72, 4.04, 1.92))]
    P += [mould([(.03, 5.02), (-.05, 5.04), (-.07, 5.08), (-.07, 5.13), (0, 5.16)], 4, 'Brass'), mould([(0, 5.16), (0, 5.62)], 4, 'Marble_Black'), mould([(0, 5.62), (-.10, 5.66), (-.16, 5.74), (-.16, 5.84), (-.10, 5.88)], 4, 'Brass'), mould([(-.10, 5.88), (-.10, 6.04), (-.24, 6.20), (-.24, 6.50)], 4, 'Wood_Walnut')]
    for i in range(8):   # chevron frieze
        x = -1.75+i*.5; P.append(plate([(x-.25, 0), (x-.13, 0), (x, .19), (x+.13, 0), (x+.25, 0), (x+.04, .33), (x-.04, .33)], .03, 'Brass', (0, 0, 5.22), c=.012))
    for s in (-1, 1):
        h = lambda w, d, z0, z1, m, c=.015: cb((w, d+.06, z1-z0), m, (s*(2-w/2), .06-(d+.06)/2, (z0+z1)/2), c=c, hide='+y', sharp='+x' if s > 0 else '-x'); P += [h(.30, .13, .0, 1.12, 'Marble_Black', .03), h(.25, .07, 1.28, 4.62, 'Marble_Cream'), h(.10, .11, 1.28, 4.62, 'Marble_Cream'), h(.28, .10, 1.26, 1.50, 'Brass'), h(.28, .11, 4.62, 4.72, 'Brass'), h(.25, .07, 4.72, 4.9, 'Marble_Black'), h(.32, .13, 4.9, 5.04, 'Brass')]
    P += caps([(0, 5.62), (-.10, 5.66), (-.16, 5.74), (-.16, 5.84), (-.10, 5.88), (-.10, 6.04), (-.24, 6.20), (-.24, 6.50)], 4, 'Wood_Walnut') + caps([(0, 1.10), (-.10, 1.12), (-.13, 1.17), (-.13, 1.24), (-.08, 1.28)], 4, 'Brass')
    done('LobbyWall', P, .6, 28, tile=((4, 0, 0), (-4, 0, 0)), ground=0)
if want('Rail'):      # 2 m railing
    reset(); P = []
    def bar(a, b, r, m, n=8): P.append(tube('t', [a, b], r, m, n))
    for s in (-1, 1): P += [cb((.13, .15, .14), 'Marble_Black', (s*.935, 0, .07), c=.02, hide='-z '+('+x' if s > 0 else '-x')), cyl('p', .028, .86, 'Brass', (s*.92, 0, .55), bv=0, n=10), sphere('k', .05, 'Brass', (s*.92, 0, .93), u=10, v=6)]
    P.append(mould([(.0, .95), (-.045, .97), (-.055, 1.0), (-.045, 1.03), (0, 1.045), (.045, 1.03), (.055, 1.0), (.045, .97), (0, .95)], 2, 'Wood_Gloss', ang=180)); bar((-.94, 0, .88), (.94, 0, .88), .016, 'Brass', 6); bar((-.94, 0, .16), (.94, 0, .16), .016, 'Brass', 6)
    for k in range(7): a = math.radians(15+k*25); bar((.17*math.cos(a), 0, .16+.17*math.sin(a)), (.66*math.cos(a), 0, .16+.66*math.sin(a)), .011, 'Brass', 6)
    for r in (.17, .42, .66): P.append(tube('t', [(r*math.cos(math.pi*i/12), 0, .16+r*math.sin(math.pi*i/12)) for i in range(13)], .014, 'Brass', 6))
    P += [tube('t', [(s*.78, 0, .16), (s*.78, 0, .88)], .011, 'Brass', 6) for s in (-1, 1)]
    done('Rail', P, .25, 24, tile=((2, 0, 0), (-2, 0, 0)))
if want('Stair'):     # descends 4 m over 7 m along +X in the game, 2.5 m wide, origin at the top corner against the wall
    reset(); P = []; n = 20; run = 7/n; W = 2.46
    def across(pts, m, y0=0, y1=-W, ang=30):   # (x, z) polyline swept across the width
        V = [(x, y, z) for x, z in pts for y in (y0, y1)]; P.append(raw(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(pts)-1)], m, ang))
    for i in range(n):
        x, z = i*run, -.2*(i+1)+.12; across([(x, z+.2), (x, z)], 'Enamel_CoralDark', -.3, -W+.3); across([(x, z+.2), (x, z)], 'Marble_Black', 0, -.3); across([(x, z+.2), (x, z)], 'Marble_Black', -W+.3, -W)
        across([(x, z), (x+run-.05, z)], 'Velvet_Red', -.36, -W+.36); across([(x, z), (x+run-.05, z)], 'Marble_Cream', 0, -.36); across([(x, z), (x+run-.05, z)], 'Marble_Cream', -W+.36, -W); across([(x+run-.06, z+.004), (x+run-.05, z+.012), (x+run+.02, z+.012), (x+run+.03, z-.005), (x+run+.02, z-.03), (x+run, z-.03)], 'Brass', ang=60)
        P += [cyl('rd', .012, W-.74, 'Brass', (x+.02, -W/2, z+.02), (90, 0, 0), 0, n=5)]
    S = [(0, .12)]; [S.extend([((i)*run, -.2*(i+1)+.12), ((i+1)*run, -.2*(i+1)+.12)]) for i in range(n)]; top = [(0, .10), (7, -3.9)]
    def skirt(y, face, m, dz0, dz1, sg=1):   # sloping stringer plate
        V = [(0, y, dz0), (7.0, y, -4+dz0), (7.0, y, -4+dz1), (0, y, dz1)]; P.append(raw(V, [(0, 1, 2, 3)], m))
    P.append(raw([(0, -W, .16), (0, -W, -4), (7.1, -W, -4), (7.1, -W, -3.84)], [(0, 1, 2, 3)], 'Marble_Black'))
    P.append(raw([(0, 0, .12), (0, 0, -4), (0, -W, -4), (0, -W, .16)], [(0, 1, 2, 3)], 'Marble_Black'))      # the high end, which you can walk behind
    P += [cb((.04, W-.5, .05), 'Brass', (-.01, -W/2, z), c=.01, hide='+x') for z in (-.5, -3.6)]
    for dz, d, w, m in ((.10, .07, .16, 'Brass'), (-.45, .04, .05, 'Brass')): P.append(cb((math.hypot(7.1, 4), d, w), m, (3.55, -W-d/2+.02, -2.0+dz), (0, math.degrees(math.atan2(4, 7.0)), 0), .015, '+y'))
    P.append(cb((.05, W, .4), 'Marble_Black', (7.06, -W/2, -3.9), c=0, hide='-x -z'))
    yr = -W+.03; P.append(tube('h', [(0, yr, 1.02), (7, yr, -2.98), (7.16, yr, -3.02)], .045, 'Wood_Gloss', 8)); P += [cyl('b', .018, .9, 'Brass', (7*(k+.5)/15, yr, -4*(k+.5)/15+.55), bv=0, n=6) for k in range(15)]
    for x, z in ((.0, 0), (7.1, -4)): P += [cb((.20, .20, 1.16), 'Marble_Black', (x, yr, z+.58), c=.025, hide='-z'), cb((.25, .25, .08), 'Brass', (x, yr, z+1.18), c=.02), sphere('nk', .11, 'Gold', (x, yr, z+1.31), u=12, v=8)]
    o = join(P, 'Stair'); o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals(); done('Stair', [o], .4, 24)

# ---------------------------------------------------------------- the five levels. Risers are 2 m wide, 4 m high step walls; the coping laps the floor above
def coping(m='Brass', w=2): return [mould([(0, 3.74), (-.05, 3.76), (-.07, 3.82)], w, 'BrassDark'), mould([(-.07, 3.82), (-.12, 3.86), (-.12, 3.97), (-.09, 4.012), (.16, 4.012), (.16, 3.99)], w, m)]
PT = ((2, 0, 0), (-2, 0, 0))
def oct_(r, n=16): return [(r*math.cos(2*math.pi*(i+.5)/n), r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
if want('Riser0'):   # PETTY CASH: walnut panelling and giant copper pennies
    reset(); P = [field(2, 3.5, 'WoodDark', (0, .05, .3), edge=.2), mould([(.05, 0), (-.08, 0), (-.08, .24), (-.04, .30), (.05, .32)], 2, 'Marble_Black'), plate(cut(1.72, 3.18, .22), .06, 'Wood_Walnut', (0, .05, 2.02), c=.05)]
    P += [disc(.66, .10, 'Copper', (0, 0, 2.28), n=28, c=.03), arc([(.50, -.10), (.52, -.13), (.60, -.13), (.63, -.10)], 'Copper', 0, 360, 28, (0, 0, 2.28)), arc([(.18, -.09), (.20, -.145), (.31, -.145), (.33, -.09)], 'Brass', 48, 312, 14, (0, 0, 2.28)), cb((.09, .06, .78), 'Brass', (0, -.115, 2.28), c=.02, hide='+y')]
    P += [mould([(.0, .95), (-.04, .97), (-.04, 1.03), (.0, 1.05)], 1.5, 'Brass')] + [stud(.05, 'Brass', (x, -.0, z), n=6) for x in (-.74, .74) for z in (.62, 3.42)]
    done('Riser0', P+coping(), .4, 28, tile=PT)
if want('Riser1'):   # SAVINGS: dusty pink safes with a snout for a dial
    reset(); P = [field(2, 3.9, 'Marble_Black', (0, .10, 0), edge=.2)]; Z = 2.62; M = 'Lobby_Trim'
    P += [plate(cut(1.90, 2.12, .20, 0, Z), .14, 'Brass', (0, .10, 0), c=.05), plate(cut(1.66, 1.88, .16, 0, Z), .19, M, (0, .10, 0), c=.05)]
    P += [disc(.46, .05, 'Brass', (0, -.08, Z-.06), n=18, c=.025, side=False), plate([(.36*math.cos(2*math.pi*(i+.5)/14), .29*math.sin(2*math.pi*(i+.5)/14)) for i in range(14)], .13, 'Skin_Pink', (0, -.10, Z-.06), c=.06)]
    P += [xform(stud(.065, 'Ink', n=6, h=.2), (s*.13, -.232, Z-.06), (0, 0, 0), (.8, 1, 1.4)) for s in (-1, 1)] + [stud(.062, 'Ink', (s*.34, -.085, Z+.50), n=7) for s in (-1, 1)]
    P += [plate([(s*.46, .54), (s*.70, .46), (s*.66, .80)], .05, 'Skin_Pink', (0, -.085, Z), c=.02, side=False) for s in (-1, 1)] + [cb((.09, .10, .34), 'Brass', (-.86, -.06, Z+dz), c=.02, hide='+y') for dz in (-.6, .6)]
    for j, (z, n) in enumerate(((.10, 2), (.80, 3))):
        for i in range(n): w = 1.94/n; x = -.97+w*(i+.5); P += [panel(w-.05, .62, .08, M, (x, .10, z+.33), c=.04), cb((.20, .05, .05), 'Brass', (x, 0, z+.28), c=.015, hide='+y'), panel(.15, .08, .015, 'Brass', (x, .02, z+.46), c=.006)]
    done('Riser1', P+coping(), .35, 28, tile=PT)
if want('Riser2'):   # BONDS: riveted red-lead plate, hung with chain you could moor a ship to
    reset(); P = [mould([(.06, 0), (-.10, 0), (-.10, .40), (-.02, .48), (.06, .48)], 2, 'Marble_Black')]
    P += [plate(rect(.97, 1.60, 0, z), .05, 'Enamel_CoralDark', (x, .06, 0), c=.025, side=False) for x in (-.5, .5) for z in (1.30, 2.92)] + [post([(-.17, .06), (-.17, -.05), (-.13, -.09), (0, -.09)] if s > 0 else [(0, -.09), (.13, -.09), (.17, -.05), (.17, .06)], .44, 3.76, 'Wood_Gloss', (s, 0, 0)) for s in (-1, 1)]
    P += [stud(.05, 'Brass', (x, .015, z), n=6) for x in (-.70, -.10, .10, .70) for z in (.62, 1.98, 2.24, 3.6)] + [stud(.10, 'Brass', (s*.9, -.085, 3.12), n=8) for s in (-1, 1)]
    L = 9; pts = [Vector((-1+2*i/L, -.15, 3.10-1.0*math.sin(math.pi*i/L))) for i in range(L+1)]
    for i in range(L):
        a, b = pts[i], pts[i+1]; d = b-a; o = lathe_ring('ln', 1, .34, 'Brass', (0, 0, 0), (0, 0, 0), 8, 3, (1, 1, 1)); o.data.transform(Matrix.Diagonal((d.length*.60, .11, .11, 1)))
        if i % 2 == 0: o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
        o.data.transform(Matrix.Translation((a+b)/2) @ Matrix.Rotation(-math.atan2(d.z, d.x), 4, 'Y')); P.append(o)
    done('Riser2', P+coping('Copper'), .35, 28, tile=PT)
if want('Riser3'):   # OFFSHORE: the sun going down behind a deco sea
    reset(); P = [field(2, 3.8, 'Enamel_TealDark', (0, .08, 0), edge=.2)]
    for k in range(7): a0 = 180*k/7; P.append(clip(wedge(.64, 1.42, a0+5, a0+21, .03, 'Brass', 2, (0, .08, 2.2), c=.012), 'x1', 'x-1'))
    P.append(wedge(.01, .56, 0, 180, .07, 'Gold', 10, (0, .08, 2.2), c=.03))
    C = [(-1, 0), (-.72, .04), (-.46, .18), (-.26, .38), (-.02, .54), (.24, .56), (.42, .44), (.46, .28), (.36, .20), (.30, .30), (.18, .36), (.10, .26), (.16, .10), (.36, .01), (.66, -.02)]
    def wave(z, dx, d, m, crest):   # a 2 m swell with a curling crest, running across the seams
        hi = [(x+dx+2*k, y) for k in (-1, 0, 1) for x, y in C if -1.35 < x+dx+2*k < 1.35]; P.append(clip(plate([(hi[-1][0], -z), *reversed(hi), (hi[0][0], -z)], d, m, (0, .08, z), c=.022, side=False), 'x1', 'x-1'))
        for k in (-1, 0, 1):
            T = [(x+dx+2*k, y) for x, y in C[1:11]]
            if T[0][0] < 1 and T[-1][0]+.5 > -1: n = len(T); o = raw([(x, .08-d-.012, z+y) for x, y in T]+[(x+(.0 if i < 6 else -.05), .08-d-.012, z+y-(.085 if i < 6 else -.03)) for i, (x, y) in enumerate(T)], [(n+i, n+i+1, i+1, i) for i in range(n-1)], crest); P.append(clip(o, 'x1', 'x-1'))
    wave(1.92, 0, .07, 'Enamel_TealDark', 'Marble_Cream'); wave(1.34, 1.0, .12, 'Enamel_Teal', 'Marble_Cream'); wave(.70, .0, .17, 'Marble_Green', 'Gold')
    P = [o for o in P if len(o.data.polygons)]; done('Riser3', P+coping('Gold'), .35, 28, tile=PT)
if want('Riser4'):   # THE FOUNDATION: gold-brick temple wall, and whoever built it had ears
    reset(); P = [field(2, 3.9, 'Marble_Black', (0, .12, 0), edge=.2)]; r = random.Random(8); H = 3.72/8
    for j in range(8):
        n = 3; off = (j % 2)*.5; D = [.10+r.uniform(0, .035) for _ in range(n)]; G = ['Enamel_Mustard' for _ in range(n)]
        for i in range(-1, n+1):
            x0, x1 = -1+(i+off)*2/n, -1+(i+1+off)*2/n
            if x1 > -.999 and x0 < .999: P.append(clip(panel(x1-x0-.03, H-.03, D[i % n], G[i % n], ((x0+x1)/2, .12, H*(j+.5)), c=.03), 'x1', 'x-1'))
    h = [(-.44, -.10), (-.26, -.46), (0, -.60), (.26, -.46), (.44, -.10), (.56, .14), (.46, .30), (.50, .66), (.26, .50), (0, .54), (-.26, .50), (-.50, .66), (-.46, .30), (-.56, .14)]; Z = 2.30
    P += [plate([(x*1.16, z*1.14) for x, z in h], .16, 'Marble_Black', (0, .10, Z), c=.04), plate(h, .22, 'Bronze', (0, .10, Z), c=.05)]
    P += [plate([(s*x, z) for x, z in ((.04, .02), (.20, -.16), (.40, -.10), (.50, .12), (.30, .24), (.10, .20))], .25, 'Marble_Black', (0, .10, Z), c=.03) for s in (-1, 1)] + [plate([(s*x, z) for x, z in ((.13, .0), (.24, -.05), (.36, .04), (.28, .13), (.15, .12))], .27, 'Gem_Green', (0, .10, Z), c=.02) for s in (-1, 1)]
    P += [plate([(-.10, -.26), (0, -.38), (.10, -.26), (0, -.20)], .28, 'Marble_Black', (0, .10, Z), c=.03), plate([(-.07, .22), (.07, .22), (.04, .46), (-.04, .46)], .25, 'Gold', (0, .10, Z), c=.02)]
    done('Riser4', P+coping('Gold'), .35, 28, tile=PT)

# ---------------------------------------------------------------- floors, 2 m tiles, top at z = 0
T4 = tuple((x, y, 0) for x, y in ((2, 0), (-2, 0), (0, 2), (0, -2)))
def tile(x, y, w, h, m, up=0, c=.012): return flat(plate(rect(w, h, x, y), .03, m, c=c, side=False), up-.03)
def inlay(o, m, up=.004, c=.004): return flat(plate(o, .02, m, c=c, side=False), up-.02)
def floor(nm, P): done(nm, P, .25, 16, floor=.7)
if want('Floor0'):    # oak parquet
    reset(); P = []
    for i in range(2):
        for j in range(2):
            for k in range(3):
                w = 1/3; m = 'Wood_Oak' if (i+j+k) % 3 else 'Wood_Walnut'; a = (-1+i+w*(k+.5), -.5+j, w, 1); b = (-.5+i, -1+j+w*(k+.5), 1, w); P.append(tile(*(a if (i+j) % 2 else b), 'Wood_Walnut' if k == 1 else 'WoodDark', c=.010))
    floor('Floor0', P)
if want('Floor1'):    # dusty pink stone with brass diamonds
    reset(); P = [tile(x, y, 1, 1, 'Stone_Dark', c=.014) for x in (-.5, .5) for y in (-.5, .5)] + [inlay([(.15*a, .15*b) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))], 'Brass', .006)]
    floor('Floor1', P)
if want('Floor2'):    # black plates, copper seams and rivets
    reset(); P = [tile(0, 0, 2, 2, 'Copper', -.004, .004)] + [inlay(cut(.94, .94, .10, x, y), 'Marble_Black', .006, .012) for x in (-.5, .5) for y in (-.5, .5)]
    for x in (-.5, .5):
        for y in (-.5, .5): P += [xform(stud(.035, 'Copper', n=5, h=.5, rings=0), (x+.34*a, y+.34*b, .005), (-90, 0, 0)) for a in (-1, 1) for b in (-1, 1)]
    floor('Floor2', P)
if want('Floor3'):    # fish-scale mosaic
    reset(); P = []; R = .5; N = 6
    def clipbox(o):
        bm = bmesh.new(); bm.from_mesh(o.data)
        for co, no in (((1, 0, 0), (1, 0, 0)), ((-1, 0, 0), (-1, 0, 0)), ((0, 1, 0), (0, 1, 0)), ((0, -1, 0), (0, -1, 0))): bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), dist=1e-5, plane_co=co, plane_no=no, clear_outer=True)
        bm.to_mesh(o.data); bm.free(); return o
    for j in range(-1, 5):
        for i in range(-1, 3):
            cx, cy = -.5+i+(.5 if j % 2 else 0), -1+j*.5
            if cx-R > .999 or cx+R < -.999: continue
            A = [(cx+R*math.cos(math.pi*k/N), cy+R*math.sin(math.pi*k/N)) for k in range(N+1)]; B = [(cx-R+R*math.sin(math.pi/2*k/3)*1-0, cy-R*(1-math.cos(math.pi/2*k/3))) for k in range(1, 4)]; C = [(2*cx-x, y) for x, y in reversed(B[:-1])]
            o = flat(raw([(x, 0, y) for x, y in A+B+C], [tuple(range(len(A+B+C)))], 'Enamel_TealDark' if j % 2 else 'Marble_Green')); r = flat(raw([(cx+(x-cx)*k, -.002, cy+(y-cy)*k) for k in (.99, .90) for x, y in A], [(i_, i_+1, N+2+i_, N+1+i_) for i_ in range(N)], 'Brass')); P += [clipbox(o), clipbox(r)]
    P = [o for o in P if len(o.data.polygons)]
    for o in P:
        if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
        o.data.update()
    floor('Floor3', P)
if want('Floor4'):    # black marble, gold paw prints
    reset(); P = [tile(0, 0, 2, 2, 'Gold', -.004, .004), inlay(cut(1.90, 1.90, .42), 'Marble_Black', .004, .012)] + [inlay([(sx*a, sy*b) for a, b in ((.97, .66), (.97, .97), (.66, .97))], 'Marble_Black', .004, .01) for sx in (-1, 1) for sy in (-1, 1)]
    P += [inlay([(x*.30, -.14+y*.24) for x, y in oct_(1, 10)], 'Gold', .008)] + [inlay([(cx+x*.085, cy+y*.13) for x, y in oct_(1, 6)], 'Gold', .008) for cx, cy in ((-.34, .10), (-.13, .30), (.13, .30), (.34, .10))]
    floor('Floor4', P)
if want('FloorLobby'):   # black marble octagons ruled in brass, with brass keystones
    reset(); k = .20; A = 1.975; P = [tile(0, 0, 2, 2, 'Brass', -.004, .004), inlay(cut(A, A, k*2), 'Marble_Black', .002, .004)] + [inlay([(sx*a, sy*b) for a, b in ((1, 1-k*2+.04), (1, 1), (1-k*2+.04, 1))], 'Brass', .002, .004) for sx in (-1, 1) for sy in (-1, 1)]
    o, i = cut(1.70, 1.70, .40), cut(1.66, 1.66, .39); P.append(flat(raw([(x, 0, y) for x, y in o+i], [(j, (j+1) % 8, 8+(j+1) % 8, 8+j) for j in range(8)], 'Brass'), .0035))
    floor('FloorLobby', P)
