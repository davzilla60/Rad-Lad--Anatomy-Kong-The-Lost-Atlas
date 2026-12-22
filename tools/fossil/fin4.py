# the bone-only replacements in 1-4 and 1-6 (cut5.py and cut6.py make the slices)
import cv2,numpy as np,json,os
A='C:/Users/davzi/Downloads/Knee CT/anatomy-kong/assets/xray/'
def P(sh,p): z=np.zeros(sh,'u1'); cv2.fillPoly(z,[np.array(p)],1); return z
def mk(f): return (cv2.GaussianBlur(cv2.imread(f'mask_{f}.png',0),(0,0),3)>127).astype('u1')
D={}
def put(n,f,crop,keep=None,add=None,close=0):
    im=cv2.imread(f'cut_{f}.png',0); m=mk(f); x0,y0,x1,y1=crop
    if keep: m=m*P(m.shape,keep)
    if add: m=m|P(m.shape,add)
    if close: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(close,close)))
    D[n]=(im[y0:y1,x0:x1],m[y0:y1,x0:x1])
put('sp_coccyx','cox0',(60,120,590,700),[(330,498),(480,498),(500,700),(330,700)])
put('sp_facet','f90',(60,130,560,560))
put('sp_t12','t12',(80,130,680,640),close=15)
put('ch_manub','manub',(0,90,470,560),[(0,0),(520,0),(520,560),(140,352),(88,334),(32,309),(0,296)])
put('ch_xiph','xiph',(0,60,440,540),[(100,312),(260,312),(260,430),(100,430)],[(160,395),(172,400),(163,420),(152,442),(144,440),(150,425)])
put('ch_rib7','rib7',(80,0,657,720))
put('ch_rib11','rib11',(60,20,700,640),close=25)
put('ch_clavicle','clav',(40,40,660,420))
put('ch_scapspine','sc_l75',(40,30,540,500),[(270,326),(400,326),(400,450),(270,450)])
# seventh needs one more bone: the second rib, on the same kind of view as the first
import sys
exec(open('cut5.py').read().split("if A=='c':")[0].replace('import sys; A=sys.argv[1]',''))
V=many('s0145',['ct','rib_left_2']); a=V['ct']; q=Q(V['rib_left_2']); save('rib2',a,V['rib_left_2'],[a.shape[0]/2,q[:,1].mean()+4,q[:,2].mean()],AX,700,500,.27,0,900,(2,14)); put('ch_rib2','rib2',(0,0,700,500),close=9)
F=json.load(open(A+'films.json')); t=[]
for n in 'sp_disc sp_foramen sp_canal ch_heart ch_arch ch_trachea ch_oesoph ch_svc ch_lung ch_cartilage'.split():
    F.pop('ff_'+n,None)
    if os.path.exists(A+f'ff_{n}.jpg'): os.remove(A+f'ff_{n}.jpg')
for n,(im,m) in D.items():
    c,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); R=[cv2.approxPolyDP(q,1.,True)[:,0] for q in c if cv2.contourArea(q)>150]
    q=580/max(im.shape); o=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC); cv2.imwrite(A+f'ff_{n}.jpg',o,[1,80])
    F['ff_'+n]={'w':o.shape[1],'h':o.shape[0],'bones':{n:[[[round(float(x)*q),round(float(y)*q)] for x,y in p] for p in R]}}
    i=cv2.cvtColor(o,cv2.COLOR_GRAY2BGR); [cv2.polylines(i,[np.array(p)],True,(0,200,255),2) for p in F['ff_'+n]['bones'][n]]; z=np.zeros((600,590,3),'u1'); z[16:16+i.shape[0],:i.shape[1]]=i[:584]; cv2.putText(z,n+' '+str(len(R)),(5,13),0,.5,(255,255,0),1); t.append(z)
json.dump(F,open(A+'films.json','w'),separators=(',',':'))
cv2.imwrite('K.jpg',cv2.resize(np.vstack([np.hstack(t[:5]),np.hstack(t[5:])]),None,fx=.68,fy=.68,interpolation=3)); print(len(t),len(F))
