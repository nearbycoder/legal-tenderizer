"""Collectibles: treasure chest, jackpot crate, golden key, the nine finds and the wardrobe of hats. Run: blender -b -P art/blender/props.py"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *

# ---- the nine finds: each stands on z = -.125 so it rests on the museum ledges ----
if want('Relics'):
    reset(); R = {}; FL = -.125
    def Y(prof, m, n=32, loc=(0, 0, 0), ang=40): return lathe('y', prof, m, loc, (90, 0, 0), n, angle=ang)     # (radius, towards the viewer)

    # The Keeper's Watch: coin-edged gold case, enamel dial, seconds subdial, chain coiled underneath
    c = (0, 0, 0); P = [Y([(0, -.022), (.070, -.022), (.092, -.016), (.099, -.008), (.099, .006), (.1005, .012), (.094, .020), (.086, .0205), (.083, .0135)], 'Gold', 40, c)]
    P += ring(lambda i: box('kn', (.0036, .0115, .0046), 'Gold', (.0995, .001, -.008), bv=0), 44, 'Y', centre=c)
    P += [disc(.0845, 'Enamel_Cream', (0, -.0138, c[2]), (0, -1, 0), 32), Y([(.0835, .0155), (.070, .0225), (.040, .0262), (0, .0275)], 'Glass', 24, c)]
    for i in range(12):
        a = rad(30*i); P.append(prism('tk', [(-.0022, .060), (.0022, .060), (.0030, .073), (-.0030, .073)] if i % 3 == 0 else [(-.0011, .067), (.0011, .067), (.0011, .074), (-.0011, .074)], .0012, 'Ink', (0, -.0146, 0), (0, 30*i, 0), bv=0)); xform(P[-1], (0, 0, c[2]))
    P += [text(s, .0125, .0010, 'Ink', (.050*math.sin(rad(a)), -.0146, c[2]+.050*math.cos(rad(a))), res=1) for s, a in (('12', 0), ('3', 90), ('9', 270))]
    P += [torus('sd', .0165, .0010, 'BrassDark', (0, -.0146, c[2]-.038), (90, 0, 0), 20, 4), prism('sh', [(-.0006, -.003), (.0006, -.003), (.0004, .013), (-.0004, .013)], .0010, 'Enamel_Coral', (0, -.0152, c[2]-.038), (0, 140, 0), bv=0)]
    hand = lambda l, w: [(-w*.35, -.012), (w*.35, -.012), (w*.35, l*.45), (w, l*.62), (0, l), (-w, l*.62), (-w*.35, l*.45)]
    P += [prism('h1', hand(.046, .0050), .0014, 'Plastic_Blue', (0, 0, 0), (0, -58, 0), bv=0), prism('h2', hand(.066, .0042), .0014, 'Plastic_Blue', (0, 0, 0), (0, 12, 0), bv=0)]; xform(P[-2], (0, -.0162, c[2])); xform(P[-1], (0, -.0180, c[2])); P.append(Y([(.005, .0140), (.005, .0198), (0, .0210)], 'Gold', 10, c))
    P += [lathe('st', [(.0085, .094), (.0085, .104), (.0070, .108)], 'Gold', (0, 0, c[2]), n=14), knurl('cw', .0125, .015, 'Gold', 12, .10, (0, 0, c[2]+.1150)), torus('bw', .0200, .0034, 'Gold', (0, 0, c[2]+.1290), (90, 0, 0), 24, 7), sphere('bj', .0030, 'Gold', (0, 0, c[2]+.1235), u=8, v=6)]
    place(P, scale=(.80, .80, .80)); place(P, (0, -.012, -.004)); hk = (0, -.012, -.004+.8*.146); bz = FL+.0235
    P += [lathe('sb', [(0, 0), (.082, 0), (.086, .004), (.084, .010), (.074, .013), (.070, .019), (.064, .0225), (0, .0235)], 'Wood_Gloss', (0, 0, FL), n=36), torus('sr', .0845, .0024, 'Gold', (0, 0, FL+.0055), n=36, k=5), lathe('sc', [(.016, -.002), (.016, .004), (.009, .009)], 'Gold', (0, .046, bz-.001), n=14)]
    P.append(tube('ar', [(0, .046, bz), (0, .052, -.040), (0, .054, .050), (0, .048, .108), (0, .026, .139), (0, -.002, .140), (hk[0], hk[1]-.003, hk[2]+.0060), (0, hk[1]-.010, hk[2]-.0030), (0, hk[1]-.018, hk[2]+.0060)], .0042, 'Gold', 8, smooth_pts=3, radii=[.0062, .0050, .0044, .0042, .0042, .0040, .0036, .0034, .0030])); P.append(sphere('kb', .0044, 'Gold', (0, hk[1]-.018, hk[2]+.0070), u=8, v=6))
    P += chain(curve([(.008, -.012, hk[2]-.006), (.030, .012, .085), (.074, .030, .020), (.086, .020, -.050), (.070, .000, -.088), (.056, -.018, bz+.0040), (.026, -.048, bz+.0035), (-.018, -.052, bz+.0035), (-.048, -.030, bz+.0035), (-.052, .004, bz+.0035), (-.034, .030, bz+.0035)], 6), 32, .0060, 'Gold', .30, 4, 7)
    R['PocketWatch'] = P

    # First Lucky Cent: struck copper coin with an enamelled clover, in a little oak coin rest
    c = (0, 0, .008); P = [Y([(0, -.013), (.112, -.013), (.118, -.010), (.119, 0), (.118, .010), (.112, .0135), (.106, .0135), (.1015, .0080), (.070, .0092), (.035, .0098), (0, .0100)], 'Copper', 48, c)]
    P += ring(lambda i: rivet(.0030, (.0950, -.0082, c[2]), m='Gold', n=5), 40, 'Y', centre=c)
    P += [arctext('LUCKY', .0790, .0170, .0040, 'Gold', (0, -.0098, c[2]), 90, res=1, sp=1.15)]
    g = text('ONE CENT', .0150, .0040, 'Gold', res=1, sp=1.12); P.append(deform(g, lambda v: Vector(((.0790-v.z)*math.sin(v.x/.0790), v.y-.0098, c[2]-(.0790-v.z)*math.cos(v.x/.0790)))))
    heart = [(0, .004), (.012, .016), (.0225, .027), (.0230, .0375), (.0150, .0440), (.0055, .0420), (0, .0355), (-.0055, .0420), (-.0150, .0440), (-.0230, .0375), (-.0225, .027), (-.012, .016)]
    for a in (0, 90, 180, 270):
        for o in (prism('cl', [(x*1.10, z*1.06-.0005) for x, z in heart], .0050, 'Gold', bv=0), prism('cl', heart, .0085, 'Leaf', bv=.0018, seg=1), prism('cv', [(-.0009, .008), (.0009, .008), (.0003, .032), (-.0003, .032)], .0100, 'Gold', bv=0)): xform(o, rot=(0, a+45, 0)); xform(o, (0, -.0100, c[2]+.004)); P.append(o)
    P.append(tube('sm', [(0, -.0100, c[2]+.002), (.004, -.0105, c[2]-.024), (.0125, -.0100, c[2]-.050)], .0032, 'Leaf', 6, smooth_pts=3, radii=[.0024, .0028, .0036])); P.append(rivet(.0050, (0, -.0130, c[2]+.004), m='Gold', n=8))
    P += [box('rs', (.150, .062, .022), 'Wood_Walnut', (0, 0, FL+.011), bv=.0055, seg=2)]+[box('rl', (.118, .012, .020), 'Wood_Walnut', (0, s*.0205, FL+.028), bv=.0045, seg=2) for s in (-1, 1)]+[rivet(.0042, (s*.058, -.0312, FL+.011), m='Brass', n=8) for s in (-1, 1)]
    R['LuckyPenny'] = P

    # The Misprint: an upside-down banknote in a brass and walnut frame
    W2, H2 = .300, .186; cz = FL+.103; lean = 7; P = [frame('fr', [(-W2/2, -H2/2), (W2/2, -H2/2), (W2/2, H2/2), (-W2/2, H2/2)], [(-.012, -.008), (-.012, .006), (-.004, .011), (.006, .0125), (.010, .0085), (.010, -.008)], 'Wood_Gloss'), frame('f2', [(-W2/2+.013, -H2/2+.013), (W2/2-.013, -H2/2+.013), (W2/2-.013, H2/2-.013), (-W2/2+.013, H2/2-.013)], [(-.0035, -.002), (-.0035, .0045), (0, .0060), (.0030, .0045), (.0030, -.002)], 'Gold')]
    P += [box('bk', (W2-.01, .006, H2-.01), 'WoodDark', (0, .0065, 0), bv=0), box('mt', (W2-.018, .003, H2-.018), 'Velvet_Red', (0, .0020, 0), bv=0)]
    P += [bill(.232, .108, None, 1, loc=(0, -.0012, 0))]
    Q = [prism('ov', [polar(1, 20*i) for i in range(18)], .0016, 'Paper', bv=0)]; xform(Q[0], scale=(.0285, 1, .0420))
    Q += [prism('bu', [(-.0215, -.036), (.0215, -.036), (.0160, -.0165), (.0060, -.0110), (-.0060, -.0110), (-.0160, -.0165)], .0016, 'Ink', (0, -.0008, 0), bv=0), prism('hd', [polar(1, 30*i) for i in range(12)], .0016, 'Fur_Mid', bv=0), prism('ha', [(-.0180, .0130), (.0180, .0130), (.0180, .0155), (.0110, .0160), (.0120, .0340), (-.0120, .0340), (-.0110, .0160), (-.0180, .0155)], .0016, 'Ink', (0, -.0024, 0), bv=0), prism('ms', [(-.0115, .0015), (.0115, .0015), (.0100, .0070), (-.0100, .0070)], .0012, 'Ink', (0, -.0024, 0), bv=0)]; xform(Q[2], (0, -.0016, .0015), scale=(.0118, 1, .0130))
    Q += [rivet(.0019, (s*.0052, -.0031, .0042), m='Eye_White', n=6, h=.3) for s in (-1, 1)]+[text('100', .0165, .0014, 'Paper', (x, -.0008, z), res=1) for x, z in ((-.0790, .0265), (.0790, -.0265))]+[text('OOPS', .0150, .0014, 'Paper', (.0790, -.0008, .0265), res=1)]
    for o in Q[:-3]: xform(o, rot=(0, 180, 0), scale=(1.12, 1, 1.12))
    for o in Q: xform(o, (0, -.0020, 0))
    P += Q+[grid('gl', lambda u, v: ((u-.5)*(W2-.026), -.0050, (v-.5)*(H2-.026)), 1, 1, 'Glass')]
    P += [box('pq', (.092, .004, .020), 'Gold', (0, -.0135, -H2/2+.0005), bv=.0018, seg=1), text('OOPS!', .0115, .0020, 'Ink', (0, -.0160, -H2/2+.0005), res=1)]
    place(P, rot=(lean, 0, 0)); place(P, (0, -.005, cz)); P += [prism('el', [(-.020, .0), (.020, .0), (.010, .120), (-.010, .120)], .006, 'WoodDark', bv=.001, seg=1)]; xform(P[-1], rot=(-24, 0, 0)); xform(P[-1], (0, .068, FL))
    R['Misprint'] = P

    # Tycoon's Clip: engraved silver round a fat fold of notes
    P = []; h = .118; z0 = FL+h/2; r = random.Random(4)
    for i in range(6):      # nested folds, open on the right
        d = .0065+.0042*i; w = .094+r.uniform(-.004, .004); pts = [(w+r.uniform(0, .007), -d)]+[(-w+.030-.0, -d)]+[(-w+.030-d*math.sin(rad(t)), -d*math.cos(rad(t))) for t in (30, 60, 90, 120, 150)]+[(-w+.030, d), (w+r.uniform(0, .007), d)]
        P.append(sweep('fd', [(x, y, z0+r.uniform(-.0015, .0015)) for x, y in pts], [(-.0016, -h/2), (-.0016, h/2), (.0016, h/2), (.0016, -h/2)], 'Money' if i % 2 else 'Leaf', up=(0, 0, 1), ang=50))
    b = bill(.176, .112, None, 1); xform(b, (.016, -.0298, z0)); P.append(b); b = bill(.176, .112, None, 0, rot=(0, 0, 180)); xform(b, (.016, .0298, z0)); P.append(b)
    cp = curve([(.016, -.0420, z0-.054), (.016, -.0345, z0-.047), (.016, -.0320, z0-.030), (.016, -.0325, z0+.030), (.016, -.0335, z0+.066), (.016, -.0230, z0+.080), (.016, 0, z0+.084), (.016, .0230, z0+.080), (.016, .0335, z0+.066), (.016, .0325, z0+.020), (.016, .0345, z0+.004)], 3)
    P.append(strap('cl', cp, .062, .0048, 'Chrome', side=(1, 0, 0), e=.0014))
    P += [prism('en', rrect(.050, .058, .012, 3), .0022, 'Marble_Cream', bv=.0006, seg=1), frame('ef', rrect(.050, .058, .012, 3), [(-.0020, -.001), (-.0012, .0026), (.0012, .0026), (.0020, -.001)], 'Gold'), text('MINE', .0128, .0016, 'Ink', (0, -.0015, -.009), res=2), gem(.0085, 'Gem_Green', 8)]; aim(P[-1], (0, -.0020, .0125), (0, -1, 0))
    for o in P[-4:]: xform(o, (.016, -.0358, z0+.010))
    place(P, (-.016, 0, -FL)); place(P, (0, 0, FL), (0, 0, 8), (1.42, 1.42, 1.42))
    R['MoneyClip'] = P

    # PAID IN FULL: turned handle, brass body, red rubber
    P = [lathe('hd', [(0, -.030), (.030, -.030), (.032, -.024), (.024, -.016), (.0165, -.004), (.0150, .012), (.0190, .030), (.0300, .048), (.0385, .066), (.0395, .080), (.0330, .096), (.0180, .105), (0, .107)], 'Wood_Gloss', n=28), lathe('hr', [(.0170, -.010), (.0215, -.008), (.0215, -.003), (.0165, .000)], 'Gold', n=24), lathe('hb', [(.0300, -.0325), (.0360, -.031), (.0360, -.026), (.0300, -.024)], 'Gold', n=24)]
    P += [box('bd', (.178, .092, .046), 'Brass', (0, 0, -.056), bv=.010, seg=2), box('bt', (.150, .070, .012), 'Brass', (0, 0, -.034), bv=.004, seg=1), box('pl', (.158, .006, .034), 'Enamel_Coral', (0, -.0445, -.056), bv=.0025, seg=1), frame('pf', [(x, z-.056) for x, z in rrect(.158, .034, .005, 2)], [(-.0020, 0), (-.0012, .0025), (.0012, .0025), (.0020, 0)], 'Gold', -.0465), text('PAID', .0235, .0035, 'Enamel_Cream', (0, -.0488, -.056), res=2)]
    P += [box('ru', (.170, .084, .020), 'Plastic_Black', (0, 0, -.087), bv=.003, seg=1), box('rb', (.160, .076, .010), 'Plastic_Red', (0, 0, -.1005), bv=.002, seg=1)]+[screw(.0040, (s*.0700, 0, -.0285), (0, 0, 1), 'Steel', n=8) for s in (-1, 1)]
    t = text('PAID', .046, .006, 'Plastic_Red', res=1); t.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); t.data.flip_normals(); xform(t, rot=(90, 0, 0)); xform(t, (0, 0, -.1060)); P.append(t)
    Q = [box('rc', (.200, .150, .0016), 'Paper', bv=0), text('PAID IN FULL', .0190, .0010, 'Plastic_Red', (0, 0, 0), res=1), box('rl', (.180, .0020, .0010), 'Plastic_Red', (0, -.0725, .0010), bv=0)]; xform(Q[1], (0, 0, 0), (-90, 0, 0)); xform(Q[1], (0, -.0580, .0010)); place(Q, (0, -.022, FL+.0132), (0, 0, 3)); place(P, (0, .014, .0035)); P += Q+[box('ip', (.232, .170, .012), 'Wood_Walnut', (0, -.012, FL+.006), bv=.004, seg=1)]; R['PaidStamp'] = P

    # Sir Oinks: glazed piggy bank with monocle, bow tie and a coin stuck in his slot
    P = [blob('pg', [('ell', (0, .018, 0), (.094, .122, .086)), ('ell', (0, -.082, .014), (.072, .060, .066)), ('cap', (0, -.120, .004), (0, -.146, .003), .032, .0335)]+[('cap', (sx*.052, .016+sy*.062, -.055), (sx*.056, .016+sy*.064, -.103), .0265, .0235) for sx in (-1, 1) for sy in (-1, 1)], 'Pink', .0085, sm=4, decimate=.30)]; pig = P[0]
    def skin(p): hit = pig.closest_point_on_mesh(Vector(p)); return hit[1]+hit[2]*.0020
    P += [lathe('nz', [(0, .0015), (.0255, .0015), (.0310, 0), (.0335, -.006)][::-1], 'Skin_Pink', (0, -.1775, .003), (90, 0, 0), 20)]+[sphere('ns', 1, 'Enamel_CoralDark', (s*.0115, -.1785, .004), (.0056, .0030, .0085), u=8, v=6) for s in (-1, 1)]
    for s in (-1, 1):
        P += [sphere('ew', .0150, 'Eye_White', (s*.0360, -.1270, .0420), (1, .7, 1.15), u=14, v=9), sphere('ep', .0082, 'Eye_Pupil', (s*.0345, -.1372, .0420), (1, .5, 1.1), u=10, v=6), sphere('eg', .0026, 'Eye_White', (s*.0345-.0028, -.1408, .0462), u=6, v=4), tube('eb', [skin((s*.0180, -.1300, .0620)), skin((s*.0340, -.1270, .0690))+Vector((0, 0, .003)), skin((s*.0500, -.1180, .0660))], .0034, 'Enamel_CoralDark', 6, radii=[.002, .0036, .002])]
        e = prism('ear', [(-.026, 0), (.026, 0), (.020, .026), (.004, .050), (-.012, .034)], .013, 'Pink', bv=.005, seg=2); xform(e, (0, 0, 0), (18, 0, 0), (s, 1, 1)); e.data.flip_normals() if s < 0 else None; xform(e, (s*.050, -.082, .066), (0, s*22, 0)); P.append(e)
    P += [torus('mn', .0205, .0024, 'Gold', (.0360, -.1440, .0410), (84, 0, 12), 24, 6)]+chain([(.0560, -.1400, .0360)]+[skin(p) for p in ((.0740, -.1180, .0120), (.0760, -.1060, -.0060), (.0700, -.1020, -.0240), (.0560, -.1100, -.0380), (.0360, -.1260, -.0460))], 14, .0030, 'Gold', .34, 4, 6)
    P += [box('sl', (.013, .064, .006), 'Iron', (0, .022, .0850), bv=.002, seg=1)]; k = coin(.0285, .0050, 'Gold', '$', n=20, detail=0); place(k, rot=(0, 90, 0)); place(k, (0, .022, .0960), (0, 0, 0)); P += k
    P += [prism('bt', [(0, -.006), (s*.032, -.019), (s*.036, 0), (s*.032, .019), (0, .006)][::s], .010, 'Plastic_Blue', (0, -.1290, -.0500), (-28, 0, 0), .003, 1) for s in (-1, 1)]+[box('bk', (.013, .015, .016), 'Gold', (0, -.1300, -.0500), (-28, 0, 0), .004, 1)]
    P += [lathe('hf', [(0, -.1235), (.0235, -.1235), (.0262, -.120), (.0262, -.108), (.0240, -.106)], 'Enamel_CoralDark', (sx*.056, .016+sy*.064, 0), n=14) for sx in (-1, 1) for sy in (-1, 1)]+[sphere('ck', 1, 'Skin_Pink', skin((sx*.066, -.128, .012)), (.011, .0030, .008), (0, 0, sx*38), u=10, v=6) for sx in (-1, 1)]
    P.append(tube('tl', [(0, .136, .020), (.018, .152, .034), (.004, .160, .050), (-.014, .154, .040), (-.004, .158, .026)], .0065, 'Pink', 8, smooth_pts=4, radii=[.0085, .0072, .0065, .0058, .0035])); place(flatten(P), (0, .010, .0015)); R['Piggy'] = P

    # The Cold One: a brilliant on a velvet cushion, held by four gold claws
    def stone(r, loc, tilt=0):
        o = gem(r, 'Gem_Clear', 8, 1.05); o.data.materials.append(mat('Gem_Blue')); o.data.materials.append(mat('Glow_Blue'))
        for i, p in enumerate(o.data.polygons): n = p.normal; a = math.degrees(math.atan2(n.y, n.x)) % 360; p.material_index = 0 if n.z > .97 else (1 if int(a/22.5+.5) % 2 else 0) if n.z > 0 else (1 if int(a/22.5+.5) % 2 == 0 else 0)
        # separate facets so every one keeps its own crisp shade
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split_edges(bm, edges=bm.edges); bm.to_mesh(o.data); bm.free(); return xform(flat(o), loc, (tilt, 0, 11))
    P = [stone(.098, (0, 0, .044))]; bz = FL; G = []
    P += [lathe('bs', [(0, 0), (.084, 0), (.088, .004), (.088, .012), (.080, .018), (.074, .021)], 'Gold', (0, 0, bz), n=32), lathe('cu', [(.076, .019), (.083, .030), (.080, .042), (.062, .050), (.036, .046), (0, .036)], 'Velvet', (0, 0, bz), n=32)]+ring(lambda i: rivet(.0032, (.0885, 0, bz+.008), (1, 0, 0), 'Brass', 6), 20)
    for i in range(4):
        a = 45+90*i; f = lambda r, z: (r*math.cos(rad(a)), r*math.sin(rad(a)), z); G.append(tube('cw', [f(.016, bz+.040), f(.034, bz+.066), f(.062, bz+.104), f(.0900, bz+.142), f(.1025, bz+.166), f(.0985, bz+.1790), f(.0850, bz+.1850)], .0042, 'Gold', 7, smooth_pts=2, radii=[.0055, .0050, .0045, .0044, .0046, .0046, .0036]))
    G += [torus('cr', .0420, .0040, 'Gold', (0, 0, bz+.077), n=24, k=6), P.pop(0)]; place(G, (0, 0, -bz-.045)); place(G, (0, .006, bz+.045), (17, 0, 10)); P += G+[sphere('jb', .020, 'Gold', (0, .004, bz+.046), (1, 1, .7), u=14, v=8)]; R['Diamond'] = P

    # Travel-Size Topper: silk hat with a size tag
    hz = FL; P = [lathe('ht', [(0, .006), (.088, .006), (.122, .004), (.138, .012), (.146, .026), (.1495, .0275), (.1500, .0240), (.144, .0090), (.128, -.001), (.090, .000)][::-1] if False else [(.088, .000), (.124, .000), (.142, .010), (.150, .026), (.1470, .0285), (.138, .0150), (.122, .0070), (.0860, .0075), (.0800, .014), (.0770, .050), (.0790, .110), (.0875, .168), (.0865, .1745), (.0800, .1775), (.0400, .1755), (0, .1745)], 'Plastic_Black', (0, 0, hz), n=44)]
    P += [lathe('bd', [(.0790, .0130), (.0825, .0135), (.0808, .030), (.0802, .044), (.0770, .0445)], 'Enamel_Coral', (0, 0, hz), n=44), prism('bw', [(0, -.005), (.020, -.013), (.023, 0), (.020, .013), (0, .005), (-.020, .013), (-.023, 0), (-.020, -.013)], .008, 'Enamel_Coral', (.0790, 0, 0), bv=.002, seg=1), box('bk', (.008, .011, .013), 'Enamel_CoralDark', (.079, 0, 0), bv=.002, seg=1)]
    for o in P[-2:]: xform(o, (-.079, 0, 0)); xform(o, (0, -.0835, hz+.028)); xform(o, rot=(0, 0, 38))
    P.append(tube('rm', [(.1488*math.cos(TAU*i/44), .1488*math.sin(TAU*i/44), hz+.0268) for i in range(44)], .0026, 'Velvet_Red', 5, True))
    P += [bill(.046, .088, lambda v: Vector((v.x, v.y+.05*max(0, v.z)**1.5, v.z)), 0), bill(.046, .080, None, 0, 'Leaf')]; xform(P[-1], rot=(0, -10, 0)); xform(P[-1], (-.004, .0016, -.004)); xform(P[-2], rot=(0, 13, 0)); place(P[-2:], (0, -.0820, hz+.058)); place(P[-2:], (0, 0, 0), (0, 0, -32)); P += [prism('tg', [(-.018, -.012), (.013, -.012), (.020, 0), (.013, .012), (-.018, .012)], .0022, 'Paper', (0, 0, 0), bv=0), text('XS', .0145, .0016, 'Enamel_Coral', (-.003, -.0016, 0), res=1), torus('tr', .0026, .0009, 'Gold', (.0140, -.0012, 0), (90, 0, 0), 8, 4)]
    for o in P[-3:]: xform(o, rot=(-32, 68, 0)); xform(o, (.052, -.108, hz+.030), (0, 0, 0))
    P.append(tube('sg', [(.0580, -.0580, hz+.030), (.060, -.086, hz+.040), (.0555, -.107, hz+.0165+.0)], .0008, 'Paper', 4, smooth_pts=3)); R['TopHat'] = P

    # The Last Ledger: leather, brass corners, clasp, ribbon and raised bands on the spine
    w, d, h = .178, .056, .238; z0 = FL+h/2; P = []
    for s in (-1, 1): P.append(prism('cv', [(x+.0, z+z0) for x, z in rrect(w, h, .009, 3)], .0075, 'Velvet_Green' if False else 'Enamel_CoralDark', (0, s*(d/2-.004), 0), bv=.0022, seg=2))
    P += [sweep('sp', [(-w/2-.002, 0, z0-h/2), (-w/2-.002, 0, z0+h/2)], [(x, y) for x, y in [(-d/2, .006), (-d/2*.80, -.006), (-d/2*.4, -.0115), (0, -.0130), (d/2*.4, -.0115), (d/2*.80, -.006), (d/2, .006)]], 'Enamel_CoralDark', up=(1, 0, 0))]
    P += [strap('rb', [(-w/2-.002+.006, -d/2-.0006, z), (-w/2-.009, -d/2*.80, z), (-w/2-.0145, -d/2*.4, z), (-w/2-.0165, 0, z), (-w/2-.0145, d/2*.4, z), (-w/2-.009, d/2*.80, z), (-w/2+.004, d/2+.0006, z)], .0085, .0040, 'Gold' if abs(z-z0) > .09 else 'Enamel_CoralDark', up=(0, 0, 1)) for z in (z0-.098, z0-.034, z0+.034, z0+.098)] if False else [tube('rb', [(-w/2+.002, -d/2+.0005, z), (-w/2-.0085, -d/2*.80, z), (-w/2-.0140, -d/2*.4, z), (-w/2-.0155, 0, z), (-w/2-.0140, d/2*.4, z), (-w/2-.0085, d/2*.80, z), (-w/2+.002, d/2-.0005, z)], .0042, 'Gold' if abs(z-z0) > .09 else 'Enamel_CoralDark', 6) for z in (z0-.094, z0-.032, z0+.032, z0+.094)]
    P += [box('pg', (w-.016, (d-.014)/7-.0006, h-.016), 'Paper' if i % 2 else 'Paper_Old', (-.001+.0012*(i % 2), -d/2+.0105+(d-.014)/7*(i+.0)+.0005, z0), bv=0) for i in range(7)]
    for s in (-1, 1):
        for q in (-1, 1): cpts = [(0, 0), (-.040, 0), (-.034, -.013), (-.013, -.034), (0, -.040)]; o = prism('co', cpts if q > 0 else [(x, -z) for x, z in cpts][::-1], .0120, 'Gold', bv=.0022, seg=1); xform(o, (w/2+.0022, s*(d/2-.0045), z0+q*(h/2+.0022))); P += [o, rivet(.0032, (w/2-.010, s*(d/2+.0012), z0+q*(h/2-.010)), (0, s, 0), 'Brass', 6)]
    P += [frame('fm', [(x+.004, z+z0) for x, z in rrect(w-.060, h-.052, .016, 3)], [(-.0016, 0), (-.0010, .0016), (.0010, .0016), (.0016, 0)], 'Gold', -d/2-.0002), text('$', .076, .0040, 'Gold', (.004, -d/2-.0012, z0+.018), bv=.0006, res=2), text('LAST LEDGER', .0115, .0020, 'Gold', (.004, -d/2-.0005, z0-.060), res=1)]
    P += [strap('ck', [(w/2-.030, -d/2-.0022, z0+.004), (w/2-.004, -d/2-.0030, z0+.004), (w/2+.0055, -d/2+.004, z0+.004), (w/2+.0060, 0, z0+.004), (w/2+.0055, d/2-.004, z0+.004), (w/2-.004, d/2+.0030, z0+.004), (w/2-.020, d/2+.0022, z0+.004)], .026, .0030, 'LeatherTan', side=(0, 0, -1))]; P += [lathe('cb', [(.0155, -.001), (.0155, .0035), (.0120, .0060), (0, .0060)], 'Gold', (w/2-.028, -d/2-.0030, z0+.004), (90, 0, 0), 20), prism('ch', [polar(.0032, 45*i, 0, .0020) for i in range(-1, 6)]+[(-.0030, -.0070), (.0030, -.0070)], .0020, 'Ink', (w/2-.028, -d/2-.0095, z0+.004), bv=0)]
    P.append(strap('rn', curve([(.030, .000, z0-h/2+.012), (.030, -.006, FL+.0030), (.030, -.034, FL+.0016), (.034, -.058, FL+.0016), (.030, -.080, FL+.0016)], 3), .0140, .0014, 'Enamel_Mustard', side=(1, 0, 0))); place(flatten(P), (.004, .004, .0035)); R['KeeperBook'] = P

    place(R['TopHat'], scale=(.90, .90, .90)); objs = pack(R)
    for o in objs: xform(o, (0, 0, FL-min(v.co.z for v in o.data.vertices)))     # every find rests exactly on its ledge
    for o in objs: bake_ao([o], .08, 32); print('RELIC', o.name, tris([o]), 'z', round(min(v.co.z for v in o.data.vertices), 4), round(max(v.co.z for v in o.data.vertices), 3))
    ship('Relics', objs); gallery('Relics', objs, floor=FL)

# ---- hats: z = 0 is the hatband, round a skull of radius about .21 with the ears just outside it ----
if want('Hats'):
    reset(); R = {}; B_ = .216
    def lining(r=B_-.006, z=-.016, m='Velvet_Red'): return lathe('ln', [(r, z), (r*.99, z+.03), (r*.72, .052), (0, .066)][::-1], m, n=24, angle=80)
    def seams(pr, n, r, m, start=0, off=0): return ring(lambda i: tube('sm', [(0, -(a+off), z) for a, z in pr], r, m, 4), n, start=start)

    # Nickel's Spare: eight-panel tweed newsboy with a patch and a name tag
    pr = [(p.x, p.z) for p in curve([(.214, 0, .004), (.246, 0, .014), (.290, 0, .046), (.294, 0, .084), (.246, 0, .124), (.140, 0, .152), (.0, 0, .163)], 2)]
    def slump(v): k = max(0, v.z)/.16; return Vector((v.x+.016*k, v.y+.012*k, v.z-.10*max(0, -v.y-.10)*k))
    def puff(v): a = math.atan2(v.y, v.x); k = math.sin(math.pi*min(1, max(0, v.z)/.150))**.5 if v.z > 0 else 0; s = 1+(.055*abs(math.sin(a*4))**.6-.030)*k; return Vector((v.x*s, v.y*s, v.z))
    cr = deform(lathe('cr', pr, 'Tweed', n=64, angle=180), puff); P = [cr]+seams([(a*(1-.022*(1 if .02 < z < .14 else 0)), z+.0005) for a, z in pr[1:-1]], 8, .0034, 'Wood_Walnut')+[lathe('bn', [(0, .1775), (.014, .176), (.021, .169), (.020, .160), (0, .157)][::-1], 'Enamel_Coral', n=14)]
    P += [lathe('bd', [(.210, -.030), (.217, -.031), (.221, -.024), (.222, .002), (.216, .010)], 'Wood_Walnut', n=48), lining(m='Velvet_Red')]
    e = lambda u: max(0, math.cos((u-.5)*math.pi))**.6
    P += [grid('vs', lambda u, v: (lambda a, r: Vector((r*math.sin(a), -r*math.cos(a), -.016-.040*v*v*e(u)+.022*(1-math.cos(a))*v)))(rad(-68+136*u), .212+(.010+.140*e(u))*v), 22, 4, 'Wood_Walnut', .011, 0, 50, bv=.0025)]
    P += stitches([(lambda a, r: (r*math.sin(a), -r*math.cos(a), -.0100-.0400*.64*e(u)+.022*(1-math.cos(a))*.8))(rad(-68+136*u), .212+(.010+.140*e(u))*.80) for u in [.08+.84*i/16 for i in range(17)]], 18, 'Enamel_Cream', .0130, .0018)
    P += [stick(cr, prism('pt', [(-.036, -.030), (.032, -.034), (.037, .030), (-.032, .033)], .007, 'Velvet_Green', bv=.0015, seg=1), (.175, -.215, .085), 12, .001)]+[stick(cr, box('st', (.0028, .006, .014), 'Enamel_Mustard', (x, -.0035, z), (0, r_, 0), 0), (.175, -.215, .085), 12, .001) for x, z, r_ in ((-.034, -.014, 90), (-.034, .014, 90), (.034, -.014, 90), (.034, .014, 90), (-.014, .031, 0), (.014, .031, 0), (-.014, -.032, 0), (.014, -.032, 0))]
    P += [around(box('tg', (.074, .003, .027), 'Enamel_Cream', bv=0), .2225, -52, -.010), around(text('SPARE', .0150, .0020, 'Ink', (0, -.0020, 0), res=1), .2225, -52, -.010)]
    for o in P[:1]+P[1:10]+P[-11:-2]: deform(o, slump)
    place(P, (0, .006, .002), (-9, 4, 0)); R['FlatCap'] = P

    # Borrowed Cone
    cp = lambda z: .168-.262*z; P = [lathe('cn', [(.196, .030), (.184, .040), (cp(.045), .060)]+[(cp(z), z+.015) for z in (.10, .1015, .205, .2065, .260, .2615, .330, .3315, .40, .455)]+[(.046, .478), (.038, .481), (.032, .474), (.030, .40), (0, .39)], 'Enamel_Coral', n=40, angle=45)]
    P[0].data.materials.append(mat('Feather_White')); P[0].data.materials.append(mat('Ink'))
    for p in P[0].data.polygons: z = p.center.z-.015; r_ = math.hypot(p.center.x, p.center.y); p.material_index = 1 if .1015 < z < .205 or .2615 < z < .330 else 2 if r_ < .034 and z < .455 else 0
    bs = prism('bs', rrect(.470, .470, .060, 4), .030, 'Enamel_Coral', bv=.008, seg=2); xform(bs, rot=(90, 0, 0)); P += [xform(bs, (0, 0, .020))]+[box('ft', (.090, .090, .020), 'Enamel_CoralDark', (sx*.172, sy*.172, .004), bv=.008, seg=1) for sx in (-1, 1) for sy in (-1, 1)]
    P += [lathe('in', [(.150, .004), (.110, .060), (0, .075)][::-1], 'Enamel_CoralDark', n=24, angle=80)]
    for s, z, h in (('NOT A', .311, .0250), ('HAT', .170, .052)): t = text(s, h, .004, 'Ink', res=1, sp=1.1); P.append(around(t, lambda q: cp(q-.015)+.0008, 0, z))
    for o in P: deform(o, lambda v: Vector((v.x+.42*max(0, v.z-.12)**2, v.y+.20*max(0, v.z-.12)**2, v.z+.010*math.sin(v.x*9)*(v.z < .05))))
    place(P, (0, .012, .010), (-7, -6, 0)); R['TrafficCone'] = P

    # Let Him Cook: pleated toque
    pf = [(p.x, p.z) for p in curve([(.224, 0, .126), (.262, 0, .150), (.318, 0, .215), (.338, 0, .290), (.305, 0, .355), (.205, 0, .385), (.090, 0, .372), (0, 0, .360)], 3)]
    def pleat(v): a = math.atan2(v.y, v.x); k = min(1, max(0, v.z-.126)/.05)*min(1, math.hypot(v.x, v.y)/.16); s = 1+.050*k*math.cos(a*12)+.030*k*math.sin(a*3+1); return Vector((v.x*s+.055*max(0, v.z-.14)/.25, v.y*s+.020*max(0, v.z-.14)/.25, v.z+.012*k*math.cos(a*12)*(v.z > .34)-.10*max(0, v.x)*max(0, v.z-.16)))
    P = [deform(lathe('pf', pf, 'Paper', n=72, angle=180), pleat), lathe('bd', [(.212, -.034), (.219, -.035), (.2235, -.029), (.2285, .060), (.2310, .122), (.2270, .130), (.220, .128)], 'Feather_White', n=56), lining(m='Paper')]
    P += [lathe('pp', [(.2235+d, z), (.2262+d, z+.002), (.2265+d, z+.007), (.2237+d, z+.009)], 'Enamel_Coral', n=56) for d, z in ((.0004, -.020), (.0062, .106))]+ring(lambda i: around(box('pl', (.0025, .003, .062), 'Enamel_Cream', bv=0), lambda z: .2262, 0, .030) if 3 < i < 22 else None, 0)
    P += [around(text('LET HIM COOK', .0410, .0050, 'Enamel_Coral', res=1, sp=1.08), lambda z: .2260+(z-.04)*.03, 0, .046)]
    place(P, (0, .006, .002), (-5, 3, 0)); R['ChefHat'] = P

    # Spinny: six-panel beanie with a twisted two-blade propeller
    pr = [(p.x, p.z) for p in curve([(.222, 0, .002), (.232, 0, .040), (.212, 0, .096), (.150, 0, .142), (.070, 0, .164), (0, 0, .168)], 2)]; cols = ['Enamel_Coral', 'Enamel_Cream', 'Enamel_Teal', 'Enamel_Mustard', 'Enamel_Coral', 'Enamel_Teal']
    dm = lathe('dm', pr, cols[0], n=48, angle=180)
    for m in ('Enamel_Cream', 'Enamel_Teal', 'Enamel_Mustard'): dm.data.materials.append(mat(m))
    for p in dm.data.polygons: a = int(((math.degrees(math.atan2(p.center.y, p.center.x))+90) % 360)/60); p.material_index = [0, 3, 2, 0, 3, 2][a]
    P = [dm]+seams([(a, z) for a, z in pr[0:-1]], 6, .0042, 'Enamel_Cream')+[lathe('rm', [(.208, -.028), (.222, -.034), (.234, -.026), (.2375, -.006), (.2340, .012), (.222, .016)], 'Enamel_Plum', n=48, angle=80), lining(m='Enamel_Plum')]
    P += [grid('vs', lambda u, v: (lambda a, r: Vector((r*math.sin(a), -r*math.cos(a), -.018-.022*v*v*e(u)+.02*(1-math.cos(a))*v)))(rad(-50+100*u), .222+(.006+.085*e(u))*v), 16, 3, 'Enamel_Mustard', .010, 0, 50, bv=.0025)]
    P += [lathe('cp', [(.040, .160), (.041, .168), (.034, .175), (.014, .178), (.011, .184), (.0095, .222), (.0140, .226), (.0140, .232), (.0095, .236), (.0095, .250)], 'Chrome', n=18), sphere('kn', .022, 'Plastic_Red', (0, 0, .262), u=14, v=9)]
    def blade(u, v): t = rad(26-12*v); w = .030+.052*math.sin(math.pi*min(1, .18+.70*v))**.8*(1 if v < .86 else math.sqrt(max(0, 1-((v-.86)/.145)**2))); x = (u-.5)*w; return Vector((.008+.215*v, x*math.cos(t), .229+x*math.sin(t)+.020*v*v))
    for s in (0, 180): b = grid('bl', blade, 6, 12, 'Plastic_Yellow' if s else 'Plastic_Red', .007, 0, 60, bv=.002); P.append(xform(b, rot=(0, 0, s+28)))
    for s in (0, 180): b = box('ht', (.040, .030, .0085), 'Gold', (.022, 0, .2295), (24, 0, 0), .003, 1); P.append(xform(b, rot=(0, 0, s+28)))
    place(P, (0, .004, .004), (-6, -4, 0)); R['Propeller'] = P

    # Safety Third: ribbed site helmet with a headlamp, sticker and rubber strap
    pr = [(p.x, p.z) for p in curve([(.240, 0, .000), (.244, 0, .030), (.232, 0, .090), (.185, 0, .146), (.105, 0, .180), (0, 0, .190)], 3)]
    sh = lathe('sh', [(.236, -.012), (.262, -.018), (.270, -.016), (.269, -.009), (.248, -.003)]+pr, 'Plastic_Yellow', n=56, angle=50); P = [sh, grid('vs', lambda u, v: (lambda a, r: Vector((r*math.sin(a), -r*math.cos(a), -.013-.030*v*v*e(u))))(rad(-62+124*u), .250+(.016+.095*e(u))*v), 20, 3, 'Plastic_Yellow', .010, 0, 50, bv=.003)]
    for x, w, h in ((0, .030, .022), (-.062, .020, .013), (.062, .020, .013)):
        q = [];
        for i in range(17):
            t = rad(-64+128*i/16); hit = sh.closest_point_on_mesh(Vector((x*1.1, .26*math.sin(t), .02+.20*math.cos(t)))); q.append(hit[1]+hit[2]*.001)
        P.append(sweep('rb', q, [(-w/2-.006, -.006), (-w/2, h*.62), (-w/2+.006, h), (w/2-.006, h), (w/2, h*.62), (w/2+.006, -.006)], 'Plastic_Yellow', side=(1, 0, 0), scale=lambda t: 1, ang=40))
    P += [lathe('sb', [(.2445, .016), (.2490, .019), (.2490, .040), (.2445, .043)], 'Rubber', n=56), lathe('sp', [(.222, -.030), (.228, -.030), (.230, -.004), (.224, -.002)], 'Plastic_Black', n=40), lining(.222, -.028, 'Plastic_Black')]
    L = [lathe('lb', [(0, -.030), (.040, -.030), (.048, -.022), (.052, .006), (.056, .010), (.057, .022), (.050, .027), (.046, .020)], 'Gunmetal', n=24), disc(.0475, 'Glow_Warm', (0, 0, .0185), n=20)]+ring(lambda i: box('fn', (.003, .020, .018), 'Gunmetal', (.0515, 0, -.004), (0, 0, 90), 0), 12)+[frame('gd', [(-.0001, .046), (-.0001, -.046)], [(0, 0)], 'Steel')] if False else [lathe('lb', [(0, -.030), (.040, -.030), (.048, -.022), (.052, .006), (.056, .010), (.057, .022), (.050, .027), (.046, .020)], 'Gunmetal', n=24), disc(.0475, 'Glow_Warm', (0, 0, .0185), n=20)]+[box('gd', (.100, .004, .004), 'Steel', (0, 0, .0245), (0, 0, a), .001, 1) for a in (45, -45)]
    aims(L, (0, -.282, .044), (0, -1, .10)); P += L+[box('br', (.060, .030, .040), 'Plastic_Black', (0, -.252, .030), bv=.006, seg=1)]
    P += [tube('cb', [(.045, -.278, .030), (.085, -.262, .012), (.130, -.222, .024), (.160, -.190, .030)], .0045, 'Plastic_Black', 6, smooth_pts=3)]
    k = [prism('sk', rrect(.086, .050, .007, 2), .0022, 'Feather_White', bv=0), prism('s2', rrect(.078, .042, .005, 2), .0030, 'Enamel_Coral', bv=0), text('SAFETY', .0130, .0046, 'Feather_White', (0, 0, .0085), res=1), text('3RD', .0155, .0046, 'Feather_White', (0, 0, -.0100), res=1)]
    for o in k: deform(o, lambda v: Vector((v.x, v.y+2.1*v.x*v.x+1.6*v.z*v.z, v.z))); stick(sh, o, (.185, -.155, .098), 10, .0012)
    P += k; k2 = [prism('tr', [polar(.030, 90+120*i) for i in range(3)], .0024, 'Hazard_Black', bv=0), prism('t2', [polar(.022, 90+120*i) for i in range(3)], .0034, 'Plastic_Yellow', bv=0), text('!', .0165, .0046, 'Ink', (0, 0, -.001), res=1)]
    for o in k2: stick(sh, o, (-.190, -.150, .098), -8, .0012)
    P += k2; 
    for o in P: deform(o, lambda v: Vector((v.x, v.y*1.04, v.z)))
    place(P, (0, .008, .004), (-7, -3, 0)); R['HardHat'] = P

    # Tax Wizard: crumpled cone, wavy brim, gold-buckled band
    ax = curve([(0, 0, .000), (0, .004, .090), (-.010, .020, .200), (.018, .050, .310), (.085, .070, .390), (.165, .062, .418), (.225, .045, .385)], 4); N_ = len(ax)-1
    def wr(t): return .222*(1-t)**.86*(1+.055*math.sin(t*21+1)*(t > .12)*(1-t*.4))+.010
    P = [tube('cn', ax, .1, 'Velvet', 26, radii=[wr(i/N_) for i in range(N_+1)])]; cn = P[0]
    P += [grid('br', lambda u, v: (lambda a, r: Vector((r*math.cos(a), r*math.sin(a), -.004-.035*v*v+.030*v*v*math.sin(a*3+.8)+.018*v*math.sin(a*5))))(TAU*u, .212+.205*v), 56, 5, 'Velvet', .012, 0, 60, True, flip=False)]
    P += [tube('rm', [(lambda a: (.418*math.cos(a), .418*math.sin(a), -.004-.035+.030*math.sin(a*3+.8)+.018*math.sin(a*5)))(TAU*i/48) for i in range(48)], .0085, 'Gold', 5, True), lining(m='Enamel_Plum')]
    P += [lathe('bd', [(.218, -.002), (.230, .000), (.2290, .020), (.2180, .046), (.205, .047)], 'Enamel_Coral', n=44)]; bk = frame('bk', rrect(.070, .056, .010, 2), [(-.007, -.002), (-.005, .006), (.005, .006), (.007, -.002)], 'Gold'); P += [around(bk, .2275, 0, .022), around(box('pn', (.050, .006, .007), 'Gold', (.006, -.006, 0), bv=.002, seg=1), .2275, 0, .022)]
    for s_, q, r_, h in (('%', (.06, -.20, .130), -14, .060), ('$', (-.13, -.14, .115), 16, .046), ('%', (.16, .10, .150), 10, .046), ('%', (-.10, .16, .170), -12, .044)): P.append(stick(cn, text(s_, h, .012, 'Gold', res=1), q, r_, .001))
    for q, r_, s_ in (((-.06, -.17, .205), 10, .021), ((.05, -.12, .300), -8, .017), ((.20, -.07, .085), 0, .020), ((-.20, .04, .10), 18, .022), ((.06, .16, .10), 0, .022), ((.10, -.02, .40), 5, .012)): P.append(stick(cn, prism('st', star(s_), .010, 'Gold', bv=.0015, seg=1), q, r_, .001))
    tp = ax[-1]; P += [torus('tr', .010, .0025, 'Gold', (tp.x+.004, tp.y, tp.z-.012), (90, 0, 0), 12, 5)]+place(coin(.030, .007, 'Gold', '$', n=20, detail=2), (tp.x+.004, tp.y, tp.z-.048), (90, 0, 12)); place(P, (0, .008, .002), (-7, 0, 0)); R['Wizard'] = P

    # New Money: silk topper with a jewelled pin, a fan of notes and a price tag still on
    pr = [(.205, -.006), (.212, -.018), (.300, -.022), (.345, -.010), (.366, .012), (.3600, .0180), (.338, .002), (.296, -.008), (.232, -.004), (.2170, .010), (.2110, .060), (.2130, .180), (.2300, .318), (.2290, .332), (.2180, .338), (.1300, .333), (0, .331)]
    def roll(v): r = math.hypot(v.x, v.y); k = max(0, (r-.235)/.13) if v.z < .05 else 0; c = v.x/max(r, 1e-4); return Vector((v.x*(1-.06*k*c*c), v.y*(1+.04*k), v.z+.055*k*k*c*c-.018*k*(1-c*c)))
    P = [deform(lathe('ht', pr, 'Enamel_Plum', n=56), roll), deform(tube('rm', [(.3640*math.cos(TAU*i/56), .3640*math.sin(TAU*i/56), .0150) for i in range(56)], .0060, 'Gold', 6, True), roll), lining()]
    P += [lathe('bd', [(.2150, .006), (.2235, .008), (.2205, .036), (.2195, .074), (.2110, .076)], 'Enamel_Coral', n=52)]
    for x, a, m in ((-.020, -16, 0), (.012, 4, 0), (.044, 22, 0)): b = bill(.070, .150, lambda v: v, 0, t=.0016); xform(b, rot=(0, a, 0)); xform(b, (x, -.0030-.0020*(a+16)/20, .100)); P.append(around(b, lambda z: .2215+max(0, z-.06)*.02, 34, 0))
    P += [around(prism('bw', [(0, -.010), (.040, -.028), (.046, 0), (.040, .028), (0, .010), (-.040, .028), (-.046, 0), (-.040, -.028)], .014, 'Enamel_CoralDark', bv=.004, seg=2), .224, 34, .040)]
    gm = [lathe('gs', [(.026, -.004), (.027, .004), (.0235, .010), (.0215, .008)], 'Gold', n=20), gem(.0225, 'Gem_Green', 8, .5, (0, 0, .007))]; place(gm, (0, 0, 0)); aims(gm, (.1340, -.1990, .040), (.56, -.83, 0)); P += gm
    tg = [prism('tg', [(-.034, -.021), (.024, -.021), (.036, 0), (.024, .021), (-.034, .021)], .003, 'Paper', bv=0), text('$$$', .0230, .0020, 'Enamel_Coral', (-.005, -.0022, 0), res=1), torus('th', .0055, .0016, 'Gold', (.026, -.0015, 0), (90, 0, 0), 10, 4)]
    place(tg, rot=(0, -68, 0)); place(tg, (0, 0, 0), (-10, 0, -28)); place(tg, (-.128, -.222, .004)); P += tg+[tube('sg', [(-.104, -.196, .052), (-.114, -.212, .044), (-.1195, -.2230, .028)], .0014, 'Paper', 4, smooth_pts=2)]
    place(P, (0, .010, .004), (-8, 5, 0)); R['TopHat'] = P

    # King of Nothing Left: one jewel is already gone, with an IOU in its place
    pk = lambda a: (1-abs(((a/TAU*8+.5) % 1)*2-1))**1.25
    P = [grid('cr', lambda u, v: (lambda a: (lambda r: Vector((r*math.cos(a), r*math.sin(a), .010+v*(.074+.120*pk(a)))))(.238-.020*v*v*(.35+.65*pk(a))))(TAU*u), 64, 3, 'Gold', .012, 0, 30, True, flip=True)]
    P += [lathe('b1', [(.218, -.004), (.232, -.004), (.246, .004), (.246, .012), (.2400, .018), (.2390, .054), (.2450, .060), (.2450, .068), (.2360, .074), (.224, .073)], 'Gold', n=40, angle=30)]
    P += ring(lambda i: (lambda z, r: [sphere('pe', .0175 if i % 2 == 0 else .0140, 'Feather_White' if i % 2 else 'Gold', (r, 0, z+.010), u=8, v=6)])(.206, .222), 8)
    er = torus('er', .230, .0265, 'Feather_White', (0, 0, -.010), n=40, k=8); P.append(deform(er, lambda v: v*(1+.016*math.sin(math.atan2(v.y, v.x)*13)+.012*math.sin(math.atan2(v.y, v.x)*29+v.z*60))))
    P += ring(lambda i: aim(prism('sp', [(-.005, -.011), (.005, -.011), (.0035, .012), (-.0035, .012)], .004, 'Ink', bv=0), (.2565, 0, -.010+(.009 if i % 2 else -.007)), (0, 0, 1), 90), 17) if False else ring(lambda i: sphere('sp', 1, 'Ink', (.2545, 0, -.010+(.010 if i % 2 else -.008)), (.0050, .0050, .0110), u=5, v=4), 17)
    for i in range(8):
        a = 45*i-90; q = [lathe('st', [(.0245, -.002), (.0262, .005), (.0225, .010), (.0205, .004)], 'Brass', n=12)]
        if i != 7: q.append(gem(.0222, ['Gem_Red', 'Gem_Blue', 'Gem_Green', 'Gem_Red', 'Gem_Blue', 'Gem_Green', 'Gem_Blue'][i], 6, .4, (0, 0, .0055)))
        else: q.append(disc(.0215, 'Ink', (0, 0, .0020), n=12))
        aims(q, (.2390*math.cos(rad(a)), .2390*math.sin(rad(a)), .036), (math.cos(rad(a)), math.sin(rad(a)), 0)); P += q
        a += 0; rr = .2300; g = gem(.0165, 'Gem_Red' if i % 2 else 'Gem_Green', 5, .4); P.append(aim(g, ((rr+.0105)*math.cos(rad(a)), (rr+.0105)*math.sin(rad(a)), .118), (math.cos(rad(a)), math.sin(rad(a)), +.12)))
    tg = [box('io', (.060, .0016, .034), 'Paper', bv=0), text('IOU', .0215, .0016, 'Ink', (0, -.0013, 0), res=1)]; place(tg, rot=(0, 12, 0)); P += [around(o, .2530, -45, .030) for o in tg]
    cap = lathe('vc', [(.214, .040), (.222, .080), (.205, .126), (.140, .158), (.050, .160), (0, .152)], 'Velvet_Red', n=32, angle=180); P += [deform(cap, lambda v: (lambda k: Vector((v.x*k, v.y*k, v.z)))(1+.030*math.cos(math.atan2(v.y, v.x)*8)*(v.z > .06))), lathe('vb', [(.020, .148), (.021, .160), (.012, .172), (0, .174)], 'Gold', n=14), lining()]
    place(P, (0, .010, .012), (-8, 6, 0)); R['Crown'] = P

    objs = pack({'Hat_'+k: v for k, v in R.items()})
    for o in objs: bake_ao([o], .12, 32); print('HAT', o.name, tris([o]), [round(x, 2) for x in o.dimensions])
    ship('Hats', objs)
    # fitting model: rough raccoon head so the fit can be judged
    hd = [sphere('h', 1, 'Fur_Light', (0, .02, -.162), (.268, .245, .240)), sphere('h', 1, 'Fur_Light', (0, -.22, -.215), (.11, .15, .075))]+[sphere('h', .030, 'Skin_Nose', (0, -.375, -.195))]+[sphere('h', 1, 'Fur_Light', (s*.26, .045, .030), (.072, .042, .100), (0, s*34, 0)) for s in (-1, 1)]+[sphere('h', .089, 'Eye_White', (s*.110, -.170, -.156)) for s in (-1, 1)]+[sphere('h', .034, 'Eye_Pupil', (s*.110, -.240, -.156)) for s in (-1, 1)]+[sphere('h', 1, 'Fur_Mid', (s*.12, -.14, -.15), (.115, .105, .105)) for s in (-1, 1)]
    head = join(hd, 'fit'); gallery('Hats', objs, d=1.36, look=(0, 0, .10), cols=4, size=(480, 480)); gallery('Hats_back', objs, {o.name: ((-.7, 1.15, .55), None) for o in objs}, d=1.36, look=(0, 0, .10), cols=4, size=(360, 360)); bpy.data.objects.remove(head)
    for n, c, l in (('Hat_TrafficCone', (.15, -.9, .5), (0, 0, .26)), ('Hat_Crown', (-.35, -.75, .35), (0, 0, .08))): solo(f'{OUT}/{n}.png', bpy.data.objects[n], objs, c, l, 50)

if want('Chest'):      # treasure chest: Lid hinges at (0, d/2, h+.02) and opens 105 degrees, showing the lining
    reset(); w, d, h = .92, .60, .40; B, C, L = [], [], []; hx, hy = w/2, d/2; r = random.Random(11)
    ph = (h-.030)/4
    for i in range(4):
        z = .030+ph*(i+.5); m = 'Wood_Walnut' if i % 2 else 'Wood_Gloss'; B += [box('pl', (w-.05, .034, ph-.005), m, (0, s*(hy-.004), z), bv=.007, seg=1) for s in (-1, 1)]+[box('pl', (.034, d-.05, ph-.005), m, (s*(hx-.004), 0, z), bv=.007, seg=1) for s in (-1, 1)]
    B += [box('fl', (w-.03, d-.03, .030), 'WoodDark', (0, 0, .045), bv=0)]+[box('ln', (w-.06, .006, h-.06), 'Velvet_Red', (0, s*(hy-.024), h/2+.028), bv=0) for s in (-1, 1)]+[box('ln', (.006, d-.06, h-.06), 'Velvet_Red', (s*(hx-.024), 0, h/2+.028), bv=0) for s in (-1, 1)]
    rim = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]; B += [sweep('rm', dice([(x, y, z) for x, y in rim], .3), [(-.030, -.016), (.012, -.016), (.018, -.008), (.018, .010), (.012, .016), (-.030, .016)], 'Gold', True) for z in (.040, h-.016)]
    for x in (-.28, .28):
        B += [box('st', (.078, .016, h-.05), 'Gold', (x, s*(hy+.018), h/2), bv=.005, seg=1) for s in (-1, 1)]+[rivet(.0135, (x, s*(hy+.025), z), (0, s, 0), 'Brass', 6) for s in (-1, 1) for z in (.105, .205, .305)]
    for sx in (-1, 1):
        for sy in (-1, 1): B += [box('co', (.070, .070, h-.066), 'BrassDark', (sx*(hx-.010), sy*(hy-.010), h/2+.004), bv=.012, seg=1), lathe('ft', [(0, 0), (.030, 0), (.042, .010), (.042, .024), (.030, .034)], 'Gold', (sx*(hx-.045), sy*(hy-.045), 0), n=14)]
        P = [box('hp', (.15, .012, .060), 'Gold', (0, -.004, 0), bv=.005, seg=1)]+[lathe('hk', [(.016, 0), (.016, .012), (.010, .020), (.010, .032), (0, .034)], 'Brass', (q*.052, -.008, 0), (90, 0, 0), 10) for q in (-1, 1)]+[tube('hr', [(-.052, -.032, .004), (-.056, -.040, -.040), (-.030, -.044, -.066), (.030, -.044, -.066), (.056, -.040, -.040), (.052, -.032, .004)], .0095, 'Iron', 7, smooth_pts=3)]
        place(P, rot=(0, 0, 90*sx)); place(P, (sx*(hx+.016), 0, .250)); B += P
    B += [prism('kp', [(-.066, .060), (.066, .060), (.066, -.020), (.040, -.062), (0, -.080), (-.040, -.062), (-.066, -.020)], .018, 'Gold', (0, -hy-.020, .290), bv=.006, seg=1)]+[rivet(.008, (s*.052, -hy-.028, z), m='Brass', n=6) for s in (-1, 1) for z in (.335, .272)]
    # hoard: a mound hidden under proper coins, bundles, loose notes and gems
    top = lambda x, y: .262+.185*math.sqrt(max(0, 1-(x/.50)**2-(y/.335)**2))
    C.append(grid('md', lambda u, v: (lambda a, b: Vector((a, b, top(a, b)-.008)))((u-.5)*(w-.062), (v-.5)*(d-.062)), 10, 6, 'BrassDark'))
    def surf(o, x, y, lift=0, tilt=12, yaw=None):
        e = .01; n = Vector((top(x-e, y)-top(x+e, y), top(x, y-e)-top(x, y+e), 2*e)).normalized(); q = Vector((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
        o = o if isinstance(o, list) else [o]; T_ = Euler((rad(r.uniform(-tilt, tilt)), rad(r.uniform(-tilt, tilt)), rad(yaw if yaw is not None else r.uniform(0, 360)))).to_matrix().to_4x4()
        for p in o: p.data.transform(Matrix.Translation((x, y, top(x, y)+lift)) @ q @ T_)
        return o
    def cn(R=.045): return lathe('cn', [(R, -.005), (R, .0045), (R*.80, .0045), (0, .0012)], 'Gold', n=11, angle=25)
    for i in range(56): q = math.sqrt((i+.5)/56); a = i*2.39996; x, y = q*.395*math.cos(a), q*.245*math.sin(a); C += surf(cn(), x, y, .003+.0045*(i % 3), 17)
    for x, y, yaw in ((-.17, -.06, 24), (.20, .05, -38)): C += surf([box('mb', (.17, .076, .050), 'Money', (0, 0, .012), bv=.006, seg=1), box('bd', (.040, .079, .053), 'Paper', (0, 0, .012), bv=.003, seg=1)], x, y, .016, 10, yaw)
    for i, (x, y, m) in enumerate(((.02, -.15, 'Gem_Red'), (-.30, -.12, 'Gem_Blue'), (.31, -.13, 'Gem_Green'), (-.06, .10, 'Gem_Red'))): C += surf(gem(.030, m, 6, 1), x, y, .020, 26)
    for x, y, yaw in ((.06, -.02, 70), (-.33, .06, 15), (.13, -.19, -20), (-.10, -.20, 30)): b = bill(.150, .068, lambda v: Vector((v.x, v.y-1.4*v.x*v.x, v.z)), 0); xform(b, rot=(-90, 0, 0)); C += surf(b, x, y, .030, 10, yaw)
    C += surf(torus('rg', .040, .0075, 'Gold', n=18, k=6), -.02, -.10, .020, 40)
    # domed lid with straps, hasp, hinges and a message in the lining
    cz = h+.020; arc = [(hy*math.cos(rad(a)), .225*math.sin(rad(a))) for a in range(0, 181, 20)]
    for i, (a, b) in enumerate(zip(arc, arc[1:])): k = .895; L.append(side('lp', [(a[0]*.997+b[0]*.003, cz+a[1]), (b[0]*.997+a[0]*.003, cz+b[1]), (b[0]*k, cz+b[1]*k), (a[0]*k, cz+a[1]*k)], w-.010, 'Wood_Walnut' if i % 2 else 'Wood_Gloss', 0, bv=.005, seg=1))
    L += [side('en', [(y*.93, cz+z*.93) for y, z in arc], .026, 'Wood_Gloss', s*(hx-.030), bv=0) for s in (-1, 1)]
    L += [grid('ll', lambda u, v: Vector(((u-.5)*(w-.085), .255*math.cos(math.pi*v), cz+.190*math.sin(math.pi*v))), 4, 10, 'Velvet_Red', ang=180)]
    t = text('MINE!', .120, .006, 'Gold', res=1, sp=1.10); xform(t, rot=(90, 0, 0)); L.append(deform(t, lambda v: Vector((v.x, v.y, cz+.190*math.sqrt(max(0, 1-(v.y/.255)**2))-.003+v.z))))
    def lst(x, ww, m='Gold', o=.008, t_=.016): return strap('ls', [(x, (hy+o)*math.cos(rad(a)), cz+(.225+o)*math.sin(rad(a))) for a in range(0, 181, 15)], ww, t_, m, side=(1, 0, 0))
    L += [lst(x, .078) for x in (-.28, .28)]+[lst(s*(hx-.016), .052, 'BrassDark', .006, .020) for s in (-1, 1)]+[rivet(.0135, (x, (hy+.015)*math.cos(rad(a)), cz+.240*math.sin(rad(a))), (0, math.cos(rad(a)), 1.3*math.sin(rad(a))), 'Brass', 6) for x in (-.28, .28) for a in (25, 58, 90, 122, 155)]
    L += [sweep('lr', dice([(x, y, cz+.006) for x, y in rim], .3), [(-.026, -.016), (.012, -.016), (.018, -.010), (.018, .010), (.010, .018), (-.026, .018)], 'Gold', True)]
    L += [prism('lk', [(-.052, .085), (.052, .085), (.058, .010), (.044, -.075), (0, -.095), (-.044, -.075), (-.058, .010)], .022, 'Gold', (0, -hy-.044, cz+.005), bv=.007, seg=2), prism('kh', [polar(.0155, 45*i, 0, .006) for i in range(-1, 6)]+[(-.016, -.040), (.016, -.040)], .004, 'Ink', (0, -hy-.0555, cz-.020), bv=0), frame('kr', [polar(.034, 30*i, 0, cz-.026) for i in range(12)], [(-.005, 0), (0, .006), (.005, 0)], 'Brass', -hy-.054), gem(.018, 'Gem_Red', 8, .5)]; aim(L[-1], (0, -hy-.052, cz+.052), (0, -1, 0))
    B += [cyl('hn', .013, .10, 'Brass', (x, hy+.030, cz), (0, 90, 0), .003, 1, 10) for x in (-.28, .28)]
    objs = pack({'Chest': B, 'Coins': C, 'Lid': L}, {'Lid': (0, hy, cz)}); O = {o.name: o for o in objs}; bake_ao([O['Chest'], O['Coins']], .16, 32, ground=0); bake_ao([O['Lid']], .16, 32, others=[O['Chest']]); lift(O['Lid'], 'Velvet_Red', .80); lift(O['Lid'], 'Gold', .62); [lift(O[k], m, .72) for k in ('Chest', 'Lid') for m in ('Wood_Gloss', 'Wood_Walnut')]; ship('Chest', objs)
    fs = [f'{OUT}/_c0.png', f'{OUT}/_c1.png', f'{OUT}/_c2.png']; shoot(fs[0], (1.0, -2.1, 1.15), (0, 0, .30), 50, (760, 640), floor=0); O['Lid'].rotation_euler = (rad(-105), 0, 0); bpy.context.view_layer.update(); shoot(fs[1], (.8, -2.0, 1.45), (0, .05, .42), 46, (760, 640), floor=0); shoot(fs[2], (-.25, -1.0, 1.05), (0, 0, .40), 46, (760, 640), floor=0); tile(fs, f'{OUT}/Chest.png', 3)

if want('Crate'):      # jackpot crate: slot reels front and back, coins on the sides
    reset(); s = .62; h = s/2; B = [box('in', (s-.070, s-.070, s-.050), 'Enamel_Plum', (0, 0, h), bv=0)]
    for a in (-1, 1):
        for b in (-1, 1): B += [box('e', (.074, .074, s-.02), 'Wood_Oak', (a*(h-.020), b*(h-.020), h), bv=.010, seg=1), box('e', (s-.12, .070, .074), 'Wood_Oak', (0, a*(h-.022), h+b*(h-.037)), bv=.010, seg=1), box('e', (.070, s-.12, .074), 'Wood_Oak', (a*(h-.022), 0, h+b*(h-.037)), bv=.010, seg=1)]
    # cast corner caps
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                P = [box('cc', (.112, .112, .016), 'Gold', (h-.044, h-.044, h+.000), bv=.005, seg=1), box('cc', (.112, .016, .112), 'Gold', (h-.044, h+.012, h-.044), bv=.005, seg=1), box('cc', (.016, .112, .112), 'Gold', (h+.012, h-.044, h-.044), bv=.005, seg=1)]+[rivet(.012, (h-.052, h+.020, h-.052), (0, 1, 0), 'Brass', 8), rivet(.012, (h+.020, h-.052, h-.052), (1, 0, 0), 'Brass', 8)]
                for o in P:
                    o.data.transform(Matrix.Diagonal((a, b, c, 1))); o.data.flip_normals() if a*b*c < 0 else None; xform(o, (0, 0, h+(.002 if c > 0 else .002)))
                B += P
    for q in (0, 180):
        P = [prism('rf', rrect(.400, .250, .040, 4), .050, 'Enamel_Coral', (0, -h+.020, h+.010), bv=.010, seg=2), frame('rg', [(x, z+h+.010) for x, z in rrect(.350, .170, .016, 2)], [(-.014, -.004), (-.010, .012), (.004, .020), (.018, .012), (.022, -.004)], 'Gold', -h-.005), prism('rb', rrect(.350, .170, .016, 2), .004, 'Ink', (0, -h-.007, h+.010), bv=0)]
        for i in (-1, 0, 1):
            P += [grid('rl', lambda u, v: Vector((i*.112+(u-.5)*.098, -h-.008-.016*math.cos((v-.5)*math.pi*.9), h+.010+.078*math.sin((v-.5)*math.pi*.9))), 1, 6, 'Enamel_Cream', ang=180)]; t = text('7', .092, .004, 'Plastic_Red', res=1); P.append(deform(t, lambda v: Vector((v.x+i*.112, v.y-h-.010-.016*math.sqrt(max(0, 1-(v.z/.080)**2)), v.z+h+.010))))
        P += [prism('ln', [(-.172, -.003), (.172, -.003), (.172, .003), (-.172, .003)], .003, 'Gold', (0, -h-.0285, h+.010), bv=0)]
        P += [text('JACKPOT', .054, .012, 'Enamel_Mustard', (0, -h+.032, h-.178), res=1, sp=1.08)]+[prism('sr', [(x+k*.085, z+h+.180) for x, z in star(.034 if k else .042)], .020, 'Gold', (0, -h+.036, 0), bv=.004, seg=1) for k in (-1, 0, 1)]
        for k in range(8): b_ = bulb(.0105, (-.185+.370*k/7, -h-.006, h+.1175), n=7); P += b_; b_ = bulb(.0105, (-.185+.370*k/7, -h-.006, h-.0975), n=7); P += b_
        place(P, rot=(0, 0, q)); B += P
    for q in (90, 270):
        k = coin(.150, .040, 'Gold', '$', n=28, detail=1); place(k, rot=(90, 0, 0)); place(k, (0, -h+.020, h)); P = k+[prism('pb', [(-.30, -.035), (.30, -.035), (.30, .035), (-.30, .035)], .026, 'Wood_Oak', (0, -h+.026, 0), (0, a_, 0), .006, 1) for a_ in (43, -43)]
        xform(P[-1], (0, 0, h)); xform(P[-2], (0, 0, h)); place(P, rot=(0, 0, q)); B += P
    # planked top with a lifting ring
    B += [box('tp', (s-.13, (s-.13)/4-.006, .030), 'Wood' if i % 2 else 'Wood_Oak', (0, -(s-.13)/2+(s-.13)/4*(i+.5), s-.032), bv=.007, seg=1) for i in range(4)]+[lathe('lp', [(.092, -.01), (.092, .006), (.078, .016), (.030, .016), (.026, .028), (0, .030)], 'Gold', (0, 0, s-.018), n=22), tube('lr', [(-.050, 0, s+.004), (-.058, .018, s+.016), (-.044, .052, s+.018), (0, .068, s+.018), (.044, .052, s+.018), (.058, .018, s+.016), (.050, 0, s+.004)], .0105, 'Iron', 7, smooth_pts=3)]
    objs = pack({'Crate': B}); bake_ao(objs, .14, 32, ground=0); ship('Crate', objs); sheet('Crate', [((1.0, -1.7, 1.15), (0, 0, .31)), ((-.9, 1.2, 1.5), (0, 0, .33))], (760, 640), floor=0)

if want('Key'):        # Nickel's master key: a raccoon for a bow, the same on both sides
    reset(); B = []; cz = .205; pts = curve([(0, .106, 0), (.032, .104, 0), (.058, .118, 0), (.094, .146, 0), (.108, .140, 0), (.106, .098, 0), (.104, .064, 0), (.112, .020, 0), (.132, -.020, 0), (.106, -.044, 0), (.074, -.078, 0), (.036, -.100, 0), (0, -.106, 0)], 2)
    head = [(p.x, p.y) for p in pts]; head = head+[(-x, z) for x, z in head[-2:0:-1]]; head = [(x*.94, z*.94) for x, z in head]
    dome = lambda x, z: .0130+.0190*max(0, 1-(x/.112)**2-(z/.112)**2)**.8; n = len(head); V_ = [(x*k, -dome(x*k, z*k), z*k+cz) for k in (1, .93, .80, .62, .42, .20) for x, z in head]+[(0, -dome(0, 0), cz)]; F_ = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(5) for i in range(n)]+[(5*n+i, 5*n+(i+1) % n, 6*n) for i in range(n)]
    fc = mesh('fc', V_, F_, 'Gold', 180, False); up_ = sum(p.normal.y*p.area for p in fc.data.polygons); fc.data.flip_normals() if up_ > 0 else None; B += [prism('hd', head, .024, 'Gold', (0, 0, cz), bv=0)]
    F = [frame('hr', [(x*.95, z*.95+cz) for x, z in head[::-1]], [(-.010, -.002), (-.006, .009), (0, .012), (.006, .009), (.010, -.002)], 'Gold', -.011)]
    for a in (-1, 1):
        m = [(.004, .022), (.030, .046), (.066, .044), (.096, .016), (.112, -.018), (.084, -.024), (.050, -.034), (.022, -.026), (.008, -.004)]; m = [(a*x*.88, z*.88) for x, z in m][::a]
        F += [prism('mk', m, .006, 'Ink', (0, -.0150, cz), bv=.0015, seg=1), lathe('ec', [(.0215, -.003), (.0225, .003), (.0185, .0065), (.0165, .003)], 'Gold', (a*.044, -.0175, cz+.004), (90, 0, 0), 16), aim(gem(.0178, 'Gem_Green', 8, .4), (a*.044, -.0200, cz+.004), (0, -1, 0))]
        F += [prism('ei', [(a*x, z) for x, z in ((.066, .092), (.088, .112), (.087, .072))][::a], .005, 'Enamel_Coral', (0, -.0140, cz), bv=.001, seg=1), prism('wk', [(a*x, z) for x, z in ((.030, -.050), (.066, -.046), (.066, -.042), (.030, -.044))][::a], .003, 'Ink', (0, -.0140, cz), bv=0)]
    F += [sphere('mz', 1, 'Gold', (0, -.0150, cz-.048), (.034, .014, .026), u=12, v=8), sphere('ns', 1, 'Ink', (0, -.0275, cz-.036), (.0125, .0070, .0090), u=10, v=6), prism('st', [(-.007, .030), (.007, .030), (.004, .082), (-.004, .082)], .005, 'Ink', (0, -.0140, cz), bv=.001, seg=1)]
    for o in F[1:]: deform(o, lambda v: Vector((v.x, v.y-(dome(v.x, v.z-cz)-.0130), v.z)))
    F.append(fc); G = []
    for o in F: c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); xform(c, rot=(0, 0, 180)); G.append(c)
    B += F+G
    B += [lathe('sh', [(0, -.250), (.010, -.248), (.017, -.240), (.019, -.232), (.014, -.222), (.0165, -.216), (.0165, -.075), (.0240, -.068), (.0260, -.058), (.0240, -.048), (.0165, -.040), (.0150, .000), (.0180, .030), (.0240, .050), (.0330, .058), (.0340, .068), (.0300, .076), (.0200, .082), (.0220, .092), (.0300, .100), (.0240, .112), (.010, .118)], 'Gold', n=24, angle=50), torus('rg', .0215, .0042, 'Enamel_Coral', (0, 0, .036), n=20, k=6)]
    B += ring(lambda i: aim(gem(.0062, 'Gem_Red', 6, .4), (.0335, 0, .063), (1, 0, 0)), 8)
    bit = [(.008, -.212), (.050, -.212), (.050, -.200), (.094, -.200), (.094, -.172), (.074, -.172), (.074, -.160), (.094, -.160), (.094, -.130), (.066, -.130), (.066, -.118), (.086, -.118), (.086, -.100), (.008, -.100)]
    B += [prism('bt', bit, .022, 'Gold', bv=.0035, seg=2, holes=[[polar(.0105, 45*i, .036, -.156) for i in range(8)]])]+[frame('br', [polar(.0155, 45*i, .036, -.156) for i in range(8)], [(-.003, -.001), (0, .003), (.003, -.001)], 'Brass', y) for y in (-.011,)]; c = B[-1].copy(); c.data = B[-1].data.copy(); bpy.context.scene.collection.objects.link(c); xform(c, (-.072, 0, 0)); xform(c, rot=(0, 0, 180)); B.append(c)
    objs = pack({'Key': B}); bake_ao(objs, .04, 32, .8); ship('Key', objs); sheet('Key', [((.22, -.95, .12), (0, 0, .03)), ((-.35, .85, .30), (0, 0, .03))], (620, 760))
