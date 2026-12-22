import sys; A=sys.argv[1]
exec(open('cut3.py').read().rsplit("{'c'",1)[0])
s='s0145'
def many(n):
    with ThreadPoolExecutor(5) as p: return dict(zip(n,p.map(lambda f:L(s,f),n)))
if A=='h':
    V=many(['ct','heart','rib_left_1','costal_cartilages','aorta']); a=V['ct']; h=np.argwhere(V['heart']>0); hc=h.mean(0); X=a.shape[0]/2; z0=h[:,2].min()
    for d in (16,24): save('heart%d'%d,a,V['heart'],[X,hc[1]-18,z0+d],AX,760,600,.29,-160,400)
    q=np.argwhere(V['rib_left_1']>0); print('rib1',q.min(0),q.max(0)); save('rib1',a,V['rib_left_1'],[X,q[:,1].mean()+4,q[:,2].mean()],AX,700,500,.27,0,900,(2,9))
    for d in (-14,-6,2,10): save('cc%d'%d,a,V['costal_cartilages'],[X,h[:,1].max()-6,z0+d],AX,760,420,.25,-120,360)
if A=='f':
    V=many(['ct','vertebrae_L3','vertebrae_L2']); a=V['ct']; m=V['vertebrae_L3']>0; q=np.argwhere(m); xm=q[q[:,1]<np.percentile(q[:,1],5)][:,0].mean()
    for d in (8,10,12): save('for%d'%d,a,m,[xm-d,q[:,1].mean()+2,q[:,2].mean()+2],SAG,520,620,.17,-250,900)
