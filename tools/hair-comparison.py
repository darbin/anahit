"""Render both hair studies with the earlier camera and lamp settings.

The fitting report uses a new pose for each export. For the close-up rows
we instead retain the v13 cameras so the geometry alone moves between them.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

import study
from angles import projection,basis
from coiffure import fragment
from dense import ORIGIN,PARTS,render,light
from registration import axes

history=Path('qa/history/hair-v13')
plates=Path('qa/plates')
poses=json.loads((history/'registration.json').read_text())
lamps=json.loads((history/'pixels.json').read_text())
names=[mesh['name'] for mesh in study.js['meshes'] if not mesh['name'].startswith('Inlay')]
parts=[]
faces=[]
vertices=[]
offset=0
for name,xyz,indices in zip(names,study.v,study.f):
    if name not in PARTS[:7]:continue
    p=xyz[:,:3].astype(float)
    tri=indices.reshape(-1,3)-indices.min()
    if name=='Neck':
        tri=tri[fragment(*p[tri].mean(1).T)]
    parts.append(np.full(len(p),PARTS.index(name)+1))
    faces.append(tri+offset)
    vertices.append(p-ORIGIN)
    offset+=len(p)
parts=np.concatenate(parts)
vertices=np.concatenate(vertices)
faces=np.concatenate(faces)

def gray(p):return np.asarray(Image.open(p),float)
def compare(field):
    def score(im):return round(float(np.abs(im-reference)[field].mean()),3)
    return dict(previous=score(old),current=score(new))
results={}
def fixed_frame(name,history,poses,lamps,suffix):
    prefix='' if name=='Prins' else name
    reference=gray(plates/(prefix+'Target.png'))
    old=gray(history/(prefix+'Sculpt.png'))
    R,t=projection(poses[name]['camera'],axes)
    frame=render(vertices@R.T+t,faces,parts,*reference.shape[::-1])
    if name=='Prins':
        values=light(frame)
    else:
        lamp=lamps['views'][name]['lamp']
        values=np.where(frame[-1]==0,17,np.where(frame[-1]==3,6,basis(frame,name)@lamp))
    new=values.clip(0,255).round()
    Image.fromarray(new.astype('B')).save(plates/(prefix+suffix+'.png'))
    return reference,old,new,prefix
for name in ['Prins','Low','Turn','Side','Detail']:
    reference,old,new,prefix=fixed_frame(name,history,poses,lamps,'Fixed')
    field=gray(plates/(prefix+'Hair.png'))>0
    results[name]=dict(pixels=int(field.sum()),**compare(field))
    if name=='Prins':
        x,y,w,h=json.loads((history/'focus.json').read_text())['curls']['box']
        results['curls']=dict(box=[x,y,w,h],**compare(np.s_[y:y+h,x:x+w]))
Path('docs/coiffure.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)

# Hold the previous camera, lighting and crop fixed for the new profile.
# Trace the ridge up to the turn of the tip in the 640 px side photograph.
history=Path('qa/history/profile-v14')
poses=json.loads((history/'registration.json').read_text())
lamps=json.loads((history/'pixels.json').read_text())
results={}
for name,box in [('Side',[45,261,119,164]),('Prins',[163,215,83,130])]:
    reference,old,new,prefix=fixed_frame(name,history,poses,lamps,'ProfileFit')
    x,y,w,h=box
    results[name]=dict(box=box,**compare(np.s_[y:y+h,x:x+w]))
    if name=='Side':
        rows=np.arange(275,391,5)
        def edge(a):
            # Skip the left background. Require two consecutive lit pixels
            # to prevent isolated bright background noise from moving the edge.
            lit=a[rows,40:151]>57
            hits=lit[:,1:]&lit[:,:-1]
            assert hits.any(1).all()
            return 40+hits.argmax(1)
        target=edge(reference)
        traces={'previous':edge(old),'current':edge(new)}
        results['ridge']=dict(rows=rows.tolist(),photo=target.tolist(),
            **{key:dict(x=trace.tolist(),mean=round(float(abs(target-trace).mean()),3))
               for key,trace in traces.items()})
Path('docs/profile.json').write_text(json.dumps(results,indent=2)+'\n')
print(results)
