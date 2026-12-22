"""Round the angle where the jaw turns into the throat.

Unwrap the joint along diagonal rays pointing down and out. Each ray
intersects the underside of the jaw and the side of the neck without
foreshortening either one. Keep the two fragment IDs for the evidence view.
"""
import numpy as np
from dense import render,sample,blur
from sculpt import unit,smooth

def close_chin(groups,scale):
    """Close the small oval at the lowest latitude of the head.

    Connect the front and rear arcs across the short axis. The shared
    rim already carries the normals for the rounded underside.
    """
    i=next(i for i,row in enumerate(groups) if row[0]=='Head')
    name,p,n,f=groups[i]
    width=round(350*scale)
    assert tuple(f[0])==(0,1,width)
    left,right=0,width-1
    strip=[]
    while right-left>1:
        if left+right<width:
            strip.append((left,right,left+1))
            left+=1
        else:
            strip.append((left,right,right-1))
            right-=1
    cap=(np.array(strip)+round(width/4))%width
    a,b,c=p[cap].transpose(1,0,2)
    assert np.all(np.cross(b-a,c-a)[:,1]<0)
    groups[i]=(name,p,n,np.vstack((f,cap)))

def blend_jaw(groups):
    parts={k:(p,n,f) for k,p,n,f in groups if k in ('Head','Neck')}
    if len(parts)<2:return
    width,pad,height,scale=1152,32,736,24.
    az=width/(2*np.pi)
    surfaces=[]
    for p,n,f in parts.values():
        x,y,z=(p-[2.04,204,1.32]).T
        r=np.hypot(x,z)
        theta=np.arctan2(x,z)
        uv=np.stack([theta*az+width/2+pad,(r+y+6)*scale],axis=1)
        verts=np.c_[uv,r-y]
        # Duplicate triangles that straddle the back meridian.
        use=f[(y[f].max(1)>-11)&(y[f].min(1)<10)]
        seam=np.ptp(uv[use,0],axis=1)>width/2
        extra=verts[use[seam].ravel()].copy()
        extra[extra[:,0]<width/2,0]+=width
        faces=np.vstack([use[~seam],len(p)+np.arange(2*len(extra)).reshape(-1,3)])
        coords=np.vstack([verts,extra,extra-[width,0,0]])
        field=render(coords,faces,np.ones(len(coords)),width+2*pad,height)[0]
        field[:,:pad]=field[:,width:width+pad]
        field[:,-pad:]=field[:,pad:2*pad]
        surfaces.append((field,uv,theta,r,y))
    H,N=[s[0] for s in surfaces]
    # Round only the angle itself. The jawline remains visible in profile.
    gap=np.abs(H-N)
    union=np.maximum(H,N)+np.maximum(0,2.42-gap)**2/9.68
    union=blur(union,5)
    dv,da=np.gradient(union)
    for (p,n,_),(_,uv,a,r,y) in zip(parts.values(),surfaces):
        idx=np.flatnonzero((y>-6.2)&(y<6.9)&(r>5.1)&(r<10.7))
        local=uv[idx]
        d=r[idx]-y[idx]
        diff=sample(gap,local)
        dz=sample(union,local)-d
        weight=smooth((2.37-diff)/1.29)*smooth((1.63-dz)/.7)
        weight*=smooth((y[idx]+6.2)/1.8)*smooth((6.9-y[idx])/1.4)
        weight*=smooth((10.7-r[idx])/1.19)*smooth((r[idx]-5.1)/1.39)
        k=weight>0
        idx=idx[k]
        weight=weight[k,None]
        local=local[k]
        s,c=np.sin(a[idx]),np.cos(a[idx])
        # A thin overlap avoids two coincident tessellations while letting
        # both cast surfaces turn towards the same tangent plane.
        move=.5*np.minimum(dz[k],.88)*.96
        p[idx]+=weight*move[:,None]*np.c_[s,-np.ones_like(s),c]
        slope=scale*sample(dv,local)
        turn=az*sample(da,local)/r[idx]
        normal=unit(np.c_[s*(1-slope)-c*turn,-1-slope,c*(1-slope)+s*turn])
        n[idx]=unit(n[idx]+weight*(normal-n[idx]))

def seat_ringlets(groups,scale):
    """Carry the two small spirals across the rounded joint under the ears."""
    parts={k:(p,n,f) for k,p,n,f in groups if k in ('Head','Neck','Hair')}
    if len(parts)!=3:return
    centre=[2.04,204.,1.32]
    def polar(p):
        x,y,z=(p-centre).T
        return np.c_[np.arctan2(x,z)*210+680,(y+9)*26,np.hypot(x,z)]
    def skin(name):
        p,n,f=parts[name]
        q=polar(p)
        keep=(np.ptp(q[f,0],axis=1)<300)&(q[f,1].max(1)>30)
        return render(q,f[keep],np.ones(len(p)),1360,500)[0]
    field=blur(np.maximum(skin('Head'),skin('Neck')),2)
    p,n,f=parts['Hair']
    def count(x):return round(x*scale)
    length=count(32)*(count(119)+1)
    block=length+count(32)*(count(82)+1)+count(18)*(count(49)+1)
    for side in range(1,3):
        start=len(p)-block*side
        strand=p[start:start+length]
        q=polar(strand)
        radius=sample(field,q[:,:2])
        along=np.linspace(0,1,count(119)+1)
        # Fit the ridge line, keeping the underside inside the bronze.
        rise=(q[:,2]-radius).reshape(len(along),-1).max(1)
        lift=np.maximum(0,.56-rise)*smooth((.45-along)/.124)*smooth((along-.012)/.055)
        for _ in range(4):lift[1:-1]=.5*lift[1:-1]+.25*(lift[:-2]+lift[2:])
        dr=lift.repeat(count(32))
        strand[:,[0,2]]+=(strand[:,[0,2]]-np.array(centre)[[0,2]])*(dr/q[:,2])[:,None]
        local=f[(f[:,0]>=start)&(f[:,0]<start+length)]-start
        normals=np.zeros_like(strand)
        a,b,c=strand[local].transpose(1,0,2)
        face=np.cross(b-a,c-a)
        for i in local.T:np.add.at(normals,i,face)
        n[start:start+length]=unit(normals)
