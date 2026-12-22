import sys
A=sys.argv[1]; sys.argv[1]='x'
src=open('vol.py').read().rsplit("{'a'",1)[0]; exec(src)
def slab(a,o,u,v,W,H,st,n,off,order=1):
    n=np.asarray(n); return np.max([plane(a,np.asarray(o)+n*k,u,v,W,H,st,order) for k in off],0)
if A=='a':
    a=L('s0790','ct'); m=L('s0790','segmentations/vertebrae_C1')>0; m2=(L('s0790','segmentations/vertebrae_C2')>0)
    p=np.argwhere(m).astype(float); c=p.mean(0); e,V=np.linalg.eigh(np.cov((p-c).T)); n=V[:,0]; n*=np.sign(n[2]); print('C1',m.sum(),n)
    u=np.array([-1.,0,0]); u-=n*(u@n); u/=np.linalg.norm(u); v=-np.cross(n,u); v=v if v[1]<0 else -v
    c=c-v*2; off=[-2,-1,0,1,2]
    save('atlas',w(slab(a,c,u,v,640,600,.11,n,off),-250,1300),slab(m.astype('f4'),c,u,v,640,600,.11,n,off))
if A=='m':
    a=L('s0790','ct'); c1=np.argwhere(L('s0790','segmentations/vertebrae_C3')>0).mean(0); o=[c1[0],c1[1]+27,c1[2]+1]; im=w(plane(a,o,[-1,0,0],[0,-1,0],640,700,.145),-250,1400); cv2.imwrite('cut_mandible.png',im)
    sk=L('s0790','segmentations/skull')>0; q=np.argwhere(sk); x=q[:,0].mean(); o=[c1[0],q[:,1].mean(),(q[:,2].min()+q[:,2].max())/2+8]; im=w(plane(a,o,[0,-1,0],[0,0,-1],760,760,.215),-250,1300); cv2.imwrite('cut_occipital.png',im)
if A=='s':
    a=L('s0329','ct'); s=(L('s0329','segmentations/sacrum')>0)|(L('s0329','segmentations/vertebrae_S1')>0); q=np.argwhere(s); z=int(q[:,2].max()-28); c=q[q[:,2]==z].mean(0); o=[c[0],c[1]+30,z]; 
    save('sacrum',w(plane(a,o,[-1,0,0],[0,-1,0],780,500,.235),-250,900),plane(s.astype('f4'),o,[-1,0,0],[0,-1,0],780,500,.235,1))
if A=='l':
    import SimpleITK as S
    B='D:/Prometheus/MRI/L-spine/Patient 6/MRI L-spine patient 6/'; o=[]
    for k in ('100','104','105','106','107','101'):
        i=S.ReadImage(B+'images/'+k+'_t1.mha'); i=S.DICOMOrient(i,'PIR'); a=S.GetArrayFromImage(i).astype('f4'); sp=i.GetSpacing(); x=a.shape[0]//2; s=a[x]; s=np.clip(s/np.percentile(s,99.5)*255,0,255).astype('u1'); s=s[:,:]; s=cv2.resize(s,(int(s.shape[1]*sp[0]*1.8),int(s.shape[0]*sp[1]*1.8)))[:560,:560]; s=np.pad(s,((0,560-s.shape[0]),(0,560-s.shape[1]))); cv2.putText(s,k,(5,20),0,.7,255,2); o.append(s)
    cv2.imwrite('ls6.png',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]))
