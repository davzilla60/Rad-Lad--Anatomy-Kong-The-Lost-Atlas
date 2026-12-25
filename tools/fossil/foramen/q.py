import json
CR='^(Occipital bone|Sphenoid bone|Temporal bone|Frontal bone|Ethmoid bone|Parietal bone)'
SK='^(Occipital bone|Sphenoid bone|Temporal bone|Parietal bone|Frontal bone|Maxilla|Palatine bone|Vomer|Zygomatic bone|Ethmoid bone|Nasal bone|Lacrimal bone)'
Q={
'transverse':dict(m='cervical-spine',b='^Vertebra C4',nz=[1478,1516],n='^Vertebral artery',ring=[[-17.5,12.6,1497],[.07,-.06,1],4.2],off=[17,12,0],d=[-.25,-.45,1],up=[0,-1,0],w=78),
'mental':dict(m='cranial-nerves',b='^Mandible',n='^Mental nerve.r',ring=[[-22.8,-70.6,1511.5],[-.45,-.8,.2],2.8],off=[6,14,6],d=[-.55,-1,.12],up=[0,0,1],w=92),
'hypoglossal':dict(m='cranial-nerves',b=CR,n='^Hypoglossal nerve',ring=[[-13.7,18.4,1565],[.1,.6,.75],4.4],off=[12.4,6,-1],d=[.32,.6,.75],up=[0,-.4,1],w=74,cut=1612),
'jugular':dict(m='cranial-nerves',b=SK,n='^(Vagus|Glossopharyngeal|Accessory) nerve .*r$',ring=[[-31.7,10.4,1562],[0,.1,-1],5],off=[14,2,0],d=[-.12,.18,-1],up=[0,-1,0],w=84),
'ovale':dict(m='cranial-nerves',b=SK,n='^(Trigeminal nerve|Anterior division of mandibular nerve|Posterior division of mandibular nerve).*r$',ring=[[-23.2,-15,1575],[-.3,-.3,-.9],4.4],off=[8,6,0],d=[-.1,.12,-1],up=[0,-1,0],w=84),
'rotundum':dict(m='cranial-nerves',b=CR,n='^Maxillary nerve.r',ring=[[-16,-24,1591.5],[-.1,.98,-.15],2.6],off=[4,0,0],d=[-.12,.8,.62],up=[0,-.6,1],w=66,cut=1614),
'optic':dict(m='cranial-nerves',b=CR,n='^Optic nerve.*r$|^Optic chiasm',ring=[[-10,-24,1604],[-.4,-.85,-.1],3],off=[9,2,-2],d=[.18,.75,.65],up=[0,-.6,1],w=66,cut=1616),
'infraorbital':dict(m='cranial-nerves',b=SK,n='^Maxillary nerve.r',ring=[[-26.8,-72,1565.5],[-.1,-.9,-.25],2.9],off=[4,0,6],d=[-.28,-1,.1],up=[0,0,1],w=92),
'sof':dict(m='cranial-nerves',b=SK,n='^(Oculomotor|Abducens|Trochlear) nerve.*r$|^Ophthalmic nerve.r',ring=[[-20.5,-32,1599],[-.35,-.93,0],4.2],off=[-5,0,-4],d=[-.36,-1,.03],up=[0,0,1],w=66),
}
Q['caro']=dict(m='cranial-nerves',b=SK,n='^(Internal carotid artery|Vagus nerve|Glossopharyngeal nerve|Accessory nerve).*r$',ring=[[-28,7,1562],[0,0,-1],.5],off=[0,0,0],d=[0,0,-1],up=[0,-1,0],w=44)
json.dump(Q,open('q.json','w'))
