# backdrop relief of the giant's pelvis: smooth shaded views of the CT masks (TotalSegmentator s0971), as small greyscale pictures the game colours in
import numpy as np,cv2
from scipy import ndimage as N
z=np.load('v_s0971.npz'); OUT='../../assets/sprites/'
def view(m,k,flip,name,H,sig):
    q=np.argwhere(m); m=m[tuple(slice(max(0,a-5),b+6) for a,b in zip(q.min(0),q.max(0)))]
    v=N.zoom(N.gaussian_filter(m.astype('f4'),sig),2.4,order=1)
    if k: v=np.rot90(v,k,(0,1))
    b=v>.42; n=b.shape[1]; hit=b.any(1); j=n-1-np.argmax(b[:,::-1],1)          # looking along -y
    X,Z=np.nonzero(hit); d=np.zeros(hit.shape,'f4'); Y=j[X,Z]; a0=v[X,Y,Z]; a1=v[X,np.minimum(Y+1,n-1),Z]; d[X,Z]=Y+(a0-.42)/np.maximum(a0-a1,1e-3)      # sub-voxel surface
    w=lambda s:cv2.GaussianBlur(np.where(hit,d,0).astype('f4'),(0,0),s)/np.maximum(cv2.GaussianBlur(hit.astype('f4'),(0,0),s),1e-3)
    g=w(1.8); gx,gz=np.gradient(g); s=-1 if flip else 1; q=1/np.sqrt(gx**2+gz**2+1)
    L=np.clip(.62*q+(gx*s*.42-gz*-.0+0)*q-(gz*-.55)*q*-1*-1,0,1.3)                          # light from the upper left
    ao=np.clip(1+(g-w(12))*.028,.45,1.2); im=np.where(hit,np.clip(.12+.78*L*ao,.06,1),0)
    im=im.T[::-1]; al=hit.T[::-1].astype('f4')
    if flip: im=im[:,::-1]; al=al[:,::-1]
    r=H/im.shape[0]; sz=(round(im.shape[1]*r),H); im=cv2.resize(im.astype('f4'),sz,interpolation=cv2.INTER_AREA); al=cv2.resize(al,sz,interpolation=cv2.INTER_AREA)
    im=np.where(al>.5,im/np.maximum(al,.3),0); o=np.dstack([(np.clip(im,0,1)*255).astype('u1')]*3+[((al>.5)*255).astype('u1')]); cv2.imwrite(OUT+name+'.png',o,[cv2.IMWRITE_PNG_COMPRESSION,9]); print(name,o.shape); return o
A=view(z['hr'],-1,True,'pvb_in',250,1.1); B=view(z['hr'],1,True,'pvb_out',250,1.1); C=view(z['sa'],0,True,'pvb_sac',170,1.0)
h=250; f=lambda o:cv2.copyMakeBorder(o[:,:,:3],0,h-o.shape[0],4,4,0); cv2.imwrite('back.png',cv2.resize(np.hstack([f(A),f(B),f(C)]),None,fx=2,fy=2,interpolation=0))
