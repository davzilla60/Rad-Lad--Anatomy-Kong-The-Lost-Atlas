import sys
exec(open('cut5.py').read().split("if A=='c':")[0].replace('import sys; A=sys.argv[1]',''))
V=many('s0145',['ct','rib_right_6','rib_left_11','clavicula_left','vertebrae_T6','sternum']); a=V['ct']; X=a.shape[0]/2
t=Q(V['rib_right_6']); near=t[np.argsort(np.abs(t[:,0]-Q(V['vertebrae_T6'])[:,0].mean()))[:400]].mean(0); print(near)
for d in (3,6,9,12): save('rh+%d'%d,a,V['rib_right_6'],[near[0]-4,near[1]-4,near[2]+d],AX,460,400,.17,-250,900)
q=Q(V['rib_left_11']); save('rib11',a,V['rib_left_11'],[X-14,q[:,1].mean(),q[:,2].mean()+4],COR,700,640,.24,-50,800,(1,14))
q=Q(V['clavicula_left']); save('clav',a,V['clavicula_left'],[X-6,q[:,1].mean()-8,q[:,2].mean()],AX,700,420,.26,-100,900,(2,9))
