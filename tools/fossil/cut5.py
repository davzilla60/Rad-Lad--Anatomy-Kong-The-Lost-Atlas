import sys; A=sys.argv[1]
exec(open('cut.py').read().rsplit("{'c'",1)[0])
def many(s,n):
    with ThreadPoolExecutor(5) as p: return dict(zip(n,p.map(lambda f:L(s,f),n)))
def Q(m): return np.argwhere(m>0)
if A=='c':
    V=many('s0145',['ct','sternum','rib_right_7','rib_right_6','rib_left_6','scapula_right','scapula_left','clavicula_right','clavicula_left','vertebrae_T12','vertebrae_L4','vertebrae_L3','vertebrae_T6','sacrum'])
    a=V['ct']; X=a.shape[0]/2; print(a.shape,{k:(len(Q(v)),Q(v).min(0).tolist() if v.any() else 0,Q(v).max(0).tolist() if v.any() else 0) for k,v in V.items() if k!='ct'})
    st=Q(V['sternum']); top=st[st[:,2]>st[:,2].max()-20].mean(0); bot=st[st[:,2]<st[:,2].min()+12].mean(0)
    save('manub',a,V['sternum'],[top[0],top[1]-18,top[2]-12],SAG,520,560,.16,-250,900)
    save('xiph',a,V['sternum'],[bot[0],bot[1]-14,bot[2]+14],SAG,520,560,.16,-200,600)
    save('manubax',a,V['sternum'],[X,top[1]-20,top[2]-3],AX,760,500,.24,-200,900)
    # ribs from the side: MIP over the right half
    r=Q(V['rib_right_7']); xs=[int(r[:,0].min()-4),int(X)-6] if r[:,0].mean()<X else [int(X)+6,int(r[:,0].max()+4)]; print('r7x',xs)
    sub=a[xs[0]:xs[1]]; mip=np.clip(sub,-200,1500).max(0); mm=V['rib_right_7'][xs[0]:xs[1]].max(0)
    f=lambda z,o:cv2.resize(np.flipud(np.fliplr(z.T)) if False else z.T[::-1,::-1].copy(),None,fx=3,fy=3,interpolation=o)
    cv2.imwrite('cut_rib7.png',f(w(mip,60,900),cv2.INTER_CUBIC)); cv2.imwrite('mask_rib7.png',f((mm>0).astype('u1')*255,cv2.INTER_LINEAR))
    for d in (0,3,6):
        t=Q(V['rib_right_6']); p=t[t[:,1]<np.percentile(t[:,1],100)]; near=t[np.argsort(np.abs(t[:,0]-Q(V['vertebrae_T6'])[:,0].mean()))[:400]].mean(0)
        save('rh%d'%d,a,V['rib_right_6'],[near[0]-0,near[1]-6,near[2]-d],AX,620,520,.14,-250,900)
    for sd in ('right','left'):
        sc=Q(V['scapula_'+sd]); 
        for q in (.62,.75,.86,.93):
            z=np.percentile(sc[:,2],0)+q*(sc[:,2].max()-sc[:,2].min()); t=sc[np.abs(sc[:,2]-z)<1].mean(0); save('sc_%s%d'%(sd[0],q*100),a,V['scapula_'+sd],[t[0],t[1],z],AX,620,560,.17,-250,900)
    cl=V['clavicula_right']+V['clavicula_left']; t=Q(cl); save('clav',a,V['clavicula_right'],[X,t[:,1].mean(),t[:,2].mean()],AX,760,520,.26,-100,900,(2,9))
    t=Q(V['vertebrae_T12']); save('t12',a,V['vertebrae_T12'],[t[:,0].mean(),t[:,1].mean()-8,t[:,2].mean()+6],COR,760,700,.2,-50,900,(1,12))
    m=V['vertebrae_L4']; t=Q(m)
    for q in (.6,.72,.82,.9):
        z=t[:,2].min()+q*(t[:,2].max()-t[:,2].min()); u=t[np.abs(t[:,2]-z)<1].mean(0); save('f%d'%(q*100),a,m,[t[:,0].mean(),t[:,1].mean(),z],AX,620,560,.12,-250,900)
if A=='p':
    V=many('s0329',['ct','sacrum']); a=V['ct']; t=Q(V['sacrum']); print(a.shape,t.min(0),t.max(0)); lo=t[t[:,2]<t[:,2].min()+10].mean(0)
    for d in (-1,0,1): save('cox%d'%d,a,V['sacrum'],[lo[0]+d,t[:,1].mean()+4,t[:,2].mean()-8],SAG,620,700,.17,-250,800)
