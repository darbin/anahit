"""Refine 3D coordinates in registered orthographic photographs.
The front view retains its fixed overhead light. Each additional view
uses one estimate of lighting shared by its two untextured renders.
Neither a texture nor a screen-space warp is used in the scored rendering.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

W,H=473,600
STUDY='--study' in sys.argv
PLATES=Path('qa/trial' if STUDY else 'qa/plates')
REPORTS=PLATES if STUDY else Path('docs')
ORIGIN=np.array([1.4,200.7,2.])
PARTS=['Head','Lip','Void','Hair','Ear','Return','Neck','Inlay','InlayIris','InlayCore']
PROFILE=np.array([[411,973],[423,968],[440,964],[455,961],[468,960],[482,960],[494,958],[508,954],[522,949],[535,945],[548,941],[558,937],[565,935],[571,935],[576,936],[580,939],[584,944],[586,961],[590,968],[596,971],[603,971],[609,970],[613,972],[617,979],[620,984],[624,980],[629,978],[633,979],[641,988],[647,990],[656,986],[665,984],[670,984],[678,988],[686,995],[692,1002],[696,1009],[700,1022]],float)

def blur(a,r):
    if not r:return a
    for axis in (0,1,0,1):
        a=np.swapaxes(a,axis,0)
        c=np.cumsum(np.pad(a,[(r+1,r),(0,0)],'edge'),axis=0,dtype='d')
        a=np.swapaxes((c[2*r+1:]-c[:-2*r-1])/(2*r+1),0,axis)
    return a

def sample(a,xy):
    h,w=a.shape
    x,y=np.clip(xy-.5,0,[w-1.001,h-1.001]).T
    i=x.astype(int);j=y.astype(int)
    u=x-i;v=y-j
    return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v

def render(points,faces,parts,width=W,height=H):
    a,b,c=faces.T
    normals=np.cross(points[b]-points[a],points[c]-points[a])
    n=np.zeros_like(points)
    for i in (a,b,c):np.add.at(n,i,normals)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-10)
    payload=f'{width} {height} {len(points)} {len(faces)}\n'.encode()+np.c_[points,n,parts].astype('f').tobytes()+faces.astype('I').tobytes()
    raw=subprocess.check_output(['tools/raster'],input=payload)
    return np.frombuffer(raw,'f').reshape(height,width,5).astype(float).transpose(2,0,1)

L=(-.07,-.868,.49)
def light(buf):
    z,x,y,k,part=buf
    # Approximate overhead key with a small frontal fill. Test the shadow
    # cast by the brow, nostrils and lips using the front depth buffer.
    lum=L[0]*x+L[1]*y+L[2]*k
    shade=np.ones_like(z)
    for i in range(2,49,2):
        dz=np.roll(z,(i,round(i*.081)),axis=(0,1))-z-.565*i
        shade=np.minimum(shade,np.clip(1-(dz-1)/(3+.18*i),.05,1))
    shade=blur(shade,1)
    return np.where((part==3)|(part==0),4.,11+136*np.maximum(lum,0)*shade+28*k+36*np.maximum(0,(lum+k)/1.727)**28*shade)

def mask():
    # Fixed evaluation window, in reference pixels. Includes both empty
    # sockets, the nose, lips, cheeks, forehead and chin. Excludes the neck.
    roi=Image.new('L',(W,H))
    ImageDraw.Draw(roi).polygon([(99,208),(119,167),(164,131),(211,109),(264,136),(306,163),(330,210),(338,272),(320,331),(297,378),(258,419),(221,436),(181,435),(142,416),(113,376),(94,315),(89,252)],fill=1)
    return np.array(roi,dtype=bool)

# Measured outline of the openings in the Prins image. Preserve the asymmetric
# inner corners even where a dark cast shadow continues up into the brow.
SOCKETS=[
    ([126,130,136,142,148,154,160,166,172,178,183,185],
     [232,227,220,216,212,211,211,213,216,220,225,230],
     [233,234,237,239,240,239,238,237,235,232,231,230]),
    ([243,247,252,258,264,270,276,282,288,294,300,304],
     [230,226,221,217,216,215,214,216,219,225,231,236],
     [231,233,235,238,239,240,241,241,240,238,237,236])]
def socket_mask():
    xx,yy=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5)
    return np.logical_or.reduce([(xx>=x[0])&(xx<x[-1])&(yy>=np.interp(xx,x,top))&(yy<np.interp(xx,x,base)) for x,top,base in SOCKETS])

def project_lids(points,buf,strength):
    # Recover the actual visible contour from triangles. Spread deviations
    # over the lids and surrounding skin. Subsequent views use the same mesh.
    yy,xx=np.mgrid[:H,:W]
    for x,top,base in SOCKETS:
        valid=(buf[4]==3)&(yy>=199)&(yy<250)&(xx>x[0]-12)&(xx<x[-1]+12)
        col=np.flatnonzero(valid.any(0))
        if len(col)<20:continue
        high=valid[:,col].argmax(0)
        low=H-valid[::-1,col].argmax(0)
        pos=col+.5
        xc=(pos-col[0])*(x[-1]-x[0])/(1+col[-1]-col[0])+x[0]
        active=(points[:,0]>x[0]-26)&(points[:,0]<x[-1]+26)&(points[:,1]>172)&(points[:,1]<269)&(points[:,2]>51)
        u,v,z=points[active].T
        def at(a):
            a=np.convolve(np.pad(a,(7,7),'edge'),np.hanning(15)/7,'valid')
            return np.interp(u,pos,a)
        p,q=at(high),at(low)
        w=np.clip((v-p)/np.maximum(1,q-p),0,1)
        dv=(1-w)*at(np.interp(xc,x,top)-high)+w*at(np.interp(xc,x,base)-low)
        fade=np.exp(-((u-u.clip(pos[0],pos[-1]))/11)**2-((v-v.clip(p,q))/15)**2)
        wt=fade*np.clip((z-51)/34,0,1)*strength
        points[active,0]+=wt*at(xc-pos).clip(-5,5)
        points[active,1]+=wt*dv.clip(-5,5)

# Centerlines from the Prins frontal view. Each station carries a half-width
# and a height above the curved bronze. The two wisps have different turns.
LOCKS=[
    [[213,79,3.1,0],[211,89,3.3,1.0],[206,98,2.8,1.7],[196,104,2.5,1.85],
     [182,106,3.25,2.0],[172,111,3.35,2.05],[166.7,118,3.0,1.95],
     [165.7,126,2.5,1.77],[169,134,2.3,1.48],[176,138,.25,.06]],
    [[218,79,3.0,0],[221,91,3.2,1.1],[228,101,2.8,1.33],[240,107,3.0,1.65],
     [252,111,3.4,1.94],[256.9,117,3.7,2.26],[257.4,124,3.82,2.24],
     [254.3,132,3.4,1.97],[246,137,2.4,1.57],[238,137.5,1.34,1.02],[235,136,.18,.09]]]
def fit_locks(points,part,tri,sections):
    from sculpt import spline
    # Sample *skin only*, so the old sweep never lifts a strand off the head.
    skin=render(points[:len(part)],tri[part[tri[:,0]]==1],part)[0]
    hair=np.flatnonzero(part==4)
    for trace,(start,count,width) in zip(LOCKS,sections):
        ids=hair[start:start+count].reshape(-1,width)
        x,y,r,h=spline(np.linspace(0,1,len(ids)),trace).T[:,:,None]
        dx,dy=np.gradient(x,axis=0),np.gradient(y,axis=0)
        l=np.hypot(dx,dy)
        a=2*np.pi*np.arange(width)/width
        c=np.cos(a)
        X=x+r*c*dy/l
        Y=y-r*c*dx/l
        Z=sample(skin,np.c_[X.ravel(),Y.ravel()]).reshape(ids.shape)
        assert Z.min()>30
        # Elliptical section with an off-centre chased line down the crest.
        Z+=h*(1.21*np.sin(a)-.19-.23*np.exp(-((c-.29)/.20)**2))-.76*np.exp(-((y-79)/10)**2)
        points[ids]=np.stack([X,Y,Z],-1)

# The two lid mouldings are independently traced from medial to lateral
# canthus. Rebuild the thickness from the open edge out to the orbital skin.
LID_EDGES=[
  [[0,186,226],[8,181,215],[20,171,207],[40,157,201],[50,149,200.7],
   [65,138,204],[73,132,209],[83,126,219],[90,123.4,227],[95,121,234],[98,120,238]],
  [[0,239,230],[8,242,222],[20,249,216],[40,262,207.5],[50,270,206],
   [65,283,208.5],[73,291,213],[83,301,222],[90,307,230],[95,311,236],[98,313,241]]]
def fit_lids(points,part,grids):
    from sculpt import profile
    for trace,(start,h,w) in zip(LID_EDGES,grids):
        ids=np.flatnonzero(part==1)[start:start+h*w].reshape(h,w)
        inner=points[ids[0]]
        outer=points[ids[-1]]
        along=np.linspace(0,98,w)
        xy=np.stack(profile(along,trace),1)
        v=np.linspace(0,1,h)[:,None]
        points[ids,:2]=inner[None,:,:2]+v[...,None]*(xy-inner[:,:2])[None]
        middle=np.sin(np.pi*along/98)**.58
        # Roll from a sharp lip into a full rounded crest and a short return.
        tip=inner[:,2]
        dz=np.clip(outer[:,2]-tip,-5.5,6)
        points[ids,2]=tip+dz*v**2+(2.8+2.25*middle)*np.sin(np.pi*v**.83)

def finish_orbits(points,part):
    x,y,z=points[:len(part)].T
    # Preserve the short recess beneath the lateral brow. The temple side
    # stops abruptly, while its inner end merges with the arch of the orbit.
    skin=(part==1)&(z>60)
    u=x[skin];v=y[skin]
    ridge=np.interp(u,[116,124,134,142,148],[199,196,193.5,192,192])
    fade=np.clip((u-114)/7,0,1)*np.clip((149-u)/5,0,1)
    notch=fade*np.exp(-((v-ridge)/4.4)**2)
    z[skin]-=2.3*notch
    z[skin]+=1.2*np.exp(-((u-128)/19)**2-((v-206)/7.4)**2)
    z[skin]+=1.15*np.exp(-((u-294)/18)**2-((v-205)/8.8)**2)

def settle_rims(pts,predicted,vertical):
    # On a steep temple edge, horizontal distances constrain the rim better
    # than vertical distances alone. Solve small corrections in both axes.
    # Smooth adjacent rows and columns to avoid stamping a pixel grid into
    # the mesh. Reproject the hollow surface between steps.
    Y,X=np.mgrid[:H,:W]
    sockets=socket_mask()
    for lo,hi in [(107,212),(212,327)]:
        m=(Y>194)&(Y<250)&(X>lo)&(X<hi)
        def limits(field):
            a=field&m
            if not vertical:a=a.T
            ok=a.any(axis=0)
            return np.flatnonzero(ok),a[:,ok].argmax(0),len(a)-a[::-1,ok].argmax(0)
        x,h1,l1=limits(sockets)
        x2,h2,l2=limits(predicted)
        keep=(pts[:,0]>lo)&(pts[:,0]<hi)&(pts[:,1]>181)&(pts[:,1]<263)&(pts[:,2]>44)
        u,w,z=pts[keep].T
        if not vertical:u,w=w,u
        def curve(a):
            k=np.exp(-np.arange(-5,6)**2/3.)
            return np.interp(u,x+.5,np.convolve(np.pad(a,(5,5),'edge'),k/k.sum(),'valid'))
        p,q=curve(h1),curve(l1)
        dh,dl=curve(h1-np.interp(x,x2,h2)),curve(l1-np.interp(x,x2,l2))
        wt=np.clip((w-p)/np.maximum(q-p,1),0,1)
        fade=np.exp(-((w-w.clip(p,q))/7)**2-((u-u.clip(x[0],x[-1]))/5)**2)*np.clip((z-44)/45,0,1)
        if not vertical:fade*=np.exp(-((w-np.where(w<(p+q)/2,p,q))/4)**2)
        pts[keep,int(vertical)]+=fade*((1-wt)*dh+wt*dl).clip(-1.3,1.3)*(.49 if vertical else .31)

def polish_skin(p,faces,quality):
    # Vary smoothing in physical units across resolutions. A vertex in the
    # lateral cheek cannot inherit the relief of corrosion in a photograph.
    # Exclude the lid flanges, brow, nose, philtrum and lip seam.
    x,y,z=p.T
    a=np.abs(x-210)
    cheek=np.clip((a-31)/36,0,1)*np.clip((y-239)/26,0,1)*np.clip((446-y)/31,0,1)
    temple=np.clip((a-83)/32,0,1)*np.clip((y-98)/37,0,1)*np.clip((313-y)/54,0,1)
    eye=np.exp(-((a-62)/45)**6-((y-221)/41)**6)
    brow=np.clip((182-y)/27,0,1)*np.clip((y-100)/17,0,1)
    weight=np.maximum.reduce([cheek,temple,.72*brow])*(1-eye)*np.clip((z-8)/49,0,1)
    n=len(p)
    src=faces.ravel()
    dst=faces[:,[1,2,0]].ravel()
    src,dst=np.r_[src,dst],np.r_[dst,src]
    keep=weight[src]>.001
    src,dst=src[keep],dst[keep]
    weight[weight<=.001]=0
    norm=np.maximum(1,np.bincount(src,minlength=n))[:,None]
    for _ in range(round(19*{'web':1,'lite':.58,'master':1.65}[quality]**2)):
        updated=np.stack([np.bincount(src,v[dst],minlength=n) for v in p.T],1)/norm
        p+=(updated-p)*(.63*weight[:,None])

def refine(groups,report,quality,anchors,axes,indices,seeds,forelocks):
    parts=[];vertices=[];faces=[];start=0;selected=[]
    for name,p,n,f in groups:
        if name not in PARTS:continue
        selected.append((p,n,f));vertices.append(p-ORIGIN)
        faces.append(f+start);start+=len(p)
        parts.append(np.full(len(p),PARTS.index(name)+1))
    part=np.concatenate(parts);tri=np.concatenate(faces)
    # The optional inlays follow the lids through every deformation. Omit
    # them from the fitting buffers, just as in the default museum view.
    tri=tri[part[tri[:,0]]<=7]
    complete_tri=tri
    # Match the estimated surviving portion of the neck. Leave hair, ears,
    # forehead and the rest of the head intact in the comparisons.
    if 'Neck' in [name for name,*_ in groups]:
        neck=part[tri[:,0]]==7
        x,y,z=(np.vstack(vertices)[tri[neck]].mean(1)+ORIGIN).T
        def ramp(t):
            t=t.clip(0,1)
            return t*t*(3-2*t)
        base=193.9+4.2*ramp((x-1.5)/13.9)+9.5*ramp((-x-2.1)/6.1)
        keep=~neck
        keep[neck]=y>base
        tri=tri[keep]
    def camera(name):
        a,b,c,s,x,y=report[name]['camera']
        r=axes(a,b,c)
        return np.array([*r,-np.cross(*r)])*s,np.array([x,y,0])
    A,offset=camera('Prins');B,side=camera('MuseumProfile')
    points=np.vstack([*vertices,anchors])@A.T+offset
    inv=np.linalg.inv(A.T)
    target=np.array(Image.open('site/assets/prins.jpg').convert('L'),float)
    roi=mask()
    def raster():return render(points[:start],tri,part)
    def evaluate(frame,field=roi,ref=target):
        err=np.abs(frame[field]-ref[field])
        return {'mae':round(float(err.mean()),3),'rmse':round(float(np.mean(err**2)**.5),3),'within10':round(float(np.mean(err<=10)),4)}
    buf=raster()
    initial=light(buf)
    first=buf[4]==3
    original=np.vstack(vertices) if quality=="web" else None
    # Match a traced profile without changing front-view image coordinates.
    # Move along the front sight line, not in the screen plane.
    def correct_profile(amount):
        s=(points-offset)@inv@B.T+side
        x,y=s[:,:2].T
        i=np.rint(y).astype(int).clip(0,799)
        edge=np.full(800,1500.)
        valid=part<=2
        np.minimum.at(edge,i[:start][valid],x[:start][valid])
        rows=np.arange(800);ok=edge<1200
        edge=np.interp(rows,rows[ok],edge[ok])
        wanted=np.interp(rows,*PROFILE.T)
        taper=np.clip((rows-410)/20,0,1)*np.clip((701-rows)/20,0,1)
        raw=np.clip(wanted-edge,-12,12)*taper
        delta=np.convolve(raw,np.exp(-np.arange(-15,16)**2/55)/13.1,'same')
        spread=51-27*np.exp(-((y-555)/40)**2)
        keep=np.exp(-((points[:,0]-205)/spread)**2)*np.clip((points[:,2]-22)/52,0,1)
        points[:,2]+=amount*np.interp(y,rows,delta)*keep/(inv@B.T)[2,0]
    correct_profile(.67)
    buf=raster()
    # Regularized optical flow on the rendered luminance. Move real vertices
    # with each incremental fit, then rasterize again so occlusions change.
    weight=blur(roi*1.,10)
    Y,X=np.mgrid[:H,:W]
    hair=((Y<180)&(Y>30)&(X>65)&(X<384))|((Y>150)&(Y<302)&(X>43)&(X<412))
    support=np.maximum(weight,.68*blur(hair*1.,12))
    falloff=np.clip((points[:,2]+12)/88,0,1)

    for radius,window in [(4,12),(3,10),(2,8),(1,7)]:
        src=blur(light(buf),radius);dst=blur(target,radius)
        sy,sx=np.gradient(src);ty,tx=np.gradient(dst)
        gx=.5*(sx+tx);gy=.5*(sy+ty)
        residual=np.clip(src-dst,-65,65)
        def avg(a):return blur(a,window)
        penalty=1.3+15/(radius+1)**2
        xx=avg(gx*gx)+penalty;yy=avg(gy*gy)+penalty
        xy=avg(gx*gy);rx=avg(gx*residual);ry=avg(gy*residual)
        det=xx*yy-xy**2
        vx=(yy*rx-xy*ry)/det;vy=(xx*ry-xy*rx)/det
        alpha=.39*support/np.sqrt(1+(vx*vx+vy*vy)/(radius+.8)**2)
        move=np.stack([sample(blur(alpha*v,max(6,window)),points[:,:2]) for v in (vx,vy)],axis=1)
        points[:,:2]+=move*falloff[:,None]
        buf=raster()
    correct_profile(.22)
    buf=raster()
    # Project a coarse correction into 3D from all four gallery photographs.
    # Only displace the visible side. Keep the forehead, cheek and nose free
    # to change in depth without shifting the measured front contours.
    from angles import views, photo, projection, area, FACE, HAIR, basis
    from registration import camera as solve
    for key,ids,obs,prior,tol in views():
        if key.startswith('Museum'):continue
        current=(points-offset)@inv
        _,_,pose=solve(current[start:][ids],obs,prior,tol)
        R,o=projection(pose,axes)
        ref=photo(key).convert('L')
        w,h=ref.size
        image=np.array(ref,float)
        coords=current@R.T+o
        frame=render(coords[:start],tri,part,w,h)
        z,nx,ny,nz,mat=frame
        field=area(ref.size,FACE[key])|area(ref.size,HAIR[key])
        gate=blur(field*1.,10)
        F=basis(frame,key)
        good=field&(mat>0)&(mat!=3)
        lamps=np.linalg.lstsq(F[good][::5],image[good][::5],rcond=None)[0].clip([6,0,15,0],[130,95,210,180])
        shaded=np.where(mat==0,17,np.where(mat==3,6,(F@lamps).clip(0,255)))
        r=4
        src=blur(shaded,r);dst=blur(image,r)
        sy,sx=np.gradient(src);ty,tx=np.gradient(dst)
        gx=.5*(sx+tx);gy=.5*(sy+ty)
        residual=np.clip(src-dst,-80,80)
        def avg(a):return blur(a,11)
        xx,yy,xy=avg(gx*gx)+.85,avg(gy*gy)+.85,avg(gx*gy)
        rx,ry=avg(gx*residual),avg(gy*residual)
        det=xx*yy-xy**2
        vx=(yy*rx-xy*ry)/det;vy=(xx*ry-xy*rx)/det
        alpha=.67*gate/np.sqrt(1+(vx*vx+vy*vy)/6**2)
        move=np.stack([sample(blur(alpha*v,9),coords[:,:2]) for v in (vx,vy)],1)
        visible=sample(blur((mat>0)*1.,5),coords[:,:2])
        # Smooth the visibility gate across cast shadows and occlusions.
        # A hard depth test would emboss the silhouette into the cheek.
        visible*=np.clip((coords[:,2]+20)/170,0,1)**2
        motion=move@np.linalg.inv(R.T)[:2]@A.T
        motion[:,:2]*=.37
        points+=motion*visible[:,None]
    # Match the visible silhouette in the three-quarter side view. The front
    # image stays registered while this step adjusts lip and chin projection.
    side_trace=np.array([[178,120],[204,108],[234,96],[270,105],[309,86],[356,62],[379,54],[395,63],[402,86],[428,86],[446,96],[458,86],[465,85],[480,90],[496,86],[515,80],[532,86],[545,96],[555,122],[570,174]])
    for key,ids,obs,prior,tol in views():
        if key!='Side':continue
        current=(points-offset)@inv
        _,_,pose=solve(current[start:][ids],obs,prior,tol)
        R,o=projection(pose,axes)
        coords=current@R.T+o
        face=part<=2
        rows=np.arange(785)
        index=np.rint(coords[:start,1]).astype(int).clip(0,784)
        edge=np.full(785,1000.)
        np.minimum.at(edge,index[face],coords[:start,0][face])
        good=edge<300
        diff=np.interp(rows,*side_trace.T)-np.interp(rows,rows[good],edge[good])
        taper=np.clip((rows-165)/42,0,1)*np.clip((558-rows)/25,0,1)
        dz=np.convolve(diff.clip(-18,18)*taper,np.hanning(61)/30,'same')
        weight3d=np.exp(-((points[:,0]-198)/47)**2)*np.clip((points[:,2]-31)/66,0,1)
        points[:,2]+=.95*weight3d*np.interp(coords[:,1],rows,dz)/(inv@R.T)[2,0]
    buf=raster()
    # Recover shallow relief from shading with a smoothness prior. This is
    # an estimate: a shadow and a patch of dark patina can have the same value.
    for r in (20,18,16,15,14,12,10,9,8,7,6,5,4):
        z,nx,ny,nz,material=buf
        image=light(buf)
        dot=nx*L[0]+ny*L[1]+nz*L[2]
        reliability=weight*np.clip((nz-.17)/.38,0,1)*np.clip((dot-.05)/.26,0,1)*(material<=2)
        residual=np.clip(blur(target-image,2),-47,47)*reliability
        # n = normalize(-dz/dx, -dz/dy, 1). Negative divergence is the
        # adjoint of the image gradient for a small depth displacement.
        dx=-(L[0]-nx*dot)*nz
        dy=-(L[1]-ny*dot)*nz
        grad=np.gradient(dx*residual,axis=1)+np.gradient(dy*residual,axis=0)
        step=blur(-grad,r)*r*r*.008
        points[:,2]+=sample(blur(2*np.tanh(step/2),max(4,r//2)),points[:,:2])*falloff**2
        buf=raster()

    # Bring drift back under control at the identifiable feature boundaries.
    xy=points[start:start+30,:2].copy()
    error=np.array(report['Prins']['observed'])-xy
    def K(a,b):
        return np.exp(-((a[:,None]-b[None])**2).sum(2)/(2*24**2))
    coef=np.linalg.solve(K(xy,xy)+np.eye(len(xy))*.074,error)
    lock=np.maximum(falloff,np.clip((points[:,2]+38)/58,0,1))
    for j in range(0,len(points),8192):
        sl=slice(j,j+8192)
        u=K(points[sl,:2],xy)@coef
        points[sl,:2]+=lock[sl,None]*u/np.sqrt(1+(u*u).sum(1,keepdims=True)/235.)
    for strength in (.86,.51):
        project_lids(points,raster(),strength)
    # Cross-check the depth of the fitted rims, cheek turns and curls against
    # the remaining views. Solve along the front camera rays, constraining
    # the displacement to a smoothly varying field within the head.
    from registration import kernel
    current=(points-offset)@inv
    controls=current[start:]
    cov=kernel(controls,controls,1.71)
    normal=np.zeros(len(controls))
    rhs=np.zeros(len(controls))
    for key,ids in indices.items():
        if key=='Prins':continue
        M,t=camera(key)
        slope=(inv@M.T)[2,:2]
        residual=np.array(report[key]['observed'])-(controls[ids]@M.T+t)[:,:2]
        level=np.linalg.norm(M[0])
        confidence=1./(level**2+np.sum(residual**2,axis=1))
        normal[ids]+=np.dot(slope,slope)*confidence
        rhs[ids]+=residual@slope*confidence
    # Keep the profile trace authoritative for the nose, chin and forehead.
    conf=np.ones(len(normal))
    conf[[14,16,17,24,29]]=.05
    coeff=np.linalg.solve((normal*conf)[:,None]*cov+.005*np.eye(len(cov)),rhs*conf)
    for j in range(0,len(current),8192):
        sl=slice(j,j+8192)
        points[sl,2]+=8*np.tanh((kernel(current[sl],controls,1.71)@coeff)/9)
    # Shape the cheek as one broad plane beneath each socket. Reduce the
    # bright ledge under the lids and carry the turn down toward the jaw.
    x,y,z=points.T
    left=np.exp(-((x-124)/45)**2-((y-283)/53)**2)
    right=np.exp(-((x-288)/46)**2-((y-276)/41)**2)
    points[:,2]-=(5.1*left+2.5*right)*falloff
    # Gentle low-frequency depth polish after moving the landmarks.
    buf=raster()
    for r in (22,18,15,13,11,10,8,7,6,5,4):
        z,nx,ny,nz,material=buf
        residual=np.clip(blur(target-light(buf),3),-40,40)*weight*np.clip(nz*2,0,1)
        dot=nx*L[0]+ny*L[1]+nz*L[2]
        gx=(L[0]-nx*dot)*nz*residual
        gy=(L[1]-ny*dot)*nz*residual
        step=blur(np.gradient(gx,axis=1)+np.gradient(gy,axis=0),r)*r*r*.008
        points[:,2]+=sample(1.4*np.tanh(step/1.4),points[:,:2])*falloff
        buf=raster()
    correct_profile(.16)
    # Broad chin projection shared with the oblique view. No lateral stretch.
    points[:,2]+=8.9*np.exp(-((points[:,0]-195)/65)**2-((points[:,1]-398)/48)**2)*falloff
    finish_orbits(points,part)
    fit_locks(points,part,tri,forelocks[0])
    fit_lids(points,part,forelocks[1])
    buf=raster()
    # Bring the lateral rim into the orbit, as seen through the gallery's
    # side and three-quarter cameras. Keep the front projection fixed.
    u,v,d=points.T
    recess=(2.45+2.23*np.clip((u-247)/48,0,1))*np.exp(-((u-273)/53)**4-((v-227)/34)**4)
    recess*=np.clip((d-17)/62,0,1)
    points[:,2]-=recess
    # Cross-check lateral relief before the final frontal pass. Each gallery
    # view contributes a bounded correction along its own viewing direction.
    # Limit motion in the central face where the front measurements are best.
    support3=np.clip((np.abs(points[:start,0]-214)-68)/62,0,1)
    support3[part==4]=.92
    support3[(part>5)|(part==3)]=0
    for key,ids,obs,prior,tol in views():
        if key.startswith('Museum'):continue
        current=(points-offset)@inv
        _,_,pose=solve(current[start:][ids],obs,prior,tol)
        R,o=projection(pose,axes)
        im=photo(key)
        gray=np.asarray(im.convert('L'),float)
        w,h=im.size
        field=area(im.size,FACE[key])|area(im.size,HAIR[key])
        gate=blur(field*1.,8)
        m=current[:start]@R.T+o
        frame=render(m,tri,part,w,h)
        z,nx,ny,nz,mat=frame
        F=basis(frame,key)
        good=field&(mat>0)&(mat!=3)
        lamps=np.linalg.lstsq(F[good][::5],gray[good][::5],rcond=None)[0].clip([6,0,15,0],[130,95,210,180])
        uv=m[:,:2]
        visible=np.clip((m[:,2]-sample(z,uv)+21)/20,0,1)*support3
        visible*=sample(blur(good*1.,7),uv)
        gain=visible*np.clip((m[:,2]+30)/125,0,1)
        # Let the wave crests turn under the band. Lock the two shallow
        # forehead strands to their supporting skin during the side solve.
        gain*=1-.9*np.exp(-((points[:start,0]-213)/53)**4-((points[:start,1]-117)/35)**4)
        lift=np.zeros(len(m))
        for r in [13,10,8,7,6,5,4,3,3,2]:
            z,nx,ny,nz,mat=frame
            shaded=np.where(mat==0,17,np.where(mat==3,6,(basis(frame,key)@lamps).clip(0,255)))
            err=blur(gray-shaded,2).clip(-65,65)*gate*np.clip(nz*2,0,1)
            # Differentiate the diffuse lobe and the gallery fill, keeping
            # cast shadow boundaries stationary for this incremental step.
            from angles import LIGHT
            Lg=np.array(LIGHT[key])/np.linalg.norm(LIGHT[key])
            diffuse=np.maximum(0,Lg[0]*nx+Lg[1]*ny+Lg[2]*nz)
            gain_l=lamps[2]*(diffuse>0)
            illum=lamps[1]*nz+gain_l*diffuse
            deriv=[Lg[0]*gain_l-illum*nx,Lg[1]*gain_l-illum*ny]
            slope=np.gradient(deriv[0]*err*nz,axis=1)+np.gradient(deriv[1]*err*nz,axis=0)
            step=blur(slope,r)*r*r*.000113
            dz=gain*sample(blur(1.36*np.tanh(step),2),uv)
            lift+=dz
            m[:,2]+=dz
            frame=render(m,tri,part,w,h)
        points[:start]+=np.clip(lift,-6,6)[:,None]*(np.linalg.inv(R.T)@A.T)[2]
    buf=raster()
    # Use the light gradient only where the surface is both visible and
    # continuous. Limit the displacement near occluding contours and orbit
    # returns, which should stay sharp in the other cameras.
    X0,Y0,Z0=points[:start].T
    crown=blur(((buf[4]==4)&(Y<325))*1.,6)
    skin=blur(((buf[4]==1)|(buf[4]==2))*1.,3)
    active=np.flatnonzero((part<=4)&(part!=3)&(Z0>0)&(Y0<453))
    uv=points[active,:2]
    depth_change=np.zeros(len(uv))
    for r in [11,9,8,7,6,6,5,5,5,4,4,4,4,3,3,3,3,2,2,2,2,2,2,2,2,1,1,1,1,1]:
        z,nx,ny,nz,material=buf
        lambert=nx*L[0]+ny*L[1]+nz*L[2]
        stable=np.clip((nz-.09)/.38,0,1)*np.clip((lambert+.06)/.18,0,1)
        residual=blur(target-light(buf),1).clip(-70,70)*stable
        residual*=np.maximum(.81*skin*weight+skin*.75*crown,1.24*crown)
        # Dampen the relief of oxide mottling across the facial planes.
        if r<6:
            residual*=np.maximum(crown,np.maximum(.24,blur(((Y>177)&(Y<249)|(Y>289)&(Y<385)&(np.abs(X-207)<50))*1.,7)))
        gx=(L[0]-nx*lambert)*nz*residual
        gy=(L[1]-ny*lambert)*nz*residual
        slope=np.gradient(gx,axis=1)+np.gradient(gy,axis=0)
        inc=blur(slope,r)*r*r*.012
        wt=sample(blur((material>0)*1.,3),uv)
        wt*=np.clip((Z0[active]-sample(z,uv)+14)/12,0,1)
        wt*=np.clip((Z0[active]+15)/70,0,1)
        total=depth_change+wt*sample(blur(1.2*np.tanh(inc/1.2),max(1,r//3)),uv)
        points[active,2]+=np.clip(total,-4.4,4.4)-depth_change
        depth_change=total.clip(-4.4,4.4)
        buf=raster()
    # The broadest temple wave on the right returns farther out than the
    # measured rim at the other temple. Move the full lock, including its back.
    u,v,d=points.T
    turn=np.exp(-((u-424)/31)**2-((v-220)/43)**2)
    points[:,0]+=5.6*turn
    points[:,1]+=2.1*turn
    # End the medial brow recess just above the lateral crease. Preserving
    # a sliver of the shelf here is characteristic of the left image socket.
    u,v,d=points.T
    groove=np.clip((u-111)/9,0,1)*np.clip((149-u)/3.8,0,1)
    wedge=groove*np.exp(-((v-(194.6-.21*(u-134)))/3.25)**4)
    points[:,2]-=1.34*wedge*np.clip((d-62)/40,0,1)
    # Polish the skin before reseating the curls. Neither step changes
    # the photographed aperture or the location of the orbital walls.
    face_idx=np.flatnonzero(part==1)
    skin=points[face_idx].copy()
    polish_skin(skin,tri[part[tri[:,0]]==1]-face_idx[0],quality)
    points[face_idx]=skin
    fit_locks(points,part,tri,forelocks[0])
    for strength in (.51,.73,.89):
        project_lids(points,raster(),strength)
    for direction in (True,False,True,True,False):
        settle_rims(points,raster()[4]==3,direction)
    from coiffure import finish,fragment
    marks,front_bend=finish(points[:start],tri,part,{'web':1,'lite':.58,'master':1.65}[quality],A,offset)
    from profile_fit import finish_nose
    finish_nose(points[:start],tri,part,target)
    from portrait import tune_lips,inlays,soften
    density={'web':1,'lite':.58,'master':1.65}[quality]
    tune_lips(points[:start],part,tri,target,density)
    if np.any(part==7):
        keep=~neck
        centers=(points[complete_tri[neck]].mean(1)-offset)@inv+ORIGIN
        keep[neck]=fragment(*centers.T)
        tri=complete_tri[keep]
    buf=raster()
    final=light(buf)
    # Keep the optical fit separate from a material estimate. Vertex-local
    # colour is constrained by exposure, view angle, occlusion and the face mask.
    rgb=np.asarray(Image.open('site/assets/prins.jpg').convert('RGB'),float)
    z,nx,ny,nz,material=buf
    chroma=np.clip((rgb+10)/(target[...,None]+10),.53,1.43)
    confidence=weight*np.clip((target-18)/30,0,1)*np.clip((nz-.18)/.36,0,1)*(material<=2)
    # Ratio to the model's diffuse irradiance. Do not reproduce cast shadows
    # or bright specular peaks as dark or bright marks in the patina.
    gain=np.clip((target+23)/(final+23),.72,1.28)
    mult=chroma*gain[...,None]
    vis=np.clip(1-np.abs(points[:,2]-sample(z,points[:,:2]))/6,0,1)
    albedo=np.stack([sample(v*confidence,points[:,:2]) for v in mult.transpose(2,0,1)],axis=1)
    alpha=sample(confidence,points[:,:2])*vis
    albedo=np.clip(albedo/np.maximum(sample(confidence,points[:,:2])[:,None],.0001),0,2)
    # Record actual mesh correspondences for all landmarks, including
    # the end stations of the two re-traced forehead wisps.
    ids=[]
    positions=np.vstack(vertices)
    for landmark in anchors:
        ids.append(np.argmin(np.sum((positions-landmark)**2,axis=1)))
    # In the new topology, use the crest of the outer turn and terminal
    # station of each lock instead of the old sweep's parameter values.
    for j,(i,count,width) in enumerate(forelocks[0]):
        strand=np.flatnonzero(part==4)[i:i+count].reshape(-1,width)
        crest=strand[:,width//4]
        ids[25+j]=crest[np.argmax((2*j-1)*points[crest,0])]
        ids[34+j]=strand[-1,width//4]
    for j,index in marks.items():ids[j]=index
    points[start:]=points[ids]
    fitted=(points-offset)@inv
    def observations(key,index):
        # The coarse neck landmark represents a whole coil. The Yerevan
        # images mark its forward bend. The museum profile marks the back
        # bend. Resolve them on the finished spiral before solving the pose.
        xyz=fitted[start:][index]
        if key in ('Side','Turn','Low'):
            xyz[index==31]=fitted[front_bend]
        return xyz
    # Blend visible colour estimates across the head. Reject deep shadow,
    # glare and nearly tangent samples. Use the front signal where reliable.
    color_sum=albedo[:start]*alpha[:start,None]*2.3
    coverage=alpha[:start]*2.3
    for key,ids,obs,prior,tol in views():
        if key.startswith('Museum'):continue
        _,_,pose=solve(observations(key,ids),obs,prior,tol)
        R,o=projection(pose,axes)
        im=photo(key)
        coords=fitted[:start]@R.T+o
        f=render(coords,tri,part,*im.size)
        z,_,_,nz,mat=f
        gray=np.asarray(im.convert('L'),float)
        rgb=np.asarray(im.convert('RGB'),float)
        chroma=np.clip((rgb+12)/(gray[...,None]+12),.66,1.37)
        cover=area(im.size,FACE[key])|area(im.size,HAIR[key])
        local=blur(gray,13)
        # High frequency reflectance variation only, with a limited range.
        texture=((gray+36)/(local+36)).clip(.78,1.25)
        confidence=blur(cover*1.,9)*np.clip((nz-.28)/.51,0,1)
        confidence*=np.clip((gray-23)/46,0,1)*np.clip((246-gray)/42,0,1)
        confidence*=((mat==1)|(mat==2)|(mat==4)|(mat==5))
        keep=(part==1)|(part==2)|(part==4)|(part==5)
        uv=coords[keep,:2]
        vis=np.clip(1-np.abs(coords[keep,2]-sample(z,uv))/6,0,1)
        quality_weight=vis*(.91 if key=='Detail' else .59)
        coverage[keep]+=quality_weight*sample(confidence,uv)
        color_sum[keep]+=quality_weight[:,None]*np.stack([sample(c*texture*confidence,uv) for c in chroma.transpose(2,0,1)],1)
    averaged=color_sum/np.maximum(coverage[:,None],.0001)
    strength=np.clip(coverage*1.27,0,1)
    values=np.rint(np.c_[np.clip(averaged*.5,0,1),strength]*255).astype('B')
    values[values[:,3]==0]=0
    attr={PARTS[k-1]:values[part==k].copy() for k in (1,2,4,5)}
    for key,ids in indices.items():
        M,t=camera(key)
        xy=(observations(key,ids)@M.T+t)[:,:2]
        rec=report[key]
        rec['fit']=xy.round(2).tolist()
        rec['afterRMS']=round(float(np.mean(((xy-rec['observed'])**2).sum(1))**.5),3)
    if quality=='web':
        PLATES.mkdir(exist_ok=True,parents=True)
        from angles import render_pair
        comparisons={}
        def hair_score(key,frame,reference):
            field=area(reference.shape[::-1],HAIR[key])
            prefix='' if key=='Prins' else key
            Image.fromarray(field.astype('B')*255).save(PLATES/(prefix+'Hair.png'))
            return dict(pixels=int(field.sum()),**evaluate(frame,field,reference))
        for name,ids,obs,prior,tol in views():
            rec=report[name]
            # Refine the pose after the shape solve for the diagnostic plates.
            M,t,pose=solve(observations(name,ids),obs,prior,tol)
            rec['camera']=pose
            pre=seeds[ids]@M.T+t
            rec['initial']=pre.round(2).tolist()
            rec['beforeRMS']=round(float(np.mean(((pre-obs)**2).sum(1))**.5),3)
            xy=observations(name,ids)@M.T+t
            rec['fit']=xy.round(2).tolist()
            rec['afterRMS']=round(float(np.mean(((xy-obs)**2).sum(1))**.5),3)
            if name.startswith('Museum'):continue
            w,h=photo(name).size
            R,o=projection(pose,axes)
            frame=render(fitted[:start]@R.T+o,tri,part,w,h)
            raw=render(original@R.T+o,tri,part,w,h)
            ref=np.asarray(photo(name).convert('L'),float)
            field=area((w,h),FACE[name])
            i0,i1,c=render_pair(name,raw,frame,ref,field)
            comparisons[name]=dict(pixels=int(field.sum()),before=evaluate(i0,field,ref),after=evaluate(i1,field,ref),lamp=c,hair=hair_score(name,i1,ref))
            for suffix,plate in [('Before',i0),('Sculpt',i1),('Mask',field*255),('Target',ref)]:
                Image.fromarray(plate.clip(0,255).round().astype('B')).save(PLATES/(name+suffix+'.png'))
        metrics=dict(pixels=int(roi.sum()),before=evaluate(initial),after=evaluate(final),hair=hair_score('Prins',final,target),views=comparisons)
        def overlap(empty):
            field=(Y>194)&(Y<250)&(X>107)&(X<327)
            actual=field&empty
            ref=socket_mask()
            return round(float((actual&ref).sum()/(actual|ref).sum()),4)
        metrics['socketIoU']={'before':overlap(first),'after':overlap(buf[4]==3)}
        for key,m in [('Prins',metrics),*comparisons.items()]:
            print(key,m['before']['mae'],'->',m['after']['mae'],'hair',m['hair']['mae'])
        print(metrics['socketIoU'])
        (REPORTS/'pixels.json').write_text(json.dumps(metrics,indent=2))
        for name,frame in [('Target',target),('Before',initial),('Sculpt',final),('Mask',roi*255)]:
            Image.fromarray(frame.clip(0,255).round().astype('B')).save(PLATES/(name+'.png'))
    pos=0
    for p,n,f in selected:
        p[:]=fitted[pos:pos+len(p)]+ORIGIN;pos+=len(p)
        normals=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
        n.fill(0)
        for i in f.T:np.add.at(n,i,normals)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    soften(groups,A,offset,ORIGIN,density)
    from jaw import blend_jaw,seat_ringlets,close_chin
    blend_jaw(groups)
    seat_ringlets(groups,density)
    close_chin(groups,density)
    if quality!="master":inlays(groups,attr,A,offset,ORIGIN,density)
    return attr
