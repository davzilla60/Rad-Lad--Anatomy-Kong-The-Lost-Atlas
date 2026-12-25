import nibabel as nib,numpy as np,cv2,sys,os,glob
V='../Rad-Lad-Anatomy-Viewer/local/imaging/'
def vol(c):
    f=glob.glob(V+c+'/ct.nii.gz')+glob.glob(V+c+'/mri.nii.gz'); n=nib.as_closest_canonical(nib.load(f[0])); return np.asarray(n.dataobj).astype(np.float32),n.header.get_zooms()[:3]
def img(v,z,pl,k,lo,hi,h=300):
    if pl=='ax': s=v[::-1,::-1,k].T; a=(z[0],z[1])
    elif pl=='cor': s=v[::-1,k,::-1].T; a=(z[0],z[2])
    else: s=v[k,::-1,::-1].T; a=(z[1],z[2])
    s=np.clip((s-lo)/(hi-lo),0,1)*255; return cv2.resize(s.astype(np.uint8),(round(h*s.shape[1]*a[0]/(s.shape[0]*a[1])),h),interpolation=cv2.INTER_CUBIC)
def sheet(c,pl,ks,lo,hi,out,h=300,cols=5):
    v,z=vol(c); n=v.shape[{'ax':2,'cor':1,'sag':0}[pl]]; ims=[]
    for k in ks:
        k=int(k*n) if k<1 else k; i=img(v,z,pl,k,lo,hi,h); cv2.putText(i,f'{pl}{k}',(5,16),0,.5,255,1); ims.append(i)
    while len(ims)%cols: ims.append(ims[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)])); print(c,v.shape,z,out)
