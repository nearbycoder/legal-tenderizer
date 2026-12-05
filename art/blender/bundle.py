import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
L, W, T = .31, .135, .052
def bundle(name, nx, ny, bev, warp):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(L, W, T), verts=bm.verts)
    # subdivide along length for pinch under band
    if nx > 1:
        ex = [e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).x) > L*.9]
        bmesh.ops.subdivide_edges(bm, edges=ex, cuts=nx-1, use_grid_fill=True)
    if ny > 1:
        ey = [e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).y) > W*.9]
        bmesh.ops.subdivide_edges(bm, edges=ey, cuts=ny-1, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(me, name, 'Money')
    if bev: bevel(o, bev, 1, 50)
    me = o.data
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; u = c.x/L+.5; v = c.y/W+.5; t = c.z/T+.5
            if abs(n.z) > .5: uv.data[li].uv = (u if n.z > 0 else 1-u, 1-892/2048+v*892/2048)
            elif abs(n.y) > .5: uv.data[li].uv = (u, 1-1196/2048+.004+t*(296/2048-.008))
            else: uv.data[li].uv = (v*892/2048*.98+.003, 1-1500/2048+.004+t*(296/2048-.008))
    if warp:
        for v in me.vertices:
            x = v.co.x/(L/2); pinch = math.exp(-(x*2.6)**2)
            v.co.z *= 1.12-.26*pinch; v.co.y *= 1-.035*pinch; v.co.z += .006*x*x*math.copysign(1, 1)
    return smooth(o, 30)
reset()
a = bundle('Bundle_LOD0', 6, 2, .0035, True); b = bundle('Bundle_LOD1', 1, 1, 0, False)
export('Bundle', [a, b])
