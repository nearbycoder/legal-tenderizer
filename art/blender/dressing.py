"""Lobby set dressing: evidence of two raccoons moving in. Object names and origins are used by SceneBuilder.Dress.
Blender +X lands on Unity -X, so things that reach sideways towards a neighbour are built towards -X here."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from sets import text
from deco import *
reset(); random.seed(8); S = {}; R = random.uniform
def up(o, loc, rz=0): return xform(o, loc, (-90, 0, rz))                 # lay a -Y piece flat, facing up
def turn(P, loc=(0,0,0), rot=(0,0,0)):
    for o in P: xform(o, loc, rot)
    return P
def bundle(loc, rot=(0,0,0), k=1.0): return turn([cb((.31*k, .135*k, .052*k), 'Money', c=.008*k), cb((.055*k, .139*k, .056*k), 'Paper', c=0, hide='+x -x')], loc, rot)

# ---- confetti under Gus's chute: a mound of single-sided scraps plus curls of shredded note
PARTY = ('Enamel_Coral', 'Enamel_Mustard', 'Enamel_Cream', 'Money', 'Money', 'Money', 'Leaf', 'Leaf', 'Enamel_Teal'); bms = {m: bmesh.new() for m in set(PARTY)}
for i in range(2850):
    r = abs(random.gauss(0, .60)); a = random.random()*6.283; h = .62*math.exp(-(r/.62)**2*1.3); x, y, z = r*math.cos(a)*1.25, r*math.sin(a), h*R(.80, 1.04)+R(.004, .02)
    if h < .05: z = R(.004, .018)
    sx, sy = R(.018, .036), R(.032, .064); t = .62 if h > .05 else .14; q = Euler((random.gauss(0, t), random.gauss(0, t), random.random()*6.28)).to_matrix(); b = bms[random.choice(PARTY)]; f = b.faces.new([b.verts.new(Vector((x, y, z))+q @ Vector((u*sx, v*sy, R(-.004, .004)))) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
P = []
for m, b in bms.items(): me = bpy.data.meshes.new('c'); b.to_mesh(me); b.free(); P.append(link(me, 'c', m))
for i in range(34):
    a = R(0, 6.28); r = R(.05, 1.0); h = .62*math.exp(-(r/.62)**2*1.3)+.03; V = []; n = 6; w = .012; th = R(0, 6.28); rr = R(.04, .08)
    for k in range(n+1): u = k/n*4.6; V += [(r*math.cos(a)*1.25+math.cos(th)*w*s*0+rr*math.cos(u+th), r*math.sin(a)+rr*math.sin(u+th), h+.05*k/n+s*w) for s in (-1, 1)]
    for fl in (0, 1): P.append(raw(V, [(2*k, 2*k+2, 2*k+3, 2*k+1) if fl else (2*k, 2*k+1, 2*k+3, 2*k+2) for k in range(n)], 'Money', 180))
S['Confetti'] = P+[lathe('core', [(0, .50), (.18, .45), (.36, .32), (.52, .15), (.64, .03), (.68, 0)], 'Leaf_Dark', scale=(1.25, 1, 1), n=24, angle=180)]

# ---- boombox, 0.86 m wide
B = [cb((.86, .24, .40), 'Plastic_Red', (0, 0, .23), c=.035, seg=2), plate(cut(.80, .34, .03, 0, .23), .015, 'Plastic_Black', (0, -.118, 0), c=.008), cb((.80, .20, .03), 'Chrome', (0, 0, .025), c=.008), tube('h', [(-.36, 0, .42), (-.36, 0, .55), (-.30, 0, .60), (.30, 0, .60), (.36, 0, .55), (.36, 0, .42)], .018, 'Chrome', 8, smooth_pts=3), cb((.34, .045, .045), 'Rubber', (0, 0, .60), c=.015), tube('an', [(.37, .07, .42), (.56, .07, .92)], .006, 'Chrome', 6), sphere('at', .012, 'Chrome', (.56, .07, .92), u=8, v=6)]
for s in (-1, 1):
    x = s*.27; B += [arc([(.118, 0), (.120, -.022), (.128, -.03), (.142, -.03), (.150, -.022), (.152, 0)], 'Chrome', 0, 360, 28, (x, -.132, .205)), lathe('sp', [(0, .030), (.018, .028), (.034, .018), (.040, .004), (.09, .018), (.104, .026), (.118, .016)], 'Gunmetal', (x, -.132, .205), (90, 0, 0), 28), lathe('cp', [(0, .042), (.018, .038), (.030, .026)], 'Chrome', (x, -.132, .205), (90, 0, 0), 14)] + [stud(.007, 'Chrome', (x+.135*math.cos(a), -.162, .205+.135*math.sin(a)), n=6) for a in (.8, 2.35, 3.9, 5.5)]
    B += [disc(.030, .03, 'Chrome', (s*.34, -.133, .365), n=14, c=.006), disc(.020, .02, 'Chrome', (s*.265, -.133, .365), n=12, c=.005)]
B += [plate(cut(.21, .15, .015, 0, .215), .022, 'Chrome', (0, -.13, 0), c=.006), plate(cut(.185, .125, .010, 0, .215), .006, 'Screen_Dark', (0, -.150, 0), c=.002), plate(rect(.15, .085, 0, .215), .006, 'Tape', (0, -.154, 0), c=.002), plate(rect(.13, .035, 0, .232), .004, 'Enamel_Coral', (0, -.159, 0), c=.001)] + [disc(.016, .005, 'Plastic_Black', (x, -.159, .202), n=10, c=.001) for x in (-.035, .035)]
B += [plate(rect(.20, .042, 0, .375), .012, 'Screen_Dark', (0, -.13, 0), c=.003)] + [plate(rect(.010, .008+.006*((i*5) % 5), -.085+i*.019, .36+.003*((i*5) % 5)), .004, 'Glow_Mint' if i % 3 else 'Glow_Amber', (0, -.141, 0), c=.0005) for i in range(10)] + [cb((.036, .03, .020), 'Chrome' if i != 2 else 'Plastic_Yellow', (-.088+i*.044, -.14, .115), c=.004, hide='+y') for i in range(5)] + [cb((.05, .05, .022), 'Chrome', (-.15+i*.06, 0, .435), c=.005, hide='-z') for i in range(4)]
S['Boombox'] = B

# ---- archive boxes. The first stack tops out at 0.94 m, where the boombox stands
def abox(w, d, h, loc, rz, label=None, lid=True, mat_='Cardboard'):
    L = [cb((w, d, h-.012), mat_, (0, 0, (h-.012)/2), c=.008, hide='-z'+(' +z' if not lid else ''))]
    if lid: L += [cb((w+.026, d+.026, .10), mat_, (0, 0, h-.05), c=.010, hide='-z'), plate(rect(.07, d+.03), .003, 'Tape', (0, 0, h-.002), (-90, 0, 0), .001)]
    for s in (0, 180): L += turn([plate(cut(.13, .045, .022, 0, h*.60), .004, 'Ink', (0, -d/2, 0), c=.001)] + ([plate(rect(w*.50, h*.24, 0, h*.30), .004, 'Paper', (0, -d/2, 0), c=.001), plate(rect(w*.50, .018, 0, h*.30+h*.12-.012), .006, 'Enamel_Coral', (0, -d/2, 0), c=.001), text(label, h*.085, .003, 'Ink', (0, -d/2-.004, h*.275), .0005, res=1)] if label and s == 0 else []), rot=(0, 0, s))
    return turn(L, loc, (0, 0, rz))
P = abox(.80, .60, .52, (0, 0, 0), 5, 'TAXES 19-97') + abox(.64, .52, .42, (-.04, .0, .52), -9, 'EVIDENCE') + abox(.62, .56, .46, (-.84, .10, 0), -16, 'RECEIPTS') + abox(.46, .34, .26, (-.82, .08, .46), 12, 'SNACKS', lid=False)
F = [cb((.016, .28, .25), random.choice(('Paper_Old', 'Cardboard', 'Paper', 'Pink')), (-.17+i*.043, 0, .15+R(0, .03)), (0, R(-9, 9), 0), .003, '-z') for i in range(8)] + [cb((.014, .06, .05), ('Enamel_Coral', 'Enamel_Mustard', 'Enamel_Teal')[i % 3], (-.15+i*.085, -.08+.05*(i % 4), .31), c=.003, hide='-z') for i in range(4)]
S['Boxes'] = P+turn(F, (-.82, .08, .46), (0, 0, 12))+[up(plate(rect(.21, .29), .003, 'Paper', c=.001), (-.42, -.46, .002), 24), up(plate(rect(.21, .29), .003, 'Paper_Old', c=.001), (-.30, -.52, .004), -12)]+bundle((.10, -.44, .03), (0, 0, 35))

# ---- the planning table: blueprints, a cardboard vault, coffee, torch, crime snacks
H = .80; T = [cb((1.74, .78, .05), 'Wood_Oak', (0, 0, H-.025), c=.014), cb((1.66, .70, .07), 'Wood_Walnut', (0, 0, H-.08), c=.01)]
for s in (-1, 1): T += [cb((.07, .05, .86), 'Wood_Walnut', (s*.66, q*.17, .37), (q*22, 0, 0), .012) for q in (-1, 1)] + [cb((.05, .42, .05), 'Wood_Walnut', (s*.66, 0, .30), c=.01)]
T.append(tube('st', [(-.66, 0, .30), (.66, 0, .30)], .018, 'Brass', 8))
bp = [up(plate(rect(.94, .62), .004, 'Plastic_Blue', c=.001), (0, 0, 0)), up(plate(rect(.90, .012, 0, .27), .0015, 'Paper', c=.0004), (0, 0, .004))]
ln = lambda w, h, x, y, rz=0: up(plate(rect(w, h), .0015, 'Paper', c=.0004), (x, y, .0045), rz)
for k in range(4): q = .44-.10*k; bp += [ln(q, .005, -.20, s*q/2) for s in (-1, 1)] + [ln(.005, q, -.20+s*q/2, 0) for s in (-1, 1)]     # the vault, from above
bp += [ln(.005, .5, .10, 0), ln(.30, .005, .28, .16), ln(.30, .005, .28, .06), ln(.22, .005, .24, -.04)] + [up(arc([(.055, 0), (.055, -.0015), (.062, -.0015), (.062, 0)], 'Paper', 0, 360, 18), (.28, -.16, .0045))] + [up(plate([(-.05, -.008), (.05, -.008), (.05, .008), (-.05, .008)], .003, 'Enamel_Coral', c=.0005), (-.20, 0, .005), a) for a in (45, -45)] + [up(plate(rect(.035, .009), .002, 'Enamel_Coral', c=.0005), (.02-.058*i, -.22+.048*i, .005), -40) for i in range(4)]
T += turn(bp, (-.14, -.02, H), (0, 0, 5)) + [tube('rl', [(.32, -.33, H+.022), (.36, .31, H+.022)], .022, 'Plastic_Blue', 10)]
# model vault: cardboard box, round bottle-cap door, sugar-cube money
mv = [cb((.30, .24, .20), 'Cardboard', (0, 0, .10), c=.006, hide='-z'), cb((.33, .27, .016), 'Cardboard', (0, 0, .208), c=.004), disc(.075, .016, 'Chrome', (0, -.12, .10), n=18, c=.005), disc(.05, .008, 'Plastic_Red', (0, -.136, .10), n=14, c=.003), plate(rect(.07, .010), .006, 'Chrome', (0, -.143, .10), (0, 35, 0), .002), plate(rect(.07, .010), .006, 'Chrome', (0, -.143, .10), (0, -55, 0), .002), text('VALT', .035, .003, 'Ink', (0, -.121, .185), .0005, res=1), plate(rect(.05, .245), .003, 'Tape', (.08, 0, .216), (-90, 0, 0), .001)]
T += turn(mv, (.60, .12, H), (0, 0, -14)) + sum([bundle((.50+.05*i+R(-.01, .01), -.10-.035*(i % 2), H+.008), (0, 0, R(-40, 40)), .22) for i in range(5)], [])
# paper cups, torch, pizza, two chess-piece raccoons
for x, y in ((-.72, -.22), (-.60, -.28)): T += [lathe('cup', [(.030, 0), (.042, .105), (.046, .108), (.046, .114), (.040, .120), (0, .120)], 'Plastic_White', (x, y, H), n=16), lathe('sl', [(.0345, .030), (.0415, .082)], 'Enamel_Coral', (x, y, H), n=16)]
T += turn([cyl('tb', .024, .16, 'Plastic_Yellow', (0, 0, .0), (0, 90, 0), .004, 1, 14), lathe('th', [(.024, 0), (.040, .035), (.042, .06), (.036, .06)], 'Plastic_Black', (.08, 0, 0), (0, 90, 0), 14), lathe('tl', [(0, .055), (.036, .055)], 'Glow_Warm', (.08, 0, 0), (0, 90, 0), 14, angle=180), cb((.03, .014, .012), 'Plastic_Red', (0, 0, .024), c=.003)], (-.36, .31, H+.042), (0, 0, -22))
T += turn([cb((.36, .36, .038), 'Cardboard', (0, 0, .019), c=.006), cb((.36, .36, .012), 'Cardboard', (0, .175, .19), (74, 0, 0), .004), up(plate([(-.09, .13), (0, -.15), (.09, .13)], .012, 'Enamel_Mustard', c=.004), (.02, 0, .038), 20), up(plate([(-.095, .13), (.095, .13), (.09, .16), (-.09, .16)], .018, 'Wood_Oak', c=.006), (.02, 0, .038), 20)] + [up(disc(.018, .004, 'Plastic_Red', n=10, c=.001), (x, y, .050), 0) for x, y in ((.03, .06), (-.02, .02), (.03, -.03))], (-.66, .13, H), (0, 0, 12))
for x, y, m in ((-.30, .03, 'Fur_Grey'), (-.20, -.06, 'Fur_Mid')): T += turn([lathe('pc', [(0, 0), (.020, 0), (.020, .006), (.011, .014), (.009, .034), (.016, .042), (.017, .054), (.010, .066), (0, .068)], m, n=12), *[plate([(s*.006, .060), (s*.016, .058), (s*.015, .076)], .004, m, (0, -.001, 0), c=.001) for s in (-1, 1)], plate(rect(.026, .008, 0, .050), .004, 'Ink', (0, -.015, 0), c=.001)], (x, y, H+.005))
S['Table'] = T

# ---- duffel with more notes than zip
P = []; n, k = 20, 22; L, W_, HH = 1.14, .46, .40; V = []
for i in range(n+1):
    t = i/n*2-1; s = max(0, 1-abs(t)**5)**(1/3.2); sag = .03*math.sin(i*1.9)
    for j in range(k):
        a = 2*math.pi*j/k; c, q = math.cos(a), math.sin(a); e = 2/2.7; y = W_/2*(.55+.45*s)*math.copysign(abs(c)**e, c); z = HH/2+HH/2*(.62+.38*s)*math.copysign(abs(q)**e, q)-(sag if q > .3 else 0); V.append((t*L/2, y*(1+.05*math.cos(2*a+i)), max(.004, z)))
V2 = V+[(-L/2-.008, 0, HH/2), (L/2+.008, 0, HH/2)]; c0, c1 = len(V), len(V)+1
F = [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)] + [(c0, (j+1) % k, j) for j in range(k)] + [(c1, n*k+j, n*k+(j+1) % k) for j in range(k)]
o = raw(V2, F, 'Velvet', 180); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); P.append(o)
ztop = lambda x: max(v[2] for v in V[round((x/(L/2)+1)/2*n)*k:][:k]); zl = [(x, .115*math.sqrt(max(0, 1-(x/.36)**2)), ztop(x)+.004) for x in [-.36+.09*i for i in range(9)]]; loop = zl+[(x, -y, z) for x, y, z in reversed(zl[1:-1])]
P += [tube('zp', loop, .013, 'Brass', 6, closed=True), up(plate([(x, y) for x, y, z in loop], .012, 'Ink', c=.002), (0, 0, HH-.040))]
for i in range(13): P += bundle((R(-.28, .28), R(-.04, .04), HH+.01+.016*(i % 4)), (R(-34, 34), R(-34, 34), R(0, 180)))
def strap(x, w=.045):
    i = round((x/(L/2)+1)/2*n); rg = [Vector(v) for v in V[i*k:(i+1)*k]]; c = Vector((0, 0, HH/2)); A = []
    for v in rg: d = Vector((0, v.y, v.z-HH/2)).normalized()*.008; A += [(v.x-w/2, v.y+d.y, max(.006, v.z+d.z)), (v.x+w/2, v.y+d.y, max(.006, v.z+d.z))]
    o = raw(A, [(2*j, 2*((j+1) % k), 2*((j+1) % k)+1, 2*j+1) for j in range(k)], 'LeatherTan', 180)
    if sum((p.normal.y*p.center.y) for p in o.data.polygons) < 0: o.data.flip_normals()
    return o
P += [strap(-.285), strap(.285)]
for s in (-1, 1): P += [tube('hd', [(-.285, s*.215, .30), (-.25, s*.24, .40), (-.12, s*(.17), .52), (.12, s*(.17), .52), (.25, s*.24, .40), (.285, s*.215, .30)], .015, 'LeatherTan', 8, smooth_pts=3), cb((.09, .012, .05), 'Brass', (-.285, s*.236, .27), c=.004), cb((.09, .012, .05), 'Brass', (.285, s*.236, .27), c=.004)]
P += [cb((.34, .035, .18), 'Velvet', (0, -.235, .17), (0, 0, 0), .025, '+y', 2), cb((.35, .016, .05), 'LeatherTan', (0, -.256, .245), c=.006, hide='+y'), stud(.014, 'Brass', (0, -.262, .238), n=8)] + sum([bundle((.50+.10*i, -.34+.12*(i % 2), .028), (0, 0, 40*i+14)) for i in range(2)], [])
S['Duffel'] = P

# ---- potted palm: feathered fronds in a deco planter
P = [lathe('pt', [(0, 0), (.20, 0), (.22, .03), (.22, .06), (.24, .08), (.29, .36), (.33, .38), (.33, .44), (.30, .45), (.28, .40), (0, .40)], 'Marble_Cream', n=16, angle=30), lathe('pb', [(.268, .24), (.278, .25), (.288, .30), (.283, .31)], 'Brass', n=16, angle=30), lathe('so', [(0, .425), (.15, .42), (.285, .40)], 'Soil', n=14)]
P += [turn([plate([(-.022, .10), (.022, .10), (.045, .22), (0, .26), (-.045, .22)], .012, 'Brass', (0, -.252, 0), c=.004)], rot=(0, 0, 22.5+45*i))[0] for i in range(8)]
for i, (x, y, h) in enumerate(((0, 0, .55), (.07, .05, .42), (-.06, .06, .46))): P.append(tube('tk', [(x, y, .38), (x*1.3, y*1.3, .38+h*.6), (x*1.8, y*1.5, .38+h)], .03, 'Wood_Walnut', 7, radii=[.040, .030, .020]))
for i in range(13):
    a = i*2.399; ring_ = i % 3; ln = (1.02, .86, .70)[ring_]*R(.92, 1.06); el = (1.15, .75, 1.35)[ring_]; base = Vector((.08*math.cos(a), .08*math.sin(a), .72+.10*ring_)); spine = []
    for q in range(8):
        t = q/7; ang = el-1.9*t**1.4*(1 if ring_ != 2 else .7); spine.append(base.copy() if q == 0 else spine[-1]+Vector((math.cos(a)*math.cos(ang), math.sin(a)*math.cos(ang), math.sin(ang)))*ln/7)
    P.append(tube('sp', spine, .008, 'Leaf_Dark', 4, radii=[.013*(1-q/7*.8) for q in range(8)])); side = Vector((-math.sin(a), math.cos(a), 0)); V = []; F = []
    for q in range(1, 8):
        for sg in (-1, 1):
            for hlf in (0, .5):
                if q == 7 and hlf: continue
                p = spine[q] if not hlf else (spine[q]+spine[q+1])/2; f = (spine[min(7, q+1)]-spine[q-1]).normalized(); tt = (q+hlf)/7; lf = .34*math.sin(math.pi*(.12+.80*tt))+.05; d = (side*sg*.9+f*.75+Vector((0, 0, -.10-.25*tt))).normalized(); tip = p+d*lf+Vector((0, 0, -.08*lf)); mid = p+d*lf*.45+Vector((0, 0, .02)); wv = f*.030; b = len(V); V += [p-f*.006, mid-wv, mid+wv, tip]; F += [(b, b+1, b+2), (b+1, b+3, b+2)]
    for fl in (0, 1): P.append(raw(V, [tuple(reversed(q)) for q in F] if fl else F, 'Leaf' if ring_ != 1 else 'Leaf_Dark', 180))
for o in P:
    for v in o.data.vertices: k = 1.22+.34*min(1, max(0, (v.co.z-.42)/.4)); v.co.x *= k if v.co.z > .46 else 1.22; v.co.y *= k if v.co.z > .46 else 1.22; v.co.z = v.co.z*1.22 if v.co.z < .46 else .5612+(v.co.z-.46)*1.75
    o.data.update()
S['Palm'] = P

# ---- the way in: bent grille, duct, crowbar, knotted rope
fr = lambda w, h: rect(w, h, 0, 3.6); A, C = fr(1.36, 1.06), fr(1.06, .78); D = [(x*.94, 3.6+(z-3.6)*.92) for x, z in C]; q = [(x, -.12, z) for x, z in A]+[(x, -.12, z) for x, z in C]+[(x, .045, z) for x, z in D]+[(x, .18, z) for x, z in A]
V = [raw(q, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]+[(12+i, 12+(i+1) % 4, (i+1) % 4, i) for i in range(4)], 'Steel'), raw(q, [(4+i, 4+(i+1) % 4, 8+(i+1) % 4, 8+i) for i in range(4)]+[(8, 9, 10, 11)], 'Ink')] + [stud(.026, 'SteelDark', (sx*.60, -.12, 3.6+sz*.46), n=6) for sx in (-1, 1) for sz in (-1, 0, 1)]
rx, ry = lambda z: .11+.05*math.sin(z*2.1), lambda z: -.225-.025*math.sin(z*1.3+1)
V += [tube('rp', [(.1, .04, 3.34), (.1, -.12, 3.27)]+[(rx(z), ry(z), z) for z in (3.0, 2.6, 2.2, 1.8, 1.4, 1.0, .6, .25)]+[(.20, -.32, .03), (.40, -.40, .025), (.46, -.22, .025), (.30, -.12, .025), (.16, -.26, .03)], .021, 'Rope', 8, smooth_pts=3)]
for z in (2.75, 2.12, 1.5, .88): V += [lathe_ring('kn', .030, .026, 'Rope', (rx(z), ry(z), z+dz), (t, 14*dz/.02, 0), 10, 6, (1, 1, 1)) for dz, t in ((.018, 24), (-.018, -20))]
g = [cb((1.12, .035, .05), 'Steel', (0, 0, z), c=.010) for z in (0, -.84)]+[cb((.05, .035, .89), 'Steel', (x, 0, -.42), c=.010) for x in (-.54, .54)]+[cb((1.04, .010, .055), 'SteelDark', (0, 0, -.09-i*.083), (35, 0, 0), .003) for i in range(9)]; o = join(g, 'g'); o.data.transform(Matrix.Translation((-.02, -.15, 3.20)) @ Matrix.Rotation(math.radians(-21), 4, 'Y') @ Matrix.Rotation(math.radians(14), 4, 'X')); V.append(o)
V += turn([tube('cb', [(0, 0, 0), (0, 0, .62), (.02, 0, .70), (.08, 0, .73)], .014, 'Plastic_Red', 8, smooth_pts=2), cb((.05, .012, .035), 'Plastic_Red', (.10, 0, .725), (0, 20, 0), .004)], (-.56, -.15, 3.92), (6, 38, 0))
S['Vent'] = V

# ---- velvet rope: the rope runs to a post 1.6 m away
S['Post'] = [lathe('p', [(0, 0), (.165, 0), (.172, .012), (.165, .030), (.10, .042), (.050, .062), (.028, .10), (.024, .16), (.024, .80), (.034, .82), (.034, .84), (.028, .86), (.028, .91), (.046, .93), (.046, .95), (.030, .965), (.036, .99), (.050, 1.015), (.046, 1.045), (.026, 1.066), (0, 1.072)], 'Gold', n=24, angle=50), lathe_ring('rg', .040, .008, 'Brass', (0, 0, .885), (0, 0, 0), 14, 6, (1, 1, 1))]
pts = [Vector((-.05-1.5*i/14, 0, .895-.30*math.sin(math.pi*i/14))) for i in range(15)]; S['Rope'] = [tube('r', pts[1:-1], .034, 'Velvet_Red', 10)]
for a, b in ((0, 1), (14, 13)): d = (pts[b]-pts[a]).normalized(); S['Rope'].append(tube('e', [pts[a], pts[a]+d*.03, pts[a]+d*.035, pts[a]+d*.12, pts[a]+d*.13], .03, 'Gold', 10, radii=[.012, .012, .036, .040, .034]))
objs = [join(p, n) for n, p in S.items()]
for o in objs: bake([o], .3, 20, ground=0); print('DRESS', o.name, tris(o))
export('Dressing', objs, 'Props')
