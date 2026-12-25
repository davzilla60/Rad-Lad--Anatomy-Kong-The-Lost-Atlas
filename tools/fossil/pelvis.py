# Level 1-8 pelvis images: X-rays (UCSD, public domain; Haggstrom, CC0) and CT (TotalSegmentator s0971, CC BY 4.0)
import numpy as np,cv2,json,os,sys
def rings(m,eps=1.,mn=120):
    c,_=cv2.findContours(m.astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); return [cv2.approxPolyDP(q,eps,True)[:,0].tolist() for q in c if cv2.contourArea(q)>mn]
def poly(sh,p): z=np.zeros(sh,'u1'); cv2.fillPoly(z,[np.array(p,'i4')],1); return z
def smooth(p,n=8):
    p=np.array(p,'f4'); k=len(p); o=[]
    for i in range(k):
        a,b,c,d=p[(i-1)%k],p[i],p[(i+1)%k],p[(i+2)%k]
        for t in np.arange(n)/n: o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o).round().astype(int).tolist()
I={};R={}
def add(n,im,r,box=None):
    if box: x0,y0,x1,y1=box; im=im[y0:y1,x0:x1]; r=[[(x-x0,y-y0) for x,y in p] for p in r]
    q=580/max(im.shape); o=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC); h,w=o.shape
    I[n]=o; R[n]=[[[int(min(max(round(x*q),0),w-1)),int(min(max(round(y*q),0),h-1))] for x,y in p] for p in r]
u=cv2.imread('ucsd.jpg',0); h=cv2.imread('normal_hip.jpg',0)
cl=cv2.createCLAHE(1.6,(8,8))
crest=[(212,470),(208,400),(235,310),(300,235),(390,185),(500,155),(610,145),(720,158),(810,195),(880,255),(850,275),(780,232),(700,205),(610,195),(510,203),(410,232),(325,280),(272,340),(250,410),(245,475)]
add('crest',cl.apply(u),[smooth(crest)],(60,60,1360,1240))
isch=[(745,420),(735,480),(752,545),(768,612),(800,655),(858,692),(915,733),(985,756),(1035,738),(1060,722),(1040,650),(1012,606),(962,620),(935,585),(915,530),(902,465),(895,400),(860,395),(800,412)]
add('ischium',h,[smooth(isch)],(420,60,1240,820))
obt=[(905,400),(935,394),(985,400),(1035,425),(1075,470),(1088,498),(1075,540),(1062,578),(1012,604),(962,614),(935,580),(915,520),(902,455)]
add('obturator',h,[smooth(obt)],(560,60,1263,800))
g=lambda n:cv2.imread(f'r_{n}.png',0)
def br(i,k): return np.clip(i.astype('f4')*k,0,250).astype('u1')
f=g('front'); m=cv2.imread('l_front.png',0); m=cv2.morphologyEx((m==180).astype('u1'),cv2.MORPH_OPEN,np.ones((3,3))); k,l,s,_=cv2.connectedComponentsWithStats(m); m=(l==1+s[1:,4].argmax()).astype('u1')
m[266:]=0; k=cv2.GaussianBlur(m.astype('f4'),(0,0),1); f=np.clip(f*(1.12+.75*k*np.clip((170-f)/90.,0,1)),0,250).astype('u1')
add('sacrum',f,rings(m,1.,60))
L=br(g('latB'),1.2); print('latB',L.shape)
asis=[(286,132),(292,150),(288,166),(276,176),(262,172),(254,158),(258,142),(270,130)]
asis=[(x+33,y+1) for x,y in asis]; add('asis',L,[smooth(asis)])
ace=[(137,300),(143,281),(155,266),(173,256),(193,252),(211,256),(223,267),(228,284),(229,301),(222,313),(205,322),(186,326),(168,331),(150,334),(141,324),(136,312)]
ace=[(round(160+(x-137)*1.0),y-1) for x,y in ace]; add('acetabulum',L,[smooth(ace)],(20,150,300,420))
A=br(g('latA'),1.15); spi=[(207,268),(220,280),(228,297),(221,306),(208,310),(200,298),(199,281)]
spi=[(x+9,y-1) for x,y in spi]; add('spine',A,[smooth(spi)],(10,150,290,430))
B=br(g('back'),1.12); tub=[(95,305),(112,296),(127,297),(133,310),(126,328),(122,350),(130,368),(145,388),(150,400),(138,408),(122,398),(104,378),(93,352),(90,325)]
tub=[(x+11,y+2) for x,y in tub]; add('tuberosity',B,[smooth(tub)],(20,190,340,430))
z=np.load('v_s0971.npz'); a,hr=z['a'],z['hr']
def ax(n,k,keep,box):
    s=a[:,:,14+k][::-1,::-1].T.astype('f4'); q=hr[:,:,14+k][::-1,::-1].T.astype('f4'); F=4
    s=cv2.resize(s,None,fx=F,fy=F,interpolation=cv2.INTER_CUBIC); q=(cv2.GaussianBlur(cv2.resize(q,None,fx=F,fy=F,interpolation=1),(0,0),2)>.5).astype('u1')
    im=np.clip((s+200)/1150*255,0,255).astype('u1'); c,l,st,ce=cv2.connectedComponentsWithStats(q); 
    print(n,[(st[i].tolist(),ce[i].round().tolist()) for i in range(1,c)]); m=(l==1+keep(st[1:],ce[1:])).astype('u1'); add(n,im,rings(m,1.,200),box)
ax('ilium',100,lambda s,c:s[:,4].argmax(),(90,140,950,820))
ax('pubis',34,lambda s,c:c[:,1].argmin(),(90,140,950,820))
if __name__=='__main__':
    t=[]
    for n in R:
        i=cv2.cvtColor(I[n],8)
        for p in R[n]: cv2.polylines(i,[np.array(p)],True,(0,200,255),1,cv2.LINE_AA)
        cv2.putText(i,n,(6,20),0,.6,(255,255,0),1); o=np.zeros((582,582,3),'u1'); o[:i.shape[0],:i.shape[1]]=i; t.append(o[::1])
    for k in(0,1): cv2.imwrite(f'S{k}.png',np.vstack([np.hstack((t+[t[0]*0]*2)[k*6+a:k*6+a+3]) for a in(0,3)]))
    if 'w' in sys.argv:
        A='../../assets/xray/'; F=json.load(open(A+'films.json')); tot=0
        for n in R:
            cv2.imwrite(A+f'ff_pv_{n}.jpg',I[n],[1,82]); tot+=os.path.getsize(A+f'ff_pv_{n}.jpg'); F['ff_pv_'+n]={'w':I[n].shape[1],'h':I[n].shape[0],'bones':{'pv_'+n:R[n]}}
        json.dump(F,open(A+'films.json','w'),separators=(',',':')); print(tot//1024,'KB')
