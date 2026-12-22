src=open('vol.py').read().rsplit("{'a'",1)[0]; exec(src)
a=L('s0790','ct'); m=L('s0790','segmentations/vertebrae_T6')>0; c=np.argwhere(m).mean(0); z=c[2]-1; o=[c[0],c[1]+40,z]
save('thoracic',w(plane(a,o,[-1,0,0],[0,-1,0],760,560,.3),-300,900),plane(m.astype('f4'),o,[-1,0,0],[0,-1,0],760,560,.3,1))
i=cv2.imread('cut_thoracic.png');k,_=cv2.findContours(cv2.imread('mask_thoracic.png',0),0,1);cv2.drawContours(i,k,-1,(0,200,255),1);cv2.imwrite('tv.jpg',i)
