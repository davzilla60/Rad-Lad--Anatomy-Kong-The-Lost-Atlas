import sys; sys.path.insert(0,'.')
from view import *
import bmesh, json
A=sys.argv[sys.argv.index('--')+1:]; keys=A[0].split(','); TEST='--test' in A
CR=r'^(Occipital bone|Sphenoid bone|Temporal bone|Frontal bone|Ethmoid bone|Parietal bone)'
# key: model, bones, nerves, [ring centre mm, normal, radius mm], look-at offset, camera direction, up, width m, cut z mm, sway deg
Q=json.load(open('q.json'))
def cut(k,z):
    for o in k:
        bm=bmesh.new(); bm.from_mesh(o.data); inv=o.matrix_world.inverted(); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=inv@Vector((0,0,z)),plane_no=(o.matrix_world.to_3x3().transposed()@Vector((0,0,1))),clear_outer=True); bm.to_mesh(o.data); bm.free()
def clip(k,zz):
    for o in k:
        for z,s in ((zz[0],-1),(zz[1],1)):
            bm=bmesh.new(); bm.from_mesh(o.data); inv=o.matrix_world.inverted(); g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=inv@Vector((0,0,z/1000)),plane_no=(o.matrix_world.to_3x3().transposed()@Vector((0,0,s))),clear_outer=True); bmesh.ops.holes_fill(bm,edges=[e for e in g['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]); bm.to_mesh(o.data); bm.free()
def emit(c,s=1):
    m=bpy.data.materials.new('e'); m.use_nodes=True; nt=m.node_tree; e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
def hold():
    m=bpy.data.materials.new('h'); m.use_nodes=True; nt=m.node_tree; e=nt.nodes.new('ShaderNodeHoldout'); nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
for key in keys:
    q=Q[key]; k=load(q['m'],'('+q['b']+')|('+q['n']+')'); ner=[o for o in k if re.search(q['n'],o.name)]; bon=[o for o in k if o not in ner]
    if q.get('cut'): cut(bon,q['cut']/1000)
    if q.get('nz'): clip(ner,q['nz'])
    bm=mat((.66,.57,.43),.75); nm=mat((1.0,.62,.05),.5); art=mat((.8,.08,.06),.5); [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',.45) or setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'],'default_value',c) for m,c in ((nm,(1,.6,.05,1)),(art,(.8,.06,.05,1)))]; hm=hold()
    for o in k: o.data.materials.clear(); o.data.materials.append(bm if o in bon else art if 'arter' in o.name else nm); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
    c=Vector(q['ring'][0])/1000; n=Vector(q['ring'][1]).normalized(); r=q['ring'][2]/1000
    bpy.ops.mesh.primitive_torus_add(location=c,rotation=n.to_track_quat('Z','Y').to_euler(),major_radius=r,minor_radius=max(.0005,r*.13),major_segments=48,minor_segments=10); ring=bpy.context.object; ring.data.materials.append(emit((.0,1.0,.75),1.2))
    mid=c+Vector(q.get('off',(0,0,0)))/1000; S=360 if TEST else 460; cam=stage(q['w']/1000,(S,S),mid,q['d'],q['up']); sc=bpy.context.scene
    d0=Vector(q['d']).normalized(); up=Vector(q['up']); rr=up.cross(d0).normalized(); u=d0.cross(rr)
    rig=bpy.data.objects.new('rig',None); sc.collection.objects.link(rig); rig.location=mid; bpy.context.view_layer.update()
    for o in [cam]+[o for o in bpy.data.objects if o.type=='LIGHT']: mw=o.matrix_world.copy(); o.parent=rig; o.matrix_parent_inverse=rig.matrix_world.inverted(); o.matrix_world=mw
    N=15; fr=[7] if TEST else range(N); import os; os.makedirs('turn/'+key,exist_ok=True); sc.eevee.taa_render_samples=8 if TEST else 24
    for ps in 'brn':
        for o in bon: o.data.materials[0]=bm if ps=='b' else hm; o.hide_render=ps=='r'
        for o in ner: o.hide_render=ps!='n'
        ring.hide_render=ps!='r'
        for f in fr:
            a=math.radians(q.get('sway',34))*math.sin((f-7)/7*math.pi/2); rig.rotation_mode='AXIS_ANGLE'; rig.rotation_axis_angle=(a,u.x,u.y,u.z); sc.render.filepath=f'{os.getcwd()}/turn/{key}/{ps}{f:02d}.png'; bpy.ops.render.render(write_still=True)
    print('DONE',key,flush=True)
