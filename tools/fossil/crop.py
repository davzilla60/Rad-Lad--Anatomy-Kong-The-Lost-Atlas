import cv2,numpy as np,json
# name:(src, x0,y0,x1,y1 as fractions)
C={'clavicle':('cxr_pa',0,.0,.62,.42),'scapula':('sh_grashey',0,0,1,.8),'humerus':('shoulder',0,0,1,.85),'radius':('elbow_ap',.12,.2,.9,1),'ulna':('elbow_lat',.1,.45,.95,1),
'scaphoid':('hand_pa',.12,.66,.66,1),'acromion':('sh_y',.08,.12,.75,.85),'metacarpal':('hand_obl',.0,.3,1,.98),'prox_phalanx':('hand_pa',.0,0,.8,.62),'dist_phalanx':('thumb_pa',.05,.25,.78,1),
'troch':('hip',0,0,1,1),'patella':('patella',0,0,1,1),'tibia':('knee_ap',.02,.2,1,1),'latmal':('ankle_ap',0,.4,1,1),'talus':('ankle_mort',0,.45,1,1),'navicular':('foot_lat',.3,0,1,1),'cuboid':('foot_obl',0,.35,1,1),'metatarsal':('foot_dp',0,0,1,.85),
'dens':('odontoid',0,0,1,1),'c5':('cspine_lat',0,.05,.75,.8),'rib':('cxr_pa',0,.0,.55,.75),'ilium':('pelvis1',0,0,1,1)}
if __name__=='__main__':
    for n,(s,a,b,c,d) in C.items():
        im=cv2.imread(f'src/{s}.jpg',0); h,w=im.shape; im=im[int(b*h):int(d*h),int(a*w):int(c*w)]; q=700/max(im.shape); im=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA if q<1 else cv2.INTER_CUBIC)
        lo,hi=np.percentile(im,[.5,99.7]); im=np.clip((im.astype('f4')-lo)/(hi-lo)*255,0,255).astype('u1'); cv2.imwrite(f'cut_{n}.png',im)
