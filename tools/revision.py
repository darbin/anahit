"""Compare saved grayscale checkpoints using the same front photo and regions."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

plates=Path('qa/plates')
def load(path):
    return np.asarray(Image.open(path),float)
target=load(plates/'Target.png')
y,x=np.mgrid[:600,:473]
face=load(plates/'Mask.png')>0
regions={'face':face,'eyes':face&(y>180)&(y<250),
         'cheeks':face&(y>243)&(y<338)&(np.abs(x-206)>42),
         'mouth':face&(y>332)&(y<385)&(np.abs(x-206)<56),
         'hair':load(plates/'Hair.png')>0}
old=abs(load('qa/history/head-v10/Sculpt.png')-target)
new=abs(load(plates/'Sculpt.png')-target)
result={k:{'pixels':int(m.sum()),'previous':round(float(old[m].mean()),3),
           'current':round(float(new[m].mean()),3)} for k,m in regions.items()}
print(json.dumps(result,indent=2))
Path('docs/revision.json').write_text(json.dumps(result,indent=2)+'\n')
# Focus on the areas that changed since the earlier eye study.
# Use whole rectangles so the crease and the area between locks also count.
prior=abs(load('qa/history/head-v11/Sculpt.png')-target)
boxes={'left':[111,179,82,71],'right':[236,179,82,71],'curls':[158,90,109,60]}
focus={}
for name,box in boxes.items():
    x0,y0,w,h=box
    area=np.s_[y0:y0+h,x0:x0+w]
    focus[name]=dict(box=box,previous=round(float(prior[area].mean()),3),
                     current=round(float(new[area].mean()),3))
focus['face']=dict(previous=round(float(prior[face].mean()),3),current=result['face']['current'])
print(focus)
Path('docs/focus.json').write_text(json.dumps(focus,indent=2)+'\n')

# Compare the last saved checkpoint with this edition, in addition to
# the original baseline and the two eye crops used in the comparison UI.
hist=Path('qa/history/portrait-v15')
last=abs(load(hist/'Sculpt.png')-target)
changes={k:dict(previous=round(float(last[m].mean()),3),current=result[k]['current'],
                pixels=result[k]['pixels']) for k,m in regions.items()}
for k in ('Low','Turn','Side','Detail'):
    ref=load(plates/(k+'Target.png'))
    field=load(plates/(k+'Mask.png'))>0
    def score(root):
        return round(float(abs(ref-load(root/(k+'Sculpt.png')))[field].mean()),3)
    changes[k]=dict(previous=score(hist),current=score(plates),pixels=int(field.sum()))
def palm(root):
    return json.loads((root/'registration.json').read_text())['MuseumHand']['afterRMS']
changes['leftHandRMS']=dict(previous=palm(hist),current=palm(Path('docs')),landmarks=12)
Path('docs/portrait.json').write_text(json.dumps(changes,indent=2)+'\n')
