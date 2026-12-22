"""Check front-view clearance between the free hand and the folded textiles."""
from study import js, v, f
from dense import render
from drapery import SHIFT
import numpy as np

names = [m['name'] for m in js['meshes'] if not m['name'].startswith('Inlay')]

def depth(name, sign=1):
    k = names.index(name)
    xyz = (v[k][:, :3] + [28, -126, 0]) * [15, -15, sign]
    triangles = f[k].reshape(-1, 3) - f[k].min()
    return sign * render(xyz, triangles, np.ones(len(xyz)))[0]

# Verify watertight, consistently oriented triangles across the right
# shoulder, elbow, wrist, web spaces, nails and all five fingertip caps.
def check_arm():
    k=names.index('Right')
    points=v[k][:,:3].astype(float)
    faces=(f[k].reshape(-1,3)-f[k].min()).astype(np.int64)
    order=faces[:,[0,1,2,0]]
    a,b=order[:,:-1].ravel(),order[:,1:].ravel()
    edges=np.sort(len(points)*a+b)
    assert np.all(np.diff(edges)>0)
    assert np.array_equal(edges,np.sort(len(points)*b+a))
    assert len(points)-len(edges)//2+len(faces)==2
    d=np.diff(points[order],axis=1)
    direction=d/np.linalg.norm(d,axis=2,keepdims=True)
    angle=np.rad2deg(np.arccos(np.clip((-direction*np.roll(direction,-1,axis=1)).sum(2),-1,1)))
    assert angle.min()>5
    normal=np.cross(d[:,0],d[:,1])
    assert np.all((normal*v[k][faces,3:].mean(1)).sum(1)>0)
    print(f'Right arm closed, {len(faces)} triangles, minimum angle {angle.min():.2f} degrees')

check_arm()
front = depth('Right')
back = depth('Right', -1)
cloth = np.maximum(depth('Mantle'), depth('Chiton'))
region = (front > 0) & (cloth > 0)
assert region.sum() > 50000
hidden = int(np.sum(region & (front <= cloth)))
print(f'{hidden} of {region.sum()} overlapping front-view samples have cloth in front of the right hand.')
assert hidden == 0
pads = region.copy()
pads[:300] = False
gap = (back - cloth)[pads]
print(f'Nearest pad to cloth signed distance along the view axis is {gap.min():.2f} cm.')
assert -.35 < gap.min() < .35

# Sample the five separate fingertips, including the thumb outside the
# lower screen strip. Locations are in the hand frame used by right_hand.py.
from right_hand import digits,world,repose
for name,stations in zip(('little','ring','middle','index','thumb'),digits):
    centres=world([stations[-1][:3]])
    repose(centres)
    x,y=centres[0,:2]
    col,row=round((x+28)*15),round((126-y)*15)
    assert region[row,col],name
    distance=back[row,col]-cloth[row,col]
    print(f'{name} pad centre {distance:+.3f} cm')
    assert abs(distance)<.11,name
    # Measure the contact patch in a 1.1 cm radius, not only the centre.
    rows,cols=np.ogrid[:region.shape[0],:region.shape[1]]
    patch=region & ((rows-row)**2+(cols-col)**2 < (1.1*15)**2)
    closest=(back-cloth)[patch].min()
    print(f'{name} nearest sample {closest:+.3f} cm')
    assert -.05<closest<.05,name

# Tight planar support under the heel, metatarsals and toe pads.
X,Y,Z=v[names.index('Feet')][:,:3].T
assert Y.min()>-.01
for side,cx,cz,angle in [(-1,-13,2,.131),(1,14,10,.224)]:
    x=np.cos(angle)*(X-cx)*side-np.sin(angle)*(Z-cz)
    z=np.cos(angle)*(Z-cz)+np.sin(angle)*(X-cx)*side
    gaps=[]
    for a,b in [(0,-2),(0,15),(-5,21.51),(-1.56,22),(1.28,21),(3.72,19.85),(5.89,18.5)]:
        patch=Y[(abs(x-a)<.65)&(abs(z-b)<.97)]
        assert len(patch)
        gaps.append(round(float(patch.min()),3))
    print('Right' if side<0 else 'Left','sole, heel through toes in cm',gaps)
    assert max(gaps)<.08

# Inspect the three curled tips on the back of the hanging cloth.
# Coordinates use the same view and crop as the GripReturn studio plate.
from registration import axes
basis=axes(2.93,-.26,0)
camera=np.vstack((basis,np.cross(basis[1],basis[0])))
def grip_depth(name):
    k=names.index(name)
    xyz=(v[k][:,:3]-SHIFT-[43.4,116.25,32.7])@camera.T*[20,20,1]+[250,256,0]
    return render(xyz,f[k].reshape(-1,3)-f[k].min(),np.ones(len(xyz)),500,512)[0]
fingers=grip_depth('Hand')
gather=np.maximum(grip_depth('Grip'),grip_depth('Fall'))
Y,X=np.mgrid[:512,:500]
for label,x,y in [('little',210,265),('ring',258,268),('middle',304,277)]:
    patch=(X-x)**2+(Y-y)**2<9**2
    seen=patch&(fingers>gather)&(fingers>-100)
    print(f'Left {label} tip visible in {seen.sum()} of {patch.sum()} samples')
    assert seen.sum()>.96*patch.sum(),label

# Test the actual 3D overlap underneath the thumb. At each height, cast
# rays along +Z from the wrap or the held fold. An odd crossing count
# places the sample inside the pleats hanging from the hand.
def overlap(points, panels, height):
    points=points[(abs(points[:,1]-height)<.49)&(points[:,0]>24)&(points[:,2]>13)]
    strip=panels[(panels[:,:,1].min(1)<height+.5)&(panels[:,:,1].max(1)>height-.5)]
    a,b,c=strip.transpose(1,0,2)
    dx,dy,dz=(b-a).T
    ex,ey,ez=(c-a).T
    area=dx*ey-dy*ex
    inside=[]
    for j in range(0,len(points),128):
        batch=points[j:j+128]
        x,y,z=(batch[:,None,:]-a).transpose(2,0,1)
        with np.errstate(divide='ignore',invalid='ignore'):
            u=(x*ey-y*ex)/area
            w=(y*dx-x*dy)/area
            hits=(u>=0)&(w>=0)&(u+w<1)&(u*dz+w*ez>z)
        inside.extend(batch[hits.sum(1)%2==1,0])
    return np.ptp(inside) if inside else 0.

k=names.index('Fall')
panels=v[k][:,:3][f[k].reshape(-1,3)-f[k].min()].astype(float)
for name,heights in [('Mantle',[106,107,108]),('Grip',[113,114])]:
    for height in heights:
        span=overlap(v[names.index(name)][:,:3],panels,height)
        print(f'{name} samples inside hanging pleats at {height} cm span {span:.2f} cm')
        assert span>3.5, (name,height,span)
