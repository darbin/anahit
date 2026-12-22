"""Validate the dimensions of the actual serialized left and right hands."""
import os
import subprocess
import sys
import numpy as np
from hand_dimensions import measure,LABELS
from right_hand import origin,frame,unit,cage
from drapery import SHIFT
from study import js,v,f

def read_mesh(name):
    names=[m['name'] for m in js['meshes'] if not m['name'].startswith('Inlay')]
    k=names.index(name)
    return v[k][:,:3].astype(float),f[k].reshape(-1,3)-f[k].min()

def check():
    left,lf=read_mesh('Hand')
    right,rf=read_mesh('Right')
    # Compare both hands in the original measurement frame.
    left -= SHIFT
    reference=measure(left,lf,True)
    actual=measure(right,rf,False)
    print('Paired finger measurements from',os.environ['ANAHIT_GLTF'])
    print('Lengths of guide segments and two diameters at 56, 33.5 and 11.5 mm from the tip. All values in mm.')
    for j,name in enumerate(LABELS):
        for side,values in [('L',reference),('R',actual)]:
            print(f'{name:7} {side}', ' '.join(f'{x*10:7.3f}' for x in values[j]))
    delta=np.max(np.abs(reference-actual))*10
    print(f'Largest difference in 35 measurements {delta:.5f} mm')
    assert delta<.01,delta
    x,y,z=left.T
    s,t,h=((right-origin)@unit(frame).T).T
    # Check the open space beyond each web in strips perpendicular to
    # the middle finger. The last five groups in the cage are the digits.
    # Each contains eleven octagonal rings followed by a four-quad cap.
    per_digit=11*8+4
    rings=rf.reshape(len(cage()[1]),-1)[-5*per_digit:].reshape(5,per_digit,-1)
    for j in range(4):
        a=np.unique(rings[j,8:].ravel())
        b=np.unique(rings[j+1,16 if j==3 else 8:].ravel())
        gaps=[]
        for station in np.arange(8,24,.1):
            u=a[np.abs(s[a]-station)<.15]
            w=b[np.abs(s[b]-station)<.15]
            if len(u) and len(w):gaps.append(t[w].min()-t[u].max())
        assert len(gaps)>12 and min(gaps)>0,(j,gaps)
        print(f'{LABELS[j]} to {LABELS[j+1]} minimum sampled lateral gap {10*min(gaps):.2f} mm')
    # Width of the wrist and of the group of four proximal fingers.
    for label,l,r in [
        ('Wrist',x[np.abs(y-128)<.145],t[np.abs(s+1)<.145]),
        ('Finger span',x[(y<116)&(np.abs(z-37)<.145)],t[(np.abs(s-13)<.145)&(t<5.62)])
    ]:
        a,b=10*np.ptp(l),10*np.ptp(r)
        print(f'{label} left {a:.2f} mm, right {b:.2f} mm')
        assert abs(a-b)<2,(a,b)

if __name__=='__main__':
    if 'ANAHIT_GLTF' in os.environ:check()
    else:
        for model in ['site/assets/anahit.glb','site/assets/lite.glb','master/Anahit.glb']:
            env={**os.environ,'ANAHIT_GLTF':model}
            subprocess.run([sys.executable,__file__],env=env,check=True)
            subprocess.run([sys.executable,'tools/check-contact.py'],env=env,check=True)
