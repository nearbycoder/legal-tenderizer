"""Renders bundles of cash for the website:  blender -b -P art/site/cash.py -- OUT_DIR REPO_DIR"""
import bpy, sys, math
out, root = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=root+'/game/Assets/Art/Models/Bundle.fbx')
objs=[o for o in bpy.data.objects if o.type=='MESH']
b=[o for o in objs if 'LOD0' in o.name][0]
for o in objs:
    if o is not b: bpy.data.objects.remove(o)
b.parent=None
import mathutils
b.matrix_world=mathutils.Matrix.Identity(4)
d=b.dimensions; print('DIM',d[:])
img=bpy.data.images.load(root+'/game/Assets/Art/Textures/BillAtlas.png'); img.colorspace_settings.name='Non-Color'
PAL=[((.02,.12,.015),(.42,.80,.16),(.95,.86,.68)),((.0,.14,.06),(.22,.72,.40),(.98,.75,.2)),((.0,.11,.13),(.28,.72,.60),(.95,.3,.16)),((.12,.04,.18),(.62,.45,.78),(.95,.84,.3)),((.25,.08,.0),(.98,.55,.1),(1,.93,.75))]
def mat(p):
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree; N=n.nodes; B=N['Principled BSDF']; B.inputs['Roughness'].default_value=.62
    t=N.new('ShaderNodeTexImage'); t.image=img
    s=N.new('ShaderNodeSeparateColor'); n.links.new(t.outputs[0],s.inputs[0])
    def mix(a,b,f):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'
        for i,v in ((6,a),(7,b)):
            if isinstance(v,tuple): x.inputs[i].default_value=(*v,1)
            else: n.links.new(v,x.inputs[i])
        n.links.new(f,x.inputs[0]); return x.outputs[2]
    paper=mix(p[0],p[1],s.outputs[0]); band=mix(tuple(c*.25 for c in p[2]),p[2],s.outputs[0])
    n.links.new(mix(paper,band,s.outputs[1]),B.inputs['Base Color']); return m
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=96; sc.render.film_transparent=True
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=560; sc.render.resolution_y=420
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.85,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
def light(p,e,s,c):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('l',l); o.location=p; sc.collection.objects.link(o)
    o.rotation_euler=(-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler()
light((-.5,-.5,1),7,.5,(1,.9,.75)); light((.8,.2,.5),5,.4,(.7,.8,1))
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; c=bpy.data.objects.new('c',cam); sc.collection.objects.link(c); sc.camera=c
cam.ortho_scale=.36; c.location=(0,-1,.85); c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler()
up=b.dimensions
b.rotation_mode='XYZ'
flat = 0 if d.z<d.y else math.pi/2
import os
for i,(p,yaw) in enumerate([(0,-14),(0,9),(0,28),(1,-12),(2,-12),(3,-12),(4,-12)]):
    b.data.materials.clear(); b.data.materials.append(mat(PAL[p]))
    b.rotation_euler=(flat,0,math.radians(yaw)) if flat==0 else (mathutils.Matrix.Rotation(math.radians(yaw),4,'Z')@mathutils.Matrix.Rotation(flat,4,'X')).to_euler()
    sc.render.filepath=f'{out}/cash{i}.png'; bpy.ops.render.render(write_still=True)
