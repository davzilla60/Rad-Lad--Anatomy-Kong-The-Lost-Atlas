import sys; src=open('enc.py').read().split("if J=='skull'")[0]; exec(src)
if J=='a': run('cranial-nerves',SK,[('opticcanal','Optic nerve \\(II\\)','.r',((-1,1),(-.033,-.012),(0,9))),('infraorb','Maxillary nerve','.r',((-1,1),(-1,-.062),(0,9))),('mentalF','Mental nerve','.r',((-1,1),(-1,-.070),(0,9)))])
else:
    k=load('cervical-spine',r'^(Vertebra C\d|Atlas|Axis|Vertebral artery.r)')
    for o in k: lo,hi=bounds([o]); print('B',o.name,[round(x*1000) for x in lo],[round(x*1000) for x in hi])
    k=load('cranial-nerves',r'^(Mandible|Occipital|Sphenoid|Temporal bone.r|Maxilla.r)')
    for o in k: lo,hi=bounds([o]); print('B',o.name,[round(x*1000) for x in lo],[round(x*1000) for x in hi])
