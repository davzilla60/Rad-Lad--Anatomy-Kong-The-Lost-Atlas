# Level 1-9 femur images. X-rays (Haggstrom, CC0) and CT (HFValid Pat001, CC BY 4.0): two slices and shaded 3D views. python fem.py [w] (w writes)
import numpy as np,cv2,json,os,sys
from femur_views import f,A,B
from scipy import ndimage as N
OUT='../../'
def smooth(p,n=8):
    p=np.array(p,'f4'); k=len(p); o=[]
    for i in range(k):
        a,b,c,d=p[(i-1)%k],p[i],p[(i+1)%k],p[(i+2)%k]
        for t in np.arange(n)/n: o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o).round().astype(int).tolist()
I={};R={}
def add(n,im,r,box):
    x0,y0,x1,y1=box; H,W=im.shape; im=cv2.copyMakeBorder(im,max(0,-y0),max(0,y1-H),max(0,-x0),max(0,x1-W),cv2.BORDER_CONSTANT,value=0); ax,ay=max(0,-x0),max(0,-y0); im=im[y0+ay:y1+ay,x0+ax:x1+ax]
    q=580/max(im.shape); o=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC); h,w=o.shape
    I[n]=o; R[n]=[[[int(min(max(round((x-x0)*q),0),w-1)),int(min(max(round((y-y0)*q),0),h-1))] for x,y in p] for p in r]
def in_(im,p):                                                     # keep an outline drawn by eye inside the bone
    m=np.zeros(im.shape,'u1'); cv2.fillPoly(m,[np.array(p,'i4')],1); m&=(im>0).astype('u1'); c,_=cv2.findContours(m,0,cv2.CHAIN_APPROX_NONE); return cv2.approxPolyDP(max(c,key=cv2.contourArea),1,True)[:,0].tolist()
g=lambda i:np.clip(i.astype('f4')*1.1,0,250).astype('u1'); A,B=g(A),g(B)
X=lambda n:cv2.imread('X-ray_of_a_normal_'+n+'.jpg',0); hip=X('hip'); kn=X('knee_by_anteroposterior_projection')
k=1071/900; t=np.radians(np.arange(-172,62,7)); head=[((520+134*np.cos(a))*k,(226+132*np.sin(a))*k) for a in t]+[(548*k,322*k),(500*k,268*k),(440*k,222*k)]
add('head',hip,[[ [round(x),round(y)] for x,y in head]],(60,40,1000,900))
lt=[(505,645),(530,680),(536,705),(526,745),(500,790),(455,820),(430,838),(425,790),(440,730),(470,680)]
add('lesser',hip,[smooth(lt)],(60,300,760,1000))
add('neck',A,[in_(A,smooth([(150,100),(186,96),(205,128),(232,163),(264,184),(243,206),(222,240),(190,236),(160,195),(136,140),(138,108)]))],(-20,0,390,420))
add('greater',B,[in_(B,smooth([(226,86),(240,70),(310,70),(330,96),(344,150),(348,205),(318,228),(278,250),(238,228),(232,200),(248,165),(250,132),(235,118)]))],(-20,0,390,420))
H=A.shape[0]; m=(A>0).astype('u1'); m[:350]=0; m[1390:]=0; c,_=cv2.findContours(m,0,cv2.CHAIN_APPROX_NONE)
add('shaft',A,[cv2.approxPolyDP(max(c,key=cv2.contourArea),2,True)[:,0].tolist()],(-250,0,620,H))
rid=[(252,437),(233,560),(219,690),(213,800),(212,875),(215,960),(219,1020)]
add('linea',B,[smooth([(x-9,y) for x,y in rid]+[(x+9,y) for x,y in rid[::-1]],4)],(-30,330,400,1110))
add('medial',kn,[smooth([(612,872),(640,900),(690,938),(760,950),(815,950),(845,905),(868,835),(878,780),(850,745),(780,725),(690,725),(620,745),(598,810)])],(90,380,1010,1230))
ax=cv2.imread('ax16.png',0); add('lateral',ax,[smooth([(166,84),(195,90),(250,115),(275,131),(272,200),(264,270),(243,322),(244,382),(222,407),(150,415),(113,397),(104,365),(121,345),(95,305),(110,255),(136,160)])],(0,0,640,500))
add('notch',B,[smooth([(160,1490),(196,1480),(231,1490),(237,1530),(231,1566),(212,1592),(188,1594),(168,1588),(164,1540)])],(-10,1270,377,1663))
add('medepi',A,[in_(A,smooth([(296,1432),(318,1456),(332,1490),(328,1525),(300,1540),(280,1518),(274,1476),(282,1446)]))],(-10,1270,377,1663))
t=[]
for n in R:
    i=cv2.cvtColor(I[n],8)
    for p in R[n]: cv2.polylines(i,[np.array(p)],True,(0,200,255),1,cv2.LINE_AA)
    cv2.putText(i,n,(6,20),0,.6,(255,255,0),1); o=np.zeros((582,582,3),'u1'); o[:i.shape[0],:i.shape[1]]=i; t.append(cv2.resize(o,(400,400),interpolation=3))
cv2.imwrite('S.png',np.vstack([np.hstack(t[:5]),np.hstack(t[5:])]))
# the bridge: the femur from behind, lying down (hip end left, outer side up), lit from above; greyscale + alpha, coloured in the game
LY=-.62
def lying(F):
    v=N.rotate(f,180,axes=(1,2),reshape=False,order=1); b=v>.45; m=b.any(1); d=np.where(m,b.argmax(1),0).astype('f4'); Y,X=np.nonzero(m); q=d[Y,X].astype(int); p=np.maximum(q-1,0); u,w=v[Y,p,X],v[Y,q,X]; d[Y,X]=q-np.clip((w-.45)/np.maximum(w-u,1e-3),0,1)
    d,m=[np.rot90(z[::-1],1) for z in(d,m)]; m=m.astype('f4'); s=lambda z,r:cv2.GaussianBlur(z,(0,0),r); q=s(np.where(m>0,d,0).astype('f4'),1.5)/np.maximum(s(m,1.5),1e-3)
    M=s(cv2.resize(s(m,.9),None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC),1.3)>.5; q=s(cv2.resize(q,None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC)*F,1.5); gy,gx=np.gradient(q); n=1/np.sqrt(gx**2+gy**2+1); L=np.clip(.5*n+(gx*.22+gy*LY)*n,0,1.2); W=s(np.where(M,q,0).astype('f4'),12)/np.maximum(s(M.astype('f4'),12),1e-3); ao=np.clip(1-(q-W)*.02,.55,1.15)
    im=np.where(M,np.clip((.16+.86*L)*ao,.05,1),0); return np.dstack([(im*255).astype('u1')]*3+[M.astype('u1')*255])
L=lying(2.31); print('lying',L.shape); W=L.shape[1]; sm=lying(.95); print('small',sm.shape); D=L[:,:,:3].copy(); cv2.imwrite('lie.png',np.vstack([D[:,:W//2],D[:,W-W//2:]])); np.save('lie.npy',L)
if 'w' in sys.argv:
    J=json.load(open(OUT+'assets/xray/films.json')); tot=0
    for n in R:
        P=OUT+f'assets/xray/ff_fm_{n}.jpg'; cv2.imwrite(P,I[n],[1,82]); tot+=os.path.getsize(P); J['ff_fm_'+n]={'w':I[n].shape[1],'h':I[n].shape[0],'bones':{'fm_'+n:R[n]}}
    json.dump(J,open(OUT+'assets/xray/films.json','w'),separators=(',',':')); print(tot//1024,'KB')
    for n,i in (('fmb_femur',L),('fmb_all',sm)): cv2.imwrite(OUT+f'assets/sprites/{n}.png',i,[16,9]); print(n,i.shape,os.path.getsize(OUT+f'assets/sprites/{n}.png'))
