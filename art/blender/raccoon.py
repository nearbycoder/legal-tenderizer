"""Nickel and the player: two raccoon burglars. Organic forms are sculpted as smooth distance fields (this file's toolkit,
also used by gus.py and magpie.py), meshed, then recoloured along exact curves so fur markings stay crisp at any poly count."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
import numpy as np
def seg(n): return n*2 if QUALITY > 1.4 else n
QUALITY = 1.0      # portraits sculpt the same model with a denser mesh
OUT = os.environ.get('LT_PREVIEW', '/tmp'); UI = os.path.join(ROOT, 'game', 'Assets', 'Resources', 'Portraits')

# ---------- sculpting toolkit: every field maps (N,3) points to signed distance ----------
def nrm(v): return np.sqrt((v*v).sum(-1))
def A3(v): return np.array(v, float)
def rotm(r): return np.array(Euler([math.radians(a) for a in r]).to_matrix())
def ell(c, r, rot=None):
    c, r = A3(c)+1e-6, A3(r); R = rotm(rot) if rot else None
    def f(P):
        q = P-c
        if R is not None: q = q @ R
        a = nrm(q/r); return a*(a-1)/np.maximum(nrm(q/(r*r)), 1e-9)
    return f
def cap(a, b, r0, r1, flat=None):
    """Round cone; flat=(direction, factor) squashes it into a leaf."""
    a, b = A3(a), A3(b); ab = b-a; L = max(ab @ ab, 1e-12); fd = None
    if flat: fd = A3(flat[0])/np.linalg.norm(flat[0]); fk = flat[1]
    def f(P):
        t = np.clip((P-a) @ ab/L, 0, 1); v = P-a-t[:, None]*ab
        if fd is not None: v = v+(v @ fd)[:, None]*fd*(fk-1); return (nrm(v)-(r0+(r1-r0)*t))/(fk*.5+.5)
        return nrm(v)-(r0+(r1-r0)*t)
    return f
def spline(pts, n=5):
    P = [A3(p) for p in pts]; Q = []
    for i in range(len(P)-1):
        p0, p1, p2, p3 = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for s in range(n): t = s/n; Q.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return Q+[P[-1]]
def chain(pts, radii, n=5, flat=None):
    """Tapering bent tube: fur tufts, fingers, grooves. flat=(direction, factor) squashes it. Far points get a cheap bound."""
    S = np.eye(3); fk = 1.0
    if flat: d = A3(flat[0])/np.linalg.norm(flat[0]); fk = flat[1]; S = S+(fk-1)*np.outer(d, d)
    Q = [S @ q for q in spline(pts, n)]; R = np.interp(np.linspace(0, len(radii)-1, len(Q)), range(len(radii)), radii); C = [cap(a, b, r, s) for a, b, r, s in zip(Q, Q[1:], R, R[1:])]; c = np.mean(Q, 0); br = max(np.linalg.norm(q-c) for q in Q)+max(radii)
    def f(P):
        P = P @ S; d = nrm(P-c)-br; near = d < .10*fk
        if near.any(): d[near] = np.minimum.reduce([g(P[near]) for g in C])
        return d/(.5+.5*fk)
    return f
def rbox(c, s, r=.01, rot=None):
    c, h = A3(c), A3(s)/2-r; R = rotm(rot) if rot else None
    def f(P):
        q = P-c
        if R is not None: q = q @ R
        q = np.abs(q)-h; return nrm(np.maximum(q, 0))+np.minimum(q.max(-1), 0)-r
    return f
def half(n, d): n = A3(n)/np.linalg.norm(n); return lambda P: P @ n-d
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def U(k, *fs):
    def f(P):
        d = fs[0](P)
        for g in fs[1:]: d = smin(d, g(P), k) if k else np.minimum(d, g(P))
        return d
    return f
def cut(a, b, k=.004): return lambda P: -smin(-a(P), b(P), k)
def both(a, b, k=.004): return lambda P: -smin(-a(P), -b(P), k)
def grow(a, r): return lambda P: a(P)-r
def lr(f): return lambda P: f(np.column_stack((np.abs(P[:, 0]), P[:, 1:])))     # mirrored left/right
TET = A3([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)])
def grad(f, P, e=.0012): return sum(t*f(P+t*e)[:, None] for t in TET)/(4*e)
def snap(f, P, k=3, lim=.02):
    for _ in range(k):
        g = grad(f, P); d = f(P); s = d/np.maximum((g*g).sum(-1), .05); P = P-g*np.clip(s, -lim, lim)[:, None]
    return P
def onto(f, pts, off=0):
    """Lift guide points on to a sculpted surface, so straps and stitches hug it."""
    P = snap(f, np.array([tuple(p) for p in pts], float), 12); g = grad(f, P); return [Vector(p) for p in P+g/nrm(g)[:, None]*off]
def hit(f, pts, d, off=0):
    """Shoot guide points along d until they land on the surface."""
    P = np.array([tuple(p) for p in pts], float); d = A3(d)/np.linalg.norm(d)
    for _ in range(70): P = P+d*np.clip(f(P)*.8, -.02, .05)[:, None]
    g = grad(f, P); return [Vector(p) for p in P+g/nrm(g)[:, None]*off]
def decal(o, f, M, off=.0):
    """Wrap a flat object (drawn in local XY, thickness Z) on to a surface."""
    v = o.data.vertices; L = np.array([p.co[:] for p in v]); R = A3(M.to_3x3()); c = A3(M.translation); Q = np.array([tuple(q) for q in hit(f, c+L[:, :1]*R[:, 0]+L[:, 1:2]*R[:, 1]+R[:, 2]*.10, -R[:, 2])]); g = grad(f, Q); g /= nrm(g)[:, None]
    for p, q, n, z in zip(v, Q, g, L[:, 2]): p.co = q+n*(z+off)
    o.data.update(); return o
def nets(f, lo, hi, res):
    """Sparse surface nets."""
    B = 8; lo = A3(lo); n = [int(math.ceil((h-l)/res/B))*B+1 for l, h in zip(lo, hi)]; V = np.empty(n, np.float32); nb = [(k-1)//B for k in n]
    bc = np.stack(np.meshgrid(*[np.arange(b) for b in nb], indexing='ij'), -1).reshape(-1, 3); cd = f(lo+(bc*B+B/2)*res); near = np.abs(cd) < B*res*1.35; o = np.arange(B+1); off = np.stack(np.meshgrid(o, o, o, indexing='ij'), -1).reshape(-1, 3)
    for c, d in zip(bc[~near], cd[~near]): V[c[0]*B:c[0]*B+B+1, c[1]*B:c[1]*B+B+1, c[2]*B:c[2]*B+B+1] = d
    hot = bc[near]
    for s in range(0, len(hot), 300):
        h = hot[s:s+300]; I = (h[:, None]*B+off).reshape(-1, 3); V[I[:, 0], I[:, 1], I[:, 2]] = f(lo+I*res)
    S = V < 0; c8 = [S[i:S.shape[0]-1+i, j:S.shape[1]-1+j, k:S.shape[2]-1+k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]; cnt = sum(c.astype(np.int8) for c in c8); C = np.argwhere((cnt > 0) & (cnt < 8)); ID = np.full(cnt.shape, -1, np.int32); ID[C[:, 0], C[:, 1], C[:, 2]] = np.arange(len(C)); acc = np.zeros((len(C), 3)); m = np.zeros(len(C))
    for ax in range(3):
        for j in (0, 1):
            for k in (0, 1):
                a = C.copy(); a[:, (ax+1) % 3] += j; a[:, (ax+2) % 3] += k; b = a.copy(); b[:, ax] += 1; va, vb = V[tuple(a.T)], V[tuple(b.T)]; x = (va < 0) != (vb < 0); t = np.where(x, va/np.where(x, va-vb, 1), 0); acc[x] += (a+(b-a)*t[:, None])[x]; m += x
    P = lo+acc/m[:, None]*res; F = []
    for ax in range(3):
        u, v = (ax+1) % 3, (ax+2) % 3; sl = [slice(None)]*3; s2 = list(sl); sl[ax] = slice(0, -1); s2[ax] = slice(1, None); E = np.argwhere(S[tuple(sl)] != S[tuple(s2)]); E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < S.shape[u]-1) & (E[:, v] < S.shape[v]-1)]; q = []
        for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): c = E.copy(); c[:, u] -= du; c[:, v] -= dv; q.append(ID[tuple(c.T)])
        q = np.stack(q, 1); fl = ~S[tuple(E.T)]; q[fl] = q[fl][:, ::-1]; F.append(q)
    return P, np.concatenate(F)
def recolour(o, f, paint):
    """Split triangles exactly along each field's zero contour and give the positive side that material."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    for g, mn in paint:
        if mn not in [m.name for m in me.materials]: me.materials.append(mat(mn))
        mi = [m.name for m in me.materials].index(mn); 
        for _ in range(3):      # narrow markings can slip between vertices: add one where they do
            val = {v: x for v, x in zip(bm.verts, g(np.array([v.co[:] for v in bm.verts])))}; E = [e for e in bm.edges if val[e.verts[0]]*val[e.verts[1]] > 0 and min(abs(val[e.verts[0]]), abs(val[e.verts[1]])) < e.calc_length()]
            if not E: break
            T = (.2, .35, .5, .65, .8); X = g(np.array([e.verts[0].co.lerp(e.verts[1].co, t)[:] for e in E for t in T])).reshape(-1, 5)*np.sign([val[e.verts[0]] for e in E])[:, None]; F2 = [(e, T[int(i)]) for e, i, x in zip(E, X.argmin(1), X.min(1)) if x < -.0004]
            if not F2: break
            for e, t in F2: bmesh.utils.edge_split(e, e.verts[0], t)
            bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 3])
        bm.verts.ensure_lookup_table(); bm.verts.index_update(); val = list(g(np.array([v.co[:] for v in bm.verts]))); moved = set()
        for e in list(bm.edges):       # slide nearby vertices on to the contour instead of making slivers
            a, b = e.verts; va, vb = val[a.index], val[b.index]
            if va*vb >= 0: continue
            t = va/(va-vb)
            for v, w, s in ((a, b, t), (b, a, 1-t)):
                if s < .22 and v.index not in moved and all((q.co-v.co).dot(w.co-v.co) > 0 for q in (e2.other_vert(v) for e2 in v.link_edges) if val[q.index]*val[v.index] < 0): v.co = v.co.lerp(w.co, s); val[v.index] = 0; moved.add(v.index); break
        zero = {v for v in bm.verts if val[v.index] == 0}; sg = {v: val[v.index] for v in bm.verts}
        X = [e for e in bm.edges if sg[e.verts[0]]*sg[e.verts[1]] < 0]; A = np.array([e.verts[0].co[:] for e in X]).reshape(-1, 3); D = np.array([e.verts[1].co[:] for e in X]).reshape(-1, 3)-A; sa = np.sign([sg[e.verts[0]] for e in X]); lo, hi = np.zeros(len(X)), np.ones(len(X))
        for _ in range(12 if X else 0): m = (lo+hi)/2; same = g(A+D*m[:, None])*sa > 0; lo = np.where(same, m, lo); hi = np.where(same, hi, m)
        for e, t in zip(X, np.clip((lo+hi)/2, .02, .98)):
            a, b = e.verts; _, nv = bmesh.utils.edge_split(e, a, t); sg[nv] = 0; zero.add(nv)
        for fc in list(bm.faces):
            z = [v for v in fc.verts if v in zero]
            if len(fc.verts) > 3 and len(z) >= 2:
                for i in range(len(z)):
                    for j in range(i+1, len(z)):
                        if not any({z[i], z[j]} == set(e.verts) for e in fc.edges) and fc.is_valid and len(fc.verts) > 3: bmesh.utils.face_split(fc, z[i], z[j]); break
                    else: continue
                    break
        for fc in bm.faces:
            s = max((sg[v] for v in fc.verts), key=abs)
            if s > 0 or (s == 0 and g(np.array([fc.calc_center_median()[:]]))[0] > 0): fc.material_index = mi
        bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 3]); zl = [v for v in bm.verts if v in zero]
        if zl:      # land boundary vertices on the true curve, not its chord
            Q = np.array([v.co[:] for v in zl]); n = np.array([v.normal[:] for v in zl]); Q0 = Q.copy()
            for _ in range(3): h = grad(g, Q); h -= (h*n).sum(-1)[:, None]*n; Q = Q-h*np.clip(g(Q)/np.maximum((h*h).sum(-1), .05), -.003, .003)[:, None]
            for v, q, q0 in zip(zl, Q, Q0):
                if np.linalg.norm(q-q0) < .006: v.co = q
    bm.to_mesh(me); bm.free()
def sculpt(name, f, lo, hi, res, m, tris=None, paint=(), relax=2, keep=None):
    P, F = nets(f, lo, hi, res); P = snap(f, P); E = np.unique(np.sort(np.concatenate([F[:, [i, (i+1) % 4]] for i in range(4)]), 1), axis=0); deg = np.bincount(E.ravel(), minlength=len(P))
    for _ in range(relax):
        s = np.zeros_like(P); np.add.at(s, E[:, 0], P[E[:, 1]]); np.add.at(s, E[:, 1], P[E[:, 0]]); P = snap(f, P*.4+s/np.maximum(deg, 1)[:, None]*.6, 2)
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.update(); o = link(me, name, m); n = 2*len(F); tris = tris and tris*QUALITY
    if tris and tris < n: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris/n; d.use_collapse_triangulate = True
    if tris and tris < n and keep:      # keep(P) 0..1 protects detail there
        g = o.vertex_groups.new(name='k'); w = keep(P)
        for v in range(len(P)): g.add([v], 1-.5*float(w[v]), 'REPLACE')
        d.vertex_group = 'k'; d.vertex_group_factor = 1
    if tris and tris < n: apply_mods(o)
    if paint: recolour(o, f, paint)
    me = o.data; me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); P = np.array([v.co[:] for v in me.vertices]); g = grad(f, P, res*.35); g /= np.maximum(nrm(g), 1e-6)[:, None]; me.normals_split_custom_set_from_vertices(g.tolist()); return o
def zig(a, n): x = (a*n) % 1; return 1-np.abs(x*2-1)      # triangle wave 0..1, for jagged fur edges

def add_mesh(name, rows, m, closed=True, caps=(), angle=60):
    """Grid of rings (or strips) to mesh; caps fills the first/last ring."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for a, b in zip(R, R[1:]):
        for i in range(n if closed else n-1): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    for c in caps: bm.faces.new(R[c])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return smooth(link(me, name, m), angle)
def rev(name, prof, m, n=32, fn=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), angle=60):
    """Lathe whose radius is shaped by fn(angle, ring index) -> multiplier: ribs, panels, gathers."""
    o = add_mesh(name, [[(r*k*math.cos(a), r*k*math.sin(a), z) for a in [2*math.pi*i/n for i in range(n)] for k in [fn(a, j) if fn else 1]] for j, (r, z) in enumerate(prof)], m, angle=angle); xform(o, loc, rot, scale); return o
def ribs(k, d=.035, hi=3): return lambda a, j: 1+(d*(1 if math.cos(a*k) > 0 else -1) if 1 < j <= hi else 0)
def frame(p, z, x=(1, 0, 0)):
    """Matrix placing local Z along z, local X near x."""
    z = Vector(z).normalized(); y = z.cross(Vector(x)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(p); return M
def put(o, M): o.data.transform(M); o.data.update(); return o
def ticks(f, items, m, name='tick'):
    """Little lifted fur locks lying on a surface. items: (start, direction, length, width)"""
    out = []; n = 5
    for p, d, L, w in items:
        T = np.linspace(0, 1, n); C = snap(f, A3(p)+np.outer(T, A3(d)/np.linalg.norm(d)*L), 8); g = grad(f, C); g /= nrm(g)[:, None]; t = np.gradient(C, axis=0); t /= nrm(t)[:, None]; sd = np.cross(t, g); rows = []
        for i, u in enumerate(T):
            ww = w*.5*[.55, 1, .95, .62, .02][i]; h = w*[.0, .30, .38, .34, .22][i]; lift = L*.16*u*u; c = C[i]+g[i]*(lift-.001); rows.append([tuple(c-sd[i]*ww), tuple(c+g[i]*h), tuple(c+sd[i]*ww), tuple(c-g[i]*min(.004, lift*.5+.001))])
        out.append(add_mesh(name, rows, m, caps=(0,), angle=75))
    return out
def text(s, h, depth, m, bv=.001, font='LilitaOne.ttf'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(os.path.join(ROOT, 'game/Assets/Resources/Fonts', font), check_existing=True); cu.size = h/.70; cu.extrude = depth/2; cu.bevel_depth = bv; cu.bevel_resolution = 0; cu.offset = -bv*.8; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 2
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); active(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.materials.clear(); o.data.materials.append(mat(m)); return smooth(o, 35)

# ---------- head ----------
HZ = 1.04; EYE = A3((.110, -.170, 1.050)); ER = .089; NECK = (0, .03, .84); JAW = (0, -.085, .905)
NICKEL = dict(fur='Fur_Grey', dark='Fur_Dark', light='Fur_Cream', iris='Iris_Amber')
PLAYER = dict(fur='Paper_Old', dark='Soil', light='Feather_White', iris='Iris_Green', scruff=True)
def wrap(P, c=.10, r=.27): return np.column_stack((r*np.arctan2(np.abs(P[:, 0]), np.maximum(c-P[:, 1], -.5)), np.zeros(len(P)), P[:, 2]))   # unrolls the head so markings keep their shape round the side
def eyeball(s, st, look=(0, 0), pupil=1.0, R=ER):
    """Concentric rings about the gaze axis, so iris edges are perfect circles."""
    P = []; a = [0, 20*pupil, 35, 38.5, 180]; ms = ['Eye_Pupil', st['iris'], 'Eye_Pupil', 'Eye_White']
    for i, m in enumerate(ms):
        k = (2, 2, 1, 6)[i]; pr = [(R*math.sin(math.radians(x)), R*math.cos(math.radians(x))) for x in np.linspace(a[i], a[i+1], k+1)]; P.append(lathe('e', pr, m, (0, 0, 0), (90, 0, 0), 28, angle=180))
    for ax, az, r in ((-13, 16, 9.5), (12, -13, 4.5)):     # catchlights sit just proud of the cornea
        o = lathe('g', [(0, R*1.006), (R*1.003*math.sin(math.radians(r)), R*1.003*math.cos(math.radians(r)))], 'Eye_White', n=14); o.data.transform(Matrix.Rotation(math.radians(90), 4, 'X')); o.data.transform(Euler((math.radians(-az), 0, math.radians(ax))).to_matrix().to_4x4()); P.append(o)
    o = join(P, 'Eye'+'RL'[s > 0]); o.data.transform(Euler((math.radians(look[1]), 0, math.radians(look[0]))).to_matrix().to_4x4()); o.data.transform(Matrix.Translation((s*EYE[0], EYE[1], EYE[2]))); return o
def lid(s, m, e0, e1, tilt=0, r0=.0912, r1=.0982, n=18, arch=0):
    """Eyelid: a thick spherical visor hinged on X. e0 = lip elevation in degrees (0 = straight ahead), e1 = where it disappears into the head."""
    bm = bmesh.new(); up = 1 if e1 > e0 else -1; rows = []; mid, t = (r0+r1)/2, (r1-r0)/2; prof = [(r0, 10)]+[(mid-t*math.cos(a), -t*math.sin(a)/mid*57.3*1.6) for a in np.linspace(0, math.pi, 4)]+[(r1, d) for d in np.linspace(10, abs(e1-e0), 5)]
    for r, d in prof:
        row = []
        for i in range(n+1):
            ph = math.radians(8+164*i/n); th = math.radians(e0+tilt*math.cos(ph)*s+arch*math.sin(ph)**2+up*d); row.append(bm.verts.new((r*math.cos(ph), -r*math.sin(ph)*math.cos(th), r*math.sin(ph)*math.sin(th))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], a[i+1], b[i+1], b[i]) if up < 0 else (b[i], b[i+1], a[i+1], a[i]))
    bmesh.ops.reverse_faces(bm, faces=bm.faces); me = bpy.data.meshes.new('lid'); bm.to_mesh(me); bm.free(); o = smooth(link(me, 'lid', m), 180); xform(o, (s*EYE[0], EYE[1], EYE[2])); return o
def skull(st):
    f = U(.08, ell((0, .02, HZ+.003), (.268, .245, .240)), lr(ell((.135, -.040, HZ-.110), (.150, .145, .118))), lr(ell((.115, -.130, HZ+.040), (.115, .097, .092))))
    T = [([(.05, .18, .97), (.08, .255, .915), (.10, .285, .835)], [.085, .055, .003]), ([(.14, .0, .965), (.27, .01, .960), (.372, .045, .918)], [.095, .066, .003]), ([(.13, -.01, .915), (.235, .0, .880), (.322, .025, .822)], [.085, .060, .003]), ([(.10, -.01, .880), (.175, -.0, .838), (.232, .015, .782)], [.060, .044, .003]), ([(.16, .02, 1.04), (.265, .035, 1.032), (.348, .07, 1.012)], [.078, .052, .003])]
    if st.get('scruff'): T += [([(.10, -.04, .86), (.15, -.06, .825), (.185, -.07, .772)], [.055, .036, .003]), ([(.19, .08, 1.08), (.275, .11, 1.085), (.345, .15, 1.10)], [.060, .040, .003]), ([(.0, .20, 1.04), (.02, .27, 1.00), (.04, .315, .945)], [.080, .050, .003])]
    f = U(.016, f, *[lr(chain(p, r, 6, flat=((.25, 1, .1), 1.5))) for p, r in T])
    return U(.05, f, cap((0, -.15, HZ+.010), (0, -.318, HZ-.052), .064, .046))
PADS = lr(ell((.050, -.283, HZ-.105), (.080, .088, .057)))
def head(st, ex):
    P = {}; S0 = skull(st); up = ex.get('corner', (.004, .020)); f = U(.020, S0, PADS); f = U(.035, f, lr(ell((.112, -.200, .902), (.050, .060, .036)))); cav = ell((0, -.205, .906), (.084, .100, .042)); G = []
    UPW, DWN = A3([(.096, .889), (.118, .888), (.140, .898), (.156, .917), (.162, .934)]), A3([(.094, .888), (.112, .884), (.127, .873), (.137, .856), (.142, .836)])
    smile = [[tuple(q) for q in hit(f, [(s*x, -.5, z+max(u, 0)*k) for (x, z), k in zip(UPW+(DWN-UPW)*min(1, max(0, -u/.05)), (0, 0, .1, .5, 1))], (0, 1, 0), .0005)] for s, u in ((-1, up[0]), (1, up[1]))]
    low = math.radians(ex.get('low', -25)); e = A3((0, math.sin(low), math.cos(low))); f = U(.022, f, lr(both(ell(EYE, (ER+.0105,)*3), lambda P: (P-EYE) @ e, .006))); f = cut(f, lr(both(ell(EYE, (ER+.0125,)*3), lambda P: -(P-EYE) @ e, .004)), .012); f = cut(f, cav, .006)
    front = lambda p: np.column_stack((np.abs(p[:, 0]), 0*p[:, 0], p[:, 2])); muz = ell((0, 0, .940), (.150, 9, .062))
    mask = lambda p: -np.maximum(np.maximum(p[:, 1]-.10, U(.035, cap((.112, 0, 1.050), (.150, 0, 1.040), .106, .082), cap((.150, 0, 1.040), (.335, 0, .992), .080, .008), cap((0, 0, 1.30), (0, 0, 1.00), .034, .036))(wrap(p))), np.minimum(.004-muz(front(p)), -.2-p[:, 1]))
    light = lambda p: -U(.03, ell((0, 0, HZ-.110), (.130, 9, .095)), cap((.08, 0, .905), (.20, 0, .915), .085, .060), cap((.20, 0, .915), (.36, 0, .900), .060, .006))(wrap(p))
    P['Head'] = [sculpt('head', f, (-.45, -.45, .74), (.45, .32, 1.32), .0072, st['fur'], 6900, [(light, st['light']), (mask, st['dark']), (lambda p: .0030-cav(p), 'Ink')], keep=lambda P: np.clip(1.6-np.abs(nrm(np.column_stack((np.abs(P[:, 0]), P[:, 1:]))-EYE)-.098)/.010, 0, 1)*(P[:, 1] < -.18))]
    P['Head'] += [tube('smile', q, .005, 'Ink', 6, radii=[.0055, .0060, .0058, .0050, .0015], smooth_pts=3) for q in smile]
    nz = U(.02, ell((0, -.362, HZ-.028), (.052, .035, .029)), ell((0, -.366, HZ-.052), (.028, .030, .026))); nz = cut(nz, lr(cap((.024, -.402, HZ-.042), (.040, -.385, HZ-.036), .0085, .006)), .006)
    P['Head'].append(sculpt('nose', nz, (-.07, -.42, .94), (.07, -.31, 1.06), .0045, 'Skin_Nose', 460))
    P['Head'] += [prism('fang', [(-.012, .016), (.012, .016), (.008, -.006), (0, -.024), (-.008, -.006)], .012, 'Tooth', (.054, -.344, .884), (8, 0, 0), .004, 1)]
    def teeth(z0, z1, rx, ry, k, w): return [put(add_mesh('tooth', [[(a*w*f0, b*.004, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, f0 in ((z0, 1), (z1, .82))], 'Tooth', caps=(0, 1), angle=30), Matrix.Translation((rx*math.sin(t), -.218-ry*math.cos(t), 0)) @ Matrix.Rotation(t, 4, 'Z')) for t in np.linspace(-1.25, 1.25, k)]
    P['Head'] += teeth(.912, .866, .066, .084, 9, .0094); lower = teeth(.868, .896, .062, .079, 9, .0088) if ex.get('grit') else []
    for s, k in ((-1, 'R'), (1, 'L')):
        P['Eye'+k] = [eyeball(s, st, ex.get('look', (0, 0)), ex.get('pupil', 1))]; P['Lid'+k] = [lid(s, st['dark'], ex.get('lid', 36), 125, ex.get('tilt', -3))]; 
        b = chain([tuple(q) for q in hit(S0, [(s*.036, -.5, 1.150), (s*.075, -.5, 1.172), (s*.130, -.5, 1.176), (s*.200, -.5, 1.138)], (0, 1, 0), .004)], [.016, .025, .023, .004], 6); P['Brow'+k] = [sculpt('brow', b, (min(0, s*.26), -.34, 1.06), (max(0, s*.26), -.06, 1.26), .0055, st['light'], 300)]
        P['Head'] += [xform(xform(q, (-s*.20, -.04, -1.17)), (s*.20, .04, 1.17), (0, s*ex.get('droop', 0), 0)) for q in ear(s, st)]
        for x, z in ((.078, .948), (.106, .930), (.102, .960)): P['Head'].append(sphere('wd', .0055, st['dark'], hit(f, [(s*x, -.5, z)], (0, 1, 0), .0005)[0], u=6, v=4))
    j = U(.02, ell((0, -.226, .898), (.102, .110, .062)), ell((0, -.262, .860), (.050, .055, .036))); dish = ell((0, -.222, .912), (.080, .088, .036)); j = cut(both(j, half((0, 0, 1), .903), .008), dish, .006)
    P['Jaw'] = [sculpt('jaw', j, (-.13, -.37, .78), (.13, 0, .96), .0065, st['light'], 800, [(lambda p: .002-dish(p), 'Ink')]), sculpt('tongue', cut(ell((0, -.232, .888), (.048, .070, .014)), cap((0, -.33, .905), (0, -.18, .905), .006, .004), .006), (-.07, -.32, .86), (.07, -.13, .93), .005, 'Tongue', 260)]+lower
    return P
def ear(s, st):
    o = U(.03, ell((s*.244, .045, 1.215), (.088, .042, .092), (0, s*34, 0)), ell((s*.275, .042, 1.262), (.066, .034, .064), (0, s*34, 0))); inn = U(.02, ell((s*.258, -.010, 1.232), (.056, .034, .070), (0, s*34, 0)), ell((s*.280, -.006, 1.264), (.042, .030, .046), (0, s*34, 0))); o = cut(o, inn, .010)
    if st.get('scruff') and s > 0: o = cut(o, cap((s*.365, .04, 1.275), (s*.318, .04, 1.262), .026, .004), .006)
    P = [sculpt('ear', o, (min(s*.10, s*.42), -.03, 1.08), (max(s*.10, s*.42), .12, 1.38), .0065, st['fur'], 560, [(lambda p: .013-inn(p), st['light']), (lambda p: .003-inn(p), 'Skin_Pink')])]
    for q in ([(s*.205, .010, 1.175), (s*.228, -.014, 1.228), (s*.252, -.006, 1.272)], [(s*.235, .008, 1.170), (s*.258, -.012, 1.208), (s*.284, -.004, 1.244)]): P.append(sculpt('if', chain(q, [.028, .020, .002]), (min(s*.14, s*.35), -.05, 1.12), (max(s*.14, s*.35), .05, 1.32), .006, st['light'], 100))
    return P
def flatcap(up=0, tip=0):
    """Eight-panel newsboy cap, pushed back on the head so the brows stay readable."""
    pr = [(p[0], p[2]) for p in spline([(.205, 0, -.010), (.235, 0, .012), (.272, 0, .040), (.276, 0, .078), (.228, 0, .116), (.130, 0, .145), (.001, 0, .157)], 2)]
    def puff(a, j): s = abs(math.sin(a*4)); return 1+(.050*s**.5-.030)*math.sin(min(1, j/(len(pr)-1)*1.15)*math.pi)**.4
    P = [rev('crown', pr, 'Velvet_Red', seg(48), puff, (0, -.004, 0), angle=180)]
    P += [tube('seam', [((r*.968+.0015)*math.cos(a), (r*.968+.0015)*math.sin(a)-.004, z+.001) for r, z in pr[3:-1]], .0032, 'Velvet_Red', 4) for a in [math.pi*i/4 for i in range(8)]]
    P += [rev('band', [(.205, -.034), (.214, -.034), (.220, -.022), (.218, .006), (.205, .010)], 'Enamel_CoralDark', 48), lathe('btn', [(0, .172), (.016, .170), (.023, .162), (.022, .152), (0, .150)], 'Enamel_Mustard', (0, -.004, 0), n=16)]
    rows = []
    for j, v in enumerate(np.linspace(0, 1, 7)):
        row = []
        for i in range(25): a = math.radians(-66+132*i/24); e = max(0, math.cos(a*.5/math.radians(66)*math.pi))**.55; r = .205+(.012+.142*e)*v; row.append((r*math.sin(a), -r*math.cos(a), -.014-.030*v*v*e-.020*(1-e)*v+.050*(1-math.cos(a))*-.6))
        rows.append(row)
    R0 = np.array(rows); P.append(add_mesh('visor', [[tuple(p) for p in list(R0[j]+(0, 0, h))] for j, h in ((0, .006), (2, .007), (4, .007), (5, .006))]+[[tuple(p) for p in R0[6]+(0, 0, h)] for h in (.004, -.003)]+[[tuple(p) for p in R0[j]+(0, 0, -.007)] for j in (5, 3, 0)], 'Velvet_Red', closed=False, angle=50))
    c = [lathe('c', [(0, .004), (.022, .004), (.024, .007), (.028, .007), (.030, .004), (.030, 0)], 'Steel', n=20), xform(text('5', .030, .004, 'SteelDark'), (0, 0, .005), (-90, 0, 0))]; P += [put(o, frame((.196, -.207, .052), (.68, -.72, .12), (.72, .68, 0))) for o in c]
    for o in P: xform(o, (0, .020, 1.206+up), (-13+tip, 5, 0))
    return P

# ---------- clothes ----------
TORSO = U(.07, ell((0, -.005, .385), (.236, .210, .235)), ell((0, .015, .60), (.180, .155, .165)), cap((0, .02, .70), (0, .025, .83), .128, .108), lr(ell((.115, .01, .705), (.085, .080, .060))))
def radii(f, z, n, cy=0., hi=.45):
    """Distance from the spine to the surface all the way round at height z (for belts, hems, collars)."""
    a = np.linspace(0, 2*np.pi, n, endpoint=False); lo, up = np.zeros(n), np.full(n, hi)
    for _ in range(18): m = (lo+up)/2; d = f(np.column_stack((m*np.cos(a), m*np.sin(a)+cy, np.full(n, z)))); lo = np.where(d < 0, m, lo); up = np.where(d < 0, up, m)
    return a, lo
def hug(name, f, z0, prof, m, n=48, rib=0, cy=0., angle=60):
    """Band that follows a sculpted body: prof = [(height offset, distance off the surface)]."""
    a, R = radii(f, z0, n, cy); k = np.where(np.cos(a*rib) > 0, rib > 0, 0)*.005; return add_mesh(name, [[((R[i]+o+(k[i] if o > .0095 else 0))*math.cos(a[i]), (R[i]+o+(k[i] if o > .0095 else 0))*math.sin(a[i])+cy, z0+h) for i in range(n)] for h, o in prof], m, angle=angle)
def band(z0, w): return lambda p: .02*np.cos(np.pi*(p[:, 2]-z0)/w)
def pillow(f, t, w, d=.0035): return lambda P: f(P)-d*np.abs(np.sin(np.pi*t(P)/w))**.6
def along(pts, n=8):
    Q = spline(pts, n); L = np.cumsum([0]+[np.linalg.norm(b-a) for a, b in zip(Q, Q[1:])])
    def f(P):
        best = np.full(len(P), 9.); out = np.zeros(len(P))
        for a, b, l0, l1 in zip(Q, Q[1:], L, L[1:]): ab = b-a; t = np.clip((P-a) @ ab/(ab @ ab), 0, 1); d = nrm(P-a-t[:, None]*ab); k = d < best; best[k] = d[k]; out[k] = (l0+(l1-l0)*t)[k]
        return out
    return f
def hand(side, M, curl=(.5, .5, .5), thumb=.3, spread=0, st=None, digits=None):
    """Four-digit paw. Local Z = fingers, X = thumb side, palm faces -Y (right) or +Y (left)."""
    yk = -1 if side > 0 else 1; F, S, T = [], [], []      # whole fingers, glove stubs, bare fingertips
    def digit(pts, r): pts = [A3(p) for p in pts]; F.append(chain(pts, r, 3)); q = pts[0]*.35+pts[1]*.65; S.append(cap(pts[0], q, r[0]+.0025, r[0]+.0030)); T.append(chain([q*.8+pts[0]*.2]+pts[1:], [r[0]-.001]+r[1:], 3))
    for i, c in enumerate(curl):
        x = .029-.029*i; p = A3((x, 0, .066)); a = 0; pts = [p]; tilt = spread*(1-i)*.25
        for L, b in ((.036, 48), (.028, 62), (.019, 40)): a += math.radians(b*c); p = p+L*A3((tilt*math.cos(a), -math.sin(a), math.cos(a))); pts.append(p)
        digit(digits[i] if digits and digits[i] is not None else pts, [.0195, .0185, .0175, .0150])
    t0 = A3((.026, -.006, .020)); t1 = t0+A3((.030, -.012*thumb*2, .024)); digit(digits[3] if digits else [t0, t1, t1+A3((.020*(1-thumb), -.030*thumb, .028))], [.0215, .0195, .0155])
    palm = U(.018, ell((0, 0, .046), (.051, .028, .042)), cap((0, 0, -.03), (0, 0, .02), .030, .035)); mir = lambda g: (lambda P: g(P*A3((1, yk, 1)))); full = st is PLAYER
    if full: o = [sculpt('hand', mir(U(.010, palm, *F)), (-.09, -.12, -.05), (.13, .12, .19), .0052, 'Glove', 1100)]+[sphere('kp', 1, 'Rubber', (.029-.029*i, yk*.0195, .066), (.0120, .0055, .0140), u=10, v=6) for i in range(3)]
    else: o = [sculpt('hand', mir(U(.010, palm, *S)), (-.09, -.12, -.05), (.13, .12, .19),   .0050, 'LeatherTan', 720)]+[sculpt('fingers', mir(U(0, *T)), (-.09, -.13, -.05), (.14, .13, .20),   .0050, st['dark'], 820)]
    o.append(rev('gc', [(.030, -.012), (.041, -.012), (.043, -.002), (.041, .008), (.030, .010)], 'Rubber' if full else 'Leather', 20)); return [put(q, M) for q in o]
def bands(rings, w, L, mats, d=.004):
    """Knitted stripes: each band is its own softly pillowed strip. rings(s) gives a closed ring of points at distance s."""
    P = []; k = int(math.ceil(L/w))
    for i in range(k):
        a, b = L-w*(i+1), L-w*i; a = max(a, 0); P.append(add_mesh('kn', [rings(a+(b-a)*v, d*p) for v, p in ((0, 0), (.18, .8), (.5, 1), (.82, .8), (1, 0))], mats[i % 2], angle=80))
    return P
def arm(side, pts, fingers, thumb_dir, st, **kw):
    Q = np.array(spline(pts, 10)); S = np.concatenate(([0], np.cumsum(nrm(np.diff(Q, axis=0))))); L = S[-1]; n = seg(18); T = np.gradient(Q, axis=0); T /= nrm(T)[:, None]; X = []; x = np.cross(T[0], (0, 1, .3)); R0 = .084
    for t in T: x = x-t*(x @ t); x /= np.linalg.norm(x); X.append(x)
    X = np.array(X); at = lambda A, s: A3([np.interp(s, S, A[:, k]) for k in range(3)]); rad = lambda s: float(np.interp(s/L, [0, .55, 1], [R0, .074, .056]))
    def ring(s, o):
        c, t, x = at(Q, s), at(T, s), at(X, s); t /= np.linalg.norm(t); y = np.cross(t, x); r = rad(s)+o; return [tuple(c+(x*math.cos(a)+y*math.sin(a))*r) for a in [2*math.pi*i/n for i in range(n)]]
    w = .054; P = bands(ring, w, L, ('Knit_Cream', 'Knit_Dark')); k = int(math.ceil(L/w)); M0 = frame(Q[0], T[0], X[0]); P.append(put(lathe('sh', [(R0*math.sin(a), -R0*math.cos(a)) for a in np.linspace(0, math.pi/2, 6)], ('Knit_Cream', 'Knit_Dark')[(k-1) % 2], n=n, angle=180), M0))
    e, d = Q[-1], T[-1]; P.append(put(rev('cuff', [(.040, -.030), (.060, -.026), (.065, -.012), (.064, .006), (.056, .018), (.040, .020)], 'Knit_Dark', 32, ribs(16, .04)), frame(e, d))); z = Vector(fingers).normalized(); M = frame(Vector(e)+Vector(d)*.022+z*.014, z, thumb_dir) @ Matrix.Scale(1.16, 4); P += hand(side, M, st=st, **kw); return P, M
def boots(m='LeatherTan'):
    P = []
    for s in (-1, 1):
        b = U(.030, ell((0, -.060, .062), (.070, .095, .052)), ell((0, .012, .060), (.060, .066, .050)), cap((0, .012, .07), (0, .016, .150), .058, .057)); B = [sculpt('boot', cut(b, half((0, 0, 1), .026), .004), (-.1, -.18, 0), (.1, .1, .23), .0075, m, 800, [(lambda p: np.minimum(-.105-p[:, 1]+.02*0, .09-p[:, 2])*1., 'Leather')])]
        so = lambda P, g=.010, z=.016, h=.016: -smin(-(b(np.column_stack((P[:, 0], P[:, 1], np.full(len(P), .055))))-g), -(np.abs(P[:, 2]-z)-h), .005); B.append(sculpt('sole', so, (-.11, -.19, -.02), (.11, .12, .06), .0065, 'Rubber', 260)); B.append(sculpt('welt', lambda P: so(P, .006, .035, .006), (-.11, -.19, 0), (.11, .12, .07), .0065, 'Canvas', 180))
        B.append(rev('top', [(.052, .150), (.066, .150), (.070, .160), (.066, .172), (.050, .172)], 'Leather', 18, None, (0, .016, 0))); 
        for i in range(3): a = onto(b, [(x, -.15, .098+.026*i) for x in (-.030, 0, .030)], .003); c = onto(b, [(x, -.15, .124+.026*i-.026*abs(x)/.03*0) for x in (-.030, 0, .030)], .003); B.append(tube('lace', [a[0], (a[1]+c[1])/2, c[2]], .0042, 'Rope', 6)); B.append(tube('lace', [a[2], (a[1]+c[1])/2+Vector((0, -.003, 0)), c[0]], .0042, 'Rope', 6))
        q = onto(b, [(0, -.15, .182)], .006)[0]; B += [tube('bow', [q, q+Vector((k*.026, -.012, .012)), q+Vector((k*.034, -.010, -.006)), q], .0042, 'Rope', 6, smooth_pts=3) for k in (-1, 1)]+[tube('bow', [q, q+Vector((k*.014, -.014, -.022)), q+Vector((k*.020, -.016, -.040))], .0040, 'Rope', 6) for k in (-1, 1)]
        for o in B: xform(o, (s*.106, 0, 0), (0, 0, s*10))
        P += B
    return P
def clothes(st):
    P = []; a = np.linspace(0, 2*np.pi, seg(36), endpoint=False)
    def ring(s, o): z = .302+s; R = radii(TORSO, z, len(a))[1]+o; return [(r*math.cos(t), r*math.sin(t), z) for r, t in zip(R, a)]
    P += bands(ring, .0562, .5058, ('Knit_Dark', 'Knit_Cream'), .005)
    P.append(hug('hem', TORSO, .312, [(-.030, -.02), (-.032, .004), (-.024, .010), (.010, .011), (.018, .007), (.020, -.01)], 'Knit_Dark', 80, 40))
    P.append(hug('collar', TORSO, .800, [(-.022, -.01), (-.018, .014), (-.004, .028), (.016, .030), (.032, .020), (.040, .004), (.034, -.012), (.010, -.016)], 'Knit_Dark', 48, 24, .02))
    tr = U(.03, ell((0, .0, .250), (.205, .178, .090)), lr(cap((.095, .0, .22), (.112, .006, .165), .098, .082))); P.append(sculpt('trousers', tr, (-.26, -.24, .05), (.26, .24, .37), .0085, 'Velvet', 1000)); 
    for s in (-1, 1): P.append(lathe('turn', [(.070, .118), (.086, .112), (.093, .124), (.092, .150), (.084, .158)], 'Fabric_Grey', (s*.112, .010, 0), n=28))
    P.append(hug('belt', tr, .256, [(-.018, -.01), (-.018, .010), (-.014, .013), (.014, .013), (.018, .010), (.018, -.01)], 'LeatherTan', 56)); y = -.196
    P += [prism('bk', rrect(.066, .050, .010, 2), .010, 'Gold', (0, y, .262), bv=.002, seg=1, holes=[rrect(.040, .026, .005, 2)]), box('pin', (.030, .006, .006), 'Gold', (.008, y-.004, .262), bv=.002, seg=1)]
    return P, tr
def tail(st, pts=((0, .13, .275), (.03, .27, .215), (.10, .40, .30), (.145, .45, .50), (.11, .42, .68), (.02, .36, .80))):
    """Overlapping fur skirts with pointed locks, so every ring breaks the silhouette."""
    Q = np.array(spline(pts, 14)); L = np.concatenate(([0], np.cumsum(nrm(np.diff(Q, axis=0))))); T = L[-1]; nb = 8; n = seg(28); P = []; up = A3((1, 0, 0))
    def at(t): t = min(max(t, 0), 1)*T; return A3([np.interp(t, L, Q[:, k]) for k in range(3)])
    R = lambda t: float(np.interp(t, [0, .12, .35, .62, .82, 1.0], [.046, .062, .098, .112, .096, .050]))
    for i in range(nb):
        t0, t1 = i/nb, (i+1)/nb; rows = []; m = st['dark'] if (nb-i) % 2 else st['fur']; last = i == nb-1; pr = [(0, .84), (.10, .93), (.35, 1.02), (.65, 1.05), (1, 1.02)]
        for j, (v, k) in enumerate(pr+[(1, .80), (.8, .70)]):
            row = []
            for q in range(n):
                a = 2*math.pi*q/n; z = abs(((q*7/n+.5*(i % 2)) % 1)*2-1); tt = t0+(t1-t0)*v; ext = (z**1.3*.050-.006)*(v**2) if j < 5 else z**1.3*.030
                if last: ext = 0; k2 = k*(1-.0*v)
                tt = min(tt+ext, 1.06); c = at(tt); d = at(tt+.01)-at(tt-.01); d /= np.linalg.norm(d); x = np.cross(d, np.cross(up, d)); x /= np.linalg.norm(x); y = np.cross(d, x); r = R(tt)*k*(1+.05*z*v if j < 5 else 1); row.append(tuple(c+(x*math.cos(a)+y*math.sin(a))*r))
            rows.append(row)
        P.append(add_mesh('tl', rows, m, angle=50))
    c = at(1); d = at(1)-at(.97); d /= np.linalg.norm(d); x = A3((1, 0, 0)); y = np.cross(d, x); tips = [chain([tuple(c-d*.04), tuple(c+d*.05+(x*math.cos(a)+y*math.sin(a))*.030), tuple(c+d*.12+(x*math.cos(a)+y*math.sin(a))*.028*k)], [.050, .036, .002], 5) for a, k in ((.3, 1), (2.3, 1.6), (4.4, .6))]
    P.append(sculpt('tip', U(.012, *tips), c-.2, c+.2, .008, st['dark'], 460)); return P
def sack():
    C = A3((-.285, .255, .50)); f = U(.07, ell(C, (.195, .150, .200)), ell(C+A3((.01, 0, -.08)), (.180, .145, .120)), cap(C+A3((.02, -.01, .14)), C+A3((.07, -.04, .255)), .080, .046)); f = U(.055, f, rbox(C+A3((-.095, .03, .05)), (.19, .15, .07), .014, (20, 14, 40)), rbox(C+A3((.06, -.075, -.10)), (.18, .12, .07), .014, (-8, -16, 14)), rbox(C+A3((-.05, .02, -.12)), (.20, .13, .07), .014, (0, 18, 60)))
    nk = Vector(C+A3((.064, -.037, .232))); ax = Vector((.05, -.03, .115)); b0, axn = f, A3(ax.normalized()); Nk = A3(nk); sx = np.cross(axn, (1, 0, 0)); sx /= np.linalg.norm(sx); sy = np.cross(axn, sx)
    def f(P): q = P-Nk; h = -(q @ axn); a = np.arctan2(q @ sx, q @ sy); return b0(P)+.0060*np.cos(a*7+1.5*np.sin(a*2))*np.clip(h/.04, 0, 1)*np.exp(-np.maximum(h-.03, 0)/.075)
    n = A3((-.50, -.86, -.04)); n /= np.linalg.norm(n); e = A3(onto(f, [C+n*.3])[0])
    P = [sculpt('sack', f, C-.28, C+.32, .0085, 'Canvas', 1400)]; E = frame(e, n, (1, 0, 0)); E = frame(e, n, np.cross((0, 0, 1), n)); P += [decal(rev('ring', [(.080, .0), (.081, .003), (.094, .003), (.095, 0)], 'Enamel_TealDark', 40), f, E, .001), decal(xform(text('$', .105, .006, 'Enamel_TealDark', 0), (0, 0, 0), (-90, 0, 0)), f, E, .003)]
    P.append(put(rev('ruff', [(.044, -.012), (.050, .004), (.066, .030), (.084, .056), (.088, .062), (.080, .060), (.058, .034), (.040, .010)], 'Canvas', 32, lambda a, j: 1+.09*math.cos(a*8)*min(1, j/3)), frame(nk, ax)))
    P += [put(torus('rp', .054, .0095, 'Rope', (0, 0, z), n=24, k=6), frame(nk, ax)) for z in (-.004, .012)]+[sphere('kn', .017, 'Rope', nk+Vector((-.03, -.052, .0)), u=10, v=8)]+[tube('rt', [nk+Vector((-.03, -.055, 0)), nk+Vector((-.045-k*.02, -.075, -.03)), nk+Vector((-.04-k*.035, -.078, -.085+k*.01))], .0075, 'Rope', 6, smooth_pts=3) for k in (0, 1)]
    for i, (x, y, r) in enumerate(((-.030, .0, (10, -16, 20)), (.008, -.02, (-6, 8, -14)), (.030, .016, (12, 22, 40)))): b = box('note', (.088, .004, .150), 'Money', (0, 0, .07), bv=0); q = box('nb', (.066, .0052, .118), 'Paper', (0, 0, .07), bv=0); q2 = cyl('nd', .020, .0064, 'Money', (0, 0, .075), (90, 0, 0), n=12, bv=0); [put(xform(o, (x, y, 0), r), frame(nk, ax)) for o in (b, q, q2)]; P += [b, q, q2]
    # rolled blueprint
    R = [tube('bp', [(0, 0, -.02), (0, 0, .24)], .026, 'Plastic_Blue', 16), lathe('bpi', [(.026, .2405), (.018, .2408), (.018, .238), (.012, .2408), (.004, .241), (0, .24)], 'Paper', n=16), torus('bb', .0275, .004, 'Plastic_Red', (0, 0, .15), n=16, k=6)]; P += [put(xform(o, (.0, .035, 0), (-14, 10, 0)), frame(nk, ax)) for o in R]
    # patch with stitches
    pn = A3((-.95, -.30, -.12)); pn /= np.linalg.norm(pn); pc = A3(onto(f, [C+pn*.3+A3((0, 0, -.04))])[0]); M = frame(pc, pn, (0, 0, 1)); R3 = A3(M.to_3x3()); Lp = lambda P: (P-pc) @ R3
    P.append(sculpt('patch', both(grow(f, .005), lambda P: np.maximum(np.maximum(np.abs(Lp(P)[:, 0]), np.abs(Lp(P)[:, 1]))-.050, np.abs(Lp(P)[:, 2])-.05), .003), pc-.1, pc+.1, .006, 'Velvet_Red', 260))
    for k in range(4):
        for u in (-.030, 0, .030): a = [(.041, u), (.060, u)]; a = [(x*math.cos(k*math.pi/2)-y*math.sin(k*math.pi/2), x*math.sin(k*math.pi/2)+y*math.cos(k*math.pi/2)) for x, y in a]; q = onto(f, [tuple(pc+R3 @ A3((x, y, .03))) for x, y in a], .007); P.append(tube('st', q, .0036, 'Paper', 5))
    return P, f, nk
def gear(tr, nk):
    """Rope strap, lockpick pouch and pocket-watch chain."""
    P = []; st = onto(TORSO, [(-.10, .16, .80), (-.115, .05, .84), (-.10, -.08, .80), (-.05, -.16, .70), (.03, -.20, .60), (.11, -.20, .50), (.19, -.14, .41), (.235, -.02, .37), (.20, .13, .37), (.06, .22, .40)], .010)+[Vector((-.10, .23, .42)), Vector((-.22, .22, .43))]; P.append(tube('strap', [nk]+st, .0135, 'Rope', 8, smooth_pts=3))
    p = onto(tr, [(-.140, -.3, .240)], .016)[0]; M = frame(p, (p.x*1.1, p.y, 0), (0, 0, 1)); Q = [torus('kr', .022, .0038, 'Steel', (-.004, 0, 0), n=16, k=5), box('loop', (.030, .016, .008), 'Leather', (.020, 0, -.004), bv=.003, seg=1)]
    for w, L, hk in ((-.018, .056, 1), (-.003, .074, 0), (.014, .064, -1)): Q += [tube('pick', [(-.022, w*.6, .003), (-.022-L*.5, w*1.5, .004), (-.022-L, w*2.1, .004), (-.030-L, w*2.1+hk*.012, .004)], .0045, 'Chrome' if hk else 'Brass', 6)]
    Q += [torus('kb', .0105, .0038, 'Brass', (-.104, -.0063, .004), n=12, k=5)]
    P += [put(o, M) for o in Q]
    a, b = onto(tr, [(.040, -.3, .250)], .016)[0], onto(tr, [(.135, -.3, .215)], .016)[0]; n = 10
    for i in range(n+1): t = i/n; q = a.lerp(b, t)+Vector((0, -.012*math.sin(t*math.pi), -.045*math.sin(t*math.pi))); P.append(torus('lk', .0085, .0028, 'Gold', tuple(q), (90 if i % 2 else 0, 90 if not i % 2 else 25, 20+40*t), 7, 4, (1.35, 1, 1)))
    w = [lathe('watch', [(0, .010), (.020, .010), (.022, .013), (.026, .011), (.028, 0), (.024, -.008), (0, -.010)], 'Gold', n=18), lathe('dial', [(0, .0108), (.0195, .0108)], 'Paper', n=14), box('wh', (.0025, .013, .002), 'Ink', (0, .0055, .0112), bv=0), box('wh', (.009, .0025, .002), 'Ink', (.0040, 0, .0112), bv=0), torus('wr', .008, .0026, 'Gold', (0, .033, 0), n=10, k=4)]; q = b+Vector((.002, -.010, -.030)); P += [put(o, frame(q, (.45, -.89, .1), (.89, .45, 0))) for o in w]; return P
def coin(M): return [put(o, M) for o in [lathe('coin', [(0, .004), (.034, .004), (.037, .0065), (.043, .0065), (.045, .004), (.045, -.004), (.043, -.0065), (.037, -.0065), (.034, -.004), (0, -.004)], 'Steel', n=24), xform(text('5', .042, .004, 'SteelDark'), (0, 0, .005), (-90, 0, 0)), xform(text('5', .042, .004, 'SteelDark'), (0, 0, -.005), (90, 0, 0))]]

# ---------- assembly ----------
SH = .168
HIP = dict(pts=[(SH, .0, .715), (.300, .020, .660), (.368, .025, .570), (.350, -.012, .492), (.292, -.072, .452)], fingers=(-.62, -.72, -.22), thumb_dir=(.1, -.1, 1), curl=(.30, .34, .40), thumb=.35, spread=.5)
PINCH = [[(.029, 0, .066), (.034, -.012, .102), (.041, -.032, .124), (.046, -.041, .140)], None, None, [(.026, -.006, .020), (.060, -.034, .044), (.060, -.064, .076), (.052, -.0715, .098)]]
COIN = dict(pts=[(SH, .0, .715), (.275, -.015, .625), (.345, -.065, .572), (.352, -.150, .600), (.330, -.215, .690)], fingers=(-.08, -.18, 1), thumb_dir=(-.9, -.42, 0), curl=(.5, .88, .98), thumb=.75, digits=PINCH)
UP = [(SH, .0, .715), (.285, -.015, .640), (.360, -.070, .600), (.375, -.160, .640), (.360, -.215, .735)]
POINT = dict(pts=UP, fingers=(.04, -.10, 1), thumb_dir=(-.9, -.42, 0), curl=(.03, .95, 1.0), thumb=1.0)
FIST = dict(pts=UP, fingers=(-.12, -.25, 1), thumb_dir=(-.85, -.5, 0), curl=(.98, 1.0, 1.02), thumb=1.15)
CHEEK = dict(pts=[(SH, .0, .715), (.290, -.03, .640), (.375, -.10, .630), (.390, -.175, .710), (.325, -.215, .790)], fingers=(-.22, -.02, 1), thumb_dir=(.1, 1, 0), curl=(.12, .10, .16), thumb=.1, spread=1.1)
CLASP = dict(pts=[(SH, .0, .715), (.260, -.06, .620), (.285, -.150, .565), (.215, -.235, .580), (.130, -.275, .635)], fingers=(-.75, -.35, .55), thumb_dir=(.1, -.4, 1), curl=(.55, .6, .65), thumb=.5)
DOWN = dict(pts=[(SH, .0, .715), (.262, .0, .640), (.312, -.005, .545), (.318, -.030, .455), (.305, -.060, .385)], fingers=(-.06, -.22, -1), thumb_dir=(-.35, -1, .2), curl=(.35, .42, .50), thumb=.4)
SIGN = dict(pts=[(SH, .0, .715), (.262, -.060, .620), (.315, -.170, .545), (.318, -.300, .500), (.294, -.400, .485)], fingers=(0, -1, .06), thumb_dir=(0, .06, 1), curl=(1, 1, 1), thumb=.4, digits=[[(x, 0, .066), (x*1.05, 0, .084), (x*1.05, -.032, .0905), (x*1.05, -.050, .086)] for x in (.029, 0, -.029)]+[[(.026, -.006, .020), (.050, -.022, .030), (.056, -.050, .034)]])
def limb(s, p, st):
    """Arm poses are written for the left side and mirrored."""
    k = {q: v for q, v in p.items() if q not in ('pts', 'fingers', 'thumb_dir')}; return arm(s, [(s*x, y, z) for x, y, z in p['pts']], (s*p['fingers'][0], *p['fingers'][1:]), (s*p['thumb_dir'][0], *p['thumb_dir'][1:]), st, **k)
def fan(M):
    P = []
    for i in range(5): a = -44+22*i; P += [put(put(o, Matrix.Translation((0, .0022*i, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Y')), M) for o in (box('n', (.076, .0018, .170), 'Money', (0, 0, .085), bv=0), box('n', (.056, .0026, .138), 'Paper', (0, 0, .087), bv=0), cyl('n', .020, .0034, 'Money', (0, 0, .092), (90, 0, 0), n=14, bv=0))]
    return P
def nickel(ex={}, R=COIN, L=HIP, prop='coin'):
    st = NICKEL; G = head(st, ex); G['Head'] += flatcap(*ex.get('cap', (0, 0))); B, tr = clothes(st); B += boots(); sk, sf, nk = sack(); B += sk+gear(tr, nk); G['Body'] = B; G['Tail'] = tail(st); G['ArmL'], _ = limb(1, L, st); G['ArmR'], M = limb(-1, R, st)
    if prop == 'coin': G['ArmR'] += [put(o, M @ frame((.048, -.058, .132), (.06, -.90, .42), (1, 0, 0)) @ Matrix.Scale(.9, 4)) for o in coin(Matrix())]
    if prop == 'fan': G['ArmR'] += fan(M @ Matrix.Translation((.046, -.074, .080)) @ Matrix.Rotation(math.radians(0), 4, 'Z'))
    return G
def bandana():
    """Knotted neckerchief: a rolled band with a loose bib on the chest."""
    P = [hug('roll', TORSO, .792, [(-.034, .000), (-.030, .028), (-.010, .046), (.014, .046), (.034, .030), (.040, .010), (.030, -.004)], 'Enamel_Mustard', 40)]; rows = []
    for v in np.linspace(0, 1, 7):
        w = .112*(1-v)**.8+.004; q = [(w*u*(1-.10*abs(u)), -.5, .826-.222*v-.020*(1-v)*(1-abs(u))) for u in np.linspace(-1, 1, 11)]; h = hit(TORSO, q, (0, 1, 0), .012); rows.append([tuple(p+Vector((0, -.010*math.sin(u*5+v*3)*(v+.2)-.010*v-.034*(1-v)**4, 0))) for p, u in zip(h, np.linspace(-1, 1, 11))])
    P.append(thick(add_mesh('bib', rows, 'Enamel_Mustard', closed=False, angle=80), .009, 50))
    P += [sphere('kn', 1, 'Enamel_Mustard', (0, .170, .800), (.030, .024, .026), u=12, v=8)]+[put(tube('kt', [(0, 0, 0), (s*.030, .022, -.030), (s*.055, .026, -.085)], .02, 'Enamel_Mustard', 8, radii=[.012, .020, .004], smooth_pts=3), Matrix.Translation((0, .18, .795))) for s in (-1, 1)]
    for x, z in ((0, .70), (.048, .752), (-.048, .752), (0, .770), (.020, .655)): q = hit(TORSO, [(x, -.5, z)], (0, 1, 0), .0245)[0]; P.append(sphere('dot', 1, 'Paper', tuple(q), (.0095, .006, .0095), u=8, v=6))
    return P
def thick(o, t, a=80): m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = t; m.offset = 0; apply_mods(o); return smooth(o, a)
def plaster():
    X = np.linspace(-1, 1, 11); w = lambda x: .0195*max(0, 1-abs(x)**8)**.5+.0006; g = lambda m, L, k, h: thick(add_mesh('pl', [[(x*L, y*w(x)*k, h*(1-abs(y)**4)*(1-abs(x)**8)-.004) for x in X] for y in (-1, -.8, 0, .8, 1)], m, closed=False, angle=80), .004)
    return [g('Skin_Pink', .050, 1, .0055), g('Paper', .017, .70, .0085)]
def static(st, ex, body, p, hat):
    """One joined, posed statue (mugshots and the cell scene)."""
    G = head(st, ex); B, tr = clothes(st); B += boots(); G['Body'] = B; G['Tail'] = tail(st)
    if hat: G['Head'] += flatcap(*ex.get('cap', (0, 0)))
    if st is PLAYER: B += bandana(); f = U(.016, skull(st), PADS); M = frame(hit(f, [(.205, -.5, .925)], (0, 1, 0))[0], grad(f, A3([(.205, -.145, .925)]))[0], (.86, -.2, .4)); G['Head'] += [decal(o, f, M, .006) for o in plaster()]
    G['ArmL'], _ = limb(1, body['L'], st); G['ArmR'], _ = limb(-1, body['R'], st); o = {k: join(v, k) for k, v in G.items()}
    for k, r in (('Jaw', (p.get('jaw', 0), 0, 0)),): turn(o[k], JAW, *r)
    for s, k, i in ((-1, 'R', 0), (1, 'L', 1)):
        turn(o['Lid'+k], (s*EYE[0], EYE[1], EYE[2]), p['lid'][i]); v = o['Brow'+k].data.vertices; c = sum((q.co for q in v), Vector())/len(v); turn(o['Brow'+k], c, 0, -s*p['brow'][i][1], 0); xform(o['Brow'+k], (0, 0, p['brow'][i][0]))
    for k in ('Head', 'Jaw', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR'): turn(o[k], NECK, *p.get('head', (0, 0, 0)))
    r = join(list(o.values()), 'Raccoon'); bake_ao([r], .18, 24, ground=0); c = r.data.color_attributes[0].data
    for q in c: v = q.color_srgb; q.color_srgb = (max(v[0], .12), v[1], v[2], 1)
    return r
STATICS = {
 'PlayerSign':  (PLAYER, dict(corner=(.012, .020), look=(0, -2)), dict(L=SIGN, R=SIGN), dict(lid=(10, 2), brow=((.0, -6), (.014, 8))), False),
 'NickelSign':  (NICKEL, dict(corner=(-.03, -.03), look=(0, 0), pupil=.62, low=-34, cap=(.014, -4)), dict(L=SIGN, R=SIGN), dict(jaw=16, lid=(-22, -22), brow=((.018, 6), (.018, 6))), True),
 'PlayerStand': (PLAYER, dict(corner=(.020, .024), look=(0, 0), low=-18), dict(L=HIP, R=DOWN), dict(jaw=12, lid=(0, 0), brow=((.006, 2), (.008, 6))), False)}
PIV = {'Head': NECK, 'Jaw': JAW, 'EyeL': tuple(EYE), 'EyeR': (-EYE[0], EYE[1], EYE[2]), 'ArmL': (SH, 0, .715), 'ArmR': (-SH, 0, .715), 'Tail': (0, .13, .275)}; PIV['LidL'], PIV['LidR'] = PIV['EyeL'], PIV['EyeR']
def shade(o, q=24):
    """Moving parts must not bake in shadows from their neighbours."""
    if 'Body' in o: bake_ao([o['Body']], .20, q, ground=0)
    bake_ao([o['Head']], .14, q); me = o['Head'].data; M = o['Head'].matrix_world; c = me.color_attributes[0].data
    for l in me.loops:
        p = np.abs(M @ me.vertices[l.vertex_index].co)*A3((1, -1, 1)) if 0 else A3(M @ me.vertices[l.vertex_index].co); d = np.linalg.norm(A3((abs(p[0]), p[1], p[2]))-EYE)
        if d < .135: v = c[l.index].color_srgb; c[l.index].color_srgb = (max(v[0], .70), v[1], v[2], 1)
    for k in o:
        if k not in ('Body', 'Head'): bake_ao([o[k]], {'Tail': .12, 'ArmL': .10, 'ArmR': .10, 'Jaw': .05}.get(k, .03), q)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def sheet(name, look=(0, 0, 1.04), d=2.6, size=(560, 560), lens=85, views=((0, 0), (-38, 8), (90, 0), (180, 10)), cols=2):
    fs = []
    for i, (az, el) in enumerate(views):
        a, e = math.radians(az), math.radians(el); c = Vector(look)+Vector((-math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))*d; fs.append(f'{OUT}/{name}_{i}.png'); preview(fs[-1], c, look, lens, size)
def turn(o, piv, rx=0, ry=0, rz=0): M = Matrix.Translation(piv) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4() @ Matrix.Translation(-Vector(piv)); o.data.transform(M)
POSE = {'Head': (4, 0, 25), 'Jaw': (20, 0, 0), 'ArmL': (0, -35, 0), 'ArmR': (-35, 0, 0), 'Tail': (0, 20, 12), 'LidL': (60, 0, 0), 'EyeR': (0, 0, 20)}
def fuse(o, **M):
    """Fold near-identical materials together to save draw calls."""
    me = o.data; n = [m.name for m in me.materials]; idx = [p.material_index for p in me.polygons]; keep = []
    for k in n:
        if M.get(k, k) not in keep: keep.append(M.get(k, k))
    me.materials.clear(); [me.materials.append(mat(k)) for k in keep]; me.polygons.foreach_set('material_index', [keep.index(M.get(n[i], n[i])) for i in idx]); me.update()
def group(G):
    o = {k: join(v, k) for k, v in G.items()}; fuse(o['Body'], Chrome='Steel', Ink='Leather', Rubber='Leather', Plastic_Red='Velvet_Red'); fuse(o['Head'], SteelDark='Ink', Enamel_CoralDark='Velvet_Red'); shade(o)
    for k, p in PIV.items():
        if k in o: o[k].data.transform(Matrix.Translation(-Vector(p))); o[k].location = p
    for s, k in ((-1, 'BrowR'), (1, 'BrowL')): v = o[k].data.vertices; c = sum((p.co for p in v), Vector())/len(v); o[k].data.transform(Matrix.Translation(-c)); o[k].location = c
    return o
def rig(o):
    """Preview only: the game parents face parts under Head."""
    for k in ('Jaw', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR'): o[k].parent = o['Head']; o[k].matrix_parent_inverse = Matrix.Translation(-Vector(NECK))
def pose(o, P):
    for k, r in P.items(): o[k].rotation_euler = [math.radians(a) for a in r]
    bpy.context.view_layer.update()
# ---------- portraits ----------
def detail():
    """Render-only micro texture, matching what the game shader adds."""
    tex = os.path.join(ROOT, 'game', 'Assets', 'Art', 'Textures', 'KnitN.png')
    for m in bpy.data.materials:
        knit = m.name.startswith(('Knit', 'Velvet', 'Fabric', 'Tweed', 'Canvas', 'Rope')); fur = m.name.startswith('Fur')
        if not (knit or fur): continue
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
        if knit and os.path.exists(tex):
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.2,)*3; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex, check_existing=True); im.image.colorspace_settings.name = 'Non-Color'; im.projection = 'BOX'; im.projection_blend = .3; nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .55; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        else:
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (150, 60, 34); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1; no.inputs['Detail'].default_value = 3; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .004; nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs[0]); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
        if fur: b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .4
def studio(path, cam, look, lens, size=(720, 720), spp=96, key=1.0):
    """Soft three-point studio with warm and cool rims, transparent background."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    try: pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in pr.devices]; sc.cycles.device = 'GPU'
    except Exception: pass
    sc.cycles.samples = spp; sc.cycles.use_denoising = True; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; gr = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(90), 0); rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = srgb('#4A3560'); rp.color_ramp.elements[1].color = srgb('#FFF1DC'); rp.color_ramp.elements[0].position = .3; rp.color_ramp.elements[1].position = .75; nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0]); nt.links.new(gr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
    D = (Vector(cam)-Vector(look)).length; ls = []
    for loc, e, s, c in (((-.75, -.9, .75), 26, .7, (1, .95, .87)), ((.9, -.7, .15), 8, .9, (.85, .88, 1)), ((.85, .75, .70), 34, .35, (1, .72, .45)), ((-.9, .7, .55), 30, .35, (.55, .75, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e*D*D*key; l.size = s*D; l.color = c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = Vector(look)+Vector(loc)*D; o.rotation_euler = (Vector(look)-o.location).to_track_quat('-Z', 'Y').to_euler(); ls.append(o)
    c = bpy.data.cameras.new('c'); c.lens = lens; co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = (Vector(look)-Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    for o in ls+[co]: bpy.data.objects.remove(o)
# jaw, upper lids (R, L), brow lift and roll (R, L), head turn; everything else reshapes the sculpt
MOODS = {
 'smile': (dict(corner=(.026, .026), low=-15, look=(5, -2), tilt=-4), dict(R=COIN, L=HIP), dict(jaw=15, lid=(-2, -2), brow=((.010, 4), (.014, 4)), head=(-3, -5, 4))),
 'talk':  (dict(corner=(.008, .012), look=(4, 0)), dict(R=DOWN, L=POINT, prop=None), dict(jaw=19, lid=(-6, -6), brow=((.010, 2), (.020, 8)), head=(0, 4, 8))),
 'wow':   (dict(corner=(-.030, -.030), look=(3, 3), pupil=.60, low=-34, cap=(.034, -9)), dict(R=CHEEK, L=CHEEK, prop=None), dict(jaw=30, lid=(-24, -24), brow=((.034, 8), (.034, 8)), head=(-5, 0, 4))),
 'sly':   (dict(corner=(.034, -.012), look=(16, -3), low=-12, tilt=2), dict(R=COIN, L=HIP, prop='fan'), dict(jaw=0, lid=(9, 19), brow=((.018, 10), (-.008, -12)), head=(3, 7, 10))),
 'sad':   (dict(corner=(-.06, -.06), look=(2, 8), pupil=1.25, tilt=-26, droop=38, cap=(.012, -4)), dict(R=CLASP, L=CLASP, prop=None), dict(jaw=0, lid=(6, 6), brow=((.004, -20), (.004, -20)), head=(7, -7, -2))),
 'angry': (dict(corner=(-.05, -.05), look=(5, 2), pupil=.80, tilt=34, low=-16, droop=16, grit=True, cap=(.012, -7)), dict(R=DOWN, L=FIST, prop=None), dict(jaw=8, lid=(12, 12), brow=((-.030, 26), (-.030, 26)), head=(4, 0, 6)))}
def mood(name, path, q=4.0, spp=96, size=720):
    global QUALITY; QUALITY = q; reset(); ex, body, p = MOODS[name]; o = group(nickel(ex, **body)); rig(o); R = {'Head': p['head'], 'Jaw': (p['jaw'], 0, 0), 'LidR': (p['lid'][0], 0, 0), 'LidL': (p['lid'][1], 0, 0), 'BrowR': (0, p['brow'][0][1], 0), 'BrowL': (0, -p['brow'][1][1], 0)}; pose(o, R)
    for k, i in (('BrowR', 0), ('BrowL', 1)): o[k].location.z += p['brow'][i][0]
    if name == 'sad': t = join([sphere('tear', .011, 'Gem_Clear', (.165, -.268, .962), (1, .8, 1.15), u=20, v=14), cyl('tt', .0095, .020, 'Gem_Clear', (.165, -.268, .978), bv=0, n=20, r2=.001)], 'Tear'); t.parent = o['Head']; t.matrix_parent_inverse = Matrix.Translation(-Vector(NECK))
    detail(); studio(path, (-.62, -2.75, 1.10), (-.015, 0, 1.000), 88, (size, size), spp); QUALITY = 1.0

if __name__ == '__main__':
    V = os.environ.get('VIEW', ''); ONLY = os.environ.get('ONLY', '').split(',')
    if V == 'mood':
        for k in (ONLY if ONLY != [''] else MOODS): mood(k, f'{OUT}/{list(MOODS).index(k)}_{k}.png', 1.5, 24, 560)
    elif V == 'static':
        QUALITY = .72
        for i, (k, a) in enumerate(STATICS.items()):
            if ONLY != [''] and k not in ONLY: continue
            reset(); o = static(*a); print(k, tris(o), [tuple(round(v, 3) for v in c) for c in (o.bound_box[0], o.bound_box[6])])
            if 'Sign' in k: box('placard', (.52, .022, .30), 'Iron', (0, -.50, .52), bv=.012)
            if i == 0: torus('hat', .222, .006, 'Plastic_Red', (0, 0, 1.205))
            sheet(f'{i}{k}', (0, -.05, .70), 4.0, (640, 760), 85, views=((0, 0), (-40, 8), (78, 4)))
    elif not V:
        reset(); G = group(nickel()); export('Nickel', list(G.values()), 'Props')
        for k in G: print('ORIGIN', k, tuple(round(v, 4) for v in G[k].location), tris(G[k]))
        for k, a in STATICS.items(): QUALITY = .74 if k == 'NickelSign' else .80; reset(); export(k, [static(*a)], 'Props')
        for k in MOODS: mood(k, f'{UI}/nickel_{k}.png')
    elif V:
        reset(); import time; t = time.time(); o = group(nickel()); n = {k: tris(v) for k, v in o.items()}; print('T', time.time()-t, n, sum(n.values())); rig(o)
        if V == 'body': sheet('nick', (0, 0, .70), 4.2, (800, 800), 85, views=((0, 0), (-38, 8), (70, 8), (180, 10)))
        if V == 'face': sheet('nick', (0, -.05, 1.06), 2.0, (800, 700), 85, views=((0, 0), (-38, 12), (40, 4), (85, 0)))
        if V == 'hand': sheet('nick', (-.33, -.23, .80), 1.1, (700, 600), 85, views=((0, 0), (-50, 10), (50, 4), (180, 10)))
        if V == 'hip': sheet('nick', (.22, -.08, .42), 1.5, (700, 600), 85, views=((0, 0), (-40, 10), (40, 4), (-90, 10)))
        if V == 'pose': pose(o, POSE); sheet('nick', (0, 0, .72), 4.2, (800, 800), 85, views=((0, 0), (-50, 8), (50, 8), (150, 10)))
