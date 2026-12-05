"""Preview only: rebuilds the whole vault from the exported FBX files the way SceneBuilder.Env.cs does, lights it like the
game (no bounce light, URP-style falloff, distance haze, ACES) and renders views of it. Nothing here is exported.
  VIEWS="lobby,hall,wall" [DUG=0..5] [W=1280] [SPP=48] blender -b -P art/blender/hall.py      -> $LT_PREVIEW/hall_<view>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
import numpy as np
OUT = os.environ.get('LT_PREVIEW', '/tmp'); DUG = int(os.environ.get('DUG', 0)); W = int(os.environ.get('W', 1280)); SPP = int(os.environ.get('SPP', 48)); EXTRA = os.environ.get('EXTRAS', '1') == '1'
H, CEIL, LZ, LX, LC, LH = 32., 13., -48., 16., 6.5, (32, 26, 20, 14, 8)
def lin(r, g, b): return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in (r, g, b)) + (1.,)
SKY, EQU, GRD, FOG = lin(.64, .56, .50), lin(.44, .36, .43), lin(.22, .19, .19), lin(.66, .46, .44)

def gamemat(name):
    key = 'G_' + name; m = bpy.data.materials.get(key)
    if m: return m
    hx, metal, smooth_, em = PALETTE[name]; m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear(); c = srgb(hx)
    def node(t, **k):
        n = N.new(t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def mth(op, a, b=0, clamp=False):
        n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in ((0, a), (1, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, bt='MIX'):
        n = node('ShaderNodeMix', data_type='RGBA', blend_type=bt)
        for s, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): n.inputs[s].default_value = v
            elif isinstance(v, tuple): n.inputs[s].default_value = v
            else: L.new(v, n.inputs[s])
        return n.outputs[2]
    out = node('ShaderNodeOutputMaterial'); vc = node('ShaderNodeVertexColor', layer_name='Col'); sep = node('ShaderNodeSeparateColor'); L.new(vc.outputs[0], sep.inputs[0]); ao, wr, rnd = sep.outputs
    tc = node('ShaderNodeTexCoord'); nz = node('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .55; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector']); g = nz.outputs[0]
    stone = name.startswith('Stone') or name in ('Plaster', 'Lobby_Floor'); grunge = .55 if stone else .38 if metal > .5 else .5 if name.startswith('Wood') else .2; wear = .55 if stone else .7 if metal > .5 else .5 if name[:6] in ('Enamel', 'Plasti', 'Marble') else .3
    v = mth('ADD', mth('MULTIPLY', mth('SUBTRACT', g, .5), grunge*1.6), 1.0); v = mth('MULTIPLY', v, mth('ADD', mth('MULTIPLY', mth('SUBTRACT', rnd, .5), .1), 1.0))
    col = mix(1.0, c, v, 'MULTIPLY'); wc = tuple(c[i] + (1-c[i])*.3 for i in range(3)) + (1.,); wm = mth('MULTIPLY', mth('SUBTRACT', mth('MULTIPLY', wr, 1.4), .08, True), wear, True); wm = mth('MULTIPLY', mth('MULTIPLY', wm, mth('MULTIPLY', g, 1.5)), .6, True); col = mix(wm, col, wc)
    geo = node('ShaderNodeNewGeometry'); sx = node('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sx.inputs[0]); up = mth('ADD', mth('MULTIPLY', sx.outputs[2], .5), .5)
    amb = mix(mth('MULTIPLY', mth('SUBTRACT', up, .5), 2, True), mix(mth('MULTIPLY', up, 2, True), GRD, EQU), SKY)
    sp = node('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0]); depth = mth('SUBTRACT', 1, mth('MULTIPLY', mth('DIVIDE', mth('MULTIPLY', sp.outputs[2], -1), 22, True), .28)); amb = mix(1.0, amb, depth, 'MULTIPLY')
    p = node('ShaderNodeBsdfPrincipled'); L.new(mix(1.0, col, mth('ADD', mth('MULTIPLY', ao, .55), .45), 'MULTIPLY'), p.inputs['Base Color']); p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = 1-smooth_
    if em: p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = em
    else:
        a2 = mth('MULTIPLY', ao, mth('ADD', mth('MULTIPLY', ao, .45), .55)); e = mix(1.0, mix(1.0, col, amb, 'MULTIPLY'), a2, 'MULTIPLY'); L.new(e, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1-metal
    surf = p.outputs[0]
    if name == 'Glass': tr = node('ShaderNodeBsdfTransparent'); mx = node('ShaderNodeMixShader'); mx.inputs[0].default_value = .28; L.new(tr.outputs[0], mx.inputs[1]); L.new(surf, mx.inputs[2]); surf = mx.outputs[0]
    cd = node('ShaderNodeCameraData'); f = mth('SUBTRACT', 1, mth('POWER', 2.71828, mth('MULTIPLY', mth('MAXIMUM', mth('SUBTRACT', cd.outputs['View Distance'], 15), 0), -.016))); f = mth('MULTIPLY', f, .5); lp = node('ShaderNodeLightPath'); f = mth('MULTIPLY', f, lp.outputs['Is Camera Ray'])
    fe = node('ShaderNodeEmission'); fe.inputs[0].default_value = FOG; ms = node('ShaderNodeMixShader'); L.new(f, ms.inputs[0]); L.new(surf, ms.inputs[1]); L.new(fe.outputs[0], ms.inputs[2]); bt = node('ShaderNodeBsdfTransparent'); bm_ = node('ShaderNodeMixShader'); L.new(geo.outputs['Backfacing'], bm_.inputs[0]); L.new(ms.outputs[0], bm_.inputs[1]); L.new(bt.outputs[0], bm_.inputs[2]); L.new(bm_.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

def signmat():
    m = bpy.data.materials.get('SignLit')
    if m: return m
    PALETTE['SignGold'] = ('#FFC23D', .35, .86, 0); m = gamemat('SignGold').copy(); m.name = 'SignLit'; p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(p.inputs['Emission Color'].links): m.node_tree.links.remove(l)
    p.inputs['Emission Color'].default_value = (.62, .34, .05, 1); p.inputs['Emission Strength'].default_value = 1; return m
LIB = {}
def model(path):
    if path in LIB: return LIB[path]
    f = os.path.join(MODELS, path + '.fbx')
    if not os.path.exists(f): print('missing', path); LIB[path] = []; return []
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); new = [o for o in bpy.data.objects if o not in before]; res = []
    for o in new:
        if o.type != 'MESH': continue
        if not o.name.startswith('Placard'): o.data.transform(o.matrix_world)
        else: o.data.transform(o.matrix_world.to_3x3().to_4x4())
        for s in o.material_slots:
            if s.material: n = s.material.name.split('.')[0]; s.material = gamemat(n) if n in PALETTE else s.material
        if o.name.startswith('Sign_'):
            for s in o.material_slots:
                if s.material and s.material.name in ('G_Gold', 'G_Brass'): s.material = signmat()
        res.append((o.name.split('.')[0], o.data))
    for o in new: bpy.data.objects.remove(o)
    LIB[path] = res; return res
def put(path, p, yaw=0, only=None, sh=False, scale=1):
    """Same arguments as SceneBuilder.Put: Unity position (x, y up, z) and yaw in degrees."""
    for n, me in model(path):
        if only and n != only: continue
        o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.location = (-p[0], -p[2], p[1]); o.rotation_euler = (0, 0, -math.radians(yaw)); o.scale = (scale,)*3; o.visible_shadow = sh
def lamp(p, c, i, spot=None, r=.05, sh=False, at=None, ang=90):
    l = bpy.data.lights.new('l', 'SPOT' if at or spot else 'POINT'); l.energy = i*39.5; l.color = lin(*c)[:3]; l.shadow_soft_size = r; l.use_shadow = sh; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = (-p[0], -p[2], p[1]); o.visible_glossy = False; o.visible_camera = False
    if spot: l.spot_size = math.radians(spot); l.spot_blend = .6
    if at: l.spot_size = math.radians(ang); l.spot_blend = .6; o.rotation_euler = (Vector((-at[0], -at[2], at[1]))-o.location).to_track_quat('-Z', 'Y').to_euler()

def dunes(x, z):
    from mathutils import noise as nz
    sm = min(1, max(0, (z+32)/58)); h = .55+.95*nz.noise((x*.045+3.1, z*.045+3.1, 0))*1.6+.45*nz.noise((x*.11-7.7, z*.11-7.7, 4))*1.6+.16*nz.noise((x*.27, z*.27, 9))*1.6+sm*sm*(3-2*sm)*2.3
    k = min(1, max(0, (z+32)/6)); return max(.06, .12+(h-.12)*k)
def money(level=0, n=150000):
    """Loose bundles over the dunes, or over a flat floor partly dug down to `level`."""
    rng = np.random.default_rng(4); half = 32 if level == 0 else LH[level]; x = rng.uniform(-half, half, n); z = rng.uniform(-half, half, n)
    if level == 0: y = np.array([dunes(a, b) for a, b in zip(x, z)])
    else: y = np.array([-4*level-1.5+dunes(a*2, b*2)*.5*max(0, 1-math.hypot(a, b)/half) for a, b in zip(x, z)])
    base = np.array([(sx*.155, sy*.0675, sz*.026) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]); e = np.stack([rng.normal(0, .2, n), rng.normal(0, .2, n), rng.uniform(0, 6.28, n)], 1)
    cx, sx_ = np.cos(e[:, 0]), np.sin(e[:, 0]); cy, sy_ = np.cos(e[:, 1]), np.sin(e[:, 1]); cz, sz_ = np.cos(e[:, 2]), np.sin(e[:, 2])
    R = np.empty((n, 3, 3)); R[:, 0] = np.stack([cz*cy, cz*sy_*sx_-sz_*cx, cz*sy_*cx+sz_*sx_], 1); R[:, 1] = np.stack([sz_*cy, sz_*sy_*sx_+cz*cx, sz_*sy_*cx-cz*sx_], 1); R[:, 2] = np.stack([-sy_, cy*sx_, cy*cx], 1)
    V = np.einsum('nij,vj->nvi', R, base) + np.stack([-x, -z, y+rng.uniform(-.03, .03, n)], 1)[:, None, :]
    F = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)]); faces = (F[None]+np.arange(n)[:, None, None]*8).reshape(-1, 4)
    me = bpy.data.meshes.new('money'); me.vertices.add(n*8); me.vertices.foreach_set('co', V.reshape(-1).astype('f4')); me.loops.add(len(faces)*4); me.loops.foreach_set('vertex_index', faces.reshape(-1).astype('i4')); me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces))*4).astype('i4')); me.update(); me.validate()
    att = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); rr = np.repeat(rng.random(n), 20); c = np.stack([np.where(np.tile(np.repeat([0, 0, 0, 0, 1], 4), n), 1., .55), rr*0, rr, rr*0+1], 1); att.data.foreach_set('color_srgb', c.reshape(-1).astype('f4'))
    PALETTE['MoneyPile'] = ('#6CC83A', 0, .3, 0); PALETTE['MoneyBand'] = ('#EDE6B0', 0, .3, 0); me.materials.append(gamemat('MoneyPile')); me.materials.append(gamemat('MoneyBand')); mi = np.where(np.repeat(rng.random(n) < .10, 5), 1, 0); me.polygons.foreach_set('material_index', mi.astype('i4')); o = link(me, 'money')
    # solid underneath so there are no holes
    g = 64; vs = [(-(-half+2*half*i/g), -(-half+2*half*j/g), 0) for j in range(g+1) for i in range(g+1)]; vs = [(a, b, (dunes(-a, -b) if level == 0 else -4*level-1.5+dunes(-a*2, -b*2)*.5*max(0, 1-math.hypot(a, b)/half))-.04) for a, b, _ in vs]
    me = bpy.data.meshes.new('u'); me.from_pydata(vs, [], [(j*(g+1)+i, j*(g+1)+i+1, (j+1)*(g+1)+i+1, (j+1)*(g+1)+i) for j in range(g) for i in range(g)]); PALETTE['MoneyUnder'] = ('#2E7A22', 0, .2, 0); me.materials.append(gamemat('MoneyUnder')); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color_srgb', np.tile([.8, 0, .5, 1], len(me.loops)).astype('f4')); link(me, 'u')

def build():
    warm = (1, .78, .52)
    for i in range(8):
        c = -28+i*8
        def bay(p, yaw):
            put('Env/WallBay', p, yaw); t = math.radians(yaw)
            for s in (-1.8, 1.8): lamp((p[0]+s*math.cos(t)+.75*math.sin(t), 7.8, p[2]-s*math.sin(t)+.75*math.cos(t)), warm, 5.5)
        bay((c, 0, H), 180); bay((H, 0, c), -90); bay((-H, 0, c), 90)
        if abs(c) > 16: bay((c, 0, -H), 0)
        put('Env/Header', (-14+i*4, 0, -H), 0)
    for l in range(5):
        h = LH[l]; y = -4*(l+1); inner = LH[l+1] if l < 4 else 0
        for i in range(int(h)):
            c = -h+1+i*2; r = f'Env/Riser{l}'
            if not (l == 4 and abs(c) < 3): put(r, (c, y, h), 180)
            put(r, (c, y, -h), 0); put(r, (h, y, c), -90); put(r, (-h, y, c), 90)
            for j in range(int(h)):
                z = -h+1+j*2
                if max(abs(c), abs(z)) >= inner and DUG: put(f'Env/Floor{l}', (c, y, z))
        k = l % 4; s0 = 15 if l == 0 else h-1; put('Env/Stair', ((-s0, y+4, -h), (h, y+4, -(h-1)), (h-1, y+4, h), (-h, y+4, h-1))[k], (0, -90, 180, 90)[k])
    for x in range(16):
        for z in range(16): put('Env/Ceiling', (-30+x*4, CEIL-.3, -30+z*4), (x+z) % 2*90)
    for i in range(8): put('Env/LobbyWall', (-14+i*4, 0, LZ))
    for i in range(4): put('Env/LobbyWall', (-LX, 0, LZ+2+i*4), 90); put('Env/LobbyWall', (LX, 0, LZ+2+i*4), -90); put('Env/Rail', (9+i*2, 0, -32.25))
    for i in range(2): put('Env/Rail', (-7+i*2, 0, -32.25))
    for x in range(16):
        for z in range(8): put('Env/FloorLobby', (-15+x*2, 0, LZ+1+z*2))
    for x in range(8):
        for z in range(4): put('Env/LobbyCeil', (-14+x*4, LC, LZ+2+z*4))
    for x in range(4):
        for z in range(2): lamp((-12+x*8, LC-.5, LZ+4+z*8), (1, .84, .62), 46, spot=125, sh=x in (1, 2) and z == 0)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.1*math.pi; sun.color = lin(1, .90, .74)[:3]; sun.angle = .01; o = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(o); o.visible_glossy = False
    a, b = math.radians(46), math.radians(38); d = Vector((-math.sin(b)*math.cos(a), -math.cos(b)*math.cos(a), -math.sin(a))); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def props():
    def P(m, p, yaw, scale=1): put(m, p, yaw, sh=True, scale=scale)
    P('Props/Shredder', (0, 0, -46.75), 0); P('Props/Teller', (-15.1, 0, -41.5), 90); P('Props/Finds', (-9, 0, -47.75), 0); P('Props/SkillBoard', (9.2, 0, -47.8), 0); P('Props/DroneBay', (15.8, 2.7, -40.5), -90); P('Props/Nickel', (4.4, 0, -44.6), 20, 1.12); P('Props/VaultDoor', (0, -20, 8.1), 180)
    for p, at, c, i, ang, sd in (((-2.6, 5.6, -41.8), (0, 1.2, -46.75), (1, .86, .66), 150, 62, 1), ((3.4, 5.4, -41.6), (.6, 1.4, -46.75), (.62, .74, 1), 80, 62, 0), ((-9, 5.6, -43.6), (-9, 2, -47.75), (1, .86, .62), 110, 66, 0), ((9.2, 5.6, -43.4), (9.2, 2.6, -47.8), (1, .9, .72), 120, 78, 0), ((-11.4, 5.4, -41.5), (-15.1, 1.5, -41.5), (1, .8, .45), 110, 62, 0), ((0, -16.6, 2.4), (0, -18, 8), (1, .8, .5), 60, 78, 0)): lamp(p, c, i, at=at, ang=ang, sh=bool(sd))
    def D(n, x, z, yaw, y=0): put('Props/Dressing', (x, y, z), yaw, only=n, sh=True)
    D('Confetti', 3.1, -45.9, 20); D('Boxes', 14.1, -46.9, 0); D('Boombox', 14.1, -46.9, -8, .94); D('Table', -13.9, -46.8, 4); D('Duffel', 6.1, -45.9, -24); D('Vent', -15.82, -35.6, 90); D('Palm', -15.1, -32.9, 0); D('Palm', 15.1, -32.9, 120); D('Palm', -15.2, -44.4, 60)
    for z in (-43.1, -39.9): D('Post', -14.6, z, 0); D('Post', -13, z, 0); D('Rope', -14.6, z, 0)
    put('Props/Express', (15.75, 1.45, -34.6), -90)
    for l in range(1, 5): put('Props/Express', (5, -4*(l+1)+1.45, -LH[l]+.16), 0)
    def S(n, p, yaw): put('Props/Signs', p, yaw, only=n)
    S('Sign_Plan', (9.2, 4.26, -47.6), 0); S('Sign_Finds', (-9, 3.42, -47.56), 0); S('Sign_Teller', (-15.1+.495, 1.92, -41.5), 90); S('Sign_Magpies', (15.8-.06, 3.55, -40.5), -90); S('Sign_Trust', (0, 10.4, H-.32), 180)
    for l in range(1, 4): S(f'Sign_L{l}', (0, -4*(l+1)+2.3, LH[l]-.3), 180)
    S('Sign_L4', (LH[4]-.3, -20+2.4, 0), -90); S('Sign_L0', (0, -2, H-.3), 180)
def stages():
    """The mugshot and jail sets from SceneBuilder.Finale, 200 m up."""
    for n in ('MugWall',): put('Props/EndSet', (0, 200, 0), 0, only=n, sh=True)
    put('Props/PlayerSign', (-.62, 200, .1), 0, sh=True); put('Props/NickelSign', (.62, 200, .1), 0, sh=True); put('Props/EndSet', (-.62, 200.52, .6), 0, only='PlacardA'); put('Props/EndSet', (.62, 200.52, .6), 0, only='PlacardB')
    lamp((-1.6, 203.2, 3.6), (1, .95, .88), 85, at=(0, 201, 0), ang=70, sh=True); lamp((2.4, 202, 3), (.8, .88, 1), 12)
    for n in ('Cell', 'CellWindow', 'Bars'): put('Props/EndSet', (0, 240, 0), 0, only=n, sh=n != 'CellWindow')
    put('Props/Nickel', (.5, 240, -.1), -8, sh=True); put('Props/PlayerStand', (-.5, 240, -.1), 8, sh=True); lamp((0, 242.3, -1.9), (.5, .7, 1), 22); lamp((.4, 242.9, 3.4), (1, .78, .5), 120, at=(.1, 241.4, .4), ang=74, sh=True)
def extras():
    import importlib
    for n, p, yaw in importlib.import_module('extras').SPOTS: put('Props/Extra_'+n, p, yaw, sh=p[1] < 6)

VIEWS = {'coltop': ((6.4, 5.0, -34.6), (8, 6.2, -32.6), 60), 'edge': ((2, 9.5, 24), (4, 12.9, 31), 60), 'edge2': ((30, 11.8, 20), (30, 12.9, 31.5), 80), 'x_desk': ((10.4, 1.7, -35.6), (13.4, 1, -37.4), 55), 'x_dep': ((-12.6, 1.7, -37.2), (-16, 1.6, -38.1), 62), 'x_trol': ((-4.5, 1.6, -36), (-5.6, .6, -34), 48), 'x_found': ((10.9, 1.6, -35.6), (11.4, 1.45, -33.3), 50), 'x_found2': ((10.9, 1.75, -34.7), (11.4, 1.85, -33.3), 42), 'x_cam': ((13.6, 3.4, -44.6), (15.6, 4.5, -45.4), 48), 'x_chan': ((4, 6, -7), (0, 10.5, 0), 60), 'x_clock': ((2, 7, -20), (0, 10.6, -32), 42), 'x_col': ((4.6, 1.7, -36), (8.6, 3.2, -32.4), 75), 'd_table': ((-13, 1.7, -45.2), (-13.9, .8, -46.8), 55), 'd_box': ((12.9, 1.5, -44.9), (14.5, .6, -46.9), 50), 'd_duf': ((5.3, 1.3, -44.6), (6.1, .25, -45.9), 48), 'd_palm': ((-13.4, 1.6, -35.4), (-15.5, 1.5, -33.5), 62), 'd_rope': ((-11.6, 1.7, -42.2), (-14.8, .9, -40.8), 60), 'd_conf': ((1.9, 1.5, -43.9), (3.1, .3, -45.9), 50), 'd_vent': ((-12.5, 1.7, -35.4), (-16, 2.6, -35.6), 66), 'd_boom': ((13.6, 1.5, -45.9), (14.1, 1.15, -46.9), 48), 'mug': ((0, 200.98, 3.7), (0, 200.8, 0), 33), 'cell': ((0, 241.25, 4.3), (0, 240.86, 0), 44), 'trust': ((3, 5, 12), (0, 10.2, 32), 40), 'signs': ((-3, -13, -14), (0, -11, 14), 60), 'ex': ((14.4, 1.7, -33.9), (15.9, 1.5, -34.6), 45), 'mag': ((6, 2, -40), (15.8, 3.2, -40.5), 50),  # Unity position, look-at, vertical fov
    'lobby': ((0, 1.7, -42), (0, 3.4, 0), 72), 'menu': ((-3, 2.2, -41), (1, 3.2, 0), 62), 'hall': ((2, 3.4, -24), (-4, 5.4, 20), 72), 'wall': ((8, 4.2, 8), (30, 6.5, 22), 72), 'bay': ((4, 5, 18), (4, 6.5, 32), 62), 'back': ((6, 4.5, 14), (-1, 5.5, -32), 72), 'up': ((0, 4, -10), (0, 13, 14), 72),
    'gus': ((-1.5, 1.7, -39), (0, 2.2, -47), 72), 'left': ((2, 1.7, -42), (-16, 2.2, -42), 72), 'right': ((0, 1.7, -41), (16, 2.0, -42), 72), 'lup': ((0, 1.7, -35), (0, 5, -44), 80),
    'l0': ((10, -2.3, 12), (4, -1.5, 32), 72), 'l1': ((12, -6.3, 8), (2, -5.8, 26), 72), 'l2': ((8, -10.3, 4), (1, -9.8, 20), 72), 'l3': ((6, -14.3, 0), (0, -13.8, 14), 72), 'l4': ((-3.5, -18.2, -4), (4, -17.6, 8), 78), 'pit': ((-14, 2, -30), (4, -12, 8), 76), 'pit2': ((20, -2, -22), (-4, -13, 6), 76), 'stair': ((-5, .6, -27), (-12, -2.2, -31), 66), 'stairup': ((-6.4, -2.3, -30.6), (-15, .2, -31), 72), 'top': ((24, 9.5, 26), (31, 11.2, 32), 50), 'mid': ((26, 7.6, 22), (32, 8.0, 25), 60), 'low': ((26, 2, 22), (32, 1.6, 25), 60), 'newel': ((-7.4, -2.2, -28.2), (-7.95, -2.8, -29.5), 50), 'pier': ((-13, 2.4, -36), (-18, 5, -31), 70), 'fl': ((3, 1.7, -38), (0, 0, -41.5), 60)}
if __name__ == '__main__':
    vw = os.environ.get('VIEWS', 'lobby').split(','); reset()
    if set(vw) & {'mug', 'cell'}: stages()
    else: build(); props()
    if EXTRA: extras()
    if DUG < 5 and not set(vw) & {'mug', 'cell'}: money(DUG)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'METAL'
    cy = sc.cycles; cy.device = 'GPU'; cy.samples = SPP; cy.use_denoising = True; cy.max_bounces = 3; cy.diffuse_bounces = 0; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 4; cy.use_light_tree = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.01, .007, .01, 1)
    sc.view_settings.view_transform = 'ACES 1.3'; sc.view_settings.exposure = float(os.environ.get('EV', .5)); sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True; sc.render.resolution_x = W; sc.render.resolution_y = W*9//16
    for v in os.environ.get('VIEWS', 'lobby').split(','):
        p, at, fov = VIEWS[v]; c = bpy.data.cameras.new(v); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_start = .05; c.clip_end = 300; o = bpy.data.objects.new(v, c); sc.collection.objects.link(o); o.location = (-p[0], -p[2], p[1]); o.rotation_euler = (Vector((-at[0], -at[2], at[1]))-o.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
        sc.render.filepath = f'{OUT}/hall_{v}{os.environ.get("TAG", "")}.png'; bpy.ops.render.render(write_still=True); print('VIEW', v)
