import cv2,json,numpy as np,os
G='./'; os.makedirs(G+'assets/foramen',exist_ok=True)
from ct import vol,img
v,z=vol('head-ct-ts-s0103'); a=img(v,z,'sag',v.shape[0]//2,-300,1400,1300); cv2.imwrite('mag_full.png',a); print(a.shape)
films=json.load(open(G+'assets/xray/films.json')); S={}
def el(cx,cy,rx,ry,n=20): return [[round(cx+rx*np.cos(t)),round(cy+ry*np.sin(t))] for t in np.linspace(0,2*np.pi,n,endpoint=False)]
def sc(ps,ox,oy,kx,ky): return [[round((x-ox)*kx),round((y-oy)*ky)] for x,y in ps]
S['vertebral']=[sc([(246,172),(262,160),(302,157),(345,160),(360,172),(352,192),(330,208),(310,222),(298,222),(278,208),(254,192)],0,0,800/700,600/480)]
S['sacral']=[sc(p,700,0,832/700,512/480) for p in ([(985,185),(1008,185),(1018,235),(1035,268),(1000,292),(975,290),(975,250),(968,215)],[(1165,185),(1190,185),(1205,215),(1195,250),(1195,290),(1168,290),(1140,268),(1155,235)])]
S['interv']=[sc(p,1400,0,640/700,610/480) for p in ([(1650,240),(1668,232),(1690,238),(1694,262),(1698,285),(1688,300),(1672,292),(1652,268)],[(1662,118),(1680,110),(1698,120),(1700,150),(1695,182),(1675,185),(1662,160)],[(1662,378),(1700,350),(1725,365),(1728,395),(1705,402),(1670,395)])]
S['carotid']=[el((1243-700)*810/700,(697-480)*1.25,72,76)]
S['iam']=[sc([(1812,742),(1835,738),(1880,765),(1935,790),(1972,818),(1945,838),(1900,815),(1850,790),(1815,765)],1400,480,810/700,1.25)]
json.dump(S,open('rings.json','w'))
r=[]
for k,p in S.items():
    i=cv2.cvtColor(cv2.imread(f'x_{k}.png',0),cv2.COLOR_GRAY2BGR); cv2.polylines(i,[np.array(q,np.int32) for q in p],True,(0,200,255),2); r.append(cv2.resize(i,(620,470)))
m=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)[560:1300,:1000]; r.append(cv2.resize(m,(620,470)))
cv2.imwrite('ringchk.png',np.vstack([np.hstack(r[:3]),np.hstack(r[3:6])]))
