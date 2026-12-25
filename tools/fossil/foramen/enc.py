# where along a nerve is it most enclosed by bone? gives the centre, direction and size of the opening
import sys; sys.path.insert(0,'.')
from view import *
import numpy as np, json
from mathutils.bvhtree import BVHTree
import bmesh
SK=BONE+r'|^Mandible'
J=sys.argv[-1]
def tree(obs):
    V=[];F=[]
    for o in obs:
        n=len(V); V+= [o.matrix_world@v.co for v in o.data.vertices]; F+=[[i+n for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
def run(f,bonepat,items):
    k=load(f,'.'); bones=[o for o in k if re.search(bonepat,o.name) and not re.search('nerve|artery',o.name)]; T=tree(bones); out={}
    rng=np.random.default_rng(1)
    for key,nm,side,box in items:
        ob=[o for o in k if re.match(nm+r'(\.r|\.l)?$',o.name) and (not side or o.name.endswith(side))]
        if not ob: print('MISSING',nm); continue
        P=np.array([ob[0].matrix_world@v.co for v in ob[0].data.vertices]); pick=P[rng.permutation(len(P))[:500]]; res=[]
        for p in pick:
            if box and not all(a<=x<=b for x,(a,b) in zip(p,box)): continue
            near=P[np.linalg.norm(P-p,axis=1)<.004]; c=near.mean(0); q=near-c; w,v=np.linalg.eigh(q.T@q); t=v[:,2]; a=v[:,0]; b=v[:,1]; d=[]
            for h in range(16):
                u=a*np.cos(h*np.pi/8)+b*np.sin(h*np.pi/8); hit=T.ray_cast(Vector(c),Vector(u),.014); d.append(hit[3] if hit[0] else .02)
            d=np.array(d); res.append((np.sum(d<.013),-np.median(d),c,t,float(np.median(d))))
        res.sort(key=lambda r:(-r[0],-r[1])); top=res[:14]; r=top[0]; print(key,ob[0].name,'hits',r[0],'c',np.round(r[2]*1000,1),'t',np.round(r[3],2),'r mm',round(r[4]*1000,1),'| next',[np.round(q[2]*1000,0).astype(int).tolist()+[int(q[0])] for q in top[1:6]]); out[key]=[r[2].tolist(),r[3].tolist(),r[4]]
    return out
if J=='skull': o=run('cranial-nerves',SK,[('hypoglossal','Hypoglossal nerve \\(XII\\)','.r',None),('vagus','Vagus nerve \\(X\\)','.r',None),('glosso','Glossopharyngeal nerve \\(IX\\)','.r',None),('acc','Accessory nerve \\(XI\\)','.r',None),('v3a','Anterior division of mandibular nerve','.r',None),('v3p','Posterior division of mandibular nerve','.r',None),('v2','Maxillary nerve','.r',None),('optic','Optic nerve \\(II\\)','.r',None),('iii','Oculomotor nerve \\(III\\)','.r',None),('vi','Abducens nerve \\(VI\\)','.r',None),('v1','Ophthalmic nerve','.r',None),('mental','Mental nerve','.r',None),('viii','Vestibulocochlear nerve \\(VIII\\)','.r',None),('ica','Internal carotid artery','.r',None)])
else: o=run('cervical-spine',r'^(Vertebra C\d|Atlas|Axis)',[('va','Vertebral artery','.r',None)])
json.dump(o,open('enc_'+J+'.json','w'))
