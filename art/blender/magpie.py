"""Magpie, the light-fingered delivery drone: a clockwork bird with a ducted fan in each wing.
blender -b -P magpie.py builds Props/Drone.fbx. VIEW=... renders previews instead."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raccoon as R; from raccoon import *

HUB = A3((.362, -.015, .080)); DR = .156; HEAD = A3((0, -.275, .120))
def feather(p, d, L, w, m, up=(0, 0, 1), bend=0., t=.010, tip=None):
    """A riveted metal feather: pointed-oval blade with a raised quill, curving down by bend."""
    d = Vector(d).normalized(); sd = d.cross(Vector(up)).normalized(); u = sd.cross(d); rows = []
    for v, k in ((0, .50), (.30, .92), (.68, 1.0), (.90, .70), (1, .12)):
        c = Vector(p)+d*(L*v)-u*(bend*v*v); ww = w*.5*k; rows.append([tuple(c-sd*ww), tuple(c+u*t*(1 if v < .95 else .3)), tuple(c+sd*ww), tuple(c-u*t*.35)])
    o = add_mesh('fe', rows, m, caps=(0, -1), angle=28)
    if tip:
        o.data.materials.append(mat(tip))
        for q in o.data.polygons: q.material_index = int((q.center-Vector(p)).dot(d) > L*.70)
    return o

def bird():
    P = []; E = []
    f = U(.055, ell((0, .035, -.005), (.150, .205, .128)), ell(tuple(HEAD), (.136, .130, .126)), cap((0, -.06, .03), (0, -.20, .08), .085, .080)); f = U(.05, f, cap((0, .20, .015), (0, .30, .030), .060, .040))
    belly = lambda p: -U(.04, ell((0, -.005, -.100), (.165, .155, .100)), ell((0, .09, -.075), (.16, .12, .075)))(p)
    P.append(sculpt('body', f, (-.2, -.45, -.18), (.2, .40, .28), .0105, 'Feather_Black', 1560, [(belly, 'Feather_White')]))
    nf = frame((0, -.150, .062), (0, -1, .42)); rg = [nf @ Vector((math.cos(t), math.sin(t), 0)) for t in np.linspace(0, 2*math.pi, 24, endpoint=False)]; c0 = nf.translation; P.append(tube('collar', [hit(f, [tuple(c0+(q-c0)*.3)], tuple(c0-q), -.0)[0] for q in rg], .0125, 'Brass', 6, closed=True))
    P += [feather((x, -.245, .222-abs(x)*.5), (x*3.4, 1, .50-abs(x)*4), L, .052, m, t=.013, bend=-.015) for x, L, m in ((-.030, .125, 'Feather_Teal'), (.030, .125, 'Feather_Teal'), (0, .165, 'Feather_Blue'))]      # crest
    # beak: hooked upper, jutting lower
    up = U(.012, chain([(0, -.360, .098), (0, -.430, .092), (0, -.490, .068), (0, -.505, .040)], [.046, .036, .020, .005], 5, flat=((1, 0, 0), 1.12))); dn = chain([(0, -.355, .062), (0, -.420, .052), (0, -.468, .044)], [.036, .025, .006], 5)
    P += [sculpt('beak', up, (-.07, -.53, .02), (.07, -.31, .16), .0075, 'Beak', 260), sculpt('beak', dn, (-.06, -.5, .0), (.06, -.31, .11), .0075, 'Beak', 130)]
    # eyes: one plain lens, one nosy telescopic one
    for s, r, ln in ((-1, .050, .0), (1, .060, .030)):
        n = Vector((s*.60, -.78, .20)).normalized(); p = hit(f, [tuple(Vector(HEAD)+Vector((s*.075, -.07, .035))+n*.3)], tuple(-n), 0)[0]; M = frame(p-n*.018, n, (0, 0, 1)); h = .030+ln
        Q = [lathe('rim', [(r*1.22, -.01), (r*1.26, .012), (r*1.10, .020), (r*1.10, h-.004), (r*1.20, h), (r*1.20, h+.012), (r*1.02, h+.016), (r*.96, h+.004)], 'Brass', n=20), lathe('lens', [(r*.98, h), (r*.80, h+.013), (r*.45, h+.021), (0, h+.024)], 'Eye_Pupil', n=18), xform(lathe('hl', [(r*.24, 0), (0, .003)], 'Feather_White', n=8), (r*.36, s*r*-.0+r*.30, h+.0205), (0, 14, 0))]
        E.append(put(lathe('iris', [(r*.80, h+.0135), (r*.74, h+.0170), (r*.54, h+.0205), (r*.50, h+.0195)], 'Glow_Mint', n=20), M)); P += [put(o, M) for o in Q]
        lid = [[(r*1.22*math.cos(a)*k, r*1.22*math.sin(a)*k, z) for a in np.linspace(math.radians(90-62), math.radians(90+62), 9)] for k, z in ((1.02, h-.012), (1.04, h+.020), (.80, h+.030), (.74, h+.024))]
        P.append(put(add_mesh('lid', lid, 'Feather_Black', closed=False, angle=50), M @ Matrix.Rotation(math.radians(-90+s*10), 4, 'Z')))
    # wings
    R0 = []
    for s in (-1, 1):
        H = Vector((s*HUB[0], HUB[1], HUB[2])); a = lambda q: Vector((s*q[0], q[1], q[2]))
        P.append(sculpt('arm', U(.03, ell((s*.135, -.015, .060), (.062, .120, .050), (0, s*8, 0)), cap((s*.13, -.02, .062), (s*.166, -.012, .072), .046, .030)), (min(0, s*.26), -.17, -.02), (max(0, s*.26), .14, .14), .0105, 'Feather_White', 200))
        P.append(put(lathe('duct', [(DR, -.030), (DR+.016, -.034), (DR+.030, -.012), (DR+.026, .020), (DR+.010, .032), (DR-.002, .026), (DR, -.030)], 'Feather_Black', n=28, angle=50), Matrix.Translation(H)))
        P.append(put(torus('lip', DR+.004, .0085, 'Brass', n=28, k=5), Matrix.Translation(H+Vector((0, 0, .028)))))
        P += [tube('vane', [H+Vector((DR*math.cos(t), DR*math.sin(t), -.018)), H+Vector((0, 0, -.018))], .0085, 'Feather_Black', 5) for t in np.radians((90, 210, 330))]+[put(lathe('mot', [(0, -.040), (.022, -.036), (.030, -.020), (.030, .004), (.018, .010), (0, .010)], 'Brass', n=12), Matrix.Translation(H))]
        W = ((-24, .160, 'Feather_White'), (-3, .195, 'Feather_White'), (19, .222, 'Feather_White'), (42, .235, 'Feather_Blue'), (65, .225, 'Feather_Teal'), (89, .195, 'Feather_Blue'), (114, .155, 'Feather_Teal'))
        for i, (ph, L, m) in enumerate(W):      # flight feathers sweep back off the duct, white windows first
            t = math.radians(ph); k = i/6; rt = H+Vector((s*math.cos(t)*(DR+.008), math.sin(t)*(DR+.008), .004-.0035*i)); d = Vector((s*(.95-.93*k), .34+.66*k, -.05)); P.append(feather(rt-d.normalized()*.01, d, L, .098, m, bend=.030, t=.011, tip='Feather_Black' if i < 3 else None)); P.append(feather(rt+Vector((0, 0, .014)), d, L*.40, .084, 'Feather_Black', bend=.006, t=.009))
        b = []
        for k in range(3):
            t = 2*math.pi*k/3; c = Vector((math.cos(t), math.sin(t), 0)); q = Vector((-math.sin(t), math.cos(t), 0)); b.append(add_mesh('blade', [[tuple(c*r+q*(w*x)+Vector((0, 0, z*tw+dz))) for x, z, dz in ((-1, -1, 0), (0, 0, .004), (1, 1, 0), (0, 0, -.003))] for r, w, tw in ((.012, .012, .012), (.060, .026, .012), (.118, .027, .007), (DR-.010, .014, .004))], 'Feather_White', caps=(0, -1), angle=40))
            b.append(add_mesh('tipb', [[tuple(c*r+q*(w*x)+Vector((0, 0, z*tw+dz))) for x, z, dz in ((-1, -1, 0), (0, 0, .0055), (1, 1, 0), (0, 0, -.0045))] for r, w, tw in ((.120, .0275, .007), (DR-.009, .0145, .004))], 'Beak', caps=(0, -1), angle=40))
        b.append(lathe('spin', [(.026, -.008), (.026, .010), (.015, .026), (0, .032)], 'Brass', n=14)); R0.append((b, H+Vector((0, 0, .016))))
    # tail: a long graduated wedge with an oily sheen
    for i, (a, L, m) in enumerate(((-30, .21, 'Feather_Black'), (30, .21, 'Feather_Black'), (-21, .28, 'Feather_Blue'), (21, .28, 'Feather_Blue'), (-11, .335, 'Feather_Teal'), (11, .335, 'Feather_Teal'), (0, .385, 'Feather_Blue'))): t = math.radians(a); P.append(feather((math.sin(t)*.05, .285, .024+.004*i), (math.sin(t), math.cos(t), .10), L, .090, m, bend=.030, t=.010))
    P += [put(torus('tr', .048, .013, 'Brass', n=18, k=6, scale=(1.1, .8, 1)), frame((0, .285, .028), (0, 1, .1)))]
    # wind-up key
    K = [tube('ks', [(0, 0, -.02), (0, 0, .055)], .009, 'Brass', 8)]+[put(torus('kw', .024, .0075, 'Brass', n=14, k=5, scale=(1.15, 1, 1)), Matrix.Translation((x, 0, .070)) @ Matrix.Rotation(math.radians(90), 4, 'X')) for x in (-.028, .028)]
    P += [put(o, Matrix.Translation((0, .075, .112)) @ Matrix.Rotation(math.radians(38), 4, 'Z') @ Matrix.Rotation(math.radians(8), 4, 'X')) for o in K]
    # legs and talons shaped round a stack about .5 m down
    for s in (-1, 1):
        P.append(tube('thigh', [(s*.062, .03, -.060), (s*.085, .03, -.130), (s*.092, .03, -.175)], .04, 'Feather_Black', 9, radii=[.052, .046, .022])); P += [tube('leg', [(s*.092, .03, -.16), (s*.105, .015, -.345)], .0130, 'Beak', 7), lathe('ank', [(0, -.020), (.022, -.014), (.024, .004), (.014, .018)], 'Brass', (s*.107, .012, -.350), n=10)]
        for y, r in ((-.105, 1), (0, 1.05), (.105, 1)): P.append(tube('toe', [(s*.107, .012, -.350), (s*.165, y*.62+.005, -.368), (s*.232, y, -.440), (s*.236, y, -.520), (s*.180, y, -.578)], .012, 'Beak', 6, radii=[.0150, .0145*r, .0135, .0115, .0030], smooth_pts=2))
    return P, E, R0

def build():
    P, E, R0 = bird(); o = {}
    if os.environ.get('COUNT'): c = {}; [c.__setitem__(q.name.split('.')[0], c.get(q.name.split('.')[0], 0)+tris(q)) for q in P]; print(sorted(c.items(), key=lambda a: -a[1]))
    o['Drone'] = join(P, 'Drone'); o['Eye'] = join(E, 'Eye')
    for i, (b, h) in enumerate(R0): o[f'Rotor{i}'] = join(b, f'Rotor{i}'); o[f'Rotor{i}'].location = h
    bpy.context.view_layer.update(); bake_ao([o['Drone']], .12, 24); bake_ao([v for k, v in o.items() if k != 'Drone'], .02, 12)
    for k, v in o.items():
        if k != 'Drone': v.parent = o['Drone']
    return o

if __name__ == '__main__':
    V = os.environ.get('VIEW', ''); R.OUT = OUT; reset(); o = build(); n = {k: tris(v) for k, v in o.items()}; print(n, 'TOTAL', sum(n.values()), [tuple(round(v, 3) for v in c) for c in (o['Drone'].bound_box[0], o['Drone'].bound_box[6])])
    if not V:
        export('Drone', list(o.values()), 'Props')
        for k in o: print('ORIGIN', k, tuple(round(v, 4) for v in o[k].matrix_world.translation), n[k])
    if V == 'bird': sheet('m', (0, .02, -.10), 4.2, (1000, 800), 100, views=((0, 0), (-38, 18), (-90, 5), (-150, 35)))
    if V == 'carry':
        for i in range(6): xform(box('b', (.31, .135, .052), 'Money', (0, 0, 0), bv=.004), ((i % 2-.5)*-.14, -(i % 3-1)*.03, -.52+i//2*.052), (0, 0, -(90+i*13)))
        sheet('m', (0, .02, -.18), 4.4, (1000, 800), 100, views=((0, 0), (-38, 8)))
    if V == 'far': sheet('m', (0, 0, -.1), 9, (700, 500), 50, views=((-30, -12), (-120, -15), (0, -5), (-200, -20)))
