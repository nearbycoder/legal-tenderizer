"""Art deco construction kit on top of common.py. Everything is built open-backed with single-segment chamfers, then face-weighted
normals make the edges read as soft radii, so repeating pieces look rounded for a handful of triangles.
Convention: fronts face -Y, profiles run bottom to top (or inner to outer), outlines run anticlockwise seen from the front."""
from common import *

def raw(V, F, m, ang=50, name='p'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); return smooth(link(me, name, m), ang)
def place(o, loc=(0,0,0), rot=(0,0,0), scale=(1,1,1)): return xform(o, loc, rot, scale)

def cb(size, m, loc=(0,0,0), rot=(0,0,0), c=.015, hide='', seg=1, ang=50, sharp=''):
    """Chamfered box. hide: any of +x -x +y -y +z -z joined by spaces; those faces (and their chamfers) are left out. sharp: faces kept, but flush and unchamfered."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.normal_update()
    dv = lambda t: [Vector([(1 if h[0] == '+' else -1) if 'xyz'.index(h[1]) == i else 0 for i in range(3)]) for h in t.split()]; dirs, keep = dv(hide), dv(sharp); gone = lambda f, ds=dirs: any(f.normal.dot(d) > .99 for d in ds)
    if c: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if not any(gone(f, dirs+keep) for f in e.link_faces)], offset=min(c, min(size)*.45), segments=seg, affect='EDGES', profile=.5); bm.normal_update()
    kill = [f for f in bm.faces if gone(f)]
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES')
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return xform(smooth(link(me, 'b', m), ang), loc, rot)

def plate(outline, d, m, loc=(0,0,0), rot=(0,0,0), c=.015, side=True, ang=50):
    """Flat shape in XZ standing d proud of y=0 with a chamfered front edge and no back."""
    P = [Vector((x, z)) for x, z in outline]; n = len(P); A = sum(P[i].x*P[(i+1) % n].y-P[(i+1) % n].x*P[i].y for i in range(n))
    if A < 0: P.reverse()
    Q = []
    for i in range(n):
        a, b = (P[i]-P[i-1]).normalized(), (P[(i+1) % n]-P[i]).normalized(); na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); t = na+nb; k = t.length; Q.append(P[i]+(t/k*min(c*2.5, c/max(.35, k/2)) if k > 1e-4 else na*c))
    bm = bmesh.new(); front = [bm.verts.new((p.x, -d, p.y)) for p in Q]; ring = [bm.verts.new((p.x, -d+c, p.y)) for p in P]; f = bm.faces.new(front)
    for i in range(n):
        j = (i+1) % n; bm.faces.new((ring[i], ring[j], front[j], front[i]))
    if side and d-c > 1e-4:
        back = [bm.verts.new((p.x, 0, p.y)) for p in P]
        for i in range(n): j = (i+1) % n; bm.faces.new((back[i], back[j], ring[j], ring[i]))
    if n > 4: bmesh.ops.triangulate(bm, faces=[f])
    bm.normal_update(); me = bpy.data.meshes.new('pl'); bm.to_mesh(me); bm.free(); return xform(smooth(link(me, 'pl', m), ang), loc, rot)
def rect(w, h, cx=0, cz=0): return [(cx-w/2, cz-h/2), (cx+w/2, cz-h/2), (cx+w/2, cz+h/2), (cx-w/2, cz+h/2)]
def cut(w, h, k, cx=0, cz=0): w /= 2; h /= 2; return [(cx+x, cz+z) for x, z in ((-w+k, -h), (w-k, -h), (w, -h+k), (w, h-k), (w-k, h), (-w+k, h), (-w, h-k), (-w, -h+k))]
def panel(w, h, d, m, loc=(0,0,0), rot=(0,0,0), c=.015, side=False): return plate(rect(w, h), d, m, loc, rot, c, side)
def disc(r, d, m, loc=(0,0,0), rot=(0,0,0), n=16, c=.012, side=True): return plate([(r*math.cos(2*math.pi*(i+.5)/n), r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)], d, m, loc, rot, c, side)
def ring(r0, r1, d, m, loc=(0,0,0), rot=(0,0,0), n=32, c=.01, a0=0, a1=360): return arc([(r0, 0), (r0, -d+c), (r0+c, -d), (r1-c, -d), (r1, -d+c), (r1, 0)], m, a0, a1, n, loc, rot)

def field(w, h, m, loc=(0,0,0), rot=(0,0,0), edge=.35):
    """Large flat face with a border loop, so baked corner shadow stays near the edges instead of greying the whole face."""
    xs = [-w/2, -w/2+min(edge, w*.3), w/2-min(edge, w*.3), w/2]; zs = [0, min(edge, h*.3), h-min(edge, h*.3), h]; V = [(x, 0, z) for z in zs for x in xs]
    return place(raw(V, [(j*4+i, j*4+i+1, j*4+i+5, j*4+i+4) for j in range(3) for i in range(3)], m), loc, rot)
def mould(prof, w, m, loc=(0,0,0), rot=(0,0,0), ang=35, cuts=1):
    """(y, z) profile swept along X. Open ends, so neighbours join without a seam."""
    n = len(prof); V = [(-w/2+w*k/cuts, y, z) for k in range(cuts+1) for y, z in prof]; return place(raw(V, [(k*n+i, (k+1)*n+i, (k+1)*n+i+1, k*n+i+1) for k in range(cuts) for i in range(n-1)], m, ang), loc, rot)
def caps(prof, w, m, back=.2):
    """Closing faces for both ends of a mould, for pieces that also end on an open corner."""
    n = len(prof); out = []
    for s in (-1, 1):
        V = [(s*w/2, y, z) for y, z in prof] + [(s*w/2, back, prof[-1][1]), (s*w/2, back, prof[0][1])]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v) for v in V]); bm.normal_update()
        if f.normal.x*s < 0: f.normal_flip()
        bmesh.ops.triangulate(bm, faces=[f]); me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); out.append(link(me, 'c', m))
    return out
def post(prof, z0, z1, m, loc=(0,0,0), rot=(0,0,0), ang=35, cuts=1):
    """(x, y) plan profile, left to right, swept up Z."""
    n = len(prof); V = [(x, y, z0+(z1-z0)*k/cuts) for k in range(cuts+1) for x, y in prof]; return place(raw(V, [(k*n+i, k*n+i+1, (k+1)*n+i+1, (k+1)*n+i) for k in range(cuts) for i in range(n-1)], m, ang), loc, rot)
def arc(prof, m, a0=0, a1=180, n=24, loc=(0,0,0), rot=(0,0,0), ang=35):
    """(radius, y) profile, inner to outer, swept round the Y axis in the XZ plane."""
    k = len(prof); full = abs(a1-a0) >= 359.9; V = []; N = n if full else n+1
    for j in range(N):
        a = math.radians(a0+(a1-a0)*j/n); V += [(r*math.cos(a), y, r*math.sin(a)) for r, y in prof]
    return place(raw(V, [(j*k+i, j*k+i+1, ((j+1) % N)*k+i+1, ((j+1) % N)*k+i) for j in range(n) for i in range(k-1)], m, ang), loc, rot)
def wedge(r0, r1, a0, a1, d, m, n=3, loc=(0,0,0), c=.02): A = [math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]; return plate([(r1*math.cos(a), r1*math.sin(a)) for a in A]+[(r0*math.cos(a), r0*math.sin(a)) for a in reversed(A)], d, m, loc, c=c, side=False)
def stud(r, m, loc=(0,0,0), rot=(0,0,0), n=8, h=.6, rings=1):
    """Domed rivet or bulb on a -Y face."""
    V = []; F = []
    for k in range(rings+1):
        t = k/(rings+1)*math.pi/2; V += [(r*math.cos(t)*math.cos(2*math.pi*i/n), -r*h*math.sin(t), r*math.cos(t)*math.sin(2*math.pi*i/n)) for i in range(n)]
    V.append((0, -r*h, 0)); L = len(V)-1
    for k in range(rings): F += [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for i in range(n)]
    F += [(rings*n+i, rings*n+(i+1) % n, L) for i in range(n)]; return place(raw(V, F, m, 180), loc, rot)
def zig(x0, x1, steps, dy, y0=0):
    """Ziggurat plan profile from x0 to x1, stepping out to the middle by dy each step (for post)."""
    w = (x1-x0)/(2*steps+1); L = []; x = x0; y = y0
    for s in range(steps): L += [(x, y), (x+w, y)]; x += w; y -= dy
    L += [(x, y), (x+w, y)]; x += w
    for s in range(steps): y += dy; L += [(x, y), (x+w, y)]; x += w
    return L

def clip(o, *planes):
    """Cut away everything beyond each plane: 'x1' removes x > 1, 'x-1' removes x < -1. Lets a motif run straight across a tile seam."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for pl in planes:
        i, d = 'xyz'.index(pl[0]), float(pl[1:]); co = [0, 0, 0]; co[i] = d; no = [0, 0, 0]; no[i] = 1 if d > 0 else -1; bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), dist=1e-5, plane_co=co, plane_no=no, clear_outer=True)
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o

def finish(objs):
    for o in objs:
        active(o); md = o.modifiers.new('w', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 60; bpy.ops.object.modifier_apply(modifier=md.name)
def bake(objs, dist=.5, rays=28, strength=1.0, tile=(), ground=None, others=None, floor=.35):
    """bake_ao, plus: neighbours of a tiling piece cast shadow too, and edge wear stays on the chamfers rather than flooding flat faces."""
    finish(objs); extra = list(others or []); tmp = []
    for t in tile:
        for o in objs:
            c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
            if len(t) > 3: c.data.transform(Matrix.Rotation(math.radians(t[3]), 4, 'Z'))
            c.data.transform(Matrix.Translation(t[:3])); tmp.append(c)
    bake_ao(objs, dist, rays, strength, ground, extra+tmp)
    for c in tmp: bpy.data.objects.remove(c)
    for o in objs:
        me = o.data; att = me.color_attributes['Col'].data
        for p in me.polygons:
            L = [me.vertices[v].co for v in p.vertices]; mx = max((L[i]-L[i-1]).length for i in range(len(L))); thin = p.area/max(mx, 1e-6) * (2 if len(L) == 3 else 1); k = max(.0, min(1, (.07-thin)/.045))
            for li in p.loop_indices: c = att[li].color_srgb; att[li].color_srgb = (max(floor, c[0]), c[1]*k, c[2], 1)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
