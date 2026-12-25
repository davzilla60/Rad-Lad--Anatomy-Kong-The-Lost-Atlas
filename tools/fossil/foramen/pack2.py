import cv2,json,numpy as np,os
from PIL import Image
G='./'; os.makedirs(G+'assets/foramen',exist_ok=True); os.makedirs('sprites',exist_ok=True)
fp=G+'assets/xray/films.json'; raw=open(fp,encoding='utf-8').read(); F=json.loads(raw); R=json.load(open('rings.json')); R['magnum']=[[[446,604],[560,626],[684,650],[682,684],[560,662],[440,640]]]
def film(k,im,rings):
    cv2.imwrite(f'{G}assets/xray/ff_fo_{k}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,84]); h,w=im.shape[:2]; F['ff_fo_'+k]={'w':w,'h':h,'bones':{'fo_'+k:rings}}
for k,p in R.items():
    i=cv2.imread(f'x_{k}.png',0)
    if k=='magnum': i=i[60:,60:]; p=[[[x-60,y-60] for x,y in q] for q in p]
    film(k,i,p)
S=460; C=5; bg=np.zeros((S,S,3)); g=np.linspace(0,1,S)[:,None]; bg[:]=(np.array([37,48,74])*(1-g)+np.array([19,26,42])*g)[:,None,:]
D={}; tot=0
for k in 'transverse mental hypoglossal jugular ovale rotundum optic infraorbital sof'.split():
    lo={'optic':5,'sof':3,'jugular':2}.get(k,0); fr=list(range(lo,15)); rows=-(-len(fr)//C); sh={p:Image.new('RGB' if p=='b' else 'RGBA',(S*C,S*rows)) for p in 'brn'}
    for n,f in enumerate(fr):
        at=(n%C*S,n//C*S)
        for p in 'brn':
            i=Image.open(f'turn/{k}/{p}{f:02d}.png').convert('RGBA')
            if p=='b':
                b=Image.fromarray(bg.astype(np.uint8)); b.paste(i,(0,0),i); sh[p].paste(b,at)
                if f==7: still=np.array(b)[...,::-1].copy()
            else: sh[p].paste(i,at)
            if p=='r' and f==7:
                a=np.array(i)[...,3]; c=max(cv2.findContours((a>90).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0]; ring=c[::max(1,len(c)//26)].tolist()
    for p in 'brn': o=f'{G}assets/foramen/{k}_{p}.webp'; sh[p].save(o,quality=80 if p=='b' else 74,method=5); tot+=os.path.getsize(o)
    D[k]=dict(n=len(fr),mid=7-lo); film(k,still,[ring])
print('sheets KB',tot//1024); json.dump(D,open(G+'assets/foramen/foramen.json','w'))
sep=(', ',': ') if '": {' in raw[:200] else (',',':'); open(fp,'w',encoding='utf-8',newline='').write(json.dumps(F,separators=sep))
# chamber walls in eight bone tones, dithered; transparent where an opening goes right through
P=[(30,24,48),(52,42,72),(78,64,96),(108,90,116),(142,122,136),(178,158,156),(212,196,180),(244,232,208)]
B=np.array([0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5]).reshape(4,4)/16-.47
for w in ('out','in','orb'):
    i=cv2.resize(cv2.imread(f'wall_{w}.png',-1),(544,384),interpolation=cv2.INTER_AREA).astype(float); v=i[...,:3].mean(2)/255; a=i[...,3]
    lc=cv2.GaussianBlur(v,(0,0),26); v=np.clip(.44+(v-lc)*1.5+(lc-lc.mean())*.55,0,1)
    n=np.clip((v*8+np.tile(B,(96,136))*.8).astype(int),0,7)+1; n[a<128]=0
    m=Image.fromarray(n.astype(np.uint8),'P'); m.putpalette([0,0,0]+[c for q in P for c in q]); o=f'{G}assets/sprites/fow_{w}.png'; m.save(o,optimize=True,transparency=0); print(w,os.path.getsize(o)//1024,'KB'); m.convert('RGBA').save(f'sprites/{w}.png')
