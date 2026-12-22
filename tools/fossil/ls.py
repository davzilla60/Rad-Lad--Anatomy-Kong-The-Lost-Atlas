import SimpleITK as S,numpy as np
from PIL import Image,ImageDraw
B='D:/Prometheus/MRI/L-spine/Patient 6/MRI L-spine patient 6/images/'; o=[]
for k in ('100','104','105','106','107','101','108','109'):
    try: i=S.DICOMOrient(S.ReadImage(B+k+'_t1.mha'),'PIR')
    except Exception as e: print(k,'none'); continue
    a=S.GetArrayFromImage(i).astype('f4'); sp=i.GetSpacing(); s=a[a.shape[0]//2]; print(k,a.shape,sp)
    im=Image.fromarray(np.clip(s/np.percentile(s,99.5)*255,0,255).astype('u1')).resize((int(s.shape[1]*sp[0]*1.7),int(s.shape[0]*sp[1]*1.7))); c=Image.new('L',(480,560)); c.paste(im,(0,0)); ImageDraw.Draw(c).text((5,5),k,fill=255); o.append(np.array(c))
Image.fromarray(np.vstack([np.hstack(o[:3]),np.hstack(o[3:6])])).save('ls6.png')
