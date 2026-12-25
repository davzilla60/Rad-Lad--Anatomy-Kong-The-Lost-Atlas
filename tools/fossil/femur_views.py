import numpy as np,cv2
from femur3d import f,view
A=view(f,0,0,'F',2.8); B=view(f,180,0,'B',2.8)
def grid(i,x,y,w,h,k=1.):
    c=cv2.cvtColor(i[y:y+h,x:x+w],8); c=cv2.resize(c,None,fx=k,fy=k)
    for q in range(0,w,50): cv2.line(c,(int(q*k),0),(int(q*k),c.shape[0]),(0,90,120),1); cv2.putText(c,str(x+q),(int(q*k)+2,10),0,.35,(0,230,255),1)
    for q in range(0,h,50): cv2.line(c,(0,int(q*k)),(c.shape[1],int(q*k)),(0,90,120),1); cv2.putText(c,str(y+q),(2,int(q*k)+10),0,.35,(0,230,255),1)
    return c
print(A.shape,B.shape); H=A.shape[0]
if __name__=='__main__':
    o=[grid(A,0,0,A.shape[1],470,1.25),grid(B,0,0,B.shape[1],470,1.25),grid(A,0,H-430,A.shape[1],430,1.25),grid(B,0,H-430,B.shape[1],430,1.25)]
    h=max(i.shape[0] for i in o); o=[cv2.copyMakeBorder(i,0,h-i.shape[0],0,10,0) for i in o]; cv2.imwrite('g3.png',np.hstack(o))
    X=lambda n:cv2.imread('X-ray_of_a_normal_'+n+'.jpg',0); h=X('hip'); k=X('knee_by_anteroposterior_projection'); v=np.load('./vol.npy')
    a=cv2.resize((np.clip((v[16][115:240,45:205].astype('f4')+150)/1000,0,1)*255).astype('u1'),None,fx=4,fy=4,interpolation=2); cv2.imwrite('ax16.png',a)
    b=cv2.resize((np.clip((v[80][95:235,50:210].astype('f4')+150)/1600,0,1)*255).astype('u1'),None,fx=4,fy=4,interpolation=2); cv2.imwrite('ax80.png',b)
    o=[grid(h,50,60,700,940,.85),grid(k,60,350,960,650,.95),grid(a,0,0,640,500)]; q=max(i.shape[0] for i in o); cv2.imwrite('g4.png',np.hstack([cv2.copyMakeBorder(i,0,q-i.shape[0],0,10,0) for i in o]))
