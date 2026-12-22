"""Match the size of each free digit to its curled counterpart, in cm.

Use fixed guides in both poses so a change to a cage cannot also move its
measuring system. The left guides follow the centre lines from hands.py
after the museum image fit. They are model coordinates, not a scan.
"""
import numpy as np
from right_hand import cast_right, digits, frame, origin, repose, unit, world
from sculpt import spline

LABELS=('little','ring','middle','index','thumb')
SECTIONS=(5.6,3.35,1.15)
LEFT=np.array([
    [(48.8268, 123.457102, 36.425297),
     (48.007278, 117.926592, 39.191278),
     (47.616825, 115.820632, 39.120508),
     (47.372779, 114.951278, 36.868681),
     (46.978067, 114.215463, 34.106002),
     (46.321622, 114.125812, 30.775508),
     (46.043442, 114.958067, 29.680007)],
    [(46.146301, 123.394879, 36.57447),
     (45.423462, 118.234556, 39.162759),
     (45.090489, 115.349318, 39.441384),
     (45.059348, 114.08635, 37.055557),
     (44.710813, 113.387654, 34.182416),
     (44.056584, 114.249442, 30.459026),
     (43.737898, 115.542195, 29.278343)],
    [(43.462055, 123.344675, 36.718229),
     (42.756641, 118.229454, 39.284577),
     (42.383268, 114.576211, 39.862249),
     (42.481519, 112.867261, 37.436976),
     (42.165555, 112.127881, 34.505097),
     (41.456393, 113.499617, 30.586529),
     (41.204441, 115.280015, 29.265365)],
    [(40.485681, 123.065355, 36.900764),
     (39.959152, 118.29813, 39.220916),
     (39.459313, 114.848154, 39.787285),
     (39.094335, 112.497623, 39.123554),
     (38.948823, 111.229881, 38.192546),
     (39.078313, 109.811223, 37.174286),
     (39.348117, 108.914514, 35.985571)],
    [(42.41083, 125.764574, 33.0128),
     (39.889192, 124.156319, 32.643596),
     (37.849647, 120.92575, 33.318467),
     (36.972255, 118.370878, 33.414108),
     (36.182044, 115.860249, 33.29495),
     (35.396472, 113.208978, 32.975361),
     (35.072975, 111.467008, 32.833453)],
])
# Fixed guides for the resting hand in its own orthonormal frame.
RIGHT=world(np.array(digits)[:,:,:3].reshape(-1,3))
repose(RIGHT)
RIGHT=((RIGHT-origin)@unit(frame).T).reshape(5,-1,3)

def chord(triangles,point,direction):
    """Ray/triangle intersections either side of a point inside the skin.
    Keep the first exit in each direction to exclude adjacent fingers."""
    a,b,c=triangles.transpose(1,0,2)
    e1,e2=b-a,c-a
    h=np.cross(direction,e2)
    d=(e1*h).sum(1)
    u=point-a
    q=np.cross(u,e1)
    inv=np.divide(1.,d,out=np.zeros_like(d),where=np.abs(d)>1.e-14)
    x=(u*h).sum(1)*inv
    y=(q@direction)*inv
    t=(e2*q).sum(1)*inv
    t=t[(x>=0)&(y>=0)&(x+y<=1)]
    return -t[t<0].max(),t[t>0].min()

def measure(p,f,left):
    if not left:p=(p-origin)@unit(frame).T
    guides=LEFT if left else RIGHT
    # Corresponding free segments in the curled and extended poses.
    starts=(3,3,3,2,3) if left else (0,0,0,1,1)
    triangles=p[f]
    result=[]
    for j,line in enumerate(guides):
        near=triangles[np.abs(triangles[:,0]-line[-1]).max(1)<17]
        path=spline(np.linspace(0,1,(len(line)-1)*50+1),line)
        tangent=unit(np.gradient(path,axis=0))
        steps=np.linalg.norm(np.diff(path,axis=0),axis=1)
        tip=chord(near,path[-1],tangent[-1])[1]
        arc=np.r_[np.cumsum(steps[::-1])[::-1],0]+tip
        row=[arc[starts[j]*50]]
        for distance in SECTIONS:
            def at(samples):
                return np.array([np.interp(distance,arc[::-1],a[::-1]) for a in samples.T])
            centre=at(path)
            axis=unit(at(tangent))
            across=[1,0,0] if left else [0,1,0]
            if j==4:across=[0,0,1]
            depth=unit(np.cross(axis,across))
            across=np.cross(depth,axis)
            local=near[np.abs(near[:,0]-centre).max(1)<3.8]
            diameters=[sum(chord(local,centre,d)) for d in (across,depth)]
            # The ring finger turns into the grip. Orient the wider
            # dimension across the extended digit, keeping both sizes.
            if j==1 and left:diameters.sort(reverse=True)
            row.extend(diameters)
        result.append(row)
    return np.array(result)

def match(quality,left,initial):
    """Compensate for tessellation and registration differences across LODs.
    Length moves along the finger. Radii change only normal to its axis."""
    target=measure(left[0],left[2],True)
    controls=np.array(digits)
    mesh=initial
    for _ in range(18):
        delta=target-measure(mesh[0],mesh[2],False)
        if np.abs(delta).max()<.00005:return mesh
        for j,line in enumerate(controls):
            steps=np.linalg.norm(np.diff(line[:,:3],axis=0),axis=1)
            arc=np.r_[np.cumsum(steps[::-1])[::-1],0]+line[-1,3]*1.014
            start=1 if j>=3 else 0
            ratio=np.clip((line[:,0]-line[start,0])/(line[-1,0]-line[start,0]),0,1)
            line[:,0]+=.77*delta[j,0]*ratio
            offsets=np.r_[SECTIONS[::-1],9.24]
            a=np.interp(arc,offsets,np.r_[delta[j,[5,3,1]],0])
            b=np.interp(arc,offsets,np.r_[delta[j,[6,4,2]],0])
            if j==4:a,b=b*.9,a*.86
            line[:,3]+=.4*a
            line[:,4]+=.475*b
        mesh=cast_right(quality,controls)
    raise ValueError(f'Finger dimensions failed to converge at {quality}: {delta}')
