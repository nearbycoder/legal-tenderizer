"""Set pieces that lift the vault: chandelier, clock, lobby columns, security camera, bullion trolley, guard desk, founder's bust and a
raided safe-deposit wall. Each exports as Props/Extra_<Name>.fbx with its origin where it touches floor, wall or ceiling, front facing -Y."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from sets import text, notch
from deco import *
MAIN = '-P' in sys.argv and os.path.basename(sys.argv[sys.argv.index('-P')+1]) == 'extras.py'; ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
def want(n): return MAIN and (ONLY is None or n in ONLY)
def done(n, P, dist=.3, rays=24, **kw): o = join(P, 'Extra_'+n); bake([o], dist, rays, **kw); export('Extra_'+n, [o], 'Props')
def turn(P, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1)):
    for o in P: xform(o, loc, rot, scale)
    return P
def up(o, loc=(0,0,0), rz=0): return xform(o, loc, (-90, 0, rz))
def bundle(loc, rz=0): return turn([cb((.31, .135, .052), 'Money', c=.008), cb((.055, .139, .056), 'Paper', c=0, hide='+x -x')], loc, (0, 0, rz))
R = random.uniform
# Unity position and yaw of each one
SPOTS = [('Chandelier', (0, 12.64, 0), 0), ('Chandelier', (-16, 12.64, 16), 0), ('Chandelier', (16, 12.64, 16), 0), ('Chandelier', (-16, 12.64, -16), 0), ('Chandelier', (16, 12.64, -16), 0), ('Clock', (0, 10.75, -32), 0), ('Column', (-8, 0, -32.6), 0), ('Column', (8, 0, -32.6), 0),
    ('Camera', (16, 4.4, -45.4), -90), ('Camera', (-16, 4.4, -45.4), 90), ('Trolley', (-5.6, 0, -34), 200), ('GuardDesk', (13.4, 0, -37.4), -90), ('Founder', (11.4, 0, -33.3), 180), ('DepositWall', (-16, 0, -38.1), 90)]

if want('Chandelier'):   # 5 m across, hangs 4.3 m
    reset(); P = [lathe('cn', [(.95, 0), (.95, -.06), (.72, -.12), (.66, -.22), (.34, -.30), (.28, -.42), (.07, -.50), (.07, -1.5), (.16, -1.56), (.22, -1.70), (.12, -1.86), (.07, -1.92), (.07, -3.4), (.24, -3.5), (.30, -3.66), (.18, -3.92), (.05, -4.0)], 'Brass', n=16, angle=45)]
    for RR, z, n, h, gm in ((2.45, -2.35, 36, .78, 'Glow_Warm'), (1.65, -2.95, 24, .74, 'Glow_Amber'), (.92, -3.45, 14, .66, 'Glow_Warm')):
        P += [lathe('rg', [(RR-.15, z+.16), (RR-.16, z-.06), (RR-.06, z-.12), (RR+.06, z-.12), (RR+.16, z-.06), (RR+.15, z+.04), (RR+.22, z+.10), (RR+.22, z+.18), (RR-.15, z+.18)], 'Brass', n=36, angle=40)]
        for i in range(n):
            a = 2*math.pi*(i+.5)/n; x, y = RR*math.cos(a), RR*math.sin(a); P.append(lathe('gl', [(0, z-h), (.05, z-h+.09), (.062, z-.10), (.062, z-.02)], gm, (x, y, 0), n=6, angle=80))
            if i % 2: P.append(lathe('cp', [(.07, z-.22), (.085, z-.18), (.085, z-.10)], 'Gold', (x, y, 0), n=6, angle=80))
        for i in range(n//6*2):
            a = 360*i/(n//6*2); P += [xform(plate([(-.16, .0), (.16, 0), (.22, .34), (0, .50), (-.22, .34)], .05, 'Gold', c=.02), (0, -RR-.17, z-.06), (0, 0, 0))]; P[-1].data.transform(Matrix.Rotation(math.radians(a), 4, 'Z'))
    for i in range(6):
        a = math.pi*i/3; c, s = math.cos(a), math.sin(a); P += [tube('ar', [(.10*c, .10*s, -1.70), (1.2*c, 1.2*s, -1.62), (2.3*c, 2.3*s, -2.22)], .035, 'Brass', 6, smooth_pts=3), tube('a2', [(2.3*c, 2.3*s, -2.5), (1.65*c, 1.65*s, -2.80)], .022, 'Brass', 5), tube('a3', [(1.6*c, 1.6*s, -3.1), (.92*c, .92*s, -3.32)], .022, 'Brass', 5)]
    for i in range(30):   # coins on strings
        a = 2*math.pi*i/30; P.append(xform(cyl('co', .085, .016, 'Gold', bv=0, n=9), (2.05*math.cos(a), 2.05*math.sin(a), -2.78-.16*(i % 3)), (90, 0, R(0, 180))))
    P += [sphere('gb', .20, 'Glow_Warm', (0, 0, -4.12), u=14, v=9), lathe('fn', [(.10, -4.28), (.06, -4.34), (0, -4.46)], 'Gold', n=10)]
    done('Chandelier', P, .5, 20)

if want('Clock'):   # 3.6 m across, hangs on the wall over the lobby opening
    reset(); P = []
    for i in range(24):   # a sunburst, stretched sideways along the header
        a = 15*i; s_ = abs(math.sin(math.radians(a))); big = i % 2 == 0; l = (1.74+1.75*s_**3)*(1 if big else .90); w = (.17 if big else .12)*(1+.5*s_**3)
        P.append(xform(plate([(-.11, 1.40), (.11, 1.40), (w, l-.14), (0, l), (-w, l-.14)], .20 if big else .15, 'Enamel_Mustard' if big else 'Enamel_Coral', c=.03), rot=(0, a, 0)))
    P += [arc([(1.26, -.16), (1.28, -.24), (1.33, -.30), (1.40, -.30), (1.45, -.24), (1.47, -.10), (1.47, 0)], 'Brass', 0, 360, 48), arc([(1.15, -.20), (1.27, -.20)], 'Glow_Warm', 0, 360, 48), disc(1.30, .14, 'Enamel_Plum', n=40, c=.02, side=False), disc(1.15, .215, 'Marble_Cream', n=40, c=.01), disc(.56, .015, 'Enamel_Plum', (0, -.21, 0), n=32, c=.004, side=False), ring(.55, .60, .03, 'Brass', (0, -.21, 0), n=32)]
    for i in range(12): q = i % 3 == 0; P.append(xform(plate([(-.055 if q else -.028, .76), (.055 if q else .028, .76), (.08 if q else .028, 1.06), (0, 1.10), (-.08 if q else -.028, 1.06)], .02, 'Ink', (0, -.212, 0), c=.01), rot=(0, 30*i, 0)))
    P += [text('$', .62, .02, 'Enamel_Mustard', (0, -.224, 0), .005)]
    hand = lambda l, w, a, m, y: xform(plate([(-w*.5, -.22), (w*.5, -.22), (w*.4, l*.72), (w*1.5, l*.72), (0, l), (-w*1.5, l*.72), (-w*.4, l*.72)], .03, m, c=.008), (0, y, 0), (0, a, 0))
    P += [hand(.72, .085, 62, 'Ink', -.26), hand(1.02, .065, 300, 'Ink', -.285), xform(plate([(-.014, -.3), (.014, -.3), (.010, 1.1), (-.010, 1.1)], .016, 'Plastic_Red', c=.003), (0, -.315, 0), (0, 152, 0)), disc(.09, .345, 'Gold', n=14, c=.03)]
    t = text('TIME IS MONEY', .26, .06, 'Enamel_Mustard', (0, -.30, -1.66), .012); P += [t, plate(notch(2.75, .50, .07), .28, 'Brass', (0, 0, -1.66), c=.03), plate(notch(2.62, .38, .06), .03, 'Enamel_Plum', (0, -.275, -1.66), c=.012, side=False)]
    done('Clock', P, .3, 24)

if want('Column'):   # 6.47 m, floor to the underside of the header
    reset(); H = 6.47; n = 16; r0 = .40; pr = []
    for i in range(n+1):
        for da, r in ((-.5, r0), (-.28, r0), (-.16, r0-.035), (.16, r0-.035), (.28, r0)):
            if i == n and da > -.4: break
            a = 2*math.pi*(i+da)/n; pr.append((r*math.sin(a), -r*math.cos(a)))
    P = [post(pr, .62, 5.40, 'Stone_Warm', ang=30)]
    e = lambda r, k=8: [(r*math.cos(2*math.pi*(i+.5)/k), r*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    P += [up(plate(e(.60), .30, 'Marble_Black', c=.03)), up(plate(e(.54), .12, 'Marble_Black', c=.03), (0, 0, .30)), lathe('b', [(.50, .42), (.52, .46), (.50, .50), (.45, .52), (.47, .57), (.44, .62), (.38, .63)], 'Brass', n=24, angle=60)]
    P += [lathe('n', [(.40, 5.28), (.46, 5.32), (.46, 5.38), (.42, 5.42)], 'Brass', n=24, angle=60), lathe('c', [(.40, 5.40), (.36, 5.55), (.42, 5.95), (.56, 6.16)], 'Glow_Amber', n=16), lathe('t', [(.56, 6.14), (.62, 6.18), (.62, 6.28), (.56, 6.30)], 'Brass', n=16, angle=40), lathe('t2', [(.56, 6.28), (.70, 6.34), (.70, H)], 'Marble_Black', n=8, rot=(0, 0, 22.5), angle=30)]
    for i in range(12):
        o = plate([(-.07, 0), (.07, 0), (.115, .50), (0, .74), (-.115, .50)], .035, 'Brass', c=.014); o.data.transform(Matrix.Rotation(math.radians(14), 4, 'X')); o.data.transform(Matrix.Translation((0, -.415, 5.42))); o.data.transform(Matrix.Rotation(math.radians(30*i), 4, 'Z')); P.append(o)
    done('Column', P, .4, 28, ground=0)

if want('Camera'):   # on the wall, with a sock over it
    reset(); P = [plate(cut(.30, .40, .05), .05, 'Gunmetal', c=.015), tube('ar', [(0, -.04, 0), (0, -.24, .02), (0, -.34, .10)], .035, 'Gunmetal', 10, smooth_pts=3), sphere('j', .06, 'Chrome', (0, -.35, .12), u=12, v=8)] + [stud(.016, 'Chrome', (x, -.05, z), n=6) for x in (-.11, .11) for z in (-.15, .15)] + [tube('w', [(.06, -.04, -.10), (.12, -.22, -.16), (.06, -.40, .10)], .010, 'Plastic_Red', 6, smooth_pts=4)]
    B = [cb((.24, .52, .22), 'Plastic_White', (0, -.08, 0), c=.03, seg=2), cb((.28, .60, .035), 'Enamel_CoralDark', (0, -.10, .13), c=.012), cb((.244, .06, .224), 'Brass', (0, .10, 0), c=.004), cyl('ln', .085, .16, 'Plastic_Black', (0, -.40, 0), (90, 0, 0), .008, 1, 16)]
    # the sock, knitted in one piece with a stripe every three rings
    so = tube('so', [(0, -.35, 0), (0, -.43, 0), (0, -.53, -.02), (0, -.62, -.08), (0, -.67, -.18), (0, -.68, -.30), (-.02, -.72, -.42), (-.05, -.83, -.49), (-.065, -.90, -.50), (-.07, -.925, -.50)], .1, 'Velvet_Red', 14, radii=[.106, .108, .108, .100, .094, .092, .096, .084, .050, .006], smooth_pts=3)
    so.data.materials.append(mat('Knit_Cream'))
    for i, f in enumerate(so.data.polygons): f.material_index = 1 if (i//14)//3 in (1, 3, 5) else 0
    B += [so, lathe_ring('cf', .106, .016, 'Velvet_Red', (0, -.35, 0), (90, 0, 0), 16, 6, (1, 1, 1))]; P += turn(B, (0, -.44, .22), (16, 0, 14))
    done('Camera', P, .2, 24)

if want('Trolley'):   # brass bullion cart
    reset(); random.seed(5); P = [cb((1.30, .72, .07), 'Wood_Walnut', (0, 0, .34), c=.02), cb((1.36, .78, .035), 'Brass', (0, 0, .30), c=.012)] + [cb((.06, .06, .10), 'Brass', (x, y, .42), c=.015) for x in (-.62, .62) for y in (-.32, .32)]
    for x in (-.46, .46):
        for y in (-.30, .30): P += [lathe('wh', [(0, -.04), (.10, -.04), (.11, -.03), (.145, -.03), (.15, -.015), (.15, .015), (.145, .03), (.11, .03), (.10, .04), (0, .04)], 'Rubber', (x, y, .15), (90, 0, 0), 18, angle=30), lathe('wc', [(0, -.052), (.05, -.05), (.10, -.042)], 'Brass', (x, y, .15), (90, 0, 0) if y < 0 else (-90, 0, 0), 14), cb((.07, .12, .16), 'Gunmetal', (x, y, .24), c=.012)]
    P += [tube('hn', [(.60, -.30, .36), (.66, -.30, .90), (.78, -.28, 1.02), (.78, .28, 1.02), (.66, .30, .90), (.60, .30, .36)], .024, 'Brass', 8, smooth_pts=3), cyl('gr', .034, .34, 'Leather', (.78, 0, 1.02), (90, 0, 0), .008, 1, 12)]
    def bar(x, y, z, rz=0):
        o = cb((.36, .15, .085), 'Enamel_Mustard', c=.010)
        for v in o.data.vertices: t = v.co.z/.085+.5; v.co.x *= 1-.07*t; v.co.y *= 1-.16*t
        return xform(o, (x, y, z), (0, 0, rz))
    for lv, (nx, ny) in enumerate(((2, 4), (2, 3), (1, 3))):
        for i in range(nx):
            for j in range(ny): P.append(bar(-.24+(i-(nx-1)/2)*.385, (j-(ny-1)/2)*.165, .42+lv*.088, R(-2, 2)))
    P += sum([bundle((.34+R(-.01, .01), -.20+.145*(i % 3), .402+.054*(i//3)), R(-4, 4)) for i in range(9)], [])
    sk = [lathe('sk', [(0, 0), (.15, .01), (.21, .08), (.22, .18), (.17, .28), (.07, .345), (.055, .37), (.09, .42), (.10, .44), (.05, .43), (0, .42)], 'Canvas', n=18, scale=(1, .86, 1), angle=180), lathe_ring('tie', .062, .016, 'Rope', (0, 0, .365), (0, 0, 0), 14, 6, (1, .86, 1)), text('$', .18, .02, 'Leaf_Dark', (0, -.186, .17), .003)]
    P += turn(sk, (.36, .06, .56), (4, -8, 10)) + [tube('tg', [(.74, -.29, .98), (.76, -.34, .88)], .004, 'Rope', 5), plate(cut(.20, .12, .02), .008, 'Paper', (.76, -.335, .81), c=.002), text('NOT STOLEN', .022, .003, 'Plastic_Red', (.76, -.344, .81), .0004, res=1)]
    done('Trolley', P, .25, 24, ground=0)

if want('GuardDesk'):   # 2.8 m wide. The guard is on a break
    reset(); random.seed(2); pr = [(-1.40, .45), (-1.40, -.20), (-1.22, -.42), (1.22, -.42), (1.40, -.20), (1.40, .45)]; gr = lambda k, dy=0: [(x*k, y*k+dy) for x, y in pr]
    P = [post(gr(.97), .12, 1.02, 'Wood_Walnut', ang=20), post(gr(.94), 0, .13, 'Marble_Black', ang=20), post(gr(1.0), .98, 1.06, 'Brass', ang=20), up(plate(gr(1.03), .05, 'Marble_Black', c=.015), (0, 0, 1.05)), post(gr(.985), .13, .18, 'Brass', ang=20), cb((2.5, .05, .9), 'Wood_Walnut', (0, .42, .55), c=.01), cb((2.4, .5, .04), 'Wood_Walnut', (0, .60, .76), c=.01)]
    for k in range(7): a0 = 180*k/7; P.append(wedge(.17, .60, a0+3, a0+180/7-3, .03, 'Brass' if k % 2 == 0 else 'Enamel_CoralDark', 2, (0, -.405, .26), .01))
    P += [wedge(.01, .14, 0, 180, .04, 'Gold', 8, (0, -.405, .26), .012)] + [plate(cut(.36, .62, .06, x, .58), .035, 'Wood_Gloss', (0, -.405, 0), c=.018) for x in (-.92, .92)]
    P += [cb((1.02, .05, .20), 'Enamel_Plum', (0, -.43, .98), c=.015), text('SECURITY', .12, .02, 'Enamel_Mustard', (0, -.455, .98), .004)]
    def crt(x, y, z, w, rz, pic):
        h = w*.80; L = [cb((w, .30, h), 'Plastic_White', (0, 0, h/2), c=.03, seg=2), cb((w*.7, .22, h*.7), 'Plastic_White', (0, .22, h*.48), c=.04), plate(cut(w*.80, h*.68, .03, -w*.03, h*.55), .012, 'Plastic_Black', (0, -.145, 0), c=.005), plate(cut(w*.72, h*.60, .025, -w*.03, h*.55), .008, 'Screen_Dark', (0, -.154, 0), c=.004)] + [stud(.010, 'Glow_Mint' if i else 'Glow_Coral', (w*.43, -.15, h*(.75-.14*i)), n=6) for i in range(2)]
        c = (-w*.03, h*.55); g = lambda o: L.append(o)
        if pic == 0:
            for i, m in enumerate(('Glow_White', 'Glow_Amber', 'Glow_Blue', 'Glow_Mint', 'Glow_Violet', 'Glow_Coral')): g(plate(rect(w*.105, h*.48, c[0]-w*.275+i*w*.11, c[1]), .003, m, (0, -.163, 0), c=.0005))
        elif pic == 1:
            g(plate([(c[0]+a*w, c[1]+b*h) for a, b in ((-.28, -.22), (.28, -.22), (.22, -.06), (.10, .0), (.02, .14), (-.10, .14), (-.16, .0), (-.24, -.06))], .003, 'Glow_Blue', (0, -.163, 0), c=.0005)); g(text('Z', h*.13, .003, 'Glow_White', (c[0]+w*.17, -.163, c[1]+h*.10), .0005, res=1)); g(text('Z', h*.09, .003, 'Glow_White', (c[0]+w*.26, -.163, c[1]+h*.19), .0005, res=1))
        else:
            g(plate([(c[0]+a*w, c[1]+b*h) for a, b in ((-.16, -.16), (.16, -.16), (.22, .02), (.20, .20), (.09, .13), (-.09, .13), (-.20, .20), (-.22, .02))], .003, 'Glow_Mint', (0, -.163, 0), c=.0005)); [g(plate(rect(w*.11, h*.08, c[0]+s*w*.09, c[1]), .003, 'Screen_Dark', (0, -.167, 0), c=.0005)) for s in (-1, 1)]
        return turn(L, (x, y, z), (0, 0, rz))
    Z = 1.10; P += crt(-.98, .12, Z, .46, 18, 0)+crt(-.46, .16, Z, .46, 2, 1)+crt(-.72, .18, Z+.37, .44, 9, 2)
    P += [lathe('lb', [(0, 0), (.09, 0), (.09, .015), (.03, .03), (.012, .05), (.012, .30)], 'Brass', (.86, .16, Z), n=16)]
    P += turn([arc([(.075, -.17), (.09, -.15), (.09, .15), (.075, .17)], 'Marble_Green', 0, 180, 10), wedge(.0, .085, 0, 180, .30, 'Glow_Warm', 8, (0, .15, 0), .01)], (.86, .13, Z+.30), (0, 0, 90)) + [tube('pc', [(.94, .16, Z+.28), (.94, .16, Z+.19)], .003, 'Brass', 5)]
    P += [lathe('bl', [(0, .062), (.02, .06), (.055, .035), (.062, .012), (.07, .010), (.07, 0)], 'Chrome', (.42, -.22, Z), n=16), stud(.010, 'Chrome', (.42, -.22, Z+.062), (-90, 0, 0), n=6, h=1.5)]
    for i, (x, y) in enumerate(((.10, -.14), (.22, -.05), (.06, .02), (.15, -.08))): P += [lathe_ring('dn', .046, .024, 'Wood_Oak', (x, y, Z+.030+(.044 if i == 3 else 0)), (0, 0, 0), 12, 7, (1, 1, 1)), lathe_ring('ic', .046, .0245, ('Pink', 'WoodDark', 'Pink', 'Pink')[i], (x, y, Z+.036+(.044 if i == 3 else 0)), (0, 0, 0), 12, 7, (1, 1, .9))]
    P += [up(plate(cut(.36, .34, .03), .008, 'Paper', c=.003), (.14, -.06, Z)), lathe('mg', [(.038, 0), (.042, .01), (.042, .10), (.036, .10), (.034, .02), (0, .02)], 'Plastic_Blue', (.62, -.10, Z), n=14), lathe_ring('mh', .028, .007, 'Plastic_Blue', (.67, -.10, Z+.05), (90, 0, 0), 12, 5, (1, 1, 1))]
    P += turn([lathe('cp', [(0, .125), (.10, .12), (.145, .095), (.15, .075), (.115, .05), (.112, .0)], 'Enamel_TealDark', n=20, scale=(1, 1.08, 1)), up(plate([(-.10, 0), (-.075, -.065), (0, -.085), (.075, -.065), (.10, 0)], .012, 'Plastic_Black', c=.003), (0, -.10, -.002)), plate([(math.cos(math.pi*(.5+k/5))*(.028 if k % 2 == 0 else .013), math.sin(math.pi*(.5+k/5))*(.028 if k % 2 == 0 else .013)) for k in range(10)], .01, 'Gold', (0, -.135, .085), (-20, 0, 0), .003)], (1.12, -.06, Z+.01), (0, 0, -24))
    P += turn(turn([cb((.46, .018, .24), 'Paper', c=.003), text('BACK', .075, .004, 'Plastic_Red', (0, -.010, .045), .001, res=1), text('IN 5 YEARS', .045, .004, 'Ink', (0, -.010, -.055), .0006, res=1)], (0, 0, .115), (-14, 0, 0)), (.60, -.28, Z), (0, 0, 8))
    ch = [cb((.50, .48, .09), 'Leather', (0, 0, .50), c=.03, seg=2), cb((.46, .08, .56), 'Leather', (0, .24, .86), (-8, 0, 0), .03, seg=2), cyl('cs', .03, .30, 'Chrome', (0, 0, .32), bv=0, n=10)] + [cb((.05, .30, .035), 'Gunmetal', (.15*math.sin(a), .15*math.cos(a), .12), (0, 0, -math.degrees(a)), .008) for a in [2*math.pi*k/5 for k in range(5)]] + [sphere('cw', .04, 'Rubber', (.29*math.sin(a), .29*math.cos(a), .045), u=8, v=6) for a in [2*math.pi*k/5 for k in range(5)]]
    P += turn(ch, (.25, 1.15, 0), (0, 0, 32)); done('GuardDesk', P, .3, 24, ground=0)

if want('Founder'):   # gilded bust of the founder, improved with a marker pen
    reset(); e = lambda r, k=8: [(r*math.cos(2*math.pi*(i+.5)/k), r*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    P = [up(plate(e(.46), .12, 'Marble_Black', c=.025)), up(plate(e(.40), .08, 'Brass', c=.025), (0, 0, .12)), up(plate(e(.34), .86, 'Marble_Green', c=.02), (0, 0, .20)), up(plate(e(.40), .06, 'Brass', c=.02), (0, 0, 1.04)), up(plate(e(.44), .08, 'Marble_Black', c=.025), (0, 0, 1.10)), plate(cut(.50, .24, .03), .03, 'Brass', (0, -.310, .74), c=.008), plate(cut(.46, .20, .025), .008, 'Enamel_Cream', (0, -.340, .74), c=.003, side=False), text('OUR FOUNDER', .048, .004, 'Ink', (0, -.346, .775), .001, res=1), text('SELF-MADE*', .040, .004, 'Ink', (0, -.346, .70), .001, res=1)]
    G = 'Marble_Cream'; b = [lathe('ch', [(0, 0), (.17, 0), (.15, .05), (.25, .09), (.36, .20), (.36, .30), (.25, .39), (.15, .44), (.12, .50)], G, n=28, scale=(1.25, .78, 1), angle=60), sphere('hd', .25, G, (0, -.02, .67), (1.10, .95, .96), u=24, v=14), sphere('j1', .13, G, (-.14, -.11, .57), (1, 1, .85), u=14, v=9), sphere('j2', .13, G, (.14, -.11, .57), (1, 1, .85), u=14, v=9), lathe('sn', [(.130, -.04), (.130, .07), (.118, .095), (.09, .10), (0, .088)], G, (0, -.22, .64), (90, 0, 0), 20, (1.1, .86, 1))]
    b += [sphere('ns', .024, 'Ink', (s*.047, -.316, .645), (.8, .5, 1.4), u=8, v=6) for s in (-1, 1)] + [sphere('ey', .045, G, (s*.105, -.218, .765), (1, .6, 1), u=12, v=8) for s in (-1, 1)] + [sphere('pu', .020, 'Ink', (s*.100, -.246, .762), (1, .5, 1), u=8, v=6) for s in (-1, 1)]
    for s in (-1, 1):   # ears, folded over at the tip
        b += turn([plate([(-.10, 0), (.10, 0), (.085, .12), (0, .22), (-.085, .12)], .05, G, c=.02), plate([(-.055, .02), (.055, .02), (.045, .11), (0, .165), (-.045, .11)], .014, 'Pink', (0, -.048, 0), c=.006)], (s*.225, -.05, .80), (18, s*48, 0))
    b += [tube('mu', [(0, -.312, .553), (s*.07, -.310, .525), (s*.16, -.27, .535), (s*.225, -.22, .60), (s*.20, -.225, .635)], .02, 'Ink', 7, radii=[.028, .034, .022, .012, .004], smooth_pts=2) for s in (-1, 1)] + [lathe_ring('mn', .066, .010, 'Brass', (.105, -.262, .765), (90, 0, 0), 20, 6, (1, 1, 1)), tube('mc', [(.165, -.255, .74), (.25, -.24, .56), (.20, -.27, .30)], .005, 'Brass', 5, smooth_pts=3)]
    b += [lathe('ht', [(0, 0), (.205, 0), (.215, .012), (.20, .026), (.135, .028), (.128, .045), (.138, .25), (.142, .275), (.13, .285), (0, .285)], G, (.02, .0, .885), (-6, 9, 0), 28, angle=40), lathe('hb', [(.134, .032), (.139, .036), (.142, .085), (.136, .09)], 'Enamel_Coral', (.02, 0, .885), (-6, 9, 0), 28)]
    b += [plate([(s*x, z) for x, z in ((0, -.025), (.14, -.075), (.14, .075), (0, .025))], .05, 'Enamel_Coral', (0, -.235, .43), c=.018) for s in (-1, 1)] + [sphere('bt', .032, 'Enamel_Coral', (0, -.28, .43), u=10, v=7)] + [sphere('bu', .020, 'Gold', (0, -.285+.012*k, .31-.085*k), (1, .6, 1), u=8, v=6) for k in (0, 1)]
    # the mask somebody drew on
    for s in (-1, 1): b += [ring(.054, .088, .012, 'Ink', (s*.105, -.232, .765), (0, 0, s*18), 16, .003)] + [tube('wk', [(s*.13, -.285, .62+.025*k), (s*.27, -.225, .63+.055*k)], .006, 'Ink', 5) for k in (-1, 0, 1)]
    P += turn(b, (0, 0, 1.18)); done('Founder', P, .25, 28, ground=0)

if want('DepositWall'):   # 2.6 m wide, 3.1 m tall, some boxes already visited
    reset(); random.seed(12); W, H = 2.6, 3.1; P = [cb((W+.24, .34, .16), 'Marble_Black', (0, -.13, .08), c=.02, hide='+y -z'), plate(notch(W+.16, H+.10, .08), .02, 'Marble_Black', (0, 0, H/2+.15), c=.005)]
    P += [cb((.14, .34, H), 'Wood_Gloss', (s*(W/2+.03), -.15, H/2+.14), c=.025, hide='+y -z') for s in (-1, 1)] + [cb((W+.30, .42, .12), 'Brass', (0, -.18, H+.18), c=.03, hide='+y'), cb((W+.12, .36, .16), 'Marble_Black', (0, -.16, H+.32), c=.03, hide='+y'), text('PRIVATE', .13, .02, 'Enamel_Mustard', (0, -.34, H+.315), .004)]
    cols, rows = 5, 7; bw, bh = (W-.10)/cols, (H-.06)/rows; opened = {(1, 2), (3, 3), (0, 5), (4, 1), (2, 4)}; P.append(field(W-.04, H, 'Velvet_Red', (0, -.02, .14)))
    for i in range(cols+1): P.append(cb((.035, .28, H), 'Wood_Walnut', (-W/2+.05+i*bw, -.14, H/2+.14), c=0, hide='+y -z +z'))
    for j in range(rows+1): P.append(cb((W-.08, .28, .035), 'Wood_Walnut', (0, -.14, .17+j*bh), c=0, hide='+y +x -x'))
    for i in range(cols):
        for j in range(rows):
            x, z = -W/2+.05+bw*(i+.5), .17+bh*(j+.5); D = [plate(rect(bw-.045, bh-.045), .035, 'Brass', c=.012), plate(rect(bw-.10, bh-.10), .010, 'Enamel_Plum', (0, -.035, 0), c=.004, side=False), stud(.030, 'Chrome', (bw*.22, -.044, 0), n=8), disc(.022, .010, 'Enamel_Mustard', (bw*.22-.085, -.044, 0), n=8, c=0), plate(rect(.11, .055), .008, 'Marble_Cream', (-bw*.16, -.044, bh*.16), c=0), text(str(101+(rows-1-j)*cols+i), .030, .003, 'Ink', (-bw*.16, -.052, bh*.16), .0003, res=1) if (i*3+j*2) % 5 == 0 else plate(rect(.07, .008), .002, 'Ink', (-bw*.16, -.052, bh*.16), c=0, side=False)]
            if (i, j) in opened:
                h = bw/2-.02; D += [plate(rect(bw-.045, bh-.045), .006, 'Enamel_Plum', (0, .0, 0), (0, 0, 180), .002)]; turn(D, (h, 0, 0)); turn(D, (x-h, -.285, z), (0, 0, -R(80, 118)))
            else: turn(D, (x, -.265, z))
            P += D
    at = lambda c: (-W/2+.05+bw*(c[0]+.5), -.15, .17+bh*c[1]+.02)
    x, y, z = at((1, 2)); P += sum([bundle((x+R(-.02, .02), y, z+.03+.054*k), R(-8, 8)) for k in range(4)], [])
    x, y, z = at((3, 3)); P += [sphere('tb', .085, 'LeatherTan', (x, y, z+.08), (1, .8, 1), u=12, v=8), sphere('th', .070, 'LeatherTan', (x, y-.02, z+.20), u=12, v=8), sphere('tm', .030, 'Canvas', (x, y-.085, z+.185), u=8, v=6)] + [sphere('te', .026, 'LeatherTan', (x+s*.055, y, z+.262), u=8, v=6) for s in (-1, 1)] + [sphere('ty', .010, 'Ink', (x+s*.028, y-.082, z+.215), u=6, v=4) for s in (-1, 1)] + [sphere('tl', .036, 'LeatherTan', (x+s*.06, y-.08, z+.032), (1, 1.4, 1), u=8, v=6) for s in (-1, 1)]
    x, y, z = at((0, 5)); P += [lathe('gj', [(0, 0), (.07, 0), (.08, .03), (.08, .14), (.06, .17), (.06, .19)], 'Glass', (x, y, z), n=14), sphere('fs', .032, 'Enamel_Coral', (x+.01, y, z+.09), (1.5, .6, 1), u=10, v=7), plate([(-.03, -.03), (0, 0), (-.03, .03)], .01, 'Enamel_Coral', (x-.035, y, z+.09), c=.002)]
    x, y, z = at((4, 1)); P += [xform(cb((.30, .11, .07), 'Enamel_Mustard', c=.01), (x, y-.04*k, z+.04+.072*k), (0, 0, R(-12, 12))) for k in range(3)]
    x, y, z = at((2, 4)); P += [tube('bn', [(x-.10, y-.02, z+.10), (x-.05, y-.03, z+.045), (x+.04, y-.03, z+.04), (x+.11, y-.02, z+.09)], .03, 'Plastic_Yellow', 7, radii=[.010, .030, .030, .010], smooth_pts=3)]
    P += [o for k in range(5) for o in bundle((R(-.9, .9), -.48-R(0, .3), .027), R(0, 180))]; done('DepositWall', P, .25, 24, ground=0)
