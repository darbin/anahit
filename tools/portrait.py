"""Finishing passes in the registered 473 x 600 frontal camera."""
import numpy as np
from sculpt import vec, smooth, g, profile, unit

def mouth(points,part,scale):
    # Each lip is an outer ribbon and an inner return. Both start at their
    # common rolled edge. Fit the corners and the bow independently.
    width=round(88*scale)+1
    height=round(20*scale)+1
    u,v=np.meshgrid(np.linspace(0,1,width),np.linspace(0,1,height))
    x=164.3+80.86*u
    q=(x-204.73)/40.43
    # x, Cupid's bow, top of opening, bottom of opening, lower border
    top,a,b,bottom=profile(x,[
        [164.3,357.91,357.91,357.91,357.91],[166,352.7,357.1,358.6,361],
        [171,346.42,355.15,358.61,365.23],[178,341.3,353.87,357.27,369.27],
        [186.9,338.78,352.43,356.28,372.51],[193,340.46,353.21,357.95,373.81],
        [202.7,344.33,355.46,359.43,374.95],[206.7,343.74,355.11,359.11,374.88],
        [216.85,339.8,353.71,357.72,373.96],[222.7,340.28,354.29,358.06,372.8],
        [231,344.4,356.14,359.69,369.8],[238.17,350.09,358.26,361.31,366.7],
        [243,355.08,359.91,361.49,363.16],[245.16,360.83,360.83,360.83,360.83]])
    # Narrow the slit at the corners and let the tubercle descend over it.
    mid=.5*(a+b)+.21*g(abs(q)-.86,.188)+.28*g(q,.255)
    mid=.71*mid+.29*(356.86+2.08*q*q+1.78*q)+.13*g(q+.082,.184)
    taper=.914-.192*smooth((abs(q)-.6)/.4)-.081*g(q+.019,.146)
    a,b=mid-(mid-a)*taper,mid+(b-mid)*taper
    top+=.98*g(q+.46,.245)+.83*g(q-.39,.232)
    # The lower vermilion turns toward the light, then falls back under
    # the chin. Avoid double highlights on the two sides of the seam.
    # Carry the rounded corners a little into the cheeks.
    top+=.34*g(q,.25)-.62*g(q+.23,.156)+.44*g(q,.84)
    bottom-=2.09*g(abs(q)-.655,.237)+.47*g(q,.22)
    bottom=np.maximum(b,bottom)
    w=np.maximum(1-q*q,0)
    left=smooth((.23-q)/1.16)
    skin=159.93-2.01*left+11.72*w+1.22*g(q,.37)
    # Ease the skin into the lip border. Smooth the little triangular
    # hollows left by the photographic depth fit at the mouth corners.
    X,Y,Z=points.T
    local=(part==1)&(Z>141)&(Y>327)&(Y<392)&(X>142)&(X<269)
    xx,yy,zz=points[local].T
    r=(xx-204.73)/40.43
    outer=np.interp(xx,x[0],top[0])
    lower=np.interp(xx,x[0],bottom[0])
    blend=smooth((yy-327)/10)*smooth((392-yy)/14)*smooth((1.46-abs(r))/.45)*smooth((zz-141)/9)
    def base(r):
        return 159.9-2.01*smooth((.23-r)/1.16)+20.06*(1-r*r)+1.01*g(r,.4)
    above=base(r)+1.54*g(abs(r)-.191,.128)*g(yy-338.11,7.68)+2.04*g(r,.31)*g(yy-332.33,6.16)
    below=base(r)-1.09*g(r,.51)+1.45*g(abs(r)-.41,.27)
    shape=above+(below-above)*smooth((yy-349)/19)
    shape-=1.76*g(abs(r)-1,.154)*g(yy-359.4,4.66)
    inside=smooth((yy-outer+1.7)/9)*smooth((lower-yy+1.7)/8)
    shape-=inside*9.97
    # Do not pull the lateral cheek or the chin into the oral aperture.
    blend*=.17*smooth((1.048-abs(r))/.19)
    blend*=smooth((yy-332)/8)*smooth((384-yy)/9)
    points[local,2]=zz+blend*(shape-zz)
    lips=[]
    for upper,start,end in [(True,a,top),(False,b,bottom)]:
        y=start+(end-start)*v
        if upper:
            projection=12.04+1.97*g(q+.036,.223)-1.03*g(abs(q)-.47,.209)
            relief=profile(v,[[0,.798],[.142,.878],[.45,.984],[.624,1.01],[.755,.995],[.91,.815],[1,.597]])[0]
            z=skin+projection*w**.803*relief+1.63*w*v
            z+=1.34*g(abs(q)-.339,.216)*g(v-.676,.394)
            z+=1.47*g(q-.031,.173)*g(v-.23,.39)
        else:
            relief=profile(v,[[0,.759],[.148,.884],[.39,1.017],[.55,1.05],[.725,1.01],[.91,.841],[1,.622]])[0]
            z=skin+(12.82-.51*g(q,.18))*w**1.12*relief+2.26*w*v
            z+=.96*g(q-.158,.321)*g(v-.463,.373)
            z+=1.5*g(q+.304,.304)*g(v-.334,.431)
        # Recess the outer boundary, let the cheek meet the vermilion.
        z-=1.53*smooth((abs(q)-.78)/.22)
        z-=2.02*smooth((abs(q)-.51)/.47)
        rim=base(q)-(.78 if upper else .05)-1.36*g(abs(q)-1,.18)
        z+=(rim-z)*.52*smooth((v-.74)/.26)
        z-=1.36*smooth((abs(q)-.874)/.126)
        lips.append(vec(x,y,z))
        ret=vec(x,start+(1 if upper else -1)*.82*np.sin(np.pi*v)*w,z[:1]-v*(12.84+8.73*w))
        lips.append(ret)
    points[part==2]=np.stack(lips).reshape(-1,3)
    # Keep the shadow slit just behind the rolled edges, above the cavity.
    ids=np.flatnonzero(part==3)[-width*height:]
    points[ids]=vec(x,a+(b-a)*v,skin+3.11*w-6*smooth((abs(q)-.65)/.29)).reshape(-1,3)

def tune_lips(points,part,tri,target,scale):
    from dense import render,light,blur,sample,L
    earlier=points[part==2].reshape(4,round(20*scale)+1,round(88*scale)+1,3)
    mouth(points,part,scale)
    # Reconcile the relief with the original under the calibrated lamp.
    # Use low-frequency changes only, keeping the lip line and corners.
    x,y,z=points.T
    active=(x>126)&(x<282)&(y>280)&(y<423)&(z>122)
    ix=np.full(len(part),-1)
    ix[active]=np.arange(active.sum())
    t=ix[tri]
    t=t[t.min(1)>=0]
    p=points[active]-[125,279,0]
    labels=part[active]
    ids=np.flatnonzero(active&((part==2)|((part==1)&(y>332)&(y<384)&(abs(x-204)<53)&(z>149))))
    idx=ix[ids]
    xx,yy,zz=points[ids].T
    uv=p[idx,:2].copy()
    active_lip=ids
    weight=smooth((yy-332)/6)*smooth((384-yy)/7)*smooth((53-abs(xx-204))/10)*smooth((zz-149)/10)
    def fit_relief(radii,limit,gain,step,cap,threshold,gate):
        base=p[idx,2].copy()
        lift=0.
        for r in radii:
            buf=render(p,t,labels,160,145)
            _,nx,ny,n,mat=buf
            diff=nx*L[0]+ny*L[1]+n*L[2]
            error=blur(target[279:424,125:285]-light(buf),1).clip(-cap,cap)
            error*=((mat==1)|(mat==2))*smooth((n-threshold)/.51)*smooth((diff+.06)/gate)
            dx=(L[0]-nx*diff)*n*error
            dy=(L[1]-ny*diff)*n*error
            slope=np.gradient(dx,axis=1)+np.gradient(dy,axis=0)
            lift+=sample(blur(np.tanh(blur(slope,r)*r*r*step),1),uv)
            p[idx,2]=base+weight*limit*np.tanh(lift*gain)
        points[ids,2]=p[idx,2]
    fit_relief([4,3,3]+[2]*9,1.42,.66,.013,52,.14,.22)
    # Seat both outer edges in the underlying cheek. Turn continuously
    # through the corners instead of leaving a vertical end to the lips.
    lip=points[part==2].reshape(4,round(20*scale)+1,round(88*scale)+1,3)
    v=np.linspace(0,1,lip.shape[1])[:,None]
    a=np.linspace(-1,1,lip.shape[2])[None,:]
    p[idx,2]=points[ids,2]
    face=t[np.all(labels[t]==1,axis=1)]
    skin=render(p,face,labels,160,145)[0]
    for j,(surf,wall) in enumerate([(lip[0],lip[1]),(lip[2],lip[3])]):
        depth=surf[:,:,2]
        # Low-pass along the flow of the lip to remove specular ripples.
        for _ in range(round(4*scale*scale)):
            depth[:,1:-1]=.5*depth[:,1:-1]+.25*(depth[:,2:]+depth[:,:-2])
        for _ in range(round(3*scale*scale)):
            depth[1:-1]=.48*depth[1:-1]+.26*(depth[2:]+depth[:-2])
        edge=sample(skin,surf[-1,:,:2]-[125,279]).clip(157,185)
        for _ in range(round(12*scale**2)):
            edge[1:-1]=.26*edge[2:]+.48*edge[1:-1]+.26*edge[:-2]
        depth+=(edge-depth[-1]-1.34)*smooth((v-.46)/.54)
        for _ in range(round(6*scale**2)):
            depth[1:-1]=.36*depth[1:-1]+.32*(depth[2:]+depth[:-2])
        depth-=.87*smooth((v-.75)/.25)
        depth-=.54*g(a,.32)*g(v-.48,.39)
        if j:
            depth+=.63*g(a-.014,.493)*g(v-.319,.359)
        else:
            depth-=.627*g(a+.03,.29)*g(v-.58,.356)
        depth-=1.02*smooth((abs(a)-.74)/.26)
        wall[:,:,2]+=depth[:1]-wall[:1,:,2]
    points[part==2]=lip.reshape(-1,3)

    # Fair a narrow band on each side of the two outlines as one surface.
    # Preserve the rolled edges around the gap and the buried overlap.
    p[:]=points[active]-[125,279,0]
    depth=render(p,t,labels,160,145)[0]
    valid=depth>140
    field=blur(np.where(valid,depth,0),3)/np.maximum(blur(valid+0.,3),1e-4)
    x,y,z=points[ids].T
    upper,lower=[np.interp(x,row[:,0],row[:,1]) for row in lip[::2,-1]]
    mid=.5*(np.interp(x,lip[0,0,:,0],lip[0,0,:,1])+np.interp(x,lip[2,0,:,0],lip[2,0,:,1]))
    out=np.maximum(upper-y,y-lower)
    amount=smooth((10-out)/7)*smooth((out+10)/8)*smooth((abs(y-mid)-2.5)/6)
    amount*=smooth((y-332)/6)*smooth((384-y)/7)*smooth((51-abs(x-204.73))/9)
    shift=sample(field,uv)-z
    amount*=smooth((9-abs(shift))/5)
    buried=np.zeros_like(part)
    block=lip.shape[1]*lip.shape[2]
    buried[part==2]=(np.arange(4*block)//block)%2
    amount[buried[ids]>0]=0
    points[ids,2]+=amount*.84*shift

    # A common relief adjustment across the two materials. Keep the
    # visible edge of the lip fixed as seen from the recorded camera.
    p[:]=points[active]-[125,279,0]
    fit_relief([3,3]+[2]*14,1.74,.605,.015,59,.09,.17)

    # Bring back the projection and the double bow of the earlier cast.
    # Keep the fitted corners and the buried return from the newer one.
    lip=points[part==2].reshape(earlier.shape)
    for _ in range(round(10*scale*scale)):
        earlier[:,:,1:-1]=.5*earlier[:,:,1:-1]+.25*(earlier[:,:,2:]+earlier[:,:,:-2])
    for j,(surf,wall) in enumerate([(lip[0],lip[1]),(lip[2],lip[3])]):
        old=earlier[2*j]
        fade=smooth((1-abs(a))/.25)
        end=.63 if j else .71
        surf[:,:,1]+=(old[:,:,1]-surf[:,:,1])*fade*(.51+v*(end-.51))
        inner=surf[0,:,2].copy()
        shape=smooth((1.-v)/.31)
        depth=surf[:,:,2]
        depth+=(old[:,:,2]-depth)*(.615 if j else .71)*fade*shape
        if j:
            depth+=1.24*g(v-.44,.35)*g(a+.06,.57)*shape
        else:
            depth+=.86*g(v-.53,.34)*g(a,.83)*shape
        for _ in range(round(3*scale**2)):
            depth[1:-1]=.42*depth[1:-1]+.29*(depth[2:]+depth[:-2])
        wall[:,:,1]+=surf[:1,:,1]-wall[:1,:,1]
        wall[:,:,2]+=depth[:1]-inner
    # Let the lips touch near the corners. Keep a small opening in
    # the centre, and continue the turned edges behind the visible lips.
    gap=lip[2,0,:,1]-lip[0,0,:,1]
    pinch=(.05+.77*smooth((abs(a)-.44)/.55))*gap*.5
    for j,direction in [(0,1),(2,-1)]:
        lip[j,:,:,1]+=direction*pinch*(1.-smooth(v/.63))
        lip[j+1,:,:,1]+=direction*pinch
    # A shared muzzle supports the lip rolls and the philtrum. Form
    # each roll in transverse section, turning the edges into the cheeks.
    top,bottom=lip[0,-1,:,1],lip[2,-1,:,1]
    for j,(surf,wall) in enumerate([(lip[0],lip[1]),(lip[2],lip[3])]):
        u=abs(a)
        fall=smooth((1-u)/.30)
        bias=-1.18*smooth((-a+.16)/.84)
        dome=np.maximum(0,1-a*a)
        base=160.04+21.26*dome+bias
        if j==0:
            ridge=profile(v,[[0,.235],[.13,.53],[.35,.838],[.60,1],[.74,.928],[.88,.506],[1,-.48]])[0]
            depth=base+(7.25+.96*g(a-.21,.27))*ridge*dome**.64
            depth+=1.61*g(a+.024,.192)*g(v-.18,.36)
            depth-=2.14*g(u-.52,.235)*g(v-.36,.412)
            depth+=1.35*g(u-.34,.17)*g(v-.76,.20)
        else:
            ridge=profile(v,[[0,.13],[.13,.463],[.37,.85],[.57,1],[.76,.903],[.9,.471],[1,-.56]])[0]
            depth=base-1.72+7.77*ridge*dome**.98
            depth+=.89*g(u-.201,.187)*g(v-.39,.5)
            depth-=1.62*g(u-.71,.31)
        shape=fall+(1.-fall)*.39
        actual=surf[:,:,2]
        actual+=shape*(depth-actual)
        actual-=2.54*smooth((u-.82)/.18)
        actual-=1.17*g(u-.69,.23)*g(v-.58,.39)
        actual-=.79*g(a,.55)*g(v-.49,.37)
        actual-=2.48*smooth((v-.63)/.37)
        wall[:,:,2]+=actual[:1]-wall[:1,:,2]
    face=(part==1)
    x,y,z=points[face].T
    q=(x-204.73)/40.43
    upper=np.interp(x,lip[0,0,:,0],top)
    lower=np.interp(x,lip[2,0,:,0],bottom)
    mix=smooth((y-327.6)/8.2)*smooth((386-y)/10)*smooth((1.16-abs(q))/.338)*smooth((z-145)/10)
    plane=159.34+19.08*(1.-q*q)-.88*smooth((.18-q)/.73)
    above=plane+2.41*g(abs(q)-.182,.125)*g(y-334,8.8)+1.52*g(q,.202)*g(y-330.1,6.)
    below=plane-.49*g(q,.64)+1.46*g(abs(q)-.43,.306)
    plane=above+(below-above)*smooth((y-344)/22)
    plane-=1.66*g(abs(q)-.973,.18)*g(y-358.8,5.27)
    plane-=10.63*smooth((y-upper-.56)/8.8)*smooth((lower-y-.45)/8.8)
    mix*=smooth((y-330)/11.2)*smooth((386-y)/14.8)*.56
    # Keep the cheek soft where the lip turns inward.
    plane+=1.02*g(abs(q)-.76,.15)*g(y-350,9)
    plane+=.93*g(q,.44)*g(y-375,4.8)
    points[face,2]=z+mix*(plane-z)
    points[part==2]=lip.reshape(-1,3)
    ids=np.flatnonzero(part==3)[-block:]
    points[ids,1]=((1-v)*lip[0,0,:,1]+v*lip[2,0,:,1]).ravel()
    # Fair just the outer margins in depth without flattening the lip rolls.
    p[:]=points[active]-[125,279,0]
    surface=render(p,t,labels,160,145)[0]
    valid=surface>140
    envelope=blur(surface*valid,2)/np.maximum(blur(valid+0.,2),1.e-6)
    ids=np.flatnonzero(active & ((part==1)|(part==2)))
    x,y,z=points[ids].T
    q=abs(x-204.73)/40.43
    dist=np.maximum(np.interp(x,lip[0,0,:,0],top)-y,y-np.interp(x,lip[2,0,:,0],bottom))
    ease=smooth((dist+8)/6)*smooth((12-dist)/5)*smooth((1.25-q)/.26)
    shift=sample(envelope,points[ids,:2]-[125,279])-z
    points[ids,2]+=.82*ease*shift*smooth((6-abs(shift))/3)*smooth((y-328)/6)
    # Keep the buried edge below the facial shell over its full width.
    lip=points[part==2].reshape(earlier.shape)
    lip[::2,:,:,2]-=1.02*smooth((v-.84)/.16)
    points[part==2]=lip.reshape(-1,3)

    # Refine the soft shadows cast by the lips under the reference light
    # with the mouth opening, bow and returned corners fixed in projection.
    p[:]=points[active]-[125,279,0]
    ids=active_lip
    uv=p[idx,:2]
    weight*=smooth((yy-333.2)/6.8)*smooth((383-yy)/8)*smooth((50-abs(xx-204))/10)
    fit_relief([4,3,3]+[2]*20,1.95,.55,.014,57,.084,.23)
    lip=points[part==2].reshape(earlier.shape)
    for roll,wall in zip(lip[::2],lip[1::2]):
        z=roll[:,:,2]
        for _ in range(round(4*scale**2)):
            z[:,1:-1]=.25*z[:,2:]+.5*z[:,1:-1]+.25*z[:,:-2]
        wall[:,:,2]+=z[:1]-wall[:1,:,2]
    points[part==2]=lip.reshape(-1,3)

def inlays(groups,attr,A,offset,origin,scale):
    """Build the two slightly different convex glass beds inside the actual
    bronze rims. The inserts continue beneath the lids. Curved iris and
    pupil layers share coordinates for the glass surface in the viewer."""
    inv=np.linalg.inv(A.T)
    plates={'Inlay':[],'InlayIris':[],'InlayCore':[]}
    for j,(cx,cy,depth,slope) in enumerate([(154.2,224.57,144.27,.363),(271.68,226.32,141.16,-.196)]):
        def layer(name,u,v,relief):
            dx=u*13.39
            dy=v*13.88
            r2=u*u+v*v
            z=depth+slope*dx-.0131*dx*dx-.0139*dy*dy+.051*dy
            z+=1.27*np.exp(-.92*r2)+relief
            # The tissue at the outer canthus lies further back.
            z-=3.87*smooth((abs(dx)-23)/12)
            p=(vec(cx+dx,cy+dy,z).reshape(-1,3)-offset)@inv+origin
            h,w=u.shape
            base=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
            f=(base[:,None,None]+np.array([[0,1,w],[w,1,w+1]])).reshape(-1,3)
            if name!='Inlay':
                # One common pole at the centre of each circular insert.
                f=np.where(f%w==w-1,f-(w-1),f)
                f[f<w]=0
                f=f[f[:,0]!=f[:,1]]
            face=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
            if (face@A[2]).sum()<0:f=f[:,::-1];face=-face
            normal=np.zeros_like(p)
            for ids in f.T:np.add.at(normal,ids,face)
            n=unit(normal)
            if name!='Inlay':
                n[:w]=n[0]
                n[w-1::w]=n[::w]
            plates[name].append((p,n,f,vec(u,v,j,1).reshape(-1,4)))
        x,y=np.meshgrid(np.linspace(-2.87,2.87,round(84*scale)+1),
                        np.linspace(-1.89,1.89,round(52*scale)+1))
        layer('Inlay',x,y,0.)
        for name,radius,height in [('InlayIris',1.,.146),('InlayCore',.407,.301)]:
            a,r=np.meshgrid(np.linspace(0,2*np.pi,max(60,round(96*scale))+1),np.linspace(0,radius,max(12,round(19*scale))+1))
            layer(name,r*np.cos(a)*1.219+.116-.094*j,r*np.sin(a)*1.219+.015+.061*j,height)
    for i,(name,*_) in enumerate(groups):
        if name not in plates:continue
        p,n,f,uv=zip(*plates[name])
        groups[i]=(name,np.vstack(p),np.vstack(n),np.vstack([f[0],f[1]+len(p[0])]))
        attr[name]=np.vstack(uv).astype('f')
def soften(groups,A,offset,origin,scale):
    """Blend the lighting normals across the two edges of the cast lips.
    Sample the outer bronze envelope, never the dark recess of the mouth.
    Keep the opposing faces sharp where they turn into the opening."""
    from dense import render,blur,sample
    surfaces={}
    coords=[]
    facets=[]
    count=0
    for name,p,n,f in groups:
        if name not in ('Head','Lip'):continue
        pts=(p-origin)@A.T+offset-[125,279,0]
        x,y,z=pts.T
        ids=np.flatnonzero((x>0)&(x<160)&(y>0)&(y<145)&(z>130))
        index=np.full(len(n),-1)
        index[ids]=np.arange(len(ids))+count
        tri=index[f]
        facets.append(tri[tri.min(1)>=0])
        coords.append(pts[ids])
        count+=len(ids)
        surfaces[name]=(n,ids,pts)
    lip=surfaces['Lip'][2].reshape(4,round(20*scale)+1,round(88*scale)+1,3)
    depth=render(np.vstack(coords),np.vstack(facets),np.ones(count),160,145)[0]
    valid=depth>140
    field=blur(np.where(valid,depth,0),3)/np.maximum(blur(valid+0.,3),1e-4)
    dy,dx=np.gradient(field)
    sy,sx=np.gradient(blur(field,3))
    for name,(n,ids,points) in surfaces.items():
        uv=points[ids,:2]
        x,y=uv.T
        upper,lower=[np.interp(x,row[:,0],row[:,1]) for row in lip[::2,-1]]
        mid=.5*(np.interp(x,lip[0,0,:,0],lip[0,0,:,1])+np.interp(x,lip[2,0,:,0],lip[2,0,:,1]))
        outside=np.maximum(upper-y,y-lower)
        radius=abs(x-79.73)
        blend=smooth((12-outside)/7)*smooth((outside+9.2)/7)
        blend*=smooth((abs(y-mid)-2.35)/4.9)
        blend=np.maximum(blend,.93*smooth((radius-33)/8)*smooth((13-abs(y-mid))/6))
        blend*=smooth((52-radius)/9)*smooth((y-53)/6)*smooth((105-y)/6)
        philtrum=smooth((y-46)/8)*smooth((71-y)/10)*smooth((47-radius)/9)
        blend=np.maximum(blend,.94*philtrum)
        if name=='Lip':
            block=(round(20*scale)+1)*(round(88*scale)+1)
            blend*=1-(ids//block)%2
        gx=sample(dx,uv)
        gy=sample(dy,uv)
        gx+=philtrum*(sample(sx,uv)-gx)
        gy+=philtrum*(sample(sy,uv)-gy)
        normal=unit(vec(-gx,-gy,1)@A)
        n[ids]=unit(n[ids]+(normal-n[ids])*(.983*blend[:,None]))
