import pydicom,glob,numpy as np,cv2
from scipy import ndimage as N
P='D:/Prometheus/CT/Femur/Patient Group 1/HFValid_Collection_dataset_v2/HFValid_Collection/Subjects/Subjects/Pat001 - DICOM/CT'
fs=sorted([pydicom.dcmread(f) for f in glob.glob(P+'/*')],key=lambda d:-float(d.ImagePositionPatient[2]))[:90]
v=np.stack([d.pixel_array*float(d.RescaleSlope)+float(d.RescaleIntercept) for d in fs]).astype('f4'); print(v.shape,fs[0].ImagePositionPatient,fs[0].PixelSpacing,fs[1].ImagePositionPatient)
np.save('hip.npy',v); o=[]
for r in (.4,.46,.5,.54,.6): 
    s=v[:,int(v.shape[1]*r)]; s=cv2.resize(s,(s.shape[1],int(s.shape[0]*2/.703)),interpolation=cv2.INTER_CUBIC); o.append(np.clip((s+250)/1250*255,0,255).astype('u1')[:, :400])
cv2.imwrite('hip5.png',np.hstack(o))
