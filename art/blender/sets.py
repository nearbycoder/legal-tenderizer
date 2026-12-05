"""Signage, the express elevator button and the ending sets. Object names and origins are used by SceneBuilder.Game.cs and Ending.cs.
Gold and Brass on anything called Sign_* is swapped for a glowing gold in the game, so sign trim that shouldn't light up is Copper."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from deco import *
OUT = os.environ.get('LT_PREVIEW', '/tmp'); ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None; MAIN = os.path.basename(sys.argv[sys.argv.index('-P')+1]) == 'sets.py' if '-P' in sys.argv else __name__ == '__main__'
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/Assets/Resources/Fonts/LilitaOne.ttf')
def want(n): return MAIN and (ONLY is None or n in ONLY)
def text(s, h, depth, m, loc=(0, 0, 0), bv=.006, sp=1.06, res=2):
    """Front-facing (-Y) extruded letters without backs, centred, cap height roughly h. They stand on y = loc.y."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = h/.70; cu.extrude = depth-bv; cu.bevel_depth = bv; cu.bevel_resolution = 0; cu.offset = -bv*.85; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = res; cu.space_character = sp; cu.fill_mode = 'FRONT'
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); active(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; me = o.data; me.transform(Matrix.Rotation(math.radians(90), 4, 'X')); me.materials.clear(); me.materials.append(mat(m))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=h*.004); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.y > depth-bv*1.2 for v in f.verts)], context='FACES'); bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_outer=True); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Translation(Vector(loc))); return smooth(o, 35)
def width(o): return max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices)
def notch(w, h, k):   # board outline with stepped corners
    w /= 2; h /= 2; q = [(w-2*k, -h), (w-2*k, -h+k), (w-k, -h+k), (w-k, -h+2*k), (w, -h+2*k)]; r = q+[(x, -z) for x, z in reversed(q)]; return r+[(-x, -z) for x, z in r]
def board(w, h, m, k=.12, back=.28, d=.10, trim='Copper', bulbs=0, br=.055):
    """Deco sign board hung on a wall `back` metres behind the sign's origin: trim, inset face, bulbs along the top and bottom."""
    P = [plate(notch(w, h, k), back+d, trim, (0, back, 0), c=.035), plate(notch(w-.16, h-.16, k), .04, m, (0, -d+.005, 0), c=.03, side=False)]
    if bulbs:
        n = int((w-5*k)/bulbs); P += [stud(br, 'Glow_Warm', (-(n-1)*bulbs/2+i*bulbs, -d-.005, s*(h/2-.02)), n=6, h=1, rings=1) for i in range(n) for s in (-1, 1)]
    return P

if want('Signs'):
    reset(); S = {}
    # small plaques that sit on the lobby machines
    def plaque(s, h, m='Enamel_Plum'): t = text(s, h, .03, 'Gold', (0, -.022, 0), .005); return [t, plate(notch(width(t)+h*1.5, h*1.75, h*.16), .035, 'Copper', (0, .02, 0), c=.01), plate(notch(width(t)+h*1.5-.05, h*1.75-.05, h*.16), .012, m, (0, -.012, 0), c=.006, side=False)]+[stud(h*.13, 'Glow_Warm', (sx*(width(t)/2+h*.42), -.02, 0), n=8, h=1) for sx in (-1, 1)]
    S['Sign_Plan'] = plaque('THE PLAN', .20); S['Sign_Finds'] = plaque('FINDS', .16, 'Enamel_TealDark')
    S['Sign_Teller'] = [text('INSERT', .13, .012, 'Glow_Mint', (0, 0, .13), .002), text('GOLDEN NOTE', .13, .012, 'Glow_Mint', (0, 0, -.08), .002)] + [plate([(s*(.34+i*.05), .09), (s*(.37+i*.05), .13), (s*(.34+i*.05), .17), (s*(.355+i*.05), .17), (s*(.385+i*.05), .13), (s*(.355+i*.05), .09)], .010, 'Glow_Mint', c=.001) for s in (-1, 1) for i in (0, 1, 2)]
    t = text('MAGPIES', .42, .10, 'Gold', (0, -.06, 0), .014); S['Sign_Magpies'] = [t]+board(width(t)+.9, .86, 'Enamel_TealDark', .08, .22, .06, bulbs=.26, br=.04)
    for s in (-1, 1):   # wings either side
        for i, (l, a) in enumerate(((.62, 8), (.54, 26), (.42, 46))): S['Sign_Magpies'].append(xform(plate([(0, -.05), (l, -.02), (l+.08, .05), (l*.6, .10), (0, .09)], .05-.012*i, ('Feather_White', 'Feather_Blue', 'Feather_Teal')[i], c=.02), (0, 0, 0), (0, -a, 0))); S['Sign_Magpies'][-1].data.transform(Matrix.Translation((width(t)/2+.50, -.02, -.12))); 
        if s < 0:
            for o in S['Sign_Magpies'][-3:]: o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()
    # the marquee on the end wall
    t = text('GILDED TRUST', 1.75, .22, 'Gold', (0, -.16, -.02), .05); w = width(t)+2.6; P = [t]+board(w, 2.56, 'Enamel_CoralDark', .24, .30, .16, 'Copper', .46, .085)
    P += [plate(notch(width(t)+1.3, 1.92, .16), .03, 'Enamel_Plum', (0, -.165, 0), c=.02, side=False)] + [wedge(.50, 1.02-.12*(abs(k-4) % 2), k*20+3, k*20+17, .24, 'Copper' if k % 2 else 'Enamel_CoralDark', 2, (0, .20, 1.26), .03) for k in range(9)]
    P += [disc(.47, .42, 'Gold', (0, .20, 1.40), n=20, c=.05), disc(.37, .04, 'Enamel_Plum', (0, -.21, 1.40), n=20, c=.02, side=False), text('GT', .36, .08, 'Gold', (0, -.24, 1.39), .012)]
    for s in (-1, 1): P += [plate([(s*a, b) for a, b in ((0, -.9), (.22, -.6), (.22, .6), (0, .9), (-.22, .6), (-.22, -.6))], .12, 'Copper', (s*(w/2+.05), -.05, 0), c=.05), plate([(s*a, b) for a, b in ((0, -.62), (.12, -.4), (.12, .4), (0, .62), (-.12, .4), (-.12, -.4))], .10, 'Glow_Amber', (s*(w/2+.05), -.12, 0), c=.04)]
    S['Sign_Trust'] = P
    # one board per level, with something of that level on it
    for i, (n, m) in enumerate((('PETTY CASH', 'Enamel_TealDark'), ('SAVINGS', 'Enamel_Plum'), ('BONDS', 'Marble_Black'), ('OFFSHORE', 'Enamel_TealDark'), ('FOUNDATION', 'Marble_Black'))):
        h = 1.0 if i < 4 else .88; t = text(n, h, .14, 'Gold', (0, -.10, 0), .03); w = width(t)+1.9; P = [t]+board(w, h+.72, m, .14, .28, .10, 'Copper', .36, .05)
        for s in (-1, 1):
            x = s*(w/2-.02)
            if i == 0: P += [disc(.52-.0, .20, 'Copper', (x, 0, 0), n=18, c=.04), disc(.40, .03, 'Wood_Walnut', (x, -.195, 0), n=18, c=.015, side=False), arc([(.14, -.215), (.15, -.25), (.23, -.25), (.24, -.215)], 'Copper', 48, 312, 10, (x, 0, 0)), cb((.07, .04, .60), 'Copper', (x, -.235, 0), c=.015, hide='+y')]
            elif i == 1: P += [plate([(x+s*a, b) for a, b in ((-.75, .74), (-.15, .66), (-.28, 1.28))], .12, 'Skin_Pink', (0, .02, 0), c=.05)] + [tube('tl', [(x, -.02, .0), (x+s*.2, -.06, .10), (x+s*.30, -.10, -.04), (x+s*.18, -.14, -.10), (x+s*.20, -.10, .10), (x+s*.48, -.06, .12)], .05, 'Skin_Pink', 6, smooth_pts=3)]
            elif i == 2: P += [tube('sh', [(x-.17, -.02, .2), (x-.17, -.02, .42), (x, -.02, .62), (x+.17, -.02, .42), (x+.17, -.02, .2)], .06, 'Steel', 8, smooth_pts=3), cb((.60, .26, .56), 'Copper', (x, -.03, 0), c=.06, hide='+y'), disc(.09, .02, 'Iron', (x, -.16, .04), n=10, c=.005), plate([(x-.035, -.16), (x+.035, -.16), (x+.02, .04), (x-.02, .04)], .02, 'Iron', (0, -.16, 0), c=.004)]
            elif i == 3: P += [tube('an', [(x, -.04, .58), (x, -.04, -.56)], .05, 'Copper', 8), tube('an', [(x-.24, -.04, .34), (x+.24, -.04, .34)], .045, 'Copper', 8), tube('an', [(x-.44, -.04, -.16), (x-.30, -.04, -.46), (x, -.04, -.58), (x+.30, -.04, -.46), (x+.44, -.04, -.16)], .055, 'Copper', 8, smooth_pts=3), lathe_ring('an', .11, .04, 'Copper', (x, -.04, .68), (90, 0, 0), 10, 5, (1, 1, 1))]
            else: P += [plate([(x+s*a, b) for a, b in ((-1.05, .70), (-.2, .62), (-.34, 1.34))], .12, 'Marble_Black', (0, .02, 0), c=.05), plate([(x+s*a, b) for a, b in ((-.84, .74), (-.36, .70), (-.44, 1.08))], .15, 'Copper', (0, .02, 0), c=.04), plate([(x+s*a, b) for a, b in ((-.28, 0), (-.04, -.15), (.24, .03), (.02, .15))], .06, 'Gem_Green', (0, -.08, 0), c=.03)]
        S[f'Sign_L{i}'] = P
    objs = [join(p, n) for n, p in S.items()]; bake(objs[:4], .06, 16); bake(objs[4:], .35, 20)
    for o in objs: print('SIGN', o.name, tris(o))
    export('Signs', objs, 'Props')

if want('Express'):   # deco elevator call plate. Hangs a little off the wall, so its box reaches back
    reset(); out = lambda w, h: [(-w/2, -h/2), (w/2, -h/2), (w/2, h*.28), (w*.34, h*.40), (w*.16, h*.5), (-w*.16, h*.5), (-w*.34, h*.40), (-w/2, h*.28)]
    B = [plate(out(.60, .92), .22, 'Marble_Black', (0, .20, 0), c=.03), plate(out(.54, .86), .055, 'Brass', (0, -.01, 0), c=.018), plate(out(.44, .76), .02, 'Enamel_Plum', (0, -.06, 0), c=.01, side=False)]
    B += [stud(.016, 'BrassDark', (x*.235, -.065, z), n=8) for x in (-1, 1) for z in (-.39, .20)] + [lathe('col', [(0, .0), (.185, .0), (.185, .02), (.17, .045), (.135, .05), (.13, .03), (0, .03)], 'Brass', (0, -.07, -.16), (90, 0, 0), 28), lathe('btn', [(0, .092), (.05, .088), (.095, .068), (.115, .035), (.115, .0)], 'Enamel_Coral', (0, -.10, -.16), (90, 0, 0), 28)]
    B += [arc([(.135, -.07), (.14, -.095), (.165, -.095), (.17, -.07)], 'Brass', 0, 180, 16, (0, 0, .155)), plate([(-.17, -.01), (.17, -.01), (.17, .01), (-.17, .01)], .03, 'Brass', (0, -.07, .155), c=.006), stud(.022, 'Brass', (0, -.095, .155), n=8)] + [xform(plate([(-.010, 0), (.010, 0), (0, .115)], .012, 'Enamel_Coral', c=.002), (0, 0, 0), (0, -32, 0))]; B[-1].data.transform(Matrix.Translation((0, -.095, .155)))
    G = [ring(.188, .212, .02, 'Glow_Warm', (0, -.06, -.16), n=28, c=.005), text('EXPRESS', .058, .012, 'Glow_Warm', (0, -.08, .085), .002)] + [stud(.011, 'Glow_Warm', (.118*math.cos(math.radians(a)), -.08, .155+.118*math.sin(math.radians(a))), n=6, h=.8) for a in (22, 56, 90, 124, 158)]
    o = [join(B, 'Express'), join(G, 'EGlow')]; bake(o, .12, 32); export('Express', o, 'Props')

if want('EndSet'):
    reset(); r = random.Random(4)
    # county photo wall, seen from 3.7 m in front
    B = [field(7, 2.9, 'Enamel_Teal', (0, .95, 1.1), edge=.1), field(7, .92, 'Enamel_TealDark', (0, .95, .18), edge=.08), mould([(.95, .0), (.90, .0), (.90, .16), (.93, .18), (.95, .18)], 7, 'WoodDark'), mould([(.95, 1.08), (.92, 1.085), (.92, 1.12), (.95, 1.125)], 7, 'Enamel_Mustard')]
    B += [flat for flat in ()] + [xform(field(7, 4.2, 'Lobby_Trim', edge=.4), (0, -2.9, 0), (-90, 0, 0))]
    for i in range(1, 12):
        z = i*.2; mj = i % 2 == 0; B.append(panel(6.6 if mj else 3.4, .016 if mj else .007, .008, 'Marble_Cream', (0, .95, z), c=.002))
        if mj: B += [text(str(int(z*100)), .085, .010, 'Marble_Cream', (x, .945, z+.068), .001) for x in (-1.62, 1.62)]
    st = [(R*math.sin(2*math.pi*i/10), R*math.cos(2*math.pi*i/10)) for i in range(10) for R in ((.30 if i % 2 == 0 else .135),)][::-1]; B += [disc(.40, .02, 'Enamel_TealDark', (0, .95, 1.56), n=28, c=.008), ring(.36, .40, .035, 'Enamel_Mustard', (0, .95, 1.56), n=28), plate(st, .05, 'Enamel_Mustard', (0, .95, 1.56), c=.03)] + [stud(.032, 'Enamel_Mustard', (.30*math.sin(2*math.pi*i/5), .91, 1.56+.30*math.cos(2*math.pi*i/5)), n=8) for i in range(5)] + [text('GCSD', .075, .012, 'Enamel_TealDark', (0, .90, 1.555), .001)]
    mug = join(B, 'MugWall')
    # cell, seen through the bars from 4.3 m
    C = [xform(field(5, 5, 'Stone_Floor', edge=.5), (0, -2.5, 0), (-90, 0, 0)), xform(field(5, 5, 'Stone_Dark', edge=.5), (0, 2.5, 3.0), (90, 0, 0))]
    def wall(M, hole=None):
        rows = 7; H = 3/rows; L = []
        L.append(field(5, 3, 'Iron_Cast', (0, .05, 0))) if not hole else None
        for j in range(rows):
            w = .92; off = .5*(j % 2)
            for k in range(-1, 6):
                x0, x1 = -2.5+w*(k+off), -2.5+w*(k+1+off); x0, x1 = max(-2.5, x0), min(2.5, x1)
                if x1-x0 < .1: continue
                parts = [(x0, x1)]
                if hole and abs((j+.5)*H-hole[1]) < hole[2]: parts = [(x0, min(x1, hole[0]-hole[3])), (max(x0, hole[0]+hole[3]), x1)]
                for a, b in parts:
                    if b-a > .09: L.append(panel(b-a-.02, H-.02, .05+r.uniform(0, .03), r.choice(('Stone_Wall', 'Stone_Wall', 'Stone_Dark')), ((a+b)/2, .05, H*(j+.5)), c=.03, side=True))
        for o in L: o.data.transform(M)
        return L
    C += wall(Matrix.Translation((0, 2.5, 0)), (0, 2.14, .42, .62)) + wall(Matrix.Translation((-2.5, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z')) + wall(Matrix.Translation((2.5, 0, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Z'))
    C += [cb((1.36, .16, .10), 'Stone_Warm', (0, 2.46, 1.68), c=.02, hide='+y'), cb((1.36, .14, .10), 'Stone_Warm', (0, 2.46, 2.60), c=.02, hide='+y')] + [cb((.10, .12, .9), 'Stone_Warm', (x, 2.47, 2.14), c=.02, hide='+y') for x in (-.64, .64)] + [cyl('wb', .026, .86, 'Iron', (x, 2.47, 2.14), bv=0, n=8) for x in (-.36, -.12, .12, .36)]
    G = [panel(1.24, .90, .02, 'Glow_Blue', (0, 2.60, 2.14), c=.005), disc(.17, .02, 'Glow_White', (.22, 2.575, 2.30), n=20, c=.005)]
    # bunk on chains
    bx, by = -1.95, 1.2; C += [cb((.98, 2.1, .09), 'Wood_Walnut', (bx, by, .52), c=.02), cb((.90, 2.02, .18), 'Canvas', (bx, by, .65), c=.06, seg=2), cb((.64, .42, .16), 'Paper', (bx, by+.72, .80), (4, 0, 6), .06, seg=2), cb((.96, 1.1, .10), 'Enamel_CoralDark', (bx, by-.40, .74), c=.04, seg=2), cb((.98, .16, .12), 'Enamel_Cream', (bx, by+.12, .745), c=.04, seg=2)]
    for yy in (by-.95, by+.95): C += [tube('ch', [(bx+.46, yy, .55), (-2.42, yy, 1.52)], .016, 'SteelDark', 6)] + [lathe_ring('l', .038, .013, 'Steel', (bx+.46-.94*t, yy, .55+.97*t), (0 if i % 2 else 90, 45, 0), 8, 4, (1, 1, 1)) for i, t in enumerate([k/9 for k in range(10)])] + [disc(.06, .03, 'Iron', (-2.43, yy, 1.52), (0, 0, 90), 8, .01)]
    # bucket, loo, tunnel behind the poster, tally marks, mouse hole
    C += [lathe('bk', [(0, .02), (.14, .02), (.185, .33), (.20, .345), (.19, .355), (.17, .34), (.13, .04), (0, .04)], 'Steel', (1.15, 2.15, 0), n=20), tube('bh', [(.965, 2.15, .34), (1.0, 2.05, .50), (1.15, 2.0, .55), (1.30, 2.05, .50), (1.335, 2.15, .34)], .010, 'SteelDark', 6, smooth_pts=2)]
    C += [lathe('loo', [(0, 0), (.17, 0), (.15, .10), (.13, .22), (.20, .36), (.235, .40), (.235, .43), (.17, .44), (.15, .36), (0, .30)], 'Plastic_White', (2.02, 1.55, 0), n=20, scale=(1.1, 1, 1)), cb((.18, .46, .36), 'Plastic_White', (2.36, 1.55, .62), c=.04, seg=2), cb((.22, .50, .05), 'Plastic_White', (2.35, 1.55, .82), c=.015), cb((.03, .10, .03), 'Chrome', (2.25, 1.42, .72), c=.008)]
    C += [disc(.36, .02, 'Iron', (1.62, 2.43, 1.02), n=14, c=.006), xform(plate([(-.30, -.42), (.30, -.42), (.30, .42), (-.30, .42)], .008, 'Paper_Old', c=.002), (1.72, 2.40, 1.22), (0, 9, 0)), xform(text('HANG', .10, .006, 'Enamel_Coral', (0, 0, .24), .001), (1.72, 2.385, 1.22), (0, 9, 0)), xform(text('IN THERE', .075, .006, 'Enamel_Coral', (0, 0, -.30), .001), (1.72, 2.385, 1.22), (0, 9, 0))]
    C += [xform(tube('br', [(-.2, 0, .10), (.2, 0, .13)], .016, 'WoodDark', 6), (1.72, 2.385, 1.22), (0, 9, 0))] + [xform(plate([(a*.10, b*.13) for a, b in ((-.6, -1), (.6, -1), (.8, 0), (1, 1.05), (.45, .72), (-.45, .72), (-1, 1.05), (-.8, 0))], .016, 'Fur_Grey', (0, 0, -.02), c=.006), (1.72, 2.385, 1.22), (0, 9, 0)), lathe('spoon', [(0, 0), (.035, .01), (.045, .05), (.03, .09), (.008, .12), (.008, .26), (.014, .28), (0, .285)], 'Steel', (1.5, 2.2, .03), (84, 0, 50), 10, (1, .35, 1))]
    for g in range(5):
        for k in range(4): C.append(panel(.016, .17, .008, 'Paper', (-2.02+g*.22+k*.040, 2.42, 1.66), (0, 4+r.uniform(-4, 4), 0), .002))
        if g < 4: C.append(panel(.20, .016, .010, 'Paper', (-1.96+g*.22, 2.42, 1.66), (0, -24, 0), .002))
    cell = join(C, 'Cell'); win = join(G, 'CellWindow')
    R = [cyl('br', .032, 2.9, 'Steel', (-2.4+i*.40, -2.4, 1.5), bv=0, n=12) for i in range(13)] + [cb((5, .09, .11), 'Gunmetal', (0, -2.4, z), c=.02) for z in (.10, 2.90)] + [cb((5, .05, .07), 'Gunmetal', (0, -2.4, z), c=.012) for z in (.30, 2.50)] + [stud(.028, 'Brass', (-2.4+i*.40, -2.42, z), n=6) for i in range(13) for z in (.30, 2.50)]
    R += [cb((.34, .16, .44), 'Brass', (1.2, -2.43, 1.15), c=.03), disc(.05, .02, 'Iron', (1.2, -2.51, 1.18), n=12, c=.004), plate([(1.18, 1.06), (1.22, 1.06), (1.21, 1.18), (1.19, 1.18)], .02, 'Iron', (0, -2.51, 0), c=.004)]
    def placard(n, a, b): return join([plate(cut(.54, .32, .03), .026, 'Iron', (0, .013, 0), c=.008), plate(cut(.51, .29, .025), .006, 'Marble_Black', (0, -.012, 0), c=.003, side=False), text('GILDED COUNTY', .030, .006, 'Marble_Cream', (0, -.016, .100), .0006, res=1), panel(.44, .004, .003, 'Brass', (0, -.016, .070), c=.001), text(a, .064 if len(a) < 9 else .045, .006, 'Marble_Cream', (0, -.016, .018), .001, res=1), text(b, .042, .006, 'Enamel_Mustard', (0, -.016, -.085), .0008, res=1)] + [stud(.008, 'Brass', (x, -.012, z), n=6) for x in (-.24, .24) for z in (-.13, .13)], n)
    pa, pb = placard('PlacardA', 'THE OTHER ONE', '1000000000'), placard('PlacardB', 'NICKEL', '0.05'); pa.location = (9, 0, 3); pb.location = (9, 0, 2.5); bars = join(R, 'Bars'); o = [mug, cell, win, bars, pa, pb]
    bake([mug], .5, 20); bake([cell, bars, win], .6, 24); bake([pa, pb], .05, 16)
    for x in o: print('END', x.name, tris(x))
    export('EndSet', o, 'Props')
