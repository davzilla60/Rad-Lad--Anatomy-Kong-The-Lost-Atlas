from ct import *
from scipy.ndimage import map_coordinates
import json
O={}
def sv(n,a): cv2.imwrite(f'x_{n}.png',a); print(n,a.shape)
v,z=vol('lumbar-ct-verse071'); a=img(v,z,'ax',202,-250,900,1400); print(a.shape); cy,cx=int(1400*.58),a.shape[1]//2
sv('vertebral',cv2.resize(a[520:1000,cx-340:cx+300],(800,600),interpolation=cv2.INTER_CUBIC))
v,z=vol('sij-ct-ts-s0426'); n=v.shape; c=np.array([n[0]/2,34,n[2]*.5]); t=np.radians(35); u=np.linspace(-52,52,832); w=np.linspace(-28,36,512); U,W=np.meshgrid(u,w)
s=map_coordinates(v,[c[0]-U,c[1]+np.sin(t)*W,c[2]-np.cos(t)*W],order=3,cval=-1000)[::-1]; sv('sacral',(np.clip((s+150)/950,0,1)*255).astype(np.uint8))
v,z=vol('lumbar-mri-ts-s0100'); a=img(v,z,'sag',3,0,950,1350); sv('interv',a[540:1150,400:400+640])
v,z=vol('head-ct-ts-s0103'); a=img(v,z,'sag',v.shape[0]//2,-300,1400,900); sv('magnum',a[300:900,60:860])
v,z=vol('ptb-ct-openear-zeta'); a=img(v,z,'ax',52,-600,2400,600); sv('carotid',a); a=img(v,z,'ax',182,-600,2400,600); sv('iam',a)
