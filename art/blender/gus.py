"""Gus, the shredder with feelings: a boiler-bodied gentleman in a stovepipe hat, bow tie and good shoes.
blender -b -P gus.py builds Props/Shredder.fbx and the gus_* portraits. VIEW=... renders previews instead."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raccoon as R; from raccoon import *

CHEEK = 0.
MC = A3((0, 1.46)); N = 144; EX, EZ, EY = .60, 3.10, -.80      # mouth centre; eye centres
def rr2(hw, hh, r, cz=1.46, r2=None):
    def f(x, z): a = np.where(z > cz, r, r if r2 is None else r2); dx = np.abs(x)-hw+a; dz = np.abs(z-cz)-hh+a; return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0))+np.minimum(np.maximum(dx, dz), 0)-a
    return f
def waist(x, z): return x/(1-.05*np.clip((z-.3)/2.4, 0, 1)**2)
BODY = lambda x, z: rr2(2.05, 1.22, .62, 1.52, .24)(waist(x, z), z)
MOUTH = rr2(1.375, .58, .25)
p0 = rrect(2.75, 1.16, .25, 60, 0, 1.46); seglen = np.cumsum([0]+[math.dist(a, b) for a, b in zip(p0, p0[1:]+p0[:1])]); idx = np.interp(np.linspace(0, seglen[-1], N, endpoint=False), seglen, range(len(p0)+1)); pp = A3(p0+p0[:1]); PM = np.array([pp[int(i)]*(1-i%1)+pp[min(int(i)+1, len(pp)-1)]*(i%1) for i in idx]); DIR = PM-MC; DIR /= nrm(DIR)[:, None]
def ring(f, inset=0., c=MC):
    """Where rays from the mouth centre meet an outline shrunk by inset."""
    lo, hi = np.zeros(N), np.full(N, 4.)
    for _ in range(30): m = (lo+hi)/2; q = c+DIR*m[:, None]; i = f(q[:, 0], q[:, 1]) < -inset; lo = np.where(i, m, lo); hi = np.where(i, hi, m)
    return c+DIR*lo[:, None]
def face(x, z): return -.775+.055*(np.abs(x)/2.05)**2.5+.03*(np.abs(z-1.5)/1.2)**3      # crowned front panel
def row(P, y): y = y(P[:, 0], P[:, 1]) if callable(y) else np.full(len(P), y); return [(a, b, c) for (a, c), b in zip(P.tolist(), y.tolist())]
def rows_mat(o, m, rows):
    """Re-colour whole rings of a loft made by add_mesh(closed)."""
    o.data.materials.append(mat(m)); k = len(o.data.materials)-1
    for r in rows:
        for i in range(r*N, r*N+N): o.data.polygons[i].material_index = k
def at(x, z, dy=0.): return (x, float(face(x, z))+dy, z)
def L(lx, ly, lz, s=1): return (s*EX+lx, EY+ly, EZ+lz)
def fwd(o, loc, rx=0, rz=0): return put(o, Matrix.Translation(loc) @ Euler((math.radians(90+rx), 0, math.radians(rz))).to_matrix().to_4x4())      # +Z -> facing out of the front
def bolts(pts, r=.032, m='Brass', n=8): return [fwd(lathe('bolt', [(r, 0), (r*.92, r*.42), (r*.5, r*.72), (0, r*.8)], m, n=n), p) for p in pts]

def shell():
    ow = lambda i, y: row(ring(BODY, i), y); e = .17; P = []
    th = [(rr2(1.10, .52, .16), 0, .64), (rr2(1.10, .52, .16), 0, .00), (rr2(1.16, .53, .18), 0, -.12), (rr2(1.33, .57, .24), 0, -.62), (MOUTH, 0, -.74)]
    rw = [row(ring(f, i), y) for f, i, y in th]+[row(ring(MOUTH, -.06), face)]
    a, b = ring(MOUTH, -.06), ring(BODY, e); rw += [row(a+(b-a)*t, face) for t in (.25, .5, .75, 1)]; fb = face(b[:, 0], b[:, 1])
    for ph in (22, 45, 68, 90): q = ring(BODY, e*(1-math.sin(math.radians(ph)))); rw.append([(x, float(f)+e*(1-math.cos(math.radians(ph))), z) for (x, z), f in zip(q, fb)])
    K = len(rw); rw += [ow(0, -.46), ow(.030, -.45), ow(.030, -.42), ow(-.004, -.41), ow(-.014, -.1), ow(-.014, .25), ow(-.004, .54), ow(.030, .55), ow(.030, .58), ow(0, .59), ow(.05, .70), ow(.16, .74)]
    o = add_mesh('shell', rw, 'Enamel_Coral', caps=(0, -1), angle=50); rows_mat(o, 'Enamel_Plum', range(1, 4)); rows_mat(o, 'Iron', [0]); rows_mat(o, 'Enamel_Cream', range(K+3, K+6)); o.data.polygons[-2].material_index = 2
    for v in o.data.vertices:      # a lifetime of knocks
        for c, r, d in (((1.45, -.76, .56), .26, .030), ((2.04, .05, 2.05), .28, .045)): q = (v.co-Vector(c)).length/r; v.co += (Vector((0, .1, 1.5))-Vector(c)).normalized()*d*math.exp(-q*q*2)
    P.append(o)
    for y, w in ((-.30, .10), (.42, .10)):      # brass boiler straps
        P.append(add_mesh('strap', [ow(.01, y), ow(-.032, y+.006), ow(-.032, y+w-.006), ow(.01, y+w)], 'Brass', angle=50)); q = ring(BODY, -.034)
        P += [put(lathe('bolt', [(.030, 0), (.026, .013), (.013, .022), (0, .024)], 'BrassDark', n=7), frame((x, y+w/2, z), (x*.7 if z < 2.2 else x*.3, 0, 0 if z < 2.2 else 1))) for k, (x, z) in enumerate(q) if z > .5 and k % 6 == 0]
    return P

def lip():
    """Brass upper lip with marquee bulbs; its ends are the jaw's hinge knuckles."""
    z0, hx, r = 1.02, 1.475, .118; top = 1.46+.68; c = .34; pts = [(-hx, z0), (-hx, 1.35), (-hx, top-c)]+[(-hx+c-c*math.cos(a), top-c+c*math.sin(a)) for a in np.radians((22, 45, 68))]+[(-hx+c, top)]; pts += [(x, top) for x in np.linspace(-.8, .8, 7)]; pts += [(-x, z) for x, z in pts[:7][::-1]]
    P = [tube('lip', [(x, float(face(x, z))-.035, z) for x, z in pts], r, 'Enamel_Mustard', 16, smooth_pts=2), tube('gum', [(x*.935, float(face(x, z))-.01, 1.46+(z-1.46)*.865) for x, z in pts], .045, 'Enamel_CoralDark', 8, smooth_pts=2)]
    q = A3(pts); s = np.r_[0, np.cumsum(nrm(np.diff(q, axis=0)))]; n = 23; B = []
    for t in np.linspace(.20, s[-1]-.20, n):
        x, z = np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1]); y = float(face(x, z))-.035-r; P.append(fwd(lathe('sock', [(.054, -.012), (.052, .012), (.036, .008)], 'BrassDark', n=14), (x, y, z))); B.append(fwd(lathe('bulb', [(.037, .0), (.040, .020), (.027, .046), (0, .057)], 'Glow_Warm', n=14), (x, y, z)))
    for sx in (-1, 1): P += [xform(lathe('kn', [(0, .135), (.06, .135), (.07, .125), (.135, .125), (.155, .105), (.155, -.105), (.135, -.125), (0, -.125)], 'Brass', n=28), (sx*1.50, -.85, .985), (0, sx*90, 0)), xform(lathe('kb', [(.062, .13), (.062, .160), (.045, .172), (0, .172)], 'Steel', n=6, angle=30), (sx*1.50, -.85, .985), (0, sx*90, 0))]
    return P, B

def jaw(lick=True):
    """Bulldog underbite: lip, chunky teeth (one gold) and a hungry tongue. Slides or swings as one piece."""
    S = np.linspace(-1, 1, 25); P = []; W = 1.40
    def path(u, o=0.): return u*(W+o*.3), -.955+.17*abs(u)**2.6-o, .10*abs(u)**2.2
    sec = [(-.06, .74), (-.015, .700), (.06, .690), (.118, .715), (.138, .77), (.135, .86), (.110, .925), (.03, .945), (-.06, .93)]
    P.append(add_mesh('chin', [[(path(u, d)[0], path(u, d)[1], z+path(u)[2]-(.035*(1-u*u) if z < .8 else 0)) for d, z in sec] for u in S], 'Enamel_Coral', caps=(0, -1), angle=60))
    P.append(tube('lower', [(x, y, .965+z) for x, y, z in [path(u, .055) for u in np.linspace(-1, 1, 19)]], .072, 'Enamel_Mustard', 12))
    P += bolts([(path(u, .137)[0], path(u, .137)[1], .80+path(u)[2]) for u in np.linspace(-.86, .86, 9)], .028)
    for i, (u, w, h) in enumerate(((-.86, .20, .13), (-.66, .23, .19), (-.44, .23, .16), (-.215, .22, .15), (.36, .22, .15), (.585, .23, .19), (.82, .22, .14))):
        x, y, z = path(u); t = rbox((0, 0, 0), (w, .13, h+.14), .052); t2 = U(.03, t, rbox((0, .0, h*.3), (w*.84, .11, h*.5), .045)); o = sculpt('tooth', t2, (-.17, -.11, -.24), (.17, .11, .24), .022, 'Gold' if i == 5 else 'Tooth', 190); P.append(xform(o, (x, y+.055, .985+z+h*.35), (-4, (-1)**i*3, 20*u)))
    tn = U(.07, chain([(.06, -.05, 1.00), (.06, -.45, 1.02), (.07, -.78, 1.055), (.08, -.985, 1.02), (.085, -1.085, .90), (.09, -1.095, .80)], [.30, .31, .27, .22, .195, .15], 6, flat=((0, .18, 1), 3.4))); tn = cut(tn, cap((.06, -.2, 1.13), (.09, -1.02, 1.10), .028, .022), .04); tn = cut(tn, cap((.085, -1.06, 1.06), (.09, -1.19, .83), .026, .012), .04)
    if lick: P.append(sculpt('tongue', tn, (-.4, -1.35, .55), (.5, .36, 1.25), .024, 'Tongue', 1300))
    return P

def roller(z, s):
    P = [tube('core', [(-1.02, 0, 0), (1.02, 0, 0)], .150, 'Enamel_CoralDark', 18)]; n = 10; a = np.linspace(0, 2*np.pi, 45, endpoint=False)
    for k in range(n):      # hooked cutter discs, interlocking with the other roller's
        x = -.945+.20*k+(.095 if s < 0 else 0); ph = k*.42; q = (a*s+ph)/(2*np.pi)*5 % 1; r = .20+.085*np.clip(q/.80, 0, 1)**1.6*(q < .86)
        w = .050; prof = [[(x+dx, rr*math.cos(t), rr*math.sin(t)) for t, rr in zip(a, r-i)] for dx, i in ((-w, .014), (-w*.6, 0), (w*.6, 0), (w, .014))]
        P.append(add_mesh('cut', prof, 'Steel' if k % 2 else 'Enamel_Mustard', caps=(0, -1), angle=35))
    return P
def eye(s):
    RR = 1.7; h = lambda r: math.sqrt(RR*RR-r*r)-RR; P = []
    bucket = [(.05, -.86), (.20, -.83), (.36, -.72), (.47, -.52), (.515, -.25), (.515, .02), (.50, .04), (.43, .04)]
    P += [fwd(lathe('pod', bucket, 'Enamel_Coral', n=44), L(0, 0, 0, s)), fwd(lathe('bez', [(.515, -.05), (.535, -.03), (.538, .06), (.520, .135), (.490, .165), (.450, .160), (.420, .120), (.412, .0)], 'Brass', n=44), L(0, 0, 0, s)), fwd(lathe('ball', [(.43, h(.43)-.02)]+[(r, h(r)) for r in (.40, .3, .2, .1, 0)], 'Eye_White', n=40), L(0, -.045, 0, s))]
    # hood: the fixed shutter box the eyelid slides out of
    X = np.linspace(-1, 1, 25); hood = lambda o, y, lo: [(x*(.565-o), y, .215+o*.4+.055*(1-x*x)+lo) for x in X]+[(.565*math.cos(t)-o*math.cos(t), y, .215+(.565-o)*.87*math.sin(t)) for t in np.linspace(0, math.pi, 27)[1:-1]]
    P.append(put(add_mesh('hood', [hood(.0, -.02, 0), hood(0, -.175, 0), hood(.012, -.215, 0), hood(.05, -.235, 0)], 'Enamel_Coral', caps=(0, -1), angle=45), Matrix.Translation(L(0, 0, 0, s)))); P.append(put(tube('hl', [(x*.560, -.205, .218+.055*(1-x*x)) for x in np.linspace(-1, 1, 15)], .018, 'Brass', 8, radii=[.004]+[.018]*13+[.004]), Matrix.Translation(L(0, 0, 0, s))))
    lo = lambda x, t, o=0: (x*.365, -math.sqrt(.25-(x*.365)**2)*(1-t)+t*(-.345+o+CHEEK*(.55+.45*(1-x*x))+.055*(1-x*x)))
    P.append(put(add_mesh('bag', [[(lo(x, t, o)[0], y, lo(x, t, o)[1]) for x in X] for y, t, o in ((-.128, 0, 0), (-.150, .5, 0), (-.162, .85, 0), (-.160, 1, 0), (-.140, 1, .012), (-.04, 1, .010))], 'Enamel_Coral', closed=False, angle=70), Matrix.Translation(L(0, 0, 0, s))))
    disc = lambda r, t, m, x=0, z=0, n=28, k=1: put(lathe('p', [(r, h(r)+t-.03), (r, h(r)+t), (r*.94, h(r*.94)+t+.004), (r*.5, h(r*.5)+t+.004), (0, t+.004)], m, n=n), Matrix.Translation((x, 0, z)) @ Euler((math.radians(90), 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1, k, 1, 1)))
    I = [disc(.250, .018, 'Eye_Pupil', n=36), disc(.226, .024, 'Iris_Green', n=36), disc(.168, .030, 'Eye_Pupil', n=32), disc(.068, .040, 'Eye_White', -.080, .090, 18), disc(.030, .040, 'Eye_White', .085, -.085, 12)]
    I = [put(o, Matrix.Translation((s*EX-s*.035, EY-.045, EZ-.045))) for o in I]
    z1 = lambda x: .172+.045*(1-x*x); top = lambda x: .205+.480*math.sqrt(max(0, 1-(x*.415/.54)**2)); lidr = lambda y, i: [[(x*.415, y+.035*x*x+(.0 if 0 else 0), z1(x)+(top(x)-z1(x))*v) for x in X] for v in ((0, .03, .28, .30, .32, .62, .64, .66, 1) if i else (1, 0))]
    R0 = lidr(-.118, 1); gro = {3, 6}; R0 = [[(a, b+(.010 if j in gro else 0), c) for a, b, c in r] for j, r in enumerate(R0)]; Ld = [add_mesh('lid', R0+lidr(-.085, 0), 'Enamel_CoralDark', closed=False, angle=45), tube('led', [(x*.41, -.104+.035*x*x, z1(x)) for x in np.linspace(-1, 1, 13)], .020, 'Brass', 8)]
    Ld = [put(o, Matrix.Translation(L(0, 0, 0, s))) for o in Ld]
    b = chain([(-.40, -.262, .375), (-.22, -.275, .490), (0, -.28, .525), (.22, -.275, .490), (.40, -.262, .375)], [.045, .080, .092, .080, .045], 6, flat=((0, 1, 0), 1.5))
    br = sculpt('brow', b, (-.5, -.45, .22), (.5, -.1, .72), .022, 'Enamel_Plum', 560)
    Bw = [put(br, Matrix.Translation(L(0, 0, 0, s)))]
    return P, I, Ld, Bw

def hat():
    """The pneumatic stack, worn as a stovepipe top hat."""
    P = [lathe('neck', [(.50, 2.66), (.50, 2.80), (.44, 2.86), (.42, 3.30), (.46, 3.40)], 'Enamel_Coral', (0, .25, 0), n=36), torus('nr', .455, .05, 'Brass', (0, .25, 2.86), n=36, k=8)]
    P.append(rev('brim', [(.38, 3.46), (.60, 3.47), (.68, 3.505), (.715, 3.50), (.70, 3.455), (.60, 3.415), (.40, 3.40)], 'Enamel_Plum', 48, None, (0, .25, 0), scale=(1, 1, 1))); o = P[-1]
    for v in o.data.vertices: v.co.z += .075*(v.co.x/.7)**2*(abs(v.co.x) > .0)
    P += [lathe('crown', [(.41, 3.44), (.405, 3.60), (.39, 4.0), (.425, 4.46), (.43, 4.49), (.41, 4.515), (.28, 4.52)], 'Enamel_Plum', (0, .25, 0), n=40), lathe('band', [(.40, 3.50), (.425, 3.505), (.425, 3.70), (.418, 3.705), (.39, 3.70)], 'Velvet_Red', (0, .25, 0), n=40)]
    P += [fwd(prism('buckle', rrect(.24, .20, .03, 3), .03, 'Gold', bv=.008, seg=1, holes=[rrect(.15, .11, .02, 3)]), (0, -.18, 3.60), -90)]
    P += [lathe('pipe', [(.25, 4.50), (.25, 5.92)], 'Enamel_Coral', (0, .25, 0), n=32)]+[lathe('fl', [(.25, z-.05), (.315, z-.045), (.325, z-.03), (.325, z+.03), (.315, z+.045), (.25, z+.05)], 'Brass', (0, .25, 0), n=32) for z in (4.56, 5.20, 5.86)]
    P += [lathe('b', [(.022, 0), (.02, .012), (0, .016)], 'BrassDark', (.287*math.cos(a), .25+.287*math.sin(a), z+.045), n=6) for z in (4.56, 5.20) for a in np.arange(0, 6.28, .785)]
    return P

def plate():
    z = 2.428; y = float(face(.9, z))-.012; P = [fwd(prism('np', rrect(2.42, .285, .07, 5), .05, 'Brass', bv=.014, seg=2), (0, y, z), -90), fwd(prism('ni', rrect(2.33, .215, .05, 4), .02, 'Enamel_Plum', bv=.004, seg=1), (0, y-.022, z), -90), put(text('LEGAL TENDERIZER', .152, .034, 'Enamel_Mustard', .0), Matrix.Translation((0, y-.042, z+.002)))]
    return P+bolts([(sx*1.135, y-.030, z) for sx in (-1, 1)], .018, 'BrassDark')

def gauge(x, z, r, a, m='Paper'):
    P = [lathe('g', [(r*1.16, -.03), (r*1.18, .035), (r*1.10, .062), (r*.98, .062), (r*.95, .035)], 'Brass', n=28), lathe('gf', [(r, .030), (0, .030)], m, n=24)]
    P += [xform(box('gt', (r*.06, r*.20, .006), 'Ink', (0, r*.78, .033), bv=0), rot=(0, 0, t)) for t in range(-120, 121, 40)]+[xform(box('gr', (r*.10, r*.24, .007), 'Plastic_Red', (0, r*.76, .034), bv=0), rot=(0, 0, t)) for t in (-100, -120)]+[xform(prism('gn', [(-r*.07, -r*.2), (r*.07, -r*.2), (0, r*.72)], .010, 'Plastic_Red', bv=0), (0, 0, .042), (-90, 0, 0)), cyl('gc', r*.13, .03, 'Iron', (0, 0, .042), bv=0, n=10)]
    for o in P[-2:-1]: xform(o, rot=(0, 0, a))
    return [fwd(o, at(x, z)) for o in P]

def meter():
    """Heat thermometer up the right cheek; every lamp is its own part."""
    x, z0, dz = 1.775, .985, .103; P = [fwd(prism('mp', rrect(.170, 1.36, .07, 5), .05, 'Brass', bv=.012, seg=2), at(x, z0+dz*5, -.005), -90), fwd(prism('mi', rrect(.130, 1.31, .055, 4), .03, 'Hazard_Black', bv=.004, seg=1), at(x, z0+dz*5, -.022), -90)]; M = []
    for i in range(11): M.append(fwd(prism('Meter%02d' % i, rrect(.096, .078, .022, 2), .030, 'Glow_Mint', bv=.007, seg=1), at(x, z0+dz*i, -.045), -90))
    return P, M

def bowtie():
    P = []; c = (0, -.865, .475)
    f = lambda P0: U(.03, *[U(.02, chain([(s*.05, 0, 0), (s*.22, -.01, .0), (s*.385, 0, 0)], [.05, .112, .142], 5, flat=((0, 1, 0), 1.9))) for s in (-1, 1)])(P0)
    g = cut(f, U(.02, *[cap((s*.07, -.12, 0), (s*.24, -.13, z), .030, .012) for s in (-1, 1) for z in (-.035, .04)]), .05); g = cut(g, U(.01, *[cap((s*.555, -.3, 0), (s*.555, .3, 0), .085, .085) for s in (-1, 1)]), .03)
    P.append(sculpt('bow', g, (-.6, -.16, -.2), (.6, .16, .2), .022, 'Enamel_Teal', 900)); P.append(sculpt('knot', rbox((0, -.01, 0), (.135, .16, .165), .055), (-.12, -.15, -.14), (.12, .13, .14), .020, 'Enamel_TealDark', 260))
    for x, z in ((-.34, .06), (-.24, -.05), (-.145, .038), (.34, .06), (.24, -.05), (.145, .038), (-.36, -.075), (.36, -.075)): q = hit(g, [(x, -.4, z)], (0, 1, 0), .001)[0]; P.append(sphere('dot', 1, 'Paper', tuple(q), (.023, .008, .023), u=8, v=5))
    return [xform(o, c) for o in P]

def shoe(s):
    C = A3((s*1.18, -.860, 0)); P = []; f = U(.10, ell((0, -.10, .10), (.285, .34, .185)), ell((0, .16, .15), (.235, .25, .20))); f = both(f, half((0, 0, -1), -.055), .02)
    sole = both(U(.10, ell((0, -.10, .03), (.315, .375, .5)), ell((0, .16, .03), (.262, .27, .5))), both(half((0, 0, 1), .080), half((0, 0, -1), 0), .012), .02)
    sp = lambda p: np.minimum(p[:, 1]+.17+.10*np.abs(p[:, 0])/.25, 1)
    P += [sculpt('shoe', f, (-.4, -.55, 0), (.4, .5, .42), .028, 'Plastic_Black', 760, [(sp, 'Enamel_Cream')]), sculpt('sole', sole, (-.4, -.56, -.05), (.4, .5, .14), .028, 'LeatherTan', 320)]
    P += [tube('lace', [tuple(q) for q in hit(f, [(x, y, .6) for x, y in ((-.09, y0), (0, y0-.012), (.09, y0))], (0, 0, -1), .008)], .014, 'Ink', 6, smooth_pts=2) for y0 in (-.095, -.015)]
    return [xform(o, tuple(C), (0, 0, s*9), (1, .76, 1)) for o in P]

def base():
    P = [prism('skid', rrect(4.36, 1.80, .16, 5), .16, 'Iron', (0, .02, .10), (90, 0, 0), bv=.03, seg=2)]; o = P[0]; a = rrect(4.24, 1.62, .16, 8); W = 4.24
    P.append(add_mesh('bump', [[(x*k, y*k2, z) for x, y in a] for z, k, k2 in ((.17, 1, 1), (.19, 1.014, 1.03), (.31, 1.014, 1.03), (.335, 1, 1))], 'Plastic_Yellow', caps=(0, -1), angle=50))
    for i in range(-8, 9): x = i*.25; P.append(prism('hz', [(x-.10, -.058), (x+.02, -.058), (x+.10, .058), (x-.02, .058)], .012, 'Hazard_Black', (0, -.8365, .25), bv=0))
    for s in (-1, 1):
        for i in range(-2, 3): y = i*.25; P.append(prism('hz', [(y-.10, -.058), (y+.02, -.058), (y+.10, .058), (y-.02, .058)], .012, 'Hazard_Black', (s*2.152, 0, .25), (0, 0, 90), bv=0))
    return P

def horn():
    """Gramophone horn that toots confetti."""
    p = [(-1.98, .24, 1.62), (-2.18, .24, 1.66), (-2.40, .22, 1.80), (-2.62, .18, 1.78), (-2.74, .12, 1.56), (-2.70, .09, 1.28), (-2.60, .06, 1.07), (-2.525, -.04, .985), (-2.572, -.102, .985)]; d = Vector((-.643, -.766, .10)).normalized(); e = Vector((-2.575, -.105, .985)); k = 10
    P = [tube('hose', p, .1, 'Brass', 14, radii=[.105, .10, .098, .098, .10, .102, .104, .108, .110], smooth_pts=3), put(lathe('hf', [(.0, -.04), (.17, -.04), (.185, -.02), (.185, .04), (.16, .06), (.10, .07)], 'BrassDark', n=24), frame((-2.0, .24, 1.62), (-1, 0, .1))), put(torus('hc', .118, .024, 'BrassDark', n=24, k=8), frame(e, d))]
    prof = [(.108, 0), (.125, .10), (.165, .20), (.235, .30), (.330, .385), (.405, .425), (.412, .440), (.398, .440), (.325, .405), (.225, .320), (.150, .215), (.105, .10), (.09, .03), (.0001, .02)]
    o = rev('horn', prof, 'Brass', 60, lambda a, j: 1+.065*abs(math.cos(a*k/2))**.6*min(1, max(0, (prof[j][0]-.14)/.2)), angle=70); i1 = len(o.data.materials); o.data.materials.append(mat('Enamel_CoralDark')); o.data.materials.append(mat('Ink'))
    for q in o.data.polygons:
        if q.index//60 >= 7: q.material_index = i1+(q.index//60 >= 10)
    P.append(put(o, frame(e, d)))
    P += [tube('st', [(-2.0, .06, 1.12), (-2.30, .05, 1.16), (-2.66, .02, 1.13)], .030, 'Iron', 8, smooth_pts=3), put(lathe('hf', [(.0, -.04), (.085, -.04), (.085, .025), (.05, .04)], 'Iron', n=16), frame((-2.02, .06, 1.12), (-1, 0, 0), (0, 1, 0)))]
    return P

def trim():
    P = []
    # warning plates
    M = at(-1.80, 1.80); P += [fwd(prism('wp', [(-.15, -.12), (.15, -.12), (0, .15)], .02, 'Plastic_Yellow', bv=.012, seg=2), at(-1.76, .64, -.008), -90), put(text('!', .13, .016, 'Hazard_Black', 0), Matrix.Translation(at(-1.76, .62, -.025)))]
    P += gauge(-1.775, 1.86, .105, 60)+gauge(-1.775, 1.56, .105, -20, 'Enamel_Cream')+[fwd(lathe('lamp', [(.060, -.01), (.062, .022), (.046, .028), (.040, .020), (.036, .034), (.020, .050), (0, .054)], m, n=16), at(-1.775, z)) for z, m in ((1.30, 'Gem_Red'), (1.14, 'Gem_Green'))]
    P += [tube('gp', [at(-1.775, 1.74, -.01), at(-1.775, 1.68, -.01)], .03, 'Copper', 8)]
    # riveted patch over the dent in his brow
    P += [fwd(xform(prism('pt', rrect(.34, .25, .03, 2), .016, 'Steel', bv=.005, seg=1), rot=(0, 14, 0)), at(1.50, 2.33, -.004), -90)]+bolts([at(1.50+x*math.cos(.24)+z*math.sin(.24), 2.33-x*math.sin(.24)+z*math.cos(.24), -.012) for x in (-.135, 0, .135) for z in (-.09, .09)], .017, 'SteelDark', 6)
    P += bolts([at(x, z) for x, z in ((1.88, .50), (1.60, .50), (1.0, .50), (-1.0, .50))]+[at(x, .50) for x in (-1.40,)], .026)
    # beacons: cage and foot (the lamp itself is emissive, on its own)
    B = []
    for s in (-1, 1):
        c = (s*1.60, .0, 2.585); t = Matrix.Translation(c) @ Matrix.Rotation(math.radians(s*33), 4, 'Y')
        P += [put(lathe('bf', [(.17, 0), (.17, .05), (.14, .075), (.12, .075)], 'Iron', n=24), t)]+[put(tube('bc', [(.125*math.cos(a), .125*math.sin(a), .06), (.13*math.cos(a), .13*math.sin(a), .18), (.08*math.cos(a), .08*math.sin(a), .27), (0, 0, .295)], .010, 'Steel', 5, smooth_pts=2), t) for a in np.arange(0, 6.28, 1.571)]
        B.append(put(lathe('bl', [(.105, .07), (.105, .16), (.085, .22), (.045, .25), (0, .258)], 'Glow_Coral', n=20), t))
    # right flank: louvres, valve wheel, no-coins sign; left flank: hose into the hat
    for i in range(6): P.append(box('lv', (.05, .46, .03), 'Enamel_CoralDark', (2.07, .12, .75+i*.085), (0, 28, 0), bv=.008, seg=1))
    P += [put(torus('vw', .16, .025, 'Plastic_Red', n=28, k=8), frame((2.17, .08, 1.62), (1, 0, 0), (0, 1, 0))), tube('vs', [(2.0, .08, 1.62), (2.18, .08, 1.62)], .035, 'Steel', 10)]+[put(tube('vk', [(0, 0, 0), (.16*math.cos(a), .16*math.sin(a), 0)], .018, 'Plastic_Red', 6), frame((2.17, .08, 1.62), (1, 0, 0), (0, 1, 0))) for a in np.arange(0, 6.28, 2.0944)]
    for s in (-1, 1): P += [tube('hs', [(s*1.0, .42, 2.62), (s*1.0, .42, 2.90), (s*.88, .40, 3.10), (s*.62, .34, 3.14), (s*.40, .30, 3.08)], .062, 'Rubber', 10, smooth_pts=4), lathe('hk', [(.10, 0), (.10, .05), (.08, .07)], 'Brass', (s*1.0, .42, 2.70), n=16)]
    return P, B

def lights():
    out = []; z0 = 1.16
    for y, f in ((-.52, rr2(1.30, .562, .23)), (-.36, rr2(1.255, .553, .22)), (-.20, rr2(1.20, .540, .20))):
        q = [(x, y, z) for x, z in ring(f, .016)]; k = [i for i, p in enumerate(q) if p[2] > z0]; st = next(i for i in k if (i-1) % N not in k); q = [q[(st+j) % N] for j in range(len(k))]; out.append(tube('strip', [p for i, p in enumerate(q) if i%6 == 0 or i == len(q)-1 or abs(p[0]) > 1.0 and p[2] > 1.7], .017, 'Glow_Mint', 6))
    return out

def gus(lick=True):
    G = {k: [] for k in ('Shredder', 'Jaw', 'RollerA', 'RollerB', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR', 'Bulbs', 'Strips', 'Beacons')}; S = G['Shredder']
    a, G['Bulbs'] = lip(); t, G['Beacons'] = trim(); m, M = meter(); S += shell()+a+t+m+hat()+plate()+bowtie()+shoe(1)+shoe(-1)+base()+horn(); G['Strips'] = lights(); G['Jaw'] = jaw(lick); G['RollerA'] = roller(1.665, 1); G['RollerB'] = roller(1.255, -1)
    for s, k in ((1, 'L'), (-1, 'R')): b, G['Eye'+k], G['Lid'+k], G['Brow'+k] = eye(s); S += b
    S += [tube('nose', [(-.125, -.86, 3.03), (0, -.885, 3.065), (.125, -.86, 3.03)], .05, 'Brass', 10, smooth_pts=3)]
    for o in M: G[o.name] = [o]
    return G
JAWO = (0, -.05, .92); ORG = {'RollerA': (0, .32, 1.665), 'RollerB': (0, .32, 1.255), 'Jaw': JAWO}
for s, k in ((1, 'L'), (-1, 'R')): ORG['Eye'+k] = ORG['Lid'+k] = (s*EX, EY, EZ)
def assemble(G, q=24):
    if os.environ.get('COUNT'): c = {}; [c.__setitem__(q.name.split('.')[0], c.get(q.name.split('.')[0], 0)+tris(q)) for v in G.values() for q in v]; print(sorted(c.items(), key=lambda a: -a[1])[:40])
    big = [p for p in G['Shredder'] if p.name.split('.')[0] in ('shell', 'lip', 'pod', 'hood', 'bump', 'skid', 'neck', 'crown', 'pipe', 'ball', 'bag', 'gum', 'shoe')]; bake_ao(big, .45, q, ground=0); bake_ao([p for p in G['Shredder'] if p not in big], .25, q, others=big, ground=0)      # small parts must not smear shadows over the coarse shell
    for p in big:
        if p.name.startswith(('ball', 'bag')):
            for c in p.data.color_attributes[0].data: v = c.color_srgb; c.color_srgb = (max(v[0], .88), 0, v[2], 1)
    o = {k: join(v, k) for k, v in G.items()}; fuse(o['Shredder'], Copper='Brass', Gold='Brass', SteelDark='Iron', Enamel_TealDark='Enamel_Teal', Plastic_Black='Hazard_Black', Rubber='Hazard_Black', BrassDark='Brass', Ink='Hazard_Black')
    for k in ('RollerA', 'RollerB'): o[k].location = ORG[k]
    for k, p in ORG.items():
        if k[0] != 'R': o[k].data.transform(Matrix.Translation(-Vector(p))); o[k].location = p
    for k in ('BrowL', 'BrowR'): v = o[k].data.vertices; c = sum((p.co for p in v), Vector())/len(v); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    for k in o:
        if k.startswith('Meter'): v = o[k].data.vertices; c = sum((p.co for p in v), Vector())/len(v); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    bpy.context.view_layer.update(); 
    for k in o:
        if k != 'Shredder': bake_ao([o[k]], .22 if k in ('Jaw', 'RollerA', 'RollerB') else .05, q)
    return o

# jaw drop, pupil shift (x, z) and size, lid drop (R, L), brow lift and roll (R, L); tongue out?; cheeks up
MOODS = {
 'happy':  (dict(jaw=.06, look=(.02, .085), pupil=1.10, lid=(-.05, -.05), brow=((.125, 0), (.125, 0))), True, .27),
 'hungry': (dict(jaw=.15, look=(.02, -.035), pupil=1.22, lid=(-.04, -.04), brow=((.05, -17), (.05, -17))), True, 0.),
 'angry':  (dict(jaw=-.035, look=(.02, .01), pupil=.68, lid=(.14, .14), brow=((-.215, 31), (-.215, 31))), False, .04)}
def act(o, jaw=0, look=(0, 0), pupil=1, lid=(0, 0), brow=((0, 0), (0, 0))):
    o['Jaw'].location.z -= jaw
    for i, k, s in ((0, 'R', -1), (1, 'L', 1)): o['Eye'+k].location.x += look[0]; o['Eye'+k].location.z += look[1]; o['Eye'+k].scale = (pupil, 1, pupil); o['Lid'+k].location.z -= lid[i]; o['Brow'+k].location.z += brow[i][0]; o['Brow'+k].rotation_euler.y = math.radians(-s*brow[i][1])
    bpy.context.view_layer.update()
def mood(name, path, spp=128, size=720):
    global CHEEK; reset(); p, lick, CHEEK = MOODS[name]; o = assemble(gus(lick)); act(o, **p); CHEEK = 0.; import random; rnd = random.Random(5)
    for m in bpy.data.materials:      # a softer glow than the preview materials
        if m.name.startswith('Glow'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6 if name != 'angry' or m.name != 'Glow_Coral' else 5
    if name == 'angry':
        for k in o:
            if k.startswith('Meter') or k == 'Strips': o[k].data.materials[0] = mat('Glow_Coral')
    if name == 'hungry': sphere('drool', 1, 'Gem_Clear', (.13, -1.11, .395), (.045, .04, .062), u=24, v=16); tube('dr', [(.13, -1.10, .56), (.13, -1.11, .42)], .016, 'Gem_Clear', 10, radii=[.034, .018])
    if name == 'happy':      # fresh confetti
        for i in range(46): x = rnd.uniform(-2.3, 2.2); z = rnd.uniform(.3, 4.4); box('cf', (.085, .012, .13), rnd.choice(('Money', 'Money', 'Paper', 'Enamel_Mustard', 'Pink', 'Enamel_Teal')), (x, -1.5-rnd.random(), z), [rnd.uniform(-70, 70) for _ in '123'], 0) if abs(x) > 1.35 or z > 3.75 or z < 1.0 else 0
        for x, r in ((-.75, -14), (-.42, 8), (.95, 12)): [put(q, Matrix.Translation((x, -.62, 1.22)) @ Matrix.Rotation(math.radians(r), 4, 'Y') @ Matrix.Rotation(math.radians(-24), 4, 'X')) for q in (box('nt', (.30, .012, .62), 'Money', (0, 0, 0), bv=0), box('nt', (.24, .016, .52), 'Paper', (0, 0, 0), bv=0), cyl('nt', .075, .020, 'Money', (0, 0, .02), (90, 0, 0), bv=0))]
    bake_ao([q for q in bpy.context.scene.objects if q.type == 'MESH' and not q.data.color_attributes], .05, 8)
    studio(path, (-3.3, -13.2, 1.75), (-.05, -.4, 2.38), 102, (size, size), spp)

if __name__ == '__main__':
    V = os.environ.get('VIEW', ''); R.OUT = OUT
    if V == 'mood':
        for i, k in enumerate(ONLY if (ONLY := os.environ.get('ONLY', '').split(',')) != [''] else MOODS): mood(k, f'{OUT}/{i}_{k}.png', 32, 560)
        sys.exit()
    import time; t = time.time(); reset(); o = assemble(gus()); n = {k: tris(v) for k, v in o.items()}; print('T', round(time.time()-t, 1), {k: v for k, v in n.items() if not k.startswith('Meter')}, 'TOTAL', sum(n.values()))
    if not V:
        export('Shredder', list(o.values()), 'Props')
        for k in sorted(o): print('ORIGIN', k, tuple(round(v, 4) for v in o[k].location), n[k])
        for k in MOODS: mood(k, f'{UI}/gus_{k}.png')
    if V == 'full': sheet('g', (0, 0, 2.25), 17, (900, 1000), 85, views=((0, 0), (-38, 6), (40, 4)))
    if V == 'pose': act(o, .12, (.07, -.03), 1, (.36, .18), ((-.06, 18), (.05, -10))); sheet('g', (0, 0, 2.05), 15, (1000, 900), 100, views=((0, 0), (-34, -6)))
    if V == 'corner': sheet('g', (1.5, -.5, 1.9), 7, (900, 900), 100, views=((0, 0), (-38, 10)))
    if V == 'horn': sheet('g', (-2.3, 0, 1.4), 8, (900, 800), 100, views=((10, 0), (50, 10)))
    if V == 'eye': sheet('g', (0, -.5, 3.0), 7, (1000, 800), 100, views=((0, -10), (-38, -20)))
    if V == 'face': sheet('g', (0, -.3, 2.05), 15, (1000, 900), 100, views=((0, 0), (-30, -8)))
