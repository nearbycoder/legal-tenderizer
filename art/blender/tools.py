"""Held tools. Origins, grips and the nozzle line up with ViewModel.cs: don't move them. Run: blender -b -P art/blender/tools.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
def fin(name, groups, ao=.10, views=(), close=(), **kw):
    objs = pack(groups); bake_ao(objs, ao, 40); ship(name, objs, 'Player')
    if views: sheet(name, views, (800, 640), **kw)
    fp(name+'_fp', name, objs, extra=close)

if want('Bucket'):   # origin = handle grip, hangs down
    reset(); P = []; top, h = -.20, .27; R_ = random.Random(7); n = 56
    wall = lambda z: .1135+(.1500-.1135)*(z-(top-h+.02))/(h-.03)          # outside radius at height z
    prof = [(0, top-h+.006), (.092, top-h+.006), (.098, top-h), (.107, top-h), (.112, top-h+.005), (.1135, top-h+.02), (wall(-.425), -.425), (wall(-.422)+.0035, -.420), (wall(-.416)+.0035, -.414), (wall(-.410), -.409), (wall(-.372), -.372), (wall(-.298), -.298), (wall(-.262), -.262), (wall(-.258)+.0035, -.256), (wall(-.252)+.0035, -.250), (wall(-.246), -.245), (wall(top-.020), top-.020), (wall(top-.012), top-.012), (.1515, top-.004)]
    b = lathe('b', prof, 'Enamel_Coral', n=n); b.data.materials.append(mat('Enamel_Cream'))
    for i, p in enumerate(b.data.polygons): p.material_index = 1 if i//n == 10 else 0
    P += [b, lathe('in', [(.1520, top-.003), (wall(top-.016)-.0055, top-.016), (wall(-.35)-.0050, -.35), (wall(top-h+.034)-.0050, top-h+.034), (.098, top-h+.019), (0, top-h+.017)], 'Enamel_Cream', n=n)]
    P.append(torus('rim', .1545, .0062, 'Gunmetal', (0, 0, top), n=n, k=9))
    # lapped seam down the back with rivets
    P.append(sweep('seam', [(0, wall(z)+.0012, z) for z in (top-h+.022, -.428, -.418, -.406, -.262, -.252, -.240, top-.008)], [(-.011, -.002), (-.009, .0018), (.009, .0018), (.011, -.002)], 'Enamel_CoralDark', up=(0, 1, 0))); P += [rivet(.0042, (0, wall(z)+.0025, z), (0, 1, -.13), 'Steel', 7) for z in (-.440, -.385, -.335, -.285, -.228)]
    # forged ears, each with two rivets and a hooked bail end
    ez = top-.036
    for s in (-1, 1):
        w = wall(ez)+.0008; pl = prism('ear', [(-.030, -.016), (-.022, -.024), (.022, -.024), (.030, -.016), (.030, .002), (.016, .020), (.011, .030), (-.011, .030), (-.016, .020), (-.030, .002)], .0055, 'Brass', bv=.0016, seg=1)
        deform(pl, lambda v: Vector(((wall(ez+v.z)+.003)*math.cos(v.x/w)-v.y, (wall(ez+v.z)+.003)*math.sin(v.x/w), ez+v.z))); xform(pl, rot=(0, 0, 0 if s > 0 else 180)); P.append(pl)
        P += [rivet(.0048, (s*w*math.cos(a), s*w*math.sin(a), ez-.008), (s*math.cos(a), s*math.sin(a), 0), 'Steel', 8) for a in (-.135, .135)]
        P.append(tube('eye', [(s*(w+.003), 0, ez+.012), (s*(w+.013), -.009, ez+.016), (s*(w+.017), 0, ez+.018), (s*(w+.013), .009, ez+.016)], .0036, 'Brass', 7, True, smooth_pts=2))
        P.append(tube('hk', [(s*.1650, 0, ez+.030), (s*.1655, 0, ez+.016), (s*.1620, 0, ez+.008), (s*.1575, 0, ez+.012), (s*.1580, 0, ez+.020)], .0046, 'SteelDark', 8, smooth_pts=3, radii=[.0048, .0048, .0046, .0044, .0030]))
    pts = [(-.1650, 0, ez+.030), (-.1640, 0, top+.055), (-.128, 0, -.050), (-.070, 0, -.005), (0, 0, 0), (.070, 0, -.005), (.128, 0, -.050), (.1640, 0, top+.055), (.1650, 0, ez+.030)]; P.append(tube('h', pts, .0048, 'SteelDark', 9, smooth_pts=5))
    P.append(lathe('grip', [(.006, -.0605), (.0125, -.0600), (.0150, -.0560), (.0158, -.050), (.0150, -.046), (.0138, -.044), (.0150, -.041), (.0172, -.020), (.0176, 0), (.0172, .020), (.0150, .041), (.0138, .044), (.0150, .046), (.0158, .050), (.0150, .0560), (.0125, .0600), (.006, .0605)], 'Wood_Oak', (0, 0, 0), (0, 90, 0), 20))
    P += [torus('gr', .0142, .0016, 'WoodDark', (x, 0, 0), (0, 90, 0), 16, 5) for x in (-.044, .044)]+[cyl('gc', .0085, .004, 'Brass', (s*.0620, 0, -.0025), (0, 90+s*8, 0), .001, 1, 12) for s in (-1, 1)]
    # struck brass medallion on the front
    mz = -.335; w = wall(mz); P += [cyl('em', .050, .011, 'Brass', (0, -w-.002, mz), (97.5, 0, 0), .0032, 2, 36), disc(.0425, 'Enamel_Cream', (0, -w-.0080, mz), (0, -1, -.131), 28), torus('et', .0425, .0018, 'Gold', (0, -w-.0078, mz), (97.5, 0, 0), 28, 5)]
    g = text('$', .060, .0035, 'Enamel_Coral', res=3); xform(g, (0, 0, 0), (7.5, 0, 0)); xform(g, (0, -w-.0092, mz)); P.append(g)
    for i in range(12): a = TAU*i/12; P.append(rivet(.0026, (.0462*math.cos(a), -w-.0077-.0462*math.sin(a)*.131, mz+.0462*math.sin(a)), (0, -1, -.13), 'Gold', 6))
    fin('Bucket', {'Bucket': P}, views=[((.42, -.68, .12), (0, 0, -.22)), ((-.50, .55, .25), (0, 0, -.22))], close=[((.10, .40, .25), (0, 0, -.02)), ((.45, .20, .20), (0, 0, -.16))])

if want('Shovel'):   # along -Y; origin = D-grip
    reset(); P = []; R_ = random.Random(2)
    # ash shaft with a slight swell, burnt lettering, cord-wrapped hold for the left hand
    P.append(lathe('shaft', [(0, .110), (.0155, .110), (.0158, .20), (.0150, .34), (.0158, .46), (.0166, .55), (.0160, .68), (.0168, .84), (.0185, .93), (0, .93)], 'Wood_Oak', (0, 0, 0), (90, 0, 0), 18))
    g = text('FINDERS  KEEPERS', .0195, .0012, 'WoodDark', res=1); P.append(deform(g, lambda v: Vector(((.0160-v.y)*math.sin(-v.z/.016-.42), -.318+v.x*.92, (.0160-v.y)*math.cos(-v.z/.016-.42)))))
    P.append(hose('wrap', [(0, -.465, 0), (0, -.545, 0), (0, -.625, 0)], .0208, 'LeatherTan', 17, .12, 14)); P += [lathe('wc', [(.0165, -.006), (.0205, -.0055), (.0225, -.002), (.0225, .002), (.0205, .0055), (.0165, .006)], 'Brass', (0, y, 0), (90, 0, 0), 18) for y in (-.463, -.627)]
    # forged D-grip: socket, two arms, turned crossbar
    gz = -.006; gy = .004; aw = .071
    P.append(lathe('sock', [(.0165, .205), (.0205, .203), (.0215, .196), (.0205, .188), (.0208, .130), (.0235, .105), (.0215, .090), (0, .086)][::-1], 'Gunmetal', (0, 0, 0), (90, 0, 0), 20)); P += [rivet(.0050, (.0205*math.cos(a), -y, .0205*math.sin(a)), (math.cos(a), 0, math.sin(a)), 'Brass', 8) for a, y in ((rad(60), .150), (rad(60), .178), (rad(240), .150))]
    for s in (-1, 1):
        P.append(tube('arm', [(s*.006, -.100, -.001), (s*.030, -.086, -.002), (s*.059, -.060, -.004), (s*aw, -.028, gz), (s*aw, gy, gz)], .01, 'Gunmetal', 10, smooth_pts=3, radii=[.0135, .0112, .0095, .0092, .0105])); P.append(cyl('boss', .0165, .013, 'Gunmetal', (s*aw, gy, gz), (0, 90, 0), .0035, 2, 18)); P.append(aim(lathe('nut', [(.0090, 0), (.0090, .003), (.0055, .0060), (0, .0068)], 'Brass', n=12), (s*(aw+.0062), gy, gz), (s, 0, 0)))
    P.append(lathe('bar', [(.0135, -.0655), (.0150, -.060), (.0170, -.030), (.0176, 0), (.0170, .030), (.0150, .060), (.0135, .0655)], 'Enamel_Mustard', (0, gy, gz), (0, 90, 0), 18)); P += [lathe('bg', [(.0160, -.0026), (.0188, -.0012), (.0188, .0012), (.0160, .0026)], 'Hazard_Black', (x, gy, gz), (0, 90, 0), 18) for x in (-.044, -.022, 0, .022, .044)]
    # pressed blade: frog, rolled treads, paint worn back to steel along the cutting edge
    B0, BL, BW = -.905, .345, .134
    def half(v): return BW*(.955+.045*min(1, v*5))*(1 if v < .56 else math.sqrt(max(0, 1-((v-.56)/.44)**2.15)))
    def zz(x, v): u = abs(x)/BW; fr = math.exp(-(x/.020)**2)*max(0, 1-v/.62)**.8; return -.006+.050*u**2.3*(1-.35*v)-.030*math.sin(v*math.pi*.62)+.014*fr+(.016*max(0, 1-v/.05)*(u > .22))
    def bl(a, v): u = a*2-1; v = 1-(1-v)**1.7 if v < .999 else .9997; u = math.copysign(abs(u)**.86, u); x = u*half(v); return Vector((x, B0-BL*v, zz(x, v)))
    nu, nv = 24, 22; b = grid('blade', bl, nu, nv, 'Enamel_Coral', ang=50, flip=True)
    so = b.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0062; so.offset = -1; apply_mods(b); P.append(smooth(b, 45))
    # sharpened steel lip following the cutting edge
    W = [(math.copysign(half(v), s), v) for s, vs in ((-1, [.26+.74*(1-(1-i/17)**2) for i in range(17)]), (1, [.26+.74*(1-(1-i/17)**2) for i in range(17, -1, -1)])) for v in vs]; W = [(x, min(v, 1)) for x, v in W]; O = [Vector((x, B0-BL*v)) for x, v in W]; V_, F_ = [], []
    for i, o in enumerate(O):
        t = (O[min(i+1, len(O)-1)]-O[max(i-1, 0)]).normalized(); q = Vector((-t.y, t.x)); q = q if q.dot(Vector((0, B0-BL*.5))-o) > 0 else -q; w_ = 1-.45*(1-min(1, i/4, (len(O)-1-i)/4))
        for ins, dz in ((.021*w_, .0002), (.0185*w_, .0017), (-.0006, .0013), (-.0058, -.0031), (-.0006, -.0075), (.0185*w_, -.0080), (.021*w_, -.0064)): p = o+q*ins; V_.append((p.x, p.y, zz(min(abs(p.x), BW), max(0, min(1, (B0-p.y)/BL)))+dz))
    for i in range(len(O)-1): F_ += [(i*7+k, i*7+(k+1) % 7, i*7+(k+1) % 7+7, i*7+k+7) for k in range(7)]
    F_ += [tuple(range(7)), tuple(range(len(V_)-7, len(V_)))]; P.append(mesh('lip', V_, F_, 'Steel', 35))
    for s in (-1, 1): P.append(tube('tread', [(s*x, B0+.0005, zz(s*x, 0)+.0015) for x in (.034, .060, .090, .112, .126)], .0062, 'Steel', 8, radii=[.0040, .0062, .0062, .0062, .0040]))
    g = text('$', .110, .0040, 'Enamel_Cream', res=3); P.append(deform(g, lambda v: Vector((-v.x, B0-.213-v.z, zz(v.x, (.213+v.z)/BL)+.0026-v.y*.6))))
    # blade socket running into the frog
    P.append(tube('neck', [(0, -.790, 0), (0, -.800, 0), (0, -.880, .001), (0, -.930, .004), (0, -.990, -.004), (0, -1.050, -.018)], .02, 'Gunmetal', 16, smooth_pts=2, radii=[.0195, .0215, .0235, .0245, .0165, .0040])); P.append(lathe('nr', [(.0185, -.005), (.0235, -.004), (.0245, 0), (.0235, .004), (.0185, .005)], 'Brass', (0, -.793, 0), (90, 0, 0), 18)); P += [rivet(.0052, (0, y, .0222), (0, 0, 1), 'Brass', 8) for y in (-.825, -.860)]+[rivet(.0055, (s*.033, -.945, zz(.033, .116)+.0005), (0, 0, 1), 'Brass', 8) for s in (-1, 1)]
    fin('Shovel', {'Shovel': P}, views=[((.75, -.15, .62), (0, -.62, 0)), ((.35, -1.55, .35), (0, -1.02, 0)), ((.30, .28, .22), (0, -.08, 0)), ((-.35, -1.45, -.45), (0, -1.0, 0))], close=[((-.28, -.18, .20), (0, -.02, 0)), ((-.35, -.40, .25), (0, -.55, 0))])

if want('Vacuum'):   # origin = rear top handle; nozzle toward -Y. The player sees the left flank (+X) and the tail.
    reset(); P = []; AZ = -.135; R_ = random.Random(5)
    def L(prof, m, n=36, ang=40, name='v'): return lathe(name, [(r, f) for r, f in prof], m, (0, 0, AZ), (90, 0, 0), n, angle=ang)      # (radius, forward)
    def S(a, f, r=0): return Vector((r*math.cos(rad(a)), -f, AZ+r*math.sin(rad(a))))                                                    # on the barrel; a=0 is the player's side, 90 is up
    def N(a): return Vector((math.cos(rad(a)), 0, math.sin(rad(a))))
    # --- tail: motor housing, bezel, turbine guard
    P += [L([(.088, -.170), (.094, -.172), (.1015, -.166), (.112, -.146), (.1165, -.118), (.1165, -.066), (.113, -.048), (.104, -.040), (.092, -.040)], 'Enamel_Teal', 48)]
    P += [L([(.0825, -.150), (.0828, -.181), (.087, -.187), (.094, -.187), (.0995, -.181), (.1005, -.170), (.096, -.164)], 'Brass', 48)]
    P += [L([(0, -.128), (.062, -.130), (.078, -.146), (.0840, -.152)], 'Gunmetal', 24)]
    for r in (.0345, .0585, .0820): P.append(torus('gd', r, .0021, 'Chrome', (0, .1815, AZ), (90, 0, 0), 36, 4))
    for i in range(8):   # swept guard wires
        a = 45*i; P.append(tube('gw', [Vector((rr*math.cos(rad(a+k)), .1815, AZ+rr*math.sin(rad(a+k)))) for rr, k in ((.016, 0), (.040, 13), (.062, 28), (.0815, 42))], .0023, 'Chrome', 5, smooth_pts=2))
    P += [L([(0, -.1905), (.0125, -.1895), (.0175, -.186), (.0185, -.178), (0, -.176)], 'Gold', 20), text('$', .020, .0035, 'Enamel_CoralDark', (0, .1905, AZ), (0, 0, 180), res=1)]
    P += [screw(.0042, S(a, -.1885, .0905), (0, 1, 0), 'Steel', n=8, roll=a) for a in range(30, 390, 60)]
    # fan, seen through the guard: eight twisted blades
    fan = [L([(0, -.170), (.010, -.169), (.0165, -.160), (.0165, -.146), (0, -.146)], 'Brass', 16)]
    def blade(u, v): rr = .014+.060*v; tw = rad(52-26*v); c = (u-.5)*(.020+.016*v); a = v*.22; x, y = c*math.cos(tw), c*math.sin(tw); return (rr*math.cos(a)-x*math.sin(a), .158+y, rr*math.sin(a)+x*math.cos(a))
    for i in range(8): b = grid('bl', blade, 2, 3, 'Enamel_Coral' if i % 2 else 'Enamel_Cream', .0016); xform(b, (0, 0, 0), (0, 45*i, 0)); xform(b, (0, 0, AZ)); fan.append(b)
    # cooling fins between motor and tank
    fz = [(.088, -.046)]
    for i in range(4): f = -.040+i*.0085; fz += [(.088, f), (.1065, f+.0008), (.1065, f+.0038), (.088, f+.0046)]
    P.append(L(fz+[(.088, -.002)], 'Gunmetal', 26))
    # --- glass tank full of swirling cash
    f0, f1 = .002, .146; gr = .094
    for f, s in ((f0, 1), (f1, -1)): P += [L([(.015, f-s*.004), (.1025, f-s*.0045), (.1025, f-s*.008), (.1065, f-s*.004), (.1065, f+s*.004), (.103, f+s*.008), (.0965, f+s*.009), (.0955, f+s*.002), (.015, f+s*.002)][::s], 'Brass', 36), L([(.0965, f+s*.006), (.0985, f+s*.0115), (.092, f+s*.0125)][::s], 'Rubber', 24)]
    GL = [L([(gr, f0+.004), (gr+.0012, f0+.03), (gr+.0012, f1-.03), (gr, f1-.004)], 'Glass', 40)]
    P.append(L([(.016, f0), (.0165, f0+.004), (.0165, f1-.004), (.016, f1)], 'Copper', 14)); P += [torus('cr', .0168, .0026, 'BrassDark', S(0, f0+.024+i*.032), (90, 0, 0), 10, 4) for i in range(4)]
    for a in (24, -36, 90, 156, 222):   # tie rods with acorn nuts
        P.append(cyl('tr', .0032, f1-f0+.018, 'Steel', S(a, (f0+f1)/2, .1015), (90, 0, 0), 0, n=6))
        for f, s in ((f0-.008, 1), (f1+.008, -1)): P.append(aim(lathe('an', [(.0058, 0), (.0058, .0045), (0, .0085)], 'Brass', n=6, angle=30), S(a, f, .1015), (0, s, 0)))
    cash = []
    for i in range(27):
        a = i*137.5+14; rr = .050+.034*((i*.5698) % 1); f = f0+.022+(f1-f0-.044)*((i*.7548) % 1); b = bill(.078, .036, curl(rr*1.05), 0, t=.0007)
        xform(b, rot=(R_.uniform(-24, 24), R_.uniform(-30, 30), R_.uniform(-14, 14))); xform(b, (0, -rr, 0)); xform(b, rot=(0, 0, a)); xform(b, rot=(90, 0, 0)); xform(b, (0, -f, AZ)); cash.append(b)
    # --- front shoulder, streamlined
    sh = [(.090, .152), (.1045, .156), (.1085, .164), (.1075, .178), (.099, .198), (.083, .217), (.068, .229), (.060, .236)]
    P.append(stripes(L(sh, 'Enamel_Teal', 48), 48, lambda i: i % 6 == 2, 'Enamel_Cream')); P.append(L([(.056, .232), (.0635, .233), (.067, .238), (.067, .252), (.0635, .257), (.054, .257)], 'Brass', 32))
    # --- ribbed hose into a gramophone horn
    P.append(hose('hs', [(0, -.246, AZ), (0, -.30, AZ-.004), (0, -.355, AZ-.005), (0, -.412, AZ)], .0485, 'Rubber', 10, .18, 14))
    P += [L([(.046, .402), (.0545, .403), (.0575, .408), (.0575, .420), (.0535, .426), (.044, .428)], 'Brass', 32), torus('jc', .0585, .0038, 'Enamel_Coral', S(0, .414), (90, 0, 0), 24, 5)]
    NP = 8; hr = lambda v: .041+.018*v+.066*v**2.6
    def horn(k, dz):
        def g(u, v): a = TAU*u; w = 1+.085*v**2.2*abs(math.cos(a*NP/2))-.05*v**2.2; r = (hr(v)-k)*w; return (r*math.cos(a), -(.424+.150*v-dz*v+.010*v**3*abs(math.cos(a*NP/2))), AZ+r*math.sin(a))
        return g
    P += [grid('ho', horn(0, 0), 48, 6, 'Brass', closed_u=True, ang=70), grid('hi', horn(.0030, .0015), 48, 6, 'Enamel_CoralDark', closed_u=True, ang=70, flip=True)]
    P.append(tube('rim', [horn(.0012, 0)(i/48, 1) for i in range(48)], .0044, 'Gold', 6, True))
    for i in range(NP): a = TAU*(i+.5)/NP; P.append(tube('rb', [Vector(horn(-.0016, 0)(((i+.5)/NP), v)) for v in (.06, .35, .62, .82, .97)], .0020, 'BrassDark', 5))
    # --- carry handle: rubber grip on cast brass arms, trigger under the index finger
    H = [(0, .068, -.030), (0, .070, -.006), (0, .058, .012), (0, .030, .0205), (0, -.005, .0225), (0, -.045, .0215), (0, -.090, .013), (0, -.130, -.008), (0, -.146, -.031)]
    P.append(tube('hd', H, .010, 'Brass', 12, smooth_pts=3, radii=[.0125, .0115, .0105, .0100, .0100, .0100, .0105, .0115, .0125]))
    P.append(hose('hg', [(0, .050, .0150), (0, .028, .0208), (0, -.005, .0225), (0, -.040, .0218), (0, -.064, .0188)], .0150, 'Rubber', 8, .10, 11, taper=lambda t: 1-.10*abs(2*t-1)**4))
    P += [torus('hc', .0135, .0030, 'Enamel_Coral', p, r, 12, 5) for p, r in (((0, .0525, .0142), (58, 0, 0)), ((0, -.0675, .0182), (102, 0, 0)))]
    P += [box('ft', (.034, .040, .012), 'Brass', (0, .072, -.0225), (-4, 0, 0), .005, 2), box('ff', (.032, .026, .016), 'Brass', (0, -.1485, -.0285), bv=.005, seg=2)] + [screw(.0042, (s*.011, .078, -.0165), (0, 0, 1), 'Steel', n=8) for s in (-1, 1)]
    P.append(tube('tr', [(0, -.062, .012), (0, -.072, .000), (0, -.068, -.012), (0, -.058, -.018)], .0048, 'Enamel_Coral', 7, smooth_pts=2, radii=[.0052, .0056, .0052, .0040]))
    # --- side foregrip for the left hand
    gx = Vector((-.43, .49, .72)).normalized(); gc = Vector((.127, -.297, -.190)); a0, a1 = gc-gx*.052, gc+gx*.050
    P.append(hose('fg', [a0, gc, a1], .0175, 'Rubber', 6, .10, 10)); P += [aim(lathe('fc', [(0, -.004), (.016, -.004), (.0205, .000), (.0205, .006), (.017, .010), (0, .012)], 'Brass', n=16), a1-gx*.002, gx), aim(lathe('fc', [(0, -.004), (.016, -.004), (.0205, .000), (.0205, .006), (.016, .012), (0, .015)], 'Brass', n=16), a0+gx*.002, -gx)]
    P.append(tube('fa', [a1+gx*.004, a1+gx*.018+Vector((-.004, .004, 0)), (.076, -.246, AZ+.004), (.058, -.245, AZ)], .0085, 'Brass', 10, smooth_pts=4, radii=[.0085, .0085, .0095, .012]))
    # --- instruments on the player's side
    def tag(o, a, f, r): return wrap(o, r, lambda da, x, rr: S(a+da, f-x, rr))
    d = Vector((.78, .46, .34)).normalized(); gp = S(8, -.103, .117); P += dial(.034, gp+d*.016, d, roll=0, needle=52, depth=.034)
    g = text('GULP', .0215, .005, 'Enamel_Cream'); P.append(deform(g, lambda v: S(47+v.x/.1150*57.3, -.1265+v.z, (.1166 if -.1265+v.z > -.118 else .1166-(-.118-(-.1265+v.z))*.16)-v.y*.8)))
    # leather belt with a brass buckle round the housing
    bf = -.0635; P.append(L([(.1155, bf-.0090), (.1188, bf-.0080), (.1196, bf), (.1188, bf+.0080), (.1155, bf+.0090)], 'LeatherTan', 40))
    P.append(tube('bk', [S(a, f, .1208) for a, f in ((24, bf-.0110), (25.5, bf-.0130), (32, bf-.0130), (38.5, bf-.0130), (40, bf-.0110), (40, bf+.0110), (38.5, bf+.0130), (32, bf+.0130), (25.5, bf+.0130), (24, bf+.0110))], .0034, 'Gold', 7, True)); P.append(tube('bp', [S(23.5, bf, .1230), S(32, bf, .1232), S(40.5, bf, .1232)], .0022, 'Gold', 6))
    led = [box('led', (.006, .010, .006), 'Glow_Mint', S(a, -.0835, .1168), (0, -a, 0), .002, 1) for a in (52, 59, 66, 73)]
    fin('Vacuum', {'Vacuum': P, 'Vac_Glass': GL, 'Vac_Fan': fan, 'Vac_Led': led, 'Vac_Cash': cash}, views=[((.52, .55, .22), (0, -.12, -.12)), ((.75, -.60, .25), (0, -.18, -.12)), ((0, .62, -.02), (0, 0, -.12)), ((.15, -1.0, .05), (0, -.2, -.13))], close=[((.35, .25, .25), (.02, -.05, -.06)), ((.35, -.75, .10), (.06, -.28, -.16))])
