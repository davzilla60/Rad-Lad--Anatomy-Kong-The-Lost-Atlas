import sys; sys.path.insert(0,'.')
from view import *
import json
src=open('turn.py').read(); exec(src[src.index('import bmesh'):src.index('def emit')].replace("A=sys.argv[sys.argv.index('--')+1:]; keys=A[0].split(','); TEST='--test' in A",""))
w=sys.argv[-1]; CR='^(Occipital bone|Sphenoid bone|Temporal bone|Frontal bone|Ethmoid bone|Parietal bone)'; SK=BONE
H={'magnum':(0,30,1553),'jugular':(-29,12,1565),'carotid':(-30,6,1567),'ovale':(-23.2,-15,1575),'spinosum':(-29,-9.5,1574),'condylar':(-23.5,33,1556),'hypoglossal':(-12.5,17,1563.5),'rotundum':(-16,-24.5,1591.5),'optic':(-10,-24,1604),'sof':(-18,-31,1600),'iof':(-24,-40,1585),'infraorbital':(-26.8,-73,1565.5),'iam':(-20,6,1582),'lacerum':(-11,-9,1573)}
W={'out':dict(b=SK,d=(0,.0,-1),up=(0,-1,0),mid=(0,18,1560),px=5),'in':dict(b=CR,d=(0,.62,.78),up=(0,-.6,1),mid=(0,7,1580),px=4.1,cut=1616),'orb':dict(b=SK,d=(-.3,-1,.02),up=(0,0,1),mid=(-26,-50,1588),px=7.5)}[w]
SK2=1
k=load('cranial-nerves',W['b']); k=[o for o in k if 'nerve' not in o.name] 
for o in [o for o in bpy.data.objects if o.type=='MESH' and 'nerve' in o.name]: bpy.data.objects.remove(o)
if W.get('cut'): cut(k,W['cut']/1000)
m=mat((.66,.6,.52),.8)
for o in k: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
mid=Vector(W['mid'])/1000; cam=stage(544/W['px']/1000,(1088,768),mid,W['d'],W['up']); sc=bpy.context.scene; sc.eevee.taa_render_samples=64
for a in ('fast_gi_distance',): pass
bpy.context.view_layer.update(); inv=cam.matrix_world.inverted(); out={}
for n,p in H.items():
    for s in (1,-1):
        v=inv@(Vector((p[0]*s,p[1],p[2]))/1000); out[n+('' if s>0 else '.l')]=[round(272+v.x*1000*W['px']),round(192-v.y*1000*W['px'])]
json.dump(out,open(f'wall_{w}.json','w')); sc.render.filepath=__import__('os').getcwd()+f'/wall_{w}.png'; bpy.ops.render.render(write_still=True)
