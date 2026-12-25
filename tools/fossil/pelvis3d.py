# shaded 3D views of the pelvis from CT masks + CT slices
import numpy as np,cv2
from scipy import ndimage as N
z=np.load('v_s0971.npz'); hr,hl,sa,a=z['hr'],z['hl'],z['sa'],z['a']
al=hr|hl|sa; q=np.argwhere(al); lo=q.min(0)-4; hi=q.max(0)+5; sl=tuple(slice(max(0,x),y) for x,y in zip(lo,hi)); print('crop',lo,hi)
F=2.6
def up(m): return N.zoom(N.gaussian_filter(m[sl].astype('f4'),.75),F,order=1)
H,S=up(hr),up(sa); HL=up(hl)
def rot(v,ax,deg): return N.rotate(v,deg,axes=ax,reshape=True,order=1)
def view(parts,rots,flipx,name):
    # each part: volume; look along +y from the front after rotation. axes x,y,z
    vs=[]
    for p in parts:
        for ax,d in rots: p=rot(p,ax,d)
        vs.append(p)
    T=np.max(vs,0); b=T>.45
    n=b.shape[1]; d=np.where(b.any(1),np.argmax(b[:,::-1],1),n).astype('f4')   # depth from the front (+y)
    lab=np.zeros(d.shape,'u1'); X,Z=np.nonzero(b.any(1)); Y=(n-1-d[X,Z]).astype(int)
    lab[X,Z]=1+np.argmax([v[X,Y,Z] for v in vs],0)
    m=b.any(1); g=cv2.GaussianBlur(np.where(m,d,0),(0,0),1.6)/np.maximum(cv2.GaussianBlur(m.astype('f4'),(0,0),1.6),1e-3)
    gx,gz=np.gradient(g); nz=1/np.sqrt(gx**2+gz**2+1); li=np.clip((nz*.72-gx*nz*.25+gz*nz*.45),0,1)
    dmin=np.percentile(d[m],2); cue=np.clip(1-(d-dmin)/(n*1.1),.45,1); ao=np.clip(1-(g-cv2.GaussianBlur(g,(0,0),9))*.03,.55,1.15)
    im=np.where(m,np.clip((.16+.95*li)*cue*ao,0,1),0)
    f=lambda i:(i.T[::-1][:,::-1] if flipx else i.T[::-1])
    im=(f(im)*245).astype('u1'); lb=f(lab); cv2.imwrite(f'r_{name}.png',im); cv2.imwrite(f'l_{name}.png',lb*60); print(name,im.shape); return im
import sys
from concurrent.futures import ThreadPoolExecutor
J=[([H,HL,S],[((1,2),-12)],True,'front'),([H],[((0,1),-90)],True,'latA'),([H],[((0,1),90)],True,'latB'),([H],[((0,1),-55)],True,'obl'),([H,HL,S],[((0,1),180)],True,'back')]
with ThreadPoolExecutor(3) as p: o=list(p.map(lambda j:view(*j),J))
h=max(i.shape[0] for i in o); cv2.imwrite('r3.png',np.hstack([cv2.copyMakeBorder(i,0,h-i.shape[0],0,10,0) for i in o]))
# CT slices, bone window; z step list
b=lambda s:np.clip((s+200)/1100*255,0,255).astype('u1'); o=[]
Q=np.argwhere(hr); z0,z1=Q[:,2].min(),Q[:,2].max(); print('hip z',z0,z1)
for k in (8,16,26,34,42,52,66,100,120): 
    s=b(a[:,:,z0+k])[::-1,::-1].T; s=cv2.cvtColor(s,8); c,_=cv2.findContours((hr[:,:,z0+k])[::-1,::-1].T.astype('u1'),0,1); cv2.drawContours(s,c,-1,(0,200,255),1); cv2.putText(s,str(k),(5,20),0,.6,(0,255,0),1); o.append(s[40:250])
cv2.imwrite('ax.png',np.vstack([np.hstack(o[i:i+3]) for i in(0,3,6)]))
