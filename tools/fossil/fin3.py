import cv2,numpy as np,json,os
src=open('../trace.py').read() if os.path.exists('../trace.py') else open('C:/Users/davzi/Downloads/Knee CT/anatomy-kong/tools/fossil/trace.py').read()
exec(src[src.index('def snap'):src.index('R={}')])
R={}; I={}
def img(n,f=None): I[n]=cv2.imread(f'cut_{f or n}.png',0); return I[n]
def mk(f): return (cv2.GaussianBlur(cv2.imread(f'mask_{f}.png',0),(0,0),2.5)>127).astype('u1')
def rings(m,eps=1.,mn=120):
    c,_=cv2.findContours(m.astype('u1'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); return [cv2.approxPolyDP(q,eps,True)[:,0].tolist() for q in c if cv2.contourArea(q)>mn]
def comp(m,pt):
    k,l=cv2.connectedComponents(m); return (l==l[pt[1],pt[0]]).astype('u1')
def poly(shape,p): z=np.zeros(shape,'u1'); cv2.fillPoly(z,[np.array(p)],1); return z
def put(n,f,m): img(n,f); R[n]=rings(m)
# spine
m=mk('ax50'); put('sp_body','ax50',comp(m,(300,230))); post=comp(m,(320,480)); q=post.copy(); q[440:]=0; put('sp_lamina','ax50',q)
m=mk('ax62'); q=m*(poly(m.shape,[(60,370),(185,352),(192,352),(192,425),(60,470)])|poly(m.shape,[(455,320),(560,380),(560,460),(455,405)])); put('sp_transverse','ax62',q)
m=mk('ax75'); q=m*(poly(m.shape,[(185,335),(275,335),(275,395),(185,395)])|poly(m.shape,[(365,335),(445,335),(445,395),(365,395)])); put('sp_pedicle','ax75',q)
m=mk('t55'); h=comp(1-m,(300,330)); put('sp_canal','t55',h)
m=mk('spinous'); put('sp_spinous','spinous',comp(m,(450,370)))
put('sp_axis','axis',mk('axis')); put('sp_c7','c7',mk('c7'))
im=img('sp_disc','disc'); R['sp_disc']=[snap(im,[(250,608),(300,582),(350,563),(395,552),(422,562),(402,586),(350,618),(305,645),(275,652),(255,632)])]
im=img('sp_foramen','for8'); R['sp_foramen']=[[[320,215],[332,212],[342,220],[350,232],[345,240],[330,247],[322,262],[315,272],[306,270],[302,262],[305,250],[316,243],[318,228]]]
# hand
def hand(n,f,p,s=1): im=img(n,f); R[n]=[snap(im,p) if s else [list(a) for a in p]]
hand('hd_lunate','wristA',[(353,525),(372,532),(392,528),(420,535),(430,555),(424,590),(410,632),(380,645),(345,645),(310,632),(285,612),(278,596),(290,575),(320,548)])
hand('hd_capitate','wristA',[(440,300),(480,305),(500,330),(508,365),(500,395),(487,415),(482,450),(475,495),(450,525),(415,533),(380,522),(352,500),(346,485),(360,455),(378,410),(383,365),(388,330),(405,305)])
hand('hd_hamate','wristA',[(290,285),(325,274),(355,280),(378,305),(380,345),(370,390),(362,430),(350,465),(332,480),(310,462),(290,425),(276,390),(272,350),(276,315)])
hand('hd_pisiform','wristA',[(200,408),(225,394),(255,395),(280,420),(296,455),(290,490),(270,512),(235,520),(205,505),(190,480),(182,445),(185,420)],0)
hand('hd_triquetrum','wristA',[(296,455),(318,487),(335,512),(310,540),(280,565),(255,577),(230,570),(205,545),(190,515),(196,485),(225,462),(262,450)],0)
hand('hd_ulnstyloid','wristA',[(160,648),(158,625),(170,603),(190,590),(205,595),(212,620),(222,648),(190,656)])
hand('hd_trapezium','wristB',[(520,450),(550,425),(590,440),(640,462),(668,490),(660,530),(635,562),(610,568),(580,550),(545,530),(518,522),(516,490)])
hand('hd_midphalanx','handA',[(403,150),(430,148),(455,153),(452,185),(445,215),(452,260),(458,290),(440,297),(415,303),(385,297),(385,275),(400,235),(408,200),(398,172)],0)
hand('hd_meta5','handA',[(172,655),(195,642),(222,650),(234,675),(228,710),(225,760),(240,830),(262,885),(285,925),(262,950),(235,965),(210,940),(200,880),(185,790),(172,720),(168,685)])
hand('hd_sesamoid','handA',[(636,818),(648,812),(660,822),(655,834),(642,836)],0)
# chest
m=cv2.morphologyEx(mk('heart16')|poly((600,760),[(300,320),(360,345),(420,330),(400,260),(300,260)]),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41))); put('ch_heart','heart16',m)
for n,f in dict(ch_arch='arch',ch_trachea='trachea',ch_oesoph='oesoph',ch_svc='svc',ch_sternum='sternum',ch_lung='lung',ch_rib1='rib1',ch_rib12='rib12',ch_cartilage='cc10').items(): put(n,f,mk(f))
CROP={'hd_sesamoid':(480,580,939,1000),'hd_midphalanx':(290,0,570,480),'hd_meta5':(20,560,480,1000),'hd_ulnstyloid':(60,380,700,916),'hd_trapezium':(300,300,900,860),
 'sp_foramen':(120,60,480,420),'sp_c7':(60,130,560,740),'sp_disc':(120,300,720,774),'ch_cartilage':(0,20,760,420)}
for n in R:
    im=I[n]; h,w=im.shape; x0,y0,x1,y1=CROP.get(n,(60,190,640,680) if n.startswith('hd') else (0,0,w,h)); x1=min(x1,w); y1=min(y1,h); I[n]=im[y0:y1,x0:x1]; R[n]=[[(int(min(max(x-x0,0),x1-x0-1)),int(min(max(y-y0,0),y1-y0-1))) for x,y in p] for p in R[n]]
if __name__=='__main__':
    import sys
    A='C:/Users/davzi/Downloads/Knee CT/anatomy-kong/assets/xray/'; F=json.load(open(A+'films.json')); tot=0
    for n in R:
        im=I[n]; q=min(1,580/max(im.shape)) if max(im.shape)>=580 else 580/max(im.shape); o=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC); cv2.imwrite(A+f'ff_{n}.jpg',o,[1,80]); tot+=os.path.getsize(A+f'ff_{n}.jpg')
        F['ff_'+n]={'w':o.shape[1],'h':o.shape[0],'bones':{n:[[[round(x*q),round(y*q)] for x,y in p] for p in R[n]]}}
    json.dump(F,open(A+'films.json','w'),separators=(',',':')); print(tot//1024,'KB')
    t=[]
    for n in R:
        i=cv2.cvtColor(I[n],cv2.COLOR_GRAY2BGR); q=460/max(i.shape[:2]); i=cv2.resize(i,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC)
        for p in R[n]: cv2.polylines(i,[(np.array(p)*q).astype(int)],True,(0,200,255),1,cv2.LINE_AA)
        o=np.zeros((478,464,3),'u1'); o[16:16+i.shape[0],:i.shape[1]]=i[:462]; cv2.putText(o,n,(3,12),0,.45,(255,255,0),1); t.append(o)
    print(len(t))
    for k in range(3): r=t[k*10:k*10+10]; r+=[np.zeros_like(t[0])]*2; cv2.imwrite(f'F{k}.jpg',np.vstack([np.hstack(r[a:a+4]) for a in (0,4,8)]))
