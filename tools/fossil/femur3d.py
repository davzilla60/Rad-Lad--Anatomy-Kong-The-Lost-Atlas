# shaded views of the right femur (HFValid Pat001, CC BY 4.0) from a CT threshold mask. Volume axes z (up), y (to the back), x (to the patient's left)
import numpy as np,cv2,sys,os
from scipy import ndimage as N
W='./'
v=np.load(W+'vol.npy'); s=np.load(W+'seg.npy'); print(v.shape,s.sum(),[ (q.min(),q.max()) for q in np.nonzero(s)])
px=.703; 
if not os.path.exists('fem.npy'):
    l,n=N.label(s); c=np.bincount(l.ravel()); c[0]=0; m=l==c.argmax(); print('parts',n,np.sort(c)[-4:])
    m=np.stack([N.binary_fill_holes(k) for k in m]); q=np.argwhere(m); a,b=q.min(0),q.max(0)+1; print(a,b)
    m=np.pad(m[a[0]:b[0],a[1]:b[1],a[2]:b[2]],5); I=np.stack([N.distance_transform_edt(k)-N.distance_transform_edt(~k) if k.any() else np.full(k.shape,-99.) for k in m])*px
    for z in range(len(m)):                                        # round off the two ends, where the slices stop
        if not m[z].any(): n=[q for q in (z-1,z+1) if 0<=q<len(m) and m[q].any()]; I[z]=np.maximum(I[n[0]]-7,-20) if n else -20
    f=N.zoom(np.clip(I,-20,20).astype('f4'),(2/.7,px/.7,px/.7),order=1); f=N.gaussian_filter(f,(2.0,1.1,1.1)); np.save('fem.npy',f*.25+.45)
f=np.load('fem.npy'); print(f.shape)
def view(f,yaw,pitch,name,F=1.6):
    g=N.rotate(f,yaw,axes=(1,2),reshape=True,order=1) if yaw else f
    if pitch: g=N.rotate(g,pitch,axes=(0,1),reshape=True,order=1)
    b=g>.45; m=b.any(1); d=np.where(m,b.argmax(1),0).astype('f4'); Y,X=np.nonzero(m); k=d[Y,X].astype(int); p=np.maximum(k-1,0); u,w=g[Y,p,X],g[Y,k,X]; d[Y,X]=k-np.clip((w-.45)/np.maximum(w-u,1e-3),0,1)   # sub-voxel depth
    m8=cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(m.astype('f4'),(0,0),.9),None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC),(0,0),1.6); q=cv2.GaussianBlur(np.where(m,d,0),(0,0),1.7)/np.maximum(cv2.GaussianBlur(m.astype('f4'),(0,0),1.7),1e-3); q=cv2.resize(q,None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC)*F; q=cv2.GaussianBlur(q,(0,0),1.8); M=m8>.5
    gz,gx=np.gradient(q); nz=1/np.sqrt(gx**2+gz**2+1); li=np.clip(nz*.62-gx*nz*.3+gz*nz*.5,0,1); ao=np.clip(1-(q-cv2.GaussianBlur(q,(0,0),14))*.012,.6,1.08); lo=np.percentile(q[M],3); cue=np.clip(1-(q-lo)/(q[M].max()-lo+1)*.55,.4,1)
    im=np.where(M,np.clip((.13+.9*li)*ao*cue,0,1),0)[::-1]; im=(im*245).astype('u1'); cv2.imwrite(f'v_{name}.png',im); np.save(f'm_{name}.npy',M[::-1]); print(name,im.shape); return im
if __name__=='__main__':
    o=[view(f,0,0,'front'),view(f,180,0,'back'),view(f,90,0,'s1'),view(f,-90,0,'s2')]
    h=max(i.shape[0] for i in o); cv2.imwrite('all.png',np.hstack([cv2.copyMakeBorder(i,0,h-i.shape[0],0,24,0) for i in o]))
