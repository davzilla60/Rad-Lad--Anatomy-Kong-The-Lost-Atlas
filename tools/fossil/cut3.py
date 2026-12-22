import nibabel as nib,numpy as np,cv2,sys
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as N
R='D:/Prometheus/Segmenters/Patient 1/Totalsegmentator_dataset_v201/'
def L(s,f): return np.asarray(nib.as_closest_canonical(nib.load(R+s+'/'+(f if f=='ct' else 'segmentations/'+f)+'.nii.gz')).dataobj)
def w(a,lo,hi): return np.clip((a-lo)/(hi-lo)*255,0,255).astype('u1')
def plane(a,o,u,v,W,H,st,order=3):
    jj,ii=np.meshgrid((np.arange(W)-W/2)*st,(np.arange(H)-H/2)*st)
    return N.map_coordinates(a.astype('f4'),[o[k]+jj*u[k]+ii*v[k] for k in range(3)],order=order,mode='nearest')
AX=([-1,0,0],[0,-1,0]); COR=([-1,0,0],[0,0,-1]); SAG=([0,-1,0],[0,0,-1])
def save(n,a,m,o,pl,W,H,st,lo,hi,slab=None):
    u,v=pl
    if slab is None: im=w(plane(a,o,u,v,W,H,st),lo,hi); mk=plane(m,o,u,v,W,H,st,1) if m is not None else None
    else:
        ax,r=slab; I=[];M=[]
        for d in range(-r,r+1):
            q=list(o); q[ax]+=d; I.append(plane(a,q,u,v,W,H,st,1)); M.append(plane(m,q,u,v,W,H,st,1))
        im=w(np.max(I,0),lo,hi); mk=np.max(M,0)
    cv2.imwrite(f'cut_{n}.png',im)
    if mk is not None: cv2.imwrite(f'mask_{n}.png',((mk>.5)*255).astype('u1'))
def c(m): return np.argwhere(m>0).mean(0)
def chest():
    s='s0145'; names=['ct','heart','aorta','trachea','esophagus','superior_vena_cava','rib_left_1','rib_right_12','costal_cartilages','sternum','lung_upper_lobe_right','lung_middle_lobe_right','lung_lower_lobe_right']
    with ThreadPoolExecutor(6) as p: V=dict(zip(names,p.map(lambda f:L(s,f),names)))
    a=V['ct']; h=np.argwhere(V['heart']>0); hc=h.mean(0); X=a.shape[0]/2; print(a.shape,'heart',h.min(0),h.max(0))
    save('heart',a,V['heart'],[X,hc[1]-18,h[:,2].min()+38],AX,760,600,.29,-160,400)
    ao=np.argwhere(V['aorta']>0); top=ao[:,2].max(); save('arch',a,V['aorta'],[X,hc[1]-18,top-7],AX,700,560,.27,-160,400)
    save('trachea',a,V['trachea'],[X,hc[1]-18,top+3],AX,700,560,.27,-400,400)
    save('oesoph',a,V['esophagus'],[X,hc[1]-30,h[:,2].min()+30],AX,560,480,.2,-160,360)
    save('svc',a,V['superior_vena_cava'],[X,hc[1]-18,h[:,2].max()-2],AX,700,560,.27,-160,450)
    st=c(V['sternum']); save('sternum',a,V['sternum'],[st[0],st[1]-22,st[2]-4],SAG,460,640,.21,-250,900)
    lung=sum((V[k]>0).astype('u1') for k in names[-3:]); lc=c(lung); save('lung',a,lung,[X,lc[1],lc[2]],COR,760,680,.29,-1050,300)
    r1=c(V['rib_left_1']); save('rib1',a,V['rib_left_1'],[X,r1[1],r1[2]-8],COR,760,560,.24,-50,900,(1,14))
    r12=c(V['rib_right_12']); print('r12',r12,(V['rib_right_12']>0).sum()); save('rib12',a,V['rib_right_12'],[X,r12[1],r12[2]+8],COR,700,640,.24,-50,800,(1,14))
    cc=np.argwhere(V['costal_cartilages']>0); y=np.percentile(cc[:,1],80); save('cartilage',a,V['costal_cartilages'],[X,y,cc[:,2].mean()+4],COR,760,640,.24,-100,420,(1,2))
def spine():
    s='s0145'; names=['ct','spinal_cord','vertebrae_L1','vertebrae_L2','vertebrae_L3','vertebrae_L4','vertebrae_T8']
    with ThreadPoolExecutor(6) as p: V=dict(zip(names,p.map(lambda f:L(s,f),names)))
    a=V['ct']; sc=V['spinal_cord']
    def ax(n,k,f,W=620,H=560,stp=.12,dy=-6):
        m=V[k]>0; q=np.argwhere(m); z=q[:,2].min()+f*(q[:,2].max()-q[:,2].min()); t=q[np.abs(q[:,2]-z)<1].mean(0); save(n,a,m,[t[0],t[1]+dy+6,z],AX,W,H,stp,-250,900)
    for f in (.35,.5,.62,.75): ax('ax%d'%(f*100),'vertebrae_L3',f)
    for f in (.55,.7,.85): ax('t%d'%(f*100),'vertebrae_T8',f)
    m=V['vertebrae_L3']>0; q=np.argwhere(m); sp=q[q[:,1]<np.percentile(q[:,1],5)]; x=sp[:,0].mean(); save('spinous',a,m,[x,q[:,1].mean()+2,q[:,2].mean()],SAG,560,640,.17,-250,900)
def neck():
    s='s0790'
    with ThreadPoolExecutor(4) as p: a,c2,c7,c1=p.map(lambda f:L(s,f),['ct','vertebrae_C2','vertebrae_C7','vertebrae_C1'])
    q=np.argwhere(c2>0); top=q[q[:,2]>q[:,2].max()-6].mean(0); save('axis',a,c2,[top[0],top[1]-1,q[:,2].mean()+4],COR,600,560,.13,-250,1300)
    q7=np.argwhere(c7>0); x=q7[q7[:,1]<np.percentile(q7[:,1],4)][:,0].mean(); save('c7',a,c7,[x,q7[:,1].mean()+8,q7[:,2].mean()+30],SAG,560,740,.16,-250,1100)
def mri():
    import SimpleITK as S
    i=S.DICOMOrient(S.ReadImage('D:/Prometheus/MRI/L-spine/Patient 6/MRI L-spine patient 6/images/100_t1.mha'),'PIR'); a=S.GetArrayFromImage(i).astype('f4'); sp=i.GetSpacing(); hi=np.percentile(a,99.6); print(a.shape,sp); m=a.shape[0]//2; o=[]
    for k in (m-5,m-4,m-3,m,m+3,m+4,m+5):
        q=cv2.resize(w(a[k],0,hi),None,fx=sp[0]*3,fy=sp[1]*3,interpolation=cv2.INTER_CUBIC); cv2.imwrite(f'mr{k-m:+d}.png',q); z=cv2.resize(q,None,fx=.5,fy=.5); cv2.putText(z,str(k-m),(5,20),0,.6,255,1); o.append(z)
    cv2.imwrite('mr.jpg',np.vstack([np.hstack(o[:4]),np.hstack(o[4:]+[np.zeros_like(o[0])])]))
{'c':chest,'s':spine,'n':neck,'m':mri}[sys.argv[1]]()
