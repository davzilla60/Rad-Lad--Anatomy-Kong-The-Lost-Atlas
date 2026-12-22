import nibabel as nib,numpy as np,cv2,sys,json,os
from scipy import ndimage as N
R='D:/Prometheus/Segmenters/Patient 1/Totalsegmentator_dataset_v201/'
def L(s,f): 
    n=nib.as_closest_canonical(nib.load(R+s+'/'+f+'.nii.gz')); return np.asarray(n.dataobj)
def w(a,lo,hi): return np.clip((a-lo)/(hi-lo)*255,0,255).astype('u1')
def plane(a,o,u,v,W,H,st,order=3):   # sample: o centre, u right, v down (voxels)
    jj,ii=np.meshgrid((np.arange(W)-W/2)*st,(np.arange(H)-H/2)*st)
    p=[o[k]+jj*u[k]+ii*v[k] for k in range(3)]
    return N.map_coordinates(a.astype(np.float32),p,order=order,mode='nearest')
def save(name,im,mask):
    cv2.imwrite(f'cut_{name}.png',im)
    if mask is not None: cv2.imwrite(f'mask_{name}.png',(mask>.5).astype('u1')*255)
def atlas():
    a=L('s0295','ct');m=L('s0295','segmentations/vertebrae_C1')>0; p=np.argwhere(m).astype(float); c=p.mean(0); e,V=np.linalg.eigh(np.cov((p-c).T)); n=V[:,0]; n*=np.sign(n[2]); print('C1',m.sum(),n)
    u=np.array([-1.,0,0]); u-=n*(u@n); u/=np.linalg.norm(u); v=-np.array([0,1.,0]); v-=n*(v@n)+u*(v@u); v/=np.linalg.norm(v)
    c=c+v*-6
    save('atlas',w(plane(a,c,u,v,640,640,.125),-250,1100),plane(m.astype('f4'),c,u,v,640,640,.125,1))
def pel():
    a=L('s0329','ct'); 
    m=L('s0329','segmentations/vertebrae_L5')>0; c=np.argwhere(m).mean(0); 
    x=int(round(c[0])); print('L5',c,a.shape)
    # sagittal, front to the left: patient's anterior = +y -> left
    o=[x,c[1]+12,c[2]+14]; u=[0,-1,0]; v=[0,0,-1]; save('l5',w(plane(a,o,u,v,560,720,.2),-250,900),plane(m.astype('f4'),o,u,v,560,720,.2,1))
    s=L('s0329','segmentations/sacrum')>0; q=np.argwhere(s); z=int(q[:,2].max()-26); c=q[q[:,2]==z].mean(0); o=[a.shape[0]/2 if 0 else c[0],c[1]+45,z]; u=[-1,0,0]; v=[0,-1,0]
    save('sacrum',w(plane(a,o,u,v,800,560,.29),-250,900),plane(s.astype('f4'),o,u,v,800,560,.29,1))
    f=L('s0329','segmentations/femur_right')>0; q=np.argwhere(f); print('femR',q.min(0),q.max(0)); c=q.mean(0); hd=q[q[:,2]>q[:,2].max()-12].mean(0); tr=q[q[:,0]<q[:,0].min()+6].mean(0); print(hd,tr); o=[(hd[0]+tr[0])/2+8,(hd[1]+tr[1])/2,q[:,2].max()-34]; u=np.array([hd[0]-tr[0],hd[1]-tr[1],0]);u=u/np.linalg.norm(u); 
    save('troch',w(plane(a,o,-u if u[0]<0 else u,[0,0,-1],640,640,.16),-250,900),plane(f.astype('f4'),o,u,[0,0,-1],640,640,.16,1))
def mand():
    a=L('s0790','ct'); m=L('s0790','segmentations/skull')>0; q=np.argwhere(m); c1=np.argwhere(L('s0790','segmentations/vertebrae_C3')>0).mean(0); print('skull',q.min(0),q.max(0),'C3',c1)
    ims=[]
    for dz in (0,6,12,18):
        o=[c1[0],c1[1]+22,c1[2]+dz]; ims.append(w(plane(a,o,[-1,0,0],[0,-1,0],560,640,.18,1),-250,1200))
    cv2.imwrite('mand4.png',np.hstack(ims))
{'a':atlas,'p':pel,'m':mand}[sys.argv[1]]()
