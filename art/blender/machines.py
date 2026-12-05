"""Lobby machines and the final vault door. Object names, pivots and sign faces are used by World.cs, Ending.cs and SceneBuilder.Game.cs. Run: blender -b -P art/blender/machines.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
def fin(name, groups, pivots=None, ao=.5, ground=0, views=(), size=(800, 640), moving=(), **kw):
    objs = pack(groups, pivots); still = [o for o in objs if o.name not in moving]; bake_ao(still, ao, 32, ground=ground)     # moving parts must not leave a baked shadow behind
    for o in objs:
        if o.name in moving: bake_ao([o], ao, 32, others=still)
    ship(name, objs, 'Props')
    if views: sheet(name, views, size, **kw)
    return objs

if want('VaultDoor'):  # round door 3.44 m across, swings away from the room about x=-1.82, y=0. Wheel spins about its own centre.
    reset(); CZ = 2.0; PX = -1.82; HZ = (-.65, .65)
    def L(prof, m, n=80, ang=35, name='l'): return lathe(name, prof, m, (0, 0, CZ), (-90, 0, 0), n, angle=ang)          # (radius, depth); list the bore from the back, then outwards
    def at(r, a, y=0): return Vector((r*math.cos(rad(a)), y, CZ+r*math.sin(rad(a))))
    F, D = [], []
    # ---- frame ring with hinge pockets cut out
    ringp = [L([(1.745, .12), (1.745, -.265), (1.775, -.335), (1.822, -.335), (1.834, -.300)], 'Steel'), L([(1.834, -.300), (1.841, -.320), (1.855, -.320), (1.863, -.285)], 'Gold'), L([(1.863, -.285), (2.018, -.285)], 'Enamel_TealDark'), L([(2.018, -.285), (2.026, -.322), (2.048, -.322), (2.072, -.290), (2.072, -.02)], 'Brass')]
    for o in ringp:
        bm = bmesh.new(); bm.from_mesh(o.data)
        for h in HZ:
            for e in (-.215, .215): g = [f for f in bm.faces if f.calc_center_median().x < -1.2]; bmesh.ops.bisect_plane(bm, geom=g+list({e_ for f in g for e_ in f.edges})+list({v for f in g for v in f.verts}), plane_co=(0, 0, CZ+h+e), plane_no=(0, 0, 1))
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < -1.2 and abs(f.calc_center_median().z-CZ-h) < .214], context='FACES')
        bm.to_mesh(o.data); bm.free()
    F += ringp
    F.append(arctext('ABSOLUTELY NO WITHDRAWALS', 1.941, .104, .018, 'Gold', (0, -.291, CZ), 90, sp=1.22, res=1))
    for a in range(-90, 270, 12):
        if 44 < a < 136 or any(abs(a-x) < 9 for x in (160.6, 199.4, 198, 162)): continue
        F += [hexbolt(.030, at(1.941, a, -.284), (0, -1, 0), 'Steel', 'Brass', a)]
    F += [wedge(1.756, 1.842, 15+30*i-3.2, 15+30*i+3.2, .030, 'Brass', (0, -.337, CZ), 1, .007) for i in range(12) if i not in (5, 6)]      # keepers the locking bolts shoot into
    # ---- wall plate, sill, lintel and corner fans
    hole = []
    for i in range(96):
        a = i*3.75; x, h = polar(1.80, a); inn = x < 0 and .45 < abs(h) < .85; hole.append((-2.03 if inn else x, CZ+h))
    pl = prism('wall', [(-3, 0), (3, 0), (3, 4), (-3, 4)], .17, 'Enamel_Plum', (0, .015, 0), bv=0, holes=[hole]); F.append(pl)
    F += [box('sill', (4.1, .26, .10), 'Gunmetal', (0, -.06, .05), bv=.018, seg=2), box('lint', (4.1, .20, .12), 'Gunmetal', (0, -.04, 3.94), bv=.018, seg=2)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = (sx*1.985, CZ+sz*1.90); a0 = {(1, 1): 180, (-1, 1): 270, (-1, -1): 0, (1, -1): 90}[(sx, sz)]
            for k in range(5): F.append(wedge(.22, .60-.025*abs(k-2)*2, a0+18*k, a0+18*k+18, .04, 'Brass' if k % 2 == 0 else 'Enamel_Teal', (c[0], -.085, c[1]), 1, .006, 1, .014))
            F += [wedge(0, .20, a0, a0+90, .07, 'Gold', (c[0], -.09, c[1]), 5, .014, 1), rivet(.035, (c[0]-sx*.075, -.122, c[1]-sz*.075), m='Steel', n=10)]
    # ---- hinge housings: jaws fixed to the frame, barrel and arm on the leaf
    for h in HZ:
        z = CZ+h
        for s in (-1, 1): F += [box('jaw', (.40, .47, .105), 'Gunmetal', (PX-.045, -.135, z+s*.262), bv=.030, seg=2), lathe('pin', [(0, .050), (.06, .046), (.085, .030), (.085, 0)][::-1] if s > 0 else [(0, -.050), (.06, -.046), (.085, -.030), (.085, 0)], 'Brass', (PX, 0, z+s*.314), n=16)]+[hexbolt(.026, (PX-.045+q*.145, -.372, z+s*.262), (0, -1, 0), 'Steel') for q in (-1, 1)]
        plan = [(-.185, .02), (-.185, -.16), (-.14, -.28), (-.02, -.375), (.16, -.415), (.70, -.415), (.76, -.385), (.76, -.29), (.26, -.29), (.165, -.13), (.165, .05), (.06, .16), (-.10, .14)]     # gooseneck seen from above
        arm = prism('arm', [(x, -y) for x, y in plan], .40, 'Steel', bv=.022, seg=2); xform(arm, (0, 0, 0), (90, 0, 0)); deform(arm, lambda v: Vector((v.x, v.y, v.z*(1-.30*max(0, min(1, v.x/.70)))))); xform(arm, (PX, 0, z)); D.append(arm)
        D += [prism('ap', [(-.25, -.150), (.20, -.112), (.24, -.07), (.24, .07), (.20, .112), (-.25, .150)], .035, 'Enamel_Teal', (PX+.47, -.425, z), bv=.012, seg=1), xform(frame('af', [(-.215, -.118), (.185, -.085), (.205, -.06), (.205, .06), (.185, .085), (-.215, .118)], [(-.010, -.002), (-.006, .008), (.006, .008), (.010, -.002)], 'Gold'), (PX+.47, -.4425, z))]+[hexbolt(.032, (PX+.47+q, -.440, z+w), (0, -1, 0), 'Chrome', 'Brass') for q, w in ((-.155, -.065), (-.155, .065), (.02, -.0), (.15, -.0))]
    # ---- leaf: stepped plug
    D += [L([(0, .16), (1.50, .16), (1.55, .11), (1.55, .02), (1.690, .02), (1.712, 0), (1.720, -.06)][::-1], 'SteelDark', 56, name='plug'), L([(1.720, -.06), (1.720, -.265), (1.695, -.300), (1.580, -.300), (1.560, -.275)][::-1], 'Steel')]
    D += [L([(1.225, -.262), (1.392, -.262), (1.400, -.272), (1.560, -.275)], 'Steel', 56), L([(1.200, -.240), (1.208, -.300), (1.232, -.318), (1.256, -.300), (1.262, -.262)], 'Brass', 72), L([(.905, -.215), (1.202, -.215)], 'Enamel_Teal', 64)]
    D += [L([(.780, -.300), (.800, -.345), (.832, -.372), (.866, -.372), (.892, -.345), (.905, -.215)], 'Brass', 72), L([(.18, -.350), (.40, -.342), (.585, -.330), (.596, -.316)], 'Steel', 56), L([(.596, -.316), (.606, -.300), (.780, -.300)], 'Hazard_Black', 56)]+[prism('dt', [(-.006, .640), (.006, .640), (.006, .740 if k % 5 == 0 else .700), (-.006, .740 if k % 5 == 0 else .700)], .010, 'Gold' if k % 5 == 0 else 'Enamel_Cream', (0, -.302, CZ), (0, k*6, 0), bv=0) for k in range(60)]
    for i in range(48):      # sunburst inlay
        a = i*7.5+3.75; D.append(wedge(.925, 1.185 if i % 2 else 1.120, a-(1.35 if i % 2 else .8), a+(1.35 if i % 2 else .8), .016, 'Gold' if i % 2 else 'Brass', (0, -.219, CZ), 1))
    D += ring(lambda i: rivet(.019, (.849, -.368, CZ), m='Gold', n=6), 36, 'Y', centre=(0, 0, CZ))
    D += ring(lambda i: rivet(.024, (1.640, -.298, CZ), m='Brass', n=6), 24, 'Y', centre=(0, 0, CZ))
    # ---- twelve locking bolts with guides and brass collars
    for i in range(12):
        a = 15+30*i; d = at(1, a)-at(0, a); t = Vector((-d.z, 0, d.x)); B = []
        B += [lathe('rod', [(.052, 1.27), (.052, 1.690), (.040, 1.708), (0, 1.708)], 'Chrome', n=14)]+[lathe('col', [(.050, z-w), (.074, z-w*.7), (.074, z+w*.7), (.050, z+w)], 'Gold', n=14) for z, w in ((1.285, .028), (1.548, .022))]
        B += [box('gd', (.200, .125, .18), 'Enamel_CoralDark', (0, .010, 1.415), bv=.022, seg=1)]+[hexbolt(.016, (s*.072, -.052, 1.415), (0, -1, 0), 'Steel') for s in (-1, 1)]
        for o in flatten(B): o.data.transform(Matrix.Translation((0, -.335, CZ)) @ Matrix.Rotation(rad(90-a), 4, 'Y'))
        D.append(B)
    # ---- three combination dials
    for a, ro in ((0, 35), (90, -50), (180, 110)):
        c = at(1.055, a); P = [lathe('db', [(.172, -.02), (.172, .016), (.160, .028), (.150, .026)], 'Gold', rot=(90, 0, 0), n=28), disc(.152, 'Hazard_Black', (0, -.0262, 0), (0, -1, 0), 28)]
        P += [prism('dt', [(-.0045, .112 if k % 5 else .098), (.0045, .112 if k % 5 else .098), (.0045, .140), (-.0045, .140)], .006, 'Enamel_Cream', (0, -.027, 0), (0, k*18, 0), bv=0) for k in range(20)]
        P += [knurl('dk', .088, .075, 'Steel', 12, .10, (0, -.062, 0), (90, 0, 0)), lathe('dc', [(.056, .095), (.052, .112), (0, .116)], 'Gold', rot=(90, 0, 0), n=16), box('dp', (.012, .010, .050), 'Enamel_Coral', (0, -.103, .060), (0, 0, 0), .003, 1)]
        for o in P: xform(o, rot=(0, ro, 0)); xform(o, (c.x, -.245, c.z))
        D += P+[prism('mk', [(-.024, .030), (.024, .030), (0, -.014)], .02, 'Enamel_Coral', (c.x, -.232, c.z+.190), bv=.004, seg=1)]
    # ---- the golden keyhole
    kz = CZ-1.030; sh = [(0, -.205), (.075, -.175), (.125, -.105), (.140, -.010), (.130, .085), (.165, .130), (.120, .165), (.065, .158), (0, .215), (-.065, .158), (-.120, .165), (-.165, .130), (-.130, .085), (-.140, -.010), (-.125, -.105), (-.075, -.175)]
    kh = [polar(.034, a, 0, .030) for a in range(-55, 236, 24)]+[(-.036, -.080), (.036, -.080)]
    big = [tuple(v) for v in ((x*1.0, y) for x, y in [tuple(q)[0::2] for q in curve([(x, 0, z) for x, z in sh], 3, True)])]
    K = [prism('k0', [(x*1.13, z*1.11) for x, z in big], .20, 'Enamel_CoralDark', (0, -.300, 0), bv=.016, seg=1), prism('k1', big, .05, 'Gold', (0, -.412, 0), bv=.013, seg=2, holes=[kh]), prism('k2', [(x*1.05, z*1.05) for x, z in kh], .02, 'Hazard_Black', (0, -.404, 0), bv=0)]
    K += [tube('kr', [(x*1.25, -.437, (z-.0)*1.16+.004) for x, z in kh], .0080, 'Gold', 6, True)]+[screw(.014, (x, -.436, z), m='Brass', n=10, roll=r) for x, z, r in ((-.092, -.070, 20), (.092, -.070, 80), (-.112, .128, 50), (.112, .128, 10))]+[aim(gem(.024, 'Gem_Red', 6), (0, -.440, .140), (0, -1, 0))]
    for o in flatten(K): xform(o, scale=(1.22, 1, 1.12)); xform(o, (0, 0, kz))
    D += K
    # ---- wheel: ship's-wheel handles, inlaid rim, coin boss
    wy = -.62; W = [cyl('sh', .075, .34, 'Chrome', (0, wy+.14, CZ), (90, 0, 0), .0, 1, 24), L([(0, -.40), (.125, -.40), (.150, -.385), (.150, -.355), (.175, -.330)], 'Gunmetal', 24)]
    W += [L([(.452, wy+.030), (.452, wy-.024), (.468, wy-.044), (.532, wy-.044), (.548, wy-.024), (.548, wy+.030), (.532, wy+.048), (.468, wy+.048), (.452, wy+.030)], 'Brass', 56, 40), L([(.480, wy-.0445), (.486, wy-.053), (.514, wy-.053), (.520, wy-.0445)], 'Steel', 56)]
    W += [L([(0, wy+.085), (.150, wy+.085), (.170, wy+.060), (.170, wy-.050), (.150, wy-.078), (.118, wy-.084), (.112, wy-.072), (0, wy-.070)][::-1], 'Brass', 36), L([(0, wy-.112), (.060, wy-.106), (.094, wy-.088), (.108, wy-.070)], 'Enamel_Coral', 28), text('$', .118, .022, 'Gold', (0, wy-.112, CZ), bv=.003, res=3)]
    for i in range(6):
        a = 60*i+30; sp = [lathe('sp', [(.050, .150), (.032, .215), (.036, .300), (.027, .350), (.029, .405), (.042, .458)], 'Brass', n=12), lathe('hd', [(.030, .540), (.040, .556), (.026, .572), (.026, .584), (.042, .625), (.044, .665), (.032, .704), (0, .720)], 'Wood_Gloss', n=12), lathe('hc', [(.041, .550), (.045, .560), (.028, .574)], 'Gold', n=12)]
        for o in sp: o.data.transform(Matrix.Translation((0, wy, CZ)) @ Matrix.Rotation(rad(90-a), 4, 'Y'))
        W += sp+[rivet(.018, at(.500, a, wy-.052), m='Gold', n=10)]
    o = fin('VaultDoor', {'DoorFrame': F, 'Door': D, 'Wheel': W}, {'Door': (PX, 0, 2), 'Wheel': (0, -.62, 2)}, moving=('Wheel',), views=[((0, -6.6, 1.7), (0, 0, 2), 42), ((3.2, -4.4, 2.4), (0, -.2, 2), 42), ((-2.4, -2.2, 2.2), (-1.4, -.2, 1.9), 40), ((.5, -2.3, 1.5), (0, -.3, 1.55), 45)], size=(1000, 800))
    d = next(q for q in o if q.name == 'Door'); w = next(q for q in o if q.name == 'Wheel'); M = Matrix.Translation((PX, 0, 2)) @ Matrix.Rotation(rad(60), 4, 'Z') @ Matrix.Translation((-PX, 0, -2))
    for q in (d, w): q.matrix_world = M @ q.matrix_world
    bpy.context.view_layer.update(); shoot(f'{OUT}/VaultDoor_open.png', (.9, -4.8, 1.9), (-.4, 0, 2), 34, (1000, 800))

if want('Teller'):     # gold-note prize machine, dressed like the best slot machine in the casino. Glowing text floats just in front of the screen at y -.495
    reset(); B, TB = [], []
    front = [(-.50, .18), (-.50, .90), (-.655, 1.05), (-.655, 1.17), (-.46, 1.50), (-.46, 2.43)]
    for s in (-1, 1):
        B.append(side('ck', [(.40, .18)]+front+[(.40, 2.43)], .085, 'Enamel_TealDark', s*.7075, bv=.014, seg=2))
        B.append(sweep('tr', [(s*.7075, y, z) for y, z in [(-.50, .185), (-.50, .895), (-.655, 1.045), (-.655, 1.175), (-.46, 1.505), (-.46, 2.425)]], [(-.052, -.010), (-.052, .010), (-.040, .022), (-.018, .022), (-.012, .014), (.012, .014), (.018, .022), (.040, .022), (.052, .010), (.052, -.010)], 'Gold', side=(1, 0, 0)))
        f = [frame('sf', [(x*w+cx, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))], [(-.022, -.004), (-.018, .012), (-.004, .018), (.010, .010), (.022, -.004)], 'Brass') for w, cx, z0, z1 in ((.30, -.01, 1.54, 2.32), (.34, -.03, .30, .86))]+[prism('sd', [(x, z+1.20) for x, z in star(.130)], .030, 'Gold', bv=.008, seg=1)]+[prism('ip', [(x*w+cx, z) for x, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))], .010, 'Enamel_Coral', bv=0) for w, cx, z0, z1 in ((.30, -.01, 1.54, 2.32), (.34, -.03, .30, .86))]+[text('$', .46, .026, 'Gold', (-.01, -.006, 1.93), res=2)]
        for o in f: B.append(xform(xform(o, rot=(0, 0, 90*s)), (s*.753, 0, 0)))
    # plinth with a brass kick rail
    B += [box('pl', (1.66, .94, .12), 'Gunmetal', (0, -.02, .06), bv=.022, seg=2), box('p2', (1.58, .98, .075), 'Gold', (0, -.02, .152), bv=.026, seg=2), box('bk', (1.40, .72, 2.26), 'Enamel_Teal', (0, .035, 1.30), bv=0)]
    # prize window
    B += [prism('lw', [(-.67, .18), (.67, .18), (.67, .92), (-.67, .92)], .16, 'Enamel_Teal', (0, -.385, 0), bv=.006, seg=1, holes=[[(x, z+.655) for x, z in rrect(.98, .32, .07, 5)]]), frame('wf', [(x, z+.655) for x, z in rrect(1.0, .34, .08, 5)], [(-.012, -.015), (-.010, .012), (.008, .030), (.034, .026), (.044, 0)], 'Gold', -.465)]
    B += [prism('wv', [(-.55, .46), (.55, .46), (.55, .85), (-.55, .85)], .004, 'Velvet_Red', (0, -.327, 0), bv=0), grid('gl', lambda u, v: ((u-.5)*1.0, -.458, .655+(v-.5)*.34), 1, 1, 'Glass'), box('wl', (.60, .02, .012), 'Glow_Warm', (0, -.40, .806), bv=0)]
    r = random.Random(5)
    for i, (x, z) in enumerate([(-.36, .515), (-.20, .515), (-.28, .568), (.20, .515), (.36, .515), (.28, .568), (.28, .515)]): o = prism('ig', [(-.072, -.026), (.072, -.026), (.056, .026), (-.056, .026)], .085, 'Gold', (x if i < 6 else .04, -.388, z), bv=.006, seg=1); B.append(o)
    for i in range(5): B += place(coin(.030, .009, 'Gold', '$', n=10, detail=0), (-.055+r.uniform(-.004, .004), -.395, .4995+.0095*i))+(place(coin(.030, .009, 'Gold', n=10, detail=0), (.125+r.uniform(-.004, .004), -.395, .4995+.0095*i)) if i < 2 else [])
    # payout tray
    B += [box('tb', (.94, .06, .22), 'Gunmetal', (0, -.485, .33), bv=.012, seg=1), box('th', (.80, .02, .13), 'Iron', (0, -.516, .345), bv=0), text('PRIZES', .046, .010, 'Gold', (0, -.530, .354), res=1)]+[side('tc', [(-.50, .235), (-.635, .262), (-.640, .300), (-.50, .300)], .030, 'Gold', s*.435, bv=.006, seg=1) for s in (-1, 1)]+[sweep('tl', [(-.43, 0, 0), (.43, 0, 0)], [(.48, .232), (.632, .258), (.645, .268), (.647, .300), (.632, .302), (.622, .276), (.48, .250)], 'Gold', side=(0, -1, 0))]
    # button deck
    K = [box('dk', (1.33, .05, .40), 'Enamel_Plum', (0, .020, 0), bv=.010, seg=1), frame('df', rrect(1.26, .325, .04, 3), [(-.010, -.002), (-.006, .008), (.006, .008), (.010, -.002)], 'Gold', -.005), prism('sm', rrect(.50, .135, .06, 5), .050, 'Gold', (0, -.018, -.050), bv=.014, seg=2), prism('s2', rrect(.40, .040, .019, 4), .010, 'Ink', (0, -.041, -.050), bv=0), text('GOLDEN NOTES ONLY', .038, .008, 'Gold', (0, -.008, .075), res=1)]
    for s in (-1, 1):
        for i, m in enumerate(('Enamel_Coral', 'Enamel_Mustard') if s < 0 else ('Plastic_Blue', 'Leaf')): x = s*(.365+.135*i); K += [lathe('bz', [(.056, -.004), (.056, .010), (.048, .016), (.044, .008)], 'Chrome', (x, 0, -.040), (90, 0, 0), 18), lathe('bt', [(.0435, .004), (.0435, .022), (.036, .032), (0, .035)], m, (x, 0, -.040), (90, 0, 0), 18)]
        K += [prism('ch', [(0, -.022), (.026, 0), (0, .022), (-.014, .022), (.012, 0), (-.014, -.022)], .010, 'Gold', (s*(.335+.045*i), -.006, .077), (0, 0 if s < 0 else 180, 0), 0) for i in range(5)]
    place(K, rot=(-30, 0, 0)); place(K, (0, -.553, 1.342)); B += K
    B += [sweep('rl', [(-.665, 0, 0), (.665, 0, 0)], [(.44, .895), (.50, .895), (.640, 1.030), (.655, 1.050), (.655, 1.165), (.640, 1.180), (.44, 1.150)], 'Enamel_Teal', side=(0, -1, 0)), cyl('rb', .022, 1.33, 'Gold', (0, -.662, 1.108), (0, 90, 0), 0, n=12)]
    # screen surround
    B += [box('sp', (1.33, .05, .95), 'Enamel_Teal', (0, -.405, 1.955), bv=.008, seg=1), frame('b1', [(x, z+1.92) for x, z in rrect(1.03, .61, .02, 2)], [(-.006, .01), (-.004, .070), (.010, .080), (.026, .062), (.040, .062)], 'Gunmetal', -.43), frame('b2', [(x, z+1.92) for x, z in rrect(1.11, .69, .04, 3)], [(-.004, .0), (-.002, .080), (.016, .094), (.040, .084), (.056, .040), (.060, 0)], 'Gold', -.43)]
    SC = [box('scr', (1.02, .02, .60), 'Screen_Dark', (0, -.478, 1.92), bv=0)]
    B += [prism('ws', [(x+.22*i, z+2.372) for x, z in star(.046 if i % 2 else .060)], .022, 'Enamel_Mustard', (0, -.436, 0), bv=.006, seg=1) for i in (-2, -1, 0, 1, 2)]+[screw(.016, (s*.625, -.431, z), (0, -1, 0), 'Brass') for s in (-1, 1) for z in (1.53, 2.38)]
    for s in (-1, 1):
        for i in range(8): q = bulb(.0165, (s*.7075, -.478, 1.56+.118*i), n=8); B.append(q[0]); TB.append(q[1])
    # marquee: cornice, sunburst arch, giant coin
    CZ = 2.33; R_ = .685; a0 = math.degrees(math.asin((2.50-CZ)/R_))
    B += [box('c1', (1.62, .98, .05), 'Gold', (0, -.02, 2.448), bv=.018, seg=2), box('c2', (1.50, .86, .05), 'Enamel_TealDark', (0, -.02, 2.495), bv=.012, seg=1)]
    arc = [polar(R_, a0+(180-2*a0)*i/28, 0, CZ) for i in range(29)]; B += [prism('mb', arc, .20, 'Enamel_Coral', (0, -.27, 0), bv=.012, seg=1)]
    B += [sweep('mr', [(x, -.27, z) for x, z in arc], [(-.115, -.012), (-.125, .006), (-.115, .030), (-.060, .040), (.060, .040), (.115, .030), (.125, .006), (.115, -.012)], 'Gold', side=(0, 1, 0))]
    B += [wedge(.30, .425, 18+12*i+1, 18+12*i+7, .012, 'Enamel_Mustard', (0, -.374, CZ), 1) for i in range(12)]
    B += [arctext('GOLD TELLER', .515, .104, .030, 'Enamel_Cream', (0, -.385, CZ), 90, sp=1.12, res=1)]; k = coin(.152, .050, 'Gold', '$', n=28, detail=1); place(k, rot=(90, 0, 0)); place(k, (0, -.405, 2.612)); B += k
    for i in range(13): q = bulb(.0165, (polar(.622, 17.5+145*i/12, 0, CZ)[0], -.372, polar(.622, 17.5+145*i/12, 0, CZ)[1]), n=8); B.append(q[0]); TB.append(q[1])
    # jackpot lever
    B += [lathe('lh', [(0, -.01), (.105, -.01), (.112, .010), (.100, .030), (.070, .036), (.062, .060), (0, .066)], 'Chrome', (.752, -.10, 1.18), (0, 90, 0), 28), tube('la', [(.790, -.10, 1.18), (.815, -.13, 1.30), (.822, -.20, 1.62)], .020, 'Chrome', 10, smooth_pts=4, radii=[.030, .022, .018]), sphere('lb', .058, 'Plastic_Red', (.822, -.212, 1.670), u=16, v=10), lathe('lc', [(.026, -.02), (.030, 0), (.024, .010)], 'Gold', (.822, -.206, 1.618), (14, 0, 0), 14)]
    fin('Teller', {'Teller': B, 'Screen': SC, 'TBulbs': TB}, ao=.30, floor=0, views=[((2.2, -6.6, 2.0), (0, 0, 1.5)), ((.35, -2.6, 2.6), (0, -.3, 2.5))], size=(700, 900))

if want('Finds'):      # museum cabinet. Finds stand at x -1.06+1.06c, y -.12, with their feet at z 2.62-.9r-.125
    reset(); B, G = [], []; WX = 1.62
    arch = [(-.345, -.265), (.345, -.265), (.345, .10)]+[(.345*math.cos(rad(a)), .10+.275*math.sin(rad(a))) for a in range(15, 180, 15)]+[(-.345, .10)]
    cells = [(-1.06+1.06*(i % 3), 2.62-.90*(i//3)) for i in range(9)]
    B += [cuts(prism('fp', [(-WX, .40), (WX, .40), (WX, 3.16), (-WX, 3.16)], .05, 'Wood_Gloss', (0, -.145, 0), bv=0, holes=[[(x+a, z+b) for a, b in arch] for x, z in cells]), x=[s*q for s in (-1, 1) for q in (.43, .63, 1.49)], z=[q-.90*i for i in range(3) for q in (3.04, 2.31)]), box('bk', (WX*2, .05, 2.78), 'WoodDark', (0, .155, 1.78), bv=0)]+[box('sd', (.06, .34, 2.78), 'Wood_Gloss', (s*(WX-.03), .005, 1.78), bv=.008, seg=1) for s in (-1, 1)]
    for i, (x, z) in enumerate(cells):
        A = [(x+a, z+b) for a, b in arch]; n = len(A); cx, cz = x, z+.03
        V_ = [(a, -.13, b) for a, b in A]+[(a, -.02, b) for a, b in A]+[(a, .115, b) for a, b in A]+[(cx+(a-cx)*.72, .128, cz+(b-cz)*.72) for a, b in A]+[(cx, .128, cz)]
        F_ = [(k*n+j, (k+1)*n+j, (k+1)*n+(j+1) % n, k*n+(j+1) % n)[::-1] for k in range(3) for j in range(n)]+[(3*n+j, 4*n, 3*n+(j+1) % n)[::-1] for j in range(n)]
        B += [mesh('nc', V_, F_, 'Velvet' if i % 2 else 'Velvet_Green', 50, False), frame('nf', A, [(-.014, -.006), (-.012, .014), (.002, .026), (.018, .020), (.026, .008), (.036, .006), (.040, -.004)], 'Gold', -.17)]
        B += [lathe('pk', [(.046, .030), (.052, .026), (.052, .002), (.044, -.004), (.036, .002)][::-1], 'Brass', (x, -.055, z+.345), n=14)]; G.append(disc(.038, 'Glow_Warm', (x, -.055, z+.343), (0, 0, -1), 12))
        lz = z-.125; B += [box('gl', (.60, .245, .014), 'Glass', (x, -.103, lz-.0075), bv=0), box('ge', (.612, .010, .020), 'Chrome', (x, -.227, lz-.0105), bv=.003, seg=1)]+[side('bc', [(.11, lz-.015), (-.185, lz-.015), (-.185, lz-.030), (.06, lz-.080), (.11, lz-.080)], .014, 'Brass', x+s*.235, bv=0) for s in (-1, 1)]
        B += [box('pq', (.205, .014, .064), 'Gold', (x, -.176, z-.352), bv=.005, seg=1), box('pi', (.185, .006, .046), 'Enamel_Cream', (x, -.183, z-.352), bv=0), text(f'No.{i+1}', .030, .004, 'Ink', (x, -.187, z-.352), res=1)]
    # fluted half columns with brass bases and capitals
    for x in (-1.60, -.53, .53, 1.60):
        c = lathe('cl', [(.060, z) for z in (.51, .75, 1.3, 1.8, 2.3, 2.83, 3.02)], 'Wood_Walnut', n=24); deform(c, lambda v: v if int(round(math.degrees(math.atan2(v.y, v.x))/15)) % 2 else Vector((v.x*.86, v.y*.86, v.z))); B.append(xform(smooth(c, 25), (x, -.165, 0)))
        for z0, s in ((.414, 1), (3.12, -1)): B.append(lathe('cb', [(.092, z0), (.092, z0+s*.034), (.076, z0+s*.046), (.084, z0+s*.062), (.084, z0+s*.076), (.066, z0+s*.090), (.060, z0+s*.112)][::s], 'Gold', (x, -.165, 0), n=16))
    # plinth with drawers, cornice with dentils, broken pediment round the sign
    B += [box('p0', (3.46, .50, .10), 'Gunmetal', (0, -.02, .05), bv=.018, seg=1), box('p1', (3.36, .42, .26), 'Wood_Gloss', (0, -.02, .21), bv=.012, seg=1), sweep('pm', dice([(-1.74, .18, .375), (-1.74, -.25, .375), (1.74, -.25, .375), (1.74, .18, .375)], .5, False), [(-.09, -.045), (-.030, -.045), (-.022, -.024), (-.006, -.010), (.004, .012), (-.004, .032), (-.020, .040), (-.09, .040)], 'Gold')]
    for x in (-1.08, 0, 1.08): B += [box('dr', (.94, .03, .175), 'Wood_Walnut', (x, -.238, .215), bv=.012, seg=2), torus('dh', .042, .0075, 'Gold', (x, -.268, .196), (78, 0, 0), 16, 6), rivet(.020, (x, -.252, .238), m='Gold', n=12)]
    B += [box('cn', (3.36, .36, .07), 'Wood_Gloss', (0, -.01, 3.185), bv=.010, seg=1), sweep('cm', dice([(-1.70, .18, 3.245), (-1.70, -.215, 3.245), (1.70, -.215, 3.245), (1.70, .18, 3.245)], .5, False), [(-.10, -.032), (-.012, -.032), (-.004, -.018), (.016, .002), (.030, .010), (.032, .030), (.022, .038), (-.10, .040)], 'Gold')]+[box('dn', (.060, .040, .040), 'Gold', (-1.60+3.2*i/24, -.200, 3.185), bv=0) for i in range(25)]
    B += [cuts(box('hp', (1.80, .16, .36), 'Enamel_TealDark', (0, -.09, 3.42), bv=.012, seg=1), x=[-.7, 0, .7], z=[3.34, 3.50]), frame('hf', [(x, z+3.42) for x, z in rrect(1.76, .33, .05, 3)], [(-.018, -.002), (-.014, .018), (.006, .032), (.026, .022), (.034, -.01)], 'Gold', -.17)]
    for s in (-1, 1):
        B += [prism('pd', [(s*.91, 3.28), (s*1.66, 3.28), (s*1.62, 3.32), (s*1.28, 3.40), (s*1.04, 3.50), (s*.91, 3.56)][::s], .14, 'Wood_Gloss', (0, -.09, 0), bv=.006, seg=1), sweep('ps', [(s*1.68, -.09, 3.315), (s*1.28, -.09, 3.405), (s*1.04, -.09, 3.505), (s*.94, -.09, 3.575)], [(-.10, -.012), (-.10, .010), (-.086, .026), (.086, .026), (.10, .010), (.10, -.012)], 'Gold', side=(0, 1, 0)), lathe('fn', [(.052, 3.28), (.052, 3.30), (.026, 3.325), (.040, 3.35), (.062, 3.395), (.048, 3.44), (.016, 3.465), (.022, 3.485), (0, 3.51)], 'Gold', (s*1.60, -.09, .02), n=16)]
    fin('Finds', {'Finds': B, 'FGlow': G}, ao=.30)
    if OUT != '/tmp':      # dress the shelves for the preview
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(MODELS, 'Props', 'Relics.fbx')); R_ = ['PocketWatch', 'LuckyPenny', 'Misprint', 'MoneyClip', 'PaidStamp', 'Piggy', 'Diamond', 'TopHat', 'KeeperBook']
        for o in set(bpy.data.objects)-old:
            if o.type == 'MESH': i = R_.index(o.name.split('.')[0]); o.location = (cells[i][0], -.12, cells[i][1])
            for s_ in o.material_slots if o.type == 'MESH' else (): s_.material = mat(s_.material.name.split('.')[0])
        sheet('Finds', [((1.6, -5.6, 2.2), (0, 0, 1.75)), ((-.5, -2.3, 2.75), (-.5, 0, 2.42)), ((2.6, -2.0, .9), (1.5, 0, .5)), ((2.4, -2.4, 3.9), (1.4, 0, 3.2))], (900, 760), floor=0)

if want('SkillBoard'): # the planning wall: the game paints 'Board', letters sit on the header
    reset(); w, h, cz = 5.6, 3.3, 2.45; B, L = [], []; hw, hh = w/2, h/2; out = [(p.x, p.y) for p in dice([(-hw, cz-hh, 0), (hw, cz-hh, 0), (hw, cz+hh, 0), (-hw, cz+hh, 0)], .42)]
    B += [box('bk', (w, .08, h), 'Wood_Walnut', (0, .085, cz), bv=0), frame('f1', out, [(-.085, -.002), (-.082, .030), (-.066, .044), (-.046, .040)], 'Gold', -.00), frame('f2', out, [(-.048, -.06), (-.048, .050), (-.030, .080), (.050, .096), (.100, .078), (.118, .040), (.118, -.11)], 'Wood_Gloss'), frame('f3', out, [(.018, .078), (.024, .098), (.044, .098), (.050, .078)], 'Gold')]
    P = [box('pl', (w-.16, .01, h-.16), 'Iron', (0, .012, cz), bv=0)]
    for a in (-1, 1):
        for b in (-1, 1): co = prism('cr', [(.135, .135), (-.30, .135), (-.285, .040), (-.10, -.015), (-.015, -.10), (.040, -.285), (.135, -.30)], .060, 'Gold', bv=.010, seg=2); xform(co, scale=(a, 1, b)); co.data.flip_normals() if a*b < 0 else None; B += [xform(co, (a*hw, -.092, cz+b*hh))]+[screw(.020, (a*(hw+x), -.122, cz+b*(hh+z)), (0, -1, 0), 'Brass', roll=40*a) for x, z in ((.075, .075), (-.21, .085), (.085, -.21))]
    # header plate with bulbs of brass, two gooseneck lamps
    hz = 4.26; B += [cuts(prism('hd', [(x, z+hz) for x, z in rrect(2.60, .42, .08, 4)], .15, 'Enamel_Plum', (0, -.105, 0), bv=.010, seg=1), x=[-.8, 0, .8], z=[hz-.1, hz+.1]), frame('hf', [(x, z+hz) for x, z in rrect(2.52, .34, .06, 4)], [(-.018, -.002), (-.012, .018), (.010, .030), (.034, .020), (.044, -.012)], 'Gold', -.18)]+[rivet(.022, (s*1.205, -.180, hz), m='Gold', n=12) for s in (-1, 1)]
    for x in (-1.75, 1.75):
        B += [lathe('lb', [(.070, -.01), (.070, .012), (.040, .030), (0, .034)], 'Brass', (x, -.06, cz+hh+.118), n=18), tube('lg', [(x, -.06, cz+hh+.13), (x, -.07, cz+hh+.36), (x, -.20, cz+hh+.54), (x, -.38, cz+hh+.52), (x, -.46, cz+hh+.42)], .018, 'Brass', 10, smooth_pts=4)]
        q = [lathe('ls', [(.205, -.122), (.216, -.118), (.212, -.092), (.196, -.056), (.160, -.016), (.112, .014), (.066, .032), (.052, .046), (.048, .074), (.036, .084), (0, .086)], 'Enamel_Coral', n=32, angle=70), lathe('li', [(0, .012), (.060, .010), (.128, -.012), (.194, -.068), (.206, -.118)], 'Enamel_Cream', n=28)]; q[1].data.flip_normals() if 0 else None; bl = sphere('bl', .062, 'Glow_Warm', (0, 0, -.045), u=14, v=10)
        for o in q+[bl]: xform(o, rot=(38, 0, 0)); xform(o, (x, -.475, cz+hh+.385))
        B += q; L.append(bl)
    # shelf: blueprints, mug of markers, coffee, magnifier, string
    sz = cz-hh-.118; B += [cuts(box('sh', (4.6, .30, .045), 'Wood_Gloss', (0, -.10, sz-.022), bv=.012, seg=2), x=[-2, -1, -.3, .1, 1.05, 1.5, 2], y=[-.20]), box('st', (4.62, .024, .030), 'Gold', (0, -.252, sz-.018), bv=.008, seg=1)]+[side('sb', [(.05, sz-.045), (-.22, sz-.045), (-.22, sz-.065), (-.02, sz-.20), (.05, sz-.20)], .045, 'Gold', x, bv=.010, seg=1) for x in (-1.9, 0, 1.9)]
    for i, (x, y, z, r, l, m) in enumerate(((-1.55, -.130, .042, .042, .72, 'Plastic_Blue'), (-1.50, -.050, .040, .040, .66, 'Paper'), (-1.53, -.092, .108, .040, .60, 'Enamel_Teal'))): B += [lathe('rp', [(r*.45, -l/2+.03), (r*.5, -l/2), (r, -l/2), (r, l/2), (r*.5, l/2), (r*.45, l/2-.03)], m, (x, y, sz+z), (0, 90, i*3-2), 18), lathe('rb', [(r*1.0, -.020), (r*1.07, -.018), (r*1.07, .018), (r*1.0, .020)], 'Enamel_Coral', (x+.10, y, sz+z), (0, 90, i*3-2), 18)]
    B += [lathe('mg', [(0, 0), (.058, 0), (.064, .008), (.064, .135), (.060, .140), (.055, .134), (.055, .02), (0, .02)], 'Enamel_Cream', (1.30, -.11, sz), n=22), torus('mh', .036, .010, 'Enamel_Cream', (1.375, -.11, sz+.070), (90, 0, 0), 16, 7), prism('mi', star(.030), .004, 'Enamel_Coral', (1.30, -.1745, sz+.07), bv=0)]
    for i, m in enumerate(('Plastic_Red', 'Plastic_Blue', 'Enamel_Mustard', 'Leaf')): a = rad(90*i+30); B.append(xform(xform(lathe('pn', [(0, 0), (.010, 0), (.011, .155), (.013, .158), (.013, .205), (.008, .212), (0, .212)], m, n=10), rot=(12*math.sin(a), 12*math.cos(a), 0)), (1.30+.026*math.cos(a), -.11+.026*math.sin(a), sz+.022)))
    B += [lathe('sp', [(0, 0), (.055, 0), (.055, .012), (.024, .020)], 'Wood_Oak', (.78, -.12, sz), n=18), lathe('sr', [(.030, .012), (.046, .020), (.050, .050), (.046, .080), (.030, .088)], 'Plastic_Red', (.78, -.12, sz), n=18), lathe('s2', [(.024, .080), (.055, .088), (.055, .100), (0, .100)], 'Wood_Oak', (.78, -.12, sz), n=18), tube('sg', [(.78-.048, -.13, sz+.05), (.64, -.215, sz+.006), (.52, -.18, sz+.005), (.40, -.22, sz+.005), (.36, -.262, sz-.06), (.37, -.262, sz-.20)], .0045, 'Plastic_Red', 5, smooth_pts=4)]
    B += [torus('mr', .085, .011, 'Brass', (-.55, -.115, sz+.013), n=24, k=7), disc(.080, 'Glass', (-.55, -.115, sz+.015)), lathe('mh', [(.012, 0), (.014, .03), (.019, .05), (.017, .16), (0, .168)], 'Wood_Walnut', (-.462, -.115, sz+.018), (0, 90, -14), 12)]
    # pinned notes and string on the frame, outside the painted area
    for x, z, a, m in ((-hw-.005, cz+.72, 7, 'Enamel_Mustard'), (-hw+.004, cz-.62, -6, 'Skin_Pink'), (hw, cz+.20, -8, 'Paper'), (hw-.004, cz-.95, 5, 'Enamel_Mustard')):
        o = grid('nt', lambda u, v: Vector(((u-.5)*.17, -.020*(1-v)**2-.002, (v-1)*.17)), 1, 4, m, .002); xform(o, rot=(0, a, 0)); B += [xform(o, (x, -.099, z)), rivet(.013, (x, -.103, z-.012), m='Plastic_Red', n=10, h=1.2)]+[xform(xform(box('ln', (.11, .002, .006), 'Ink', (0, -.0125-.004*k, -.060-.028*k), bv=0), rot=(0, a, 0)), (x, -.0995, z)) for k in range(3)]
    fin('SkillBoard', {'SkillBoard': B, 'Board': P, 'BLamp': L}, ao=.30, ground=None, views=[((2.4, -8.6, 3), (0, 0, 2.5)), ((-1.2, -2.2, 1.2), (-.9, 0, .85)), ((1.6, -2.4, 4.3), (1.4, 0, 4.2))])

if want('DroneBay'):   # magpie roost, mounted 2.7 m up. Birds park at x +-.7 / +-2.1, .8 or 1.8 m out, .55 up; MAGPIES letters hang at z .85, y -.06
    reset(); B, G = [], []; r = random.Random(8); XS = (-2.1, -.7, .7, 2.1)
    B += [cuts(box('dk', (6.0, 1.42, .12), 'Wood_Oak', (0, -.69, .01), bv=.022, seg=2), x=[-2.8, -1.4, 0, 1.4, 2.8], y=[-1.3, -.15])]+[box('gr', (.010, 1.36, .004), 'WoodDark', (-2.8+.35*i, -.69, .0705), bv=0) for i in range(17)]
    B += [sweep('eg', dice([(-3.02, 0, 0), (-3.02, -1.42, 0), (3.02, -1.42, 0), (3.02, 0, 0)], .6, False), [(-.05, -.085), (.030, -.085), (.044, -.070), (.044, .072), (.030, .086), (-.05, .086)], 'Enamel_Mustard')]
    B += [prism('hz', [(-.17, -.056), (-.03, -.056), (.17, .056), (.03, .056)], .006, 'Hazard_Black', (-2.80+.4*i, -1.4655, .001), bv=0) for i in range(15)]
    B += [cuts(box('wl', (5.96, .07, .34), 'Enamel_TealDark', (0, -.005, -.12), bv=.012, seg=1), x=[-2, 0, 2])]
    # knee braces
    for x in (-2.75, -1.4, 0, 1.4, 2.75):
        B += [side('br', [(.0, -.055), (-1.22, -.055), (-1.22, -.085), (-1.10, -.13), (-.62, -.22), (-.30, -.42), (-.16, -.68), (-.10, -.80), (.0, -.80)], .060, 'Enamel_Teal', x, bv=.010, seg=1), strap('bs', [(x, -1.20, -.092), (x, -1.10, -.135), (x, -.62, -.225), (x, -.30, -.425), (x, -.16, -.685), (x, -.10, -.805)], .090, .012, 'Gold', side=(1, 0, 0))]
    # sign board behind the letters, roofed like a birdhouse
    B += [box('sp', (.09, .07, 1.08), 'Wood_Walnut', (s*1.42, .012, .60), bv=.012, seg=1) for s in (-1, 1)]+[cuts(prism('sb', [(-1.50, .54), (1.50, .54), (1.50, 1.17), (0, 1.40), (-1.50, 1.17)], .07, 'Enamel_Plum', (0, .022, 0), bv=.010, seg=1), x=[-1.2, -.5, .5, 1.2], z=[.65, 1.05])]
    B += [frame('sf', [(-1.49, .55), (-.5, .55), (.5, .55), (1.49, .55), (1.49, 1.165), (0, 1.39), (-1.49, 1.165)], [(-.022, -.002), (-.016, .018), (.008, .028), (.030, .014), (.034, -.05)], 'Gold', -.012)]
    for s in (-1, 1): B.append(sweep('rf', [(s*1.68, -.07, 1.150), (s*.84, -.07, 1.2975), (0, -.07, 1.445)], [(-.17, -.022), (-.18, 0), (-.17, .022), (.13, .022), (.13, -.022)], 'Enamel_Coral', side=(0, -s, 0)))
    B += [lathe('fn', [(.050, 0), (.050, .02), (.020, .045), (.044, .09), (.028, .13), (0, .145)], 'Gold', (0, -.07, 1.455), n=16), prism('vt', [polar(.072, 30*i, 0, 1.245) for i in range(12)], .020, 'Gold', (0, -.020, 0), bv=.004, seg=1), prism('v2', [polar(.052, 30*i, 0, 1.245) for i in range(12)], .022, 'Ink', (0, -.022, 0), bv=0)]
    # nests: woven twigs on a charging pad, each lined with stolen shinies
    tw = ['Wood_Oak', 'Wood', 'Wood_Walnut', 'Rope']
    for k, x in enumerate(XS):
        y = -.80; B += [lathe('pd', [(.575, .060), (.575, .088), (.555, .100), (.500, .104), (.300, .098)], 'Gunmetal', (x, y, 0), n=26), lathe('pb', [(.574, .066), (.588, .077), (.574, .088)], 'Gold', (x, y, 0), n=26)]; G.append(lathe('rg', [(.554, .098), (.546, .112), (.530, .112), (.522, .100)], 'Glow_Mint', (x, y, 0), n=26))
        B.append(lathe('nb', [(.370, .095), (.385, .125), (.372, .155), (.320, .158), (.220, .140), (0, .132)], 'Rope', (x, y, 0), n=18, angle=80))
        for i in range(46):
            a = i*137.5+r.uniform(-12, 12); ph = -55+225*((i*.618) % 1); R0 = .378+.058*math.cos(rad(ph)); z = .168+.054*math.sin(rad(ph)); l = r.uniform(.30, .52); tl, fl = r.uniform(-.16, .16), r.uniform(-.14, .14); o = lathe('tw', [(.0125, -l/2), (.0185, -l/6), (.0170, l/6), (.0070, l/2)], tw[i % 4], n=3, angle=180)
            deform(o, lambda v: (lambda q, t: Vector((x+q*math.cos(t), y+q*math.sin(t), z+v.y+tl*v.z)))(R0+v.x+fl*v.z+.10*v.z*v.z, rad(a)+v.z/R0)); o.data.flip_normals(); B.append(o)
        for i in range(5): a = 72*i+k*31; B += place([lathe('cn', [(0, -.007), (.052, -.007), (.052, .007), (.044, .007), (.040, .004), (0, .004)], 'Gold', n=12)], (x+.17*math.cos(rad(a)), y+.17*math.sin(rad(a)), .152+.006*(i % 2)), (r.uniform(-16, 16), r.uniform(-16, 16), 0))
        sh = [lambda: gem(.050, 'Gem_Red', 8), lambda: gem(.050, 'Gem_Blue', 8), lambda: torus('rn', .044, .010, 'Gold', n=18, k=6), lambda: gem(.050, 'Gem_Green', 8)][k](); B.append(xform(sh, (x+.02, y-.03, .192), (24, 14, 0))); b = bill(.20, .09, lambda v: Vector((v.x, v.y, v.z+.9*v.x*v.x)), 0); xform(b, (0, 0, 0), (-74, 0, 0)); B.append(xform(b, (x-.03, y+.10, .182), (0, 0, 35+k*50)))
        # outrigger perch for the second row of birds
        B += [side('ob', [(-1.36, -.045), (-1.36, .045), (-1.62, .105), (-1.66, .060)], .055, 'Gold', x, bv=.010, seg=1), tube('oa', [(x, -1.40, .0), (x, -1.62, .085), (x, -1.78, .200), (x, -1.80, .285)], .024, 'Gold', 8, smooth_pts=3), lathe('op', [(.028, -.30), (.034, -.29), (.034, .29), (.028, .30)], 'Wood_Oak', (x, -1.80, .300), (0, 90, 0), 12)]+[sphere('ok', .044, 'Enamel_Coral', (x+s*.31, -1.80, .300), u=10, v=6) for s in (-1, 1)]
        G.append(lathe('ol', [(.0365, -.035), (.0365, .035)], 'Glow_Mint', (x, -1.80, .300), (0, 90, 0), 12))
        B += [box('cb', (.11, .05, .09), 'Plastic_Black', (x+.47, -.10, .115), bv=.010, seg=1), tube('cw', [(x+.47, -.12, .115), (x+.50, -.20, .085), (x+.44, -.28, .078), (x+.40, -.40, .084)], .011, 'Rubber', 6, smooth_pts=3)]; G.append(disc(.014, 'Glow_Mint', (x+.47, -.1262, .130), (0, -1, 0), 8))
    G.append(box('ls', (5.4, .05, .02), 'Glow_Warm', (0, -.95, -.058), bv=0))
    fin('DroneBay', {'DroneBay': B, 'DGlow': G}, ao=.30, ground=None, views=[((2.6, -8.6, 2.6), (0, -.6, .3)), ((-.3, -3.2, 1.7), (-.7, -.8, .25))])

if want('AutoPump'):   # the Siphon: sucks loose notes out of the vault and up the pipe
    reset(); B, G = [], []; CO = 'Enamel_Coral'
    B += [lathe('bs', [(0, 0), (.415, 0), (.420, .012), (.420, .060), (.404, .076), (.330, .084), (.318, .100), (.18, .102)], 'Gunmetal', n=36)]+ring(lambda i: hexbolt(.026, (.372, 0, .079), (0, 0, 1), 'Steel', 'Brass', i*11), 8, start=22.5)
    T = [(.235, .100), (.290, .128), (.312, .180), (.315, .250), (.315, .32), (.315, .45), (.315, .575), (.315, .70), (.315, .83), (.315, .90), (.312, .965), (.285, 1.030), (.225, 1.078), (.140, 1.104)]; B.append(lathe('tk', T, CO, n=40, angle=60)); B += [lathe('hb', [(.310, z-.030), (.326, z-.034), (.332, z-.020), (.332, z+.020), (.326, z+.034), (.310, z+.030)], 'Gold', n=40) for z in (.265, .885)]
    B += [x for z in (.265, .885) for x in ring(lambda i: rivet(.0125, (.331, 0, z), (1, 0, 0), 'Brass', 6), 12)]
    # sight glass full of notes
    P = [prism('sg', rrect(.150, .420, .070, 6), .080, 'Gold', (0, -.322, .575), bv=.010, seg=2, holes=[rrect(.100, .370, .048, 6)]), prism('si', rrect(.110, .380, .050, 6), .006, 'Ink', (0, -.317, .575), bv=0), grid('gl', lambda u, v: ((u-.5)*.104, -.352, .575+(v-.5)*.374), 1, 1, 'Glass')]
    rr = random.Random(3); P += [bill(.080, .038, None, 0, loc=(rr.uniform(-.008, .008), -.3240-.0050*(i % 4), .435+.045*i), rot=(0, rr.uniform(-40, 40), 0)) for i in range(7)]+[screw(.0085, (s*.060, -.363, .575+q*.180), (0, -1, 0), 'Steel', n=8) for s in (-1, 1) for q in (-1, 1)]; place(P, rot=(0, 0, 0)); B += P
    # pressure gauge on a stalk, status lamp, name plate
    def out(a, z, r_=.315): return (r_*math.sin(rad(a)), -r_*math.cos(rad(a)), z)
    d = lambda a: (math.sin(rad(a)), -math.cos(rad(a)), 0)
    B += [aim(lathe('gs', [(.030, -.01), (.030, .02), (.016, .03), (.016, .080)], 'Brass', n=12), out(52, .700), d(52))]+dial(.094, out(52, .700, .425), d(52), 0, 'Brass', needle=-30, n=24)
    B += [around(cuts(prism('np', rrect(.210, .074, .012, 2), .012, 'Enamel_Cream', bv=0), x=[.02*k for k in range(-4, 5)]), .318, -50, .720), around(text('SIPHON', .040, .010, CO, (0, -.006, 0), res=1), .318, -50, .720)]
    q = [lathe('lb', [(.052, -.02), (.054, .006), (.046, .014)], 'Brass', n=16)]; lm = lathe('ll', [(.044, .008), (.045, .030), (.030, .056), (0, .064)], 'Glow_Mint', n=16, angle=80); aims(q+[lm], (0, -.262, 1.030), (0, -.72, .70)); B += q; G.append(lm)
    # valve wheel on the side
    v = [lathe('vs', [(.052, -.02), (.052, .020), (.030, .034), (.018, .050), (.018, .105), (0, .108)], 'Brass', n=14), torus('vw', .112, .0145, 'Plastic_Red', (0, 0, .100), n=26, k=8), lathe('vh', [(.030, .086), (.034, .100), (.026, .116), (0, .120)], 'Gold', n=14)]+ring(lambda i: strap('vp', [(.018, 0, .100), (.060, 0, .106), (.112, 0, .100)], .020, .010, 'Plastic_Red'), 5)
    aims(v, out(-50, .480), d(-50), 10); B += v
    # cash hopper: a brass funnel low on the side with notes being gulped down
    h = [lathe('hn', [(.070, -.02), (.074, .060), (.082, .100), (.150, .190), (.168, .205), (.172, .222), (.160, .226), (.140, .200), (.070, .100), (0, .070)], 'Brass', n=28, angle=45), lathe('hc', [(.082, .020), (.092, .026), (.092, .052), (.082, .058)], CO, n=20)]
    for i in range(6): b = bill(.130, .062, curl(.14), 0); xform(b, rot=(0, 90, 0)); xform(b, rot=(rr.uniform(-22, 22), rr.uniform(-22, 22), 47*i)); h.append(xform(b, (.060*math.cos(rad(60*i)), .060*math.sin(rad(60*i)), .200+.016*(i % 3))))
    aims(h, out(118, .430, .270), (.80, .30, .62)); B += h
    # riser pipe: flanges, clamp brackets and a bellows joint
    pp = [(0, 0, 1.085), (0, 0, 1.45), (0, .02, 1.80), (0, .14, 2.08), (0, .36, 2.26), (0, .48, 2.46), (0, .50, 2.75)]
    B += [tube('pp', pp, .118, CO, 20, smooth_pts=4), tube('pu', [(0, .5, z) for z in (2.75, 3.6, 4.4, 5.2, 6)], .118, CO, 20)]
    B.append(lathe('bl', [(.118, 1.22)]+[(.160 if i % 2 else .130, 1.235+.022*i) for i in range(1, 10)]+[(.118, 1.470)], 'Rubber', n=24, angle=180)); B += [lathe('fl', [(.116, z-.026), (.178, z-.026), (.184, z-.018), (.184, z+.018), (.178, z+.026), (.116, z+.026)], 'Gold', (0, y, 0), n=24) for y, z in ((0, 1.125), (0, 1.205), (0, 1.490), (.5, 2.78), (.5, 4.40))]
    B += [hexbolt(.018, (.154*math.cos(rad(60*i+30)), y+.154*math.sin(rad(60*i+30)), z+.024), (0, 0, 1), 'Steel', roll=i*20) for y, z in ((0, 1.490), (.5, 2.78)) for i in range(6)]
    # suction hose to the floor grate
    hp = [(.26, -.02, .300), (.46, -.05, .330), (.60, -.18, .240), (.58, -.40, .100), (.40, -.56, .072), (.16, -.60, .068)]
    B += [hose('hs', hp, .056, 'Rubber', 28, .16, 10), aim(lathe('h0', [(.076, -.03), (.076, .030), (.066, .042), (.056, .042)], 'Gold', n=18), (.318, -.028, .306), (1, -.1, .12)), aim(lathe('h1', [(.062, -.03), (.066, 0), (.070, .02), (.118, .13), (.126, .145), (.118, .150), (.060, .03), (0, .01)], 'Gold', n=20, scale=(1, .62, 1)), (.170, -.600, .0740), (-1, -.08, -.02), 0)]
    for i in range(3): b = bill(.150, .068, lambda v: Vector((v.x, v.y+.6*v.x*v.x, v.z)), 0); xform(b, rot=(-90, 0, 24*i-30)); xform(b, rot=(0, -10*i, 0)); B.append(xform(b, (-.05-.055*i, -.60+.03*i, .030+.014*(2-i))))
    fin('AutoPump', {'AutoPump': B, 'PLight': G}, ao=.22, floor=0, views=[((1.2, -3.0, 1.6), (0, 0, .80)), ((-1.3, -1.9, 1.0), (0, 0, .62))])
