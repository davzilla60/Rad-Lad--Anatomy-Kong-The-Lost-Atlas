import nibabel as nib,numpy as np,cv2,glob,pydicom,sys
K='C:/Users/davzi/Downloads/Knee CT/'
if sys.argv[1]=='b':
    f=glob.glob(K+'brain-mri/source/ds005752/sub-ON02693/ses-01/anat/*acq-MPRAGE_T1w.nii.gz')[0]
    n=nib.as_closest_canonical(nib.load(f)); a=np.asarray(n.dataobj).astype('f4'); print(a.shape,n.header.get_zooms()); o=[]
    for dx in (-3,0,3):
        s=a[a.shape[0]//2+dx,::-1,::-1].T; o.append(np.clip(s/np.percentile(a,99.3)*255,0,255).astype('u1'))
    cv2.imwrite('brain3.png',cv2.resize(np.hstack(o),None,fx=2.6,fy=2.6,interpolation=cv2.INTER_CUBIC))
else:
    d=glob.glob(K+'tibfib-mri-sim/src_dicom/DICOM/*'); print(d)
    p=[x for x in d if x.endswith('DIXON_IN')][0]; fs=[pydicom.dcmread(x) for x in glob.glob(p+'/**/*',recursive=True) if x.lower().endswith('.dcm') or '.' not in x.split('\\')[-1] and __import__('os').path.isfile(x)]
    fs.sort(key=lambda q:float(q.ImagePositionPatient[0])); v=np.stack([q.pixel_array for q in fs]).astype('f4'); q=fs[0]; print(v.shape,q.PixelSpacing,q.ImageOrientationPatient,q.ImagePositionPatient,fs[-1].ImagePositionPatient)
    dx=abs(float(fs[1].ImagePositionPatient[0])-float(q.ImagePositionPatient[0])); ps=float(q.PixelSpacing[0]); o=[]
    for r in (.45,.55,.62,.7):
        s=v[:,int(v.shape[1]*r),:].T; s=cv2.resize(s,(int(s.shape[1]*dx*4),int(s.shape[0]*ps*4)),interpolation=cv2.INTER_CUBIC); o.append(np.clip(s/np.percentile(v,99.5)*255,0,255).astype('u1'))
    cv2.imwrite('leg4.png',np.hstack(o)); np.save('leg.npy',v)
