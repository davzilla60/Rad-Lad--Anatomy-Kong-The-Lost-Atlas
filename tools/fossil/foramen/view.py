import bpy,sys,math,re,os
from mathutils import Vector,Matrix
R='../Rad-Lad-Anatomy-Viewer/assets/models/regions/'
BONE=r'^(Occipital bone|Sphenoid bone|Temporal bone|Parietal bone|Frontal bone|Maxilla|Palatine bone|Vomer|Zygomatic bone|Ethmoid bone|Nasal bone|Lacrimal bone|Inferior nasal concha)'
def load(f,pat,rot=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R+f+'.glb'); keep=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w
        if re.search(pat,o.name): keep.append(o)
        else: bpy.data.objects.remove(o)
    return keep
def mat(col,rough=.7):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m
def stage(size,res,mid,d,up,ao=True):
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='Standard'
    w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.35
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.type='ORTHO'; cam.data.ortho_scale=size; cam.data.clip_end=50; sc.collection.objects.link(cam); sc.camera=cam
    d=Vector(d).normalized(); u=Vector(up); r=u.cross(d).normalized(); u=d.cross(r); cam.matrix_world=Matrix(((r.x,u.x,d.x,mid[0]+d.x*3),(r.y,u.y,d.y,mid[1]+d.y*3),(r.z,u.z,d.z,mid[2]+d.z*3),(0,0,0,1)))
    for v,e in (((-.6,.7,.75),3.2),((.8,-.2,.6),.9)):
        l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=e; l.data.angle=.15; sc.collection.objects.link(l); dd=(r*v[0]+u*v[1]+d*v[2]).normalized(); l.rotation_euler=dd.to_track_quat('Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=res; sc.eevee.taa_render_samples=16
    try: sc.eevee.use_raytracing=True
    except Exception: pass
    return cam
def bounds(k):
    P=[o.matrix_world@Vector(c) for o in k for c in o.bound_box]; return [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min,max)]
