"""Build the view behind the visitor at Garni from the terrace panorama.

site/assets/Garni.png covers about a third of the circle at the scale used in
the viewer. This lays differently scaled and mirrored mountain pieces end to
end. Each join follows the path where the two pieces agree best, and only the
broad tones are blended across it. The result starts and ends on the panorama
itself, so the two pictures meet without a seam.
"""
import numpy as np
from PIL import Image

SOURCE,OUT='site/assets/Garni.png','site/assets/Garni-around.jpg'
START=.89           # Panorama position where this picture takes over.
WIDTH=1.9814        # Its width in panorama widths. Keep in step with src/garni.js.
ROWS,OVERLAP=640,100
plate=np.asarray(Image.open(SOURCE).convert('RGB'),np.float32)
H,W,_=plate.shape

def trace(points):
    x,y=np.array(points,float).T
    return np.interp(np.arange(W),x,y)
# Read from the panorama, in pixels: where the paving ends and the ridges begin.
edge=trace([(0,544),(100,542),(200,539),(300,535),(400,530),(500,526),(600,524),(700,521),(780,519),
    (1210,520),(1300,522),(1400,525),(1500,529),(1600,533),(1700,540),(1773,544)])
skyline=trace([(0,407),(60,412),(180,431),(230,423),(300,432),(380,430),(450,413),(490,411),(520,408),(560,405),
    (590,406),(640,413),(690,420),(735,415),(780,408),(812,406),(1190,405),(1230,392),(1270,385),(1300,378),(1330,376),
    (1360,368),(1395,358),(1430,358),(1470,371),(1500,376),(1550,369),(1590,376),(1640,386),(1700,397),(1740,402),(1773,407)])
LEVEL=544.

def piece(a,b,scale=1,mirror=False):
    """Cut columns a to b, level the terrace and scale around its edge."""
    n=int((b-a)*W*scale);cols=np.clip(a*W+np.arange(n)/scale,0,W-1.001)
    rows=np.arange(ROWS)[:,None];base=np.interp(cols,np.arange(W),edge)
    y=np.clip(base+(rows-LEVEL)/scale,0,H-1.001)
    x=np.broadcast_to(cols,y.shape)
    i,j=y.astype(int),x.astype(int);u,v=(y-i)[...,None],(x-j)[...,None]
    p=(plate[i,j]*(1-v)+plate[i,j+1]*v)*(1-u)+(plate[i+1,j]*(1-v)+plate[i+1,j+1]*v)*u
    top=LEVEL+(np.interp(cols,np.arange(W),skyline)-base)*scale
    return (p[:,::-1],top[::-1]) if mirror else (p,top)

def blur(a,s):
    r=int(3*s);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    for axis in (0,1):
        pad=[(0,0)]*a.ndim;pad[axis]=(r,r)
        a=np.apply_along_axis(np.convolve,axis,np.pad(a,pad,mode='edge'),k,'valid')
    return a

def smooth_rows(a,s):
    r=int(2.5*s);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2)
    return np.apply_along_axis(lambda v:np.convolve(np.pad(v,r),k,'valid'),1,a)

def even(p,top,amount):
    """Bring the sky to one common gradient and keep its clouds."""
    sky=1/(1+np.exp((np.arange(ROWS)[:,None]-top[None]+5)/2.2))
    weight=smooth_rows(sky,130)+1e-3
    low=np.stack([smooth_rows(p[...,c]*sky,130)/weight for c in range(3)],2)
    return p+(sky*amount*np.clip(weight/60,0,1))[...,None]*(SKY[:,None]-low)

def seam(A,B):
    cost=np.abs(A-B).sum(2)+2*np.abs(np.diff(A-B,axis=1,prepend=0)).sum(2)
    cost[:,:12]+=1e4;cost[:,-12:]+=1e4;total=cost.copy();n=cost.shape[1]
    for r in range(1,ROWS):
        q=np.pad(total[r-1],3,constant_values=1e9)
        total[r]+=np.min([q[k:k+n] for k in range(7)],axis=0)
    return total

def fit(ta,tb,slack_a,slack_b):
    """Trim both pieces so the ridges leave one and enter the other together."""
    best=None;n=OVERLAP
    for i in range(0,slack_a+1,6):
        A=ta[len(ta)-n-i:len(ta)-i]
        for j in range(0,slack_b+1,6):
            d=np.abs(A-tb[j:j+n])
            # A crossing near the middle, with a similar slope, hides the join.
            score=d[n//4:3*n//4].mean()+.5*np.abs(np.diff(A[::10])-np.diff(tb[j:j+n][::10])).mean()+.006*(i+j)
            if best is None or score<best[0]:best=(score,i,j)
    return best

def join(first,second,slack_a=60,slack_b=60):
    (a,ta),(b,tb)=first,second;n=OVERLAP
    score,i,j=fit(ta,tb,max(0,min(slack_a,len(ta)-2*n)),max(0,min(slack_b,len(tb)-2*n)))
    if i:a,ta=a[:,:-i],ta[:-i]
    b,tb=b[:,j:],tb[j:]
    A,B=a[:,-n:],b[:,:n];total=seam(A,B)
    path=np.empty(ROWS,int);path[-1]=total[-1].argmin()
    for r in range(ROWS-2,-1,-1):
        lo=max(0,path[r+1]-3);path[r]=lo+total[r,lo:path[r+1]+4].argmin()
    print('join: ridge mismatch %.1f px'%score)
    mask=(np.arange(n)[None]>path[:,None]).astype(np.float32)
    out=0;low=(A,B)
    for s in (1.5,5,16):              # fine detail cuts sharply, tones blend widely
        soft=blur(mask,s)[...,None];smooth=(blur(low[0],s),blur(low[1],s))
        out=out+(low[0]-smooth[0])*(1-soft)+(low[1]-smooth[1])*soft;low=smooth
    ramp=np.linspace(0,1,n)[None,:,None];ramp=ramp*ramp*(3-2*ramp)
    out=out+low[0]*(1-ramp)+low[1]*ramp
    m=mask[int(min(ta[-n:].min(),tb[:n].min()))]
    return np.concatenate([a[:,:-n],out,b[:,n:]],1),np.concatenate([ta[:-n],ta[-n:]*(1-m)+tb[:n]*m,tb[n:]])

# Common sky: the average colour above the ridges in each row.
clear=np.arange(ROWS)[:,None]<skyline[None]-8
clear[:,:int(.12*W)]=False;clear[:,int(.41*W):int(.70*W)]=False
count=clear.sum(1);SKY=(plate[:ROWS]*clear[...,None]).sum(1)/np.maximum(count,1)[:,None]
good=np.flatnonzero(count>60);SKY[good[-1]:]=SKY[good[-1]]
SKY=np.stack([np.convolve(np.pad(SKY[:,c],12,mode='edge'),np.ones(25)/25,'valid') for c in range(3)],1)

def fixed(a,b,rising):
    """The panorama itself at the outer end, easing into the common sky."""
    p,t=piece(a,b)
    if rising:                        # The terrace edge falls to LEVEL by itself here.
        c=slice(int(a*W),int(a*W)+p.shape[1]);p,t=plate[:ROWS,c],skyline[c]
    ramp=np.linspace(0,1,p.shape[1]);ramp=ramp*ramp*(3-2*ramp)
    return even(p,t,(ramp if rising else ramp[::-1])[None]),t
def cut(a,b,s,m):
    p,t=piece(a,b,s,m);return even(p,t,1),t
# Positions avoid the temple and the sun. Each scale brings the ridge to the
# height of its neighbour, so the ranges continue across the joins.
image=fixed(START,1,True)
for a,b,s,m in [(.105,.415,1.25,False),(.69,.985,1.03,False),(.105,.415,1.31,False),
    (.69,.985,.98,True),(.105,.415,1.18,True),(.69,.985,1.02,False)]:
    image=join(image,cut(a,b,s,m))
image=join(image,fixed(.70,1,False))[0]
target=int(round(WIDTH*W));print('size',image.shape,'target',target,'stretch',round(target/image.shape[1],3))
assert .9<target/image.shape[1]<1.12,'Change the pieces'
image=np.asarray(Image.fromarray(np.uint8(np.clip(image+.5,0,255))).resize((target,ROWS),Image.LANCZOS))
Image.fromarray(image).save(OUT,quality=88,optimize=True)
