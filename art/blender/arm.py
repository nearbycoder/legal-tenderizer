"""Rigged right arm: gloved hand + striped knit sleeve. Fingers point to -Y (Unity +Z), palm down, thumb +X."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
OUT = os.environ.get('LT_PREVIEW', '/tmp')
reset()
V = Vector
# finger: base, direction, segment lengths, radii
F = {
 'Index':  (V((.034, -.098, .004)), V((.10, -1, .03)), (.044, .029, .022), (.0152, .0142, .0133, .0122)),
 'Middle': (V((.011, -.104, .007)), V((.02, -1, .04)), (.049, .032, .023), (.0156, .0146, .0136, .0125)),
 'Ring':   (V((-.012, -.099, .004)), V((-.06, -1, .02)), (.045, .030, .022), (.0150, .0141, .0132, .0121)),
 'Pinky':  (V((-.034, -.088, -.002)), V((-.16, -1, -.02)), (.034, .023, .019), (.0136, .0128, .0120, .0112)),
 'Thumb':  (V((.036, -.030, -.010)), V((.66, -.80, -.22)), (.034, .027, .021), (.0200, .0172, .0156, .0138)),
}
el = []; joints = {}
for n, (b, d, ls, rs) in F.items():
    d = d.normalized(); p = b.copy(); J = [p.copy()]
    for i, l in enumerate(ls):
        q = p+d*l
        # gentle natural bend
        d = (d + V((0, 0, -.10 if n != 'Thumb' else -.03))).normalized()
        el.append(('cap', p, q, rs[i], rs[i+1])); p = q; J.append(p.copy())
    joints[n] = J
# palm: metacarpal webbing so the knuckles flow into the wrist
wr = V((0, .012, 0))
for n in ('Index', 'Middle', 'Ring', 'Pinky'):
    b = F[n][0]; el.append(('cap', wr+V((b.x*.55, 0, 0)), b, .021, F[n][3][0]*1.12))
el += [('ell', (.0, -.052, -.003), (.044, .050, .0205)), ('cap', (.018, .0, -.006), F['Thumb'][0], .022, .0215), ('ell', (.022, -.028, -.013), (.022, .032, .016), (0, 0, 24)), ('ell', (-.026, -.036, -.011), (.018, .034, .015))]
el += [('cap', (0, .0, 0), (0, .060, 0), .0285, .0305)]
hand = blob('hand', el, 'Glove', .0032, sm=9)
# tighten: keep detail but fewer tris
d = hand.modifiers.new('d', 'DECIMATE'); d.ratio = .42; apply_mods(hand); smooth(hand, 180)
# glove seam + knuckle pads + strap (rigidly follow the hand bone)
pads = []
for n in ('Index', 'Middle', 'Ring', 'Pinky'):
    b = F[n][0]; pads.append(sphere('k', 1, 'Rubber', (b.x*.98, b.y+.012, b.z+.0165), (.0088, .0120, .0040), (8, 0, 0), 20, 12))
pads.append(lathe('strap', [(.0315, 0), (.0345, .002), (.0345, .020), (.0315, .022)], 'Rubber', (0, .046, 0), (90, 0, 0), 40, (1, 1, 1)))
pads.append(box('buckle', (.022, .017, .006), 'Brass', (0, .036, .0335), bv=.002, seg=2))
# sleeve: ribbed cuff then alternating knit bands with soft wrinkles
def ring(y, r, a, k): return r*(1+.018*math.sin(a*3+k*1.7)+.012*math.sin(a*5-k*.9))
def sleeve(y0, y1, m, r0, r1, seg=8, rib=False):
    bm = bmesh.new(); n = 48; rows = []
    for i in range(seg+1):
        t = i/seg; y = y0+(y1-y0)*t; r = r0+(r1-r0)*t; puff = math.sin(t*math.pi)*.0022
        row = []
        for k in range(n):
            a = 2*math.pi*k/n; rr = (ring(y, r+puff, a, y*30) if not rib else r*(1+.018*(1 if k % 2 else -1))+puff)
            row.append(bm.verts.new((rr*math.cos(a), y, rr*math.sin(a)*.97)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); return smooth(link(me, 's', m), 70)
sl = [sleeve(.060, .064, 'Knit_Dark', .0300, .0400, 2), sleeve(.064, .100, 'Knit_Dark', .0400, .0405, 6, True), sleeve(.100, .106, 'Knit_Dark', .0405, .0455, 2)]
y = .106; r = .0455; dark = False
for i in range(9):
    L = .046; r2 = r+.0024; sl.append(sleeve(y, y+L, 'Knit_Dark' if dark else 'Knit_Cream', r, r2, 7)); y += L; r = r2; dark = not dark
body = join([hand]+pads+sl, 'Arm'); bake_ao([body], .07, 36, .95)
# remember which verts are hand-skin before weighting
arm = bpy.data.armatures.new('Rig'); ao = bpy.data.objects.new('Rig', arm); bpy.context.scene.collection.objects.link(ao); active(ao); bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones
def bone(n, h, t, par=None, conn=False):
    b = eb.new(n); b.head = h; b.tail = t; b.parent = par; b.use_connect = conn; b.align_roll(V((0, 0, 1))); return b
fo = bone('Forearm', (0, .5, 0), (0, .03, 0)); ha = bone('Hand', (0, .03, 0), (0, -.06, 0), fo)
for n, J in joints.items():
    p = ha
    for i in range(3): p = bone(f'{n}{i+1}', J[i], J[i+1] if i < 2 else J[3]+(J[3]-J[2]).normalized()*.008, p)
bpy.ops.object.mode_set(mode='OBJECT')
# weights: distance to bone segments with sharp falloff, deterministic and clean for capsule fingers
segs = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in arm.bones]
rad = {'Hand': .030, 'Forearm': .034}
for b, _, _ in segs: body.vertex_groups.new(name=b)
def dseg(p, a, b): ab = b-a; t = max(0, min(1, (p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*t)).length, t
for v in body.data.vertices:
    p = v.co
    if p.y > .046: body.vertex_groups['Forearm'].add([v.index], 1, 'REPLACE'); continue
    c = []
    for n, a, b in segs:
        dd, t = dseg(p, a, b)
        if n == 'Hand':
            q = V((max(-.030, min(.030, p.x)), max(-.088, min(.03, p.y)), p.z*.3)); dd = (p-q).length*.92
        if n == 'Forearm': dd = max(0, .046-p.y)*1.2+.012
        c.append((dd, n))
    c.sort(); d0 = c[0][0]; ws = [(n, max(0, 1-(dd-d0)/.0085)**2) for dd, n in c[:3]]; s = sum(w for _, w in ws)
    # never blend across different fingers
    root = c[0][1].rstrip('123'); ws = [(n, w) for n, w in ws if n.rstrip('123') in (root, 'Hand', 'Forearm') or root in ('Hand', 'Forearm')]; s = sum(w for _, w in ws)
    for n, w in ws:
        if w > 0: body.vertex_groups[n].add([v.index], w/s, 'REPLACE')
md = body.modifiers.new('a', 'ARMATURE'); md.object = ao; body.parent = ao
# preview: open + grip
def pose(curl, th=0):
    for n in F:
        for i in range(3):
            pb = ao.pose.bones[f'{n}{i+1}']; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
            pb.rotation_euler.x = math.radians(-(curl if n != 'Thumb' else th)*(1 if i else .85))
    bpy.context.view_layer.update()
for k, (c, t) in enumerate(((6, 0), (62, 28))):
    pose(c, t); preview(f'{OUT}/arm{k}.png', (.18, .38, .36), (0, -.05, 0), 55, (800, 620))
pose(0)
export('Rig_Arm', [body, ao], 'Player')
