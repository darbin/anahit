"""Anahit. Parametric surfaces in cm, face points towards +Z. No external mesh inputs."""
import numpy as np, sys, json, struct, os
from numpy import pi, sin, cos, exp, sqrt, clip, abs, maximum as mx, minimum as mn
from pathlib import Path
quality=sys.argv[1] if len(sys.argv)>1 else 'web'
Q={'web':1,'master':1.65,'lite':.58}.get(quality,1)
meshes={}
lid_anchors={}
forelocks=[]
lid_grids=[]
def grid(w,h,minimum=4):
    return np.meshgrid(np.linspace(0,1,max(minimum,round(w*Q))+1),np.linspace(0,1,max(minimum,round(h*Q))+1))
def g(x,w=1):return exp(-(x/w)**2)
def sat(x):return clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def vec(*a):return np.stack(np.broadcast_arrays(*a),axis=-1)
def unit(x):return x/mx(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def spline(t,points):
    p=np.array(points,float); u=clip(t,0,1)*(len(p)-1);i=mn(u.astype(int),len(p)-2)
    r=(u-i)[...,None]
    a,b,c,d=p[mx(0,i-1)],p[i],p[i+1],p[mn(i+2,len(p)-1)]
    return b+.5*r*(c-a+r*(2*a-5*b+4*c-d+r*(3*(b-c)+d-a)))
def profile(t,rows):
    # Hermite curves with slopes in physical units maintain C1 continuity
    # across unevenly spaced cheek, chin and garment cross sections.
    a=np.asarray(rows,float)
    y,p=a[:,0],a[:,1:]
    sec=np.diff(p,axis=0)/np.diff(y)[:,None]
    m=np.vstack((sec[0],(sec[:-1]+sec[1:])*.5,sec[-1]))
    m[1:-1]=np.where(sec[:-1]*sec[1:]<=0,0,np.sign(m[1:-1])*mn(abs(m[1:-1]),2*mn(abs(sec[:-1]),abs(sec[1:]))))
    i=np.clip(np.searchsorted(y,t)-1,0,len(y)-2)
    h=y[i+1]-y[i]; v=sat((t-y[i])/h)[...,None]
    f=v*v*(3-2*v)
    return np.moveaxis(p[i]+(p[i+1]-p[i])*f+h[...,None]*v*(1-v)*((1-v)*m[i]-v*m[i+1]),-1,0)
def headspace(p):
    x,y,z=np.moveaxis(p,-1,0)
    z=z+.5
    a=-.21
    return vec(1.4+x*cos(a)+z*sin(a),200.7+y+.046*x-.044*z,2+z*cos(a)-x*sin(a))
def add(name,p,mask=None,flip=False,wrap=False,out=None):
    h,w=p.shape[:2]
    base=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    f=(base[:,None,None]+np.array([[0,1,w],[w,1,w+1]])).reshape(-1,3)
    if mask is not None:f=f[mask.ravel()[f].sum(1)>=2]
    if wrap:f=np.where(f%w==w-1,f-w+1,f)
    if flip:f=f[:,::-1]
    if name=="Neck":p[...,1]-=2.2*smooth((p[...,1]-190)/11)
    if name in ('Head','Ear','Inlay','InlayCore','InlayIris','Lip','Void'):
        x,y,z=np.moveaxis(p,-1,0)
        p[...,1]+=(1.04*g(y-16,6.3)+.66*g(y-6,3))*smooth((z+3)/10)-.035*x
    if name in ('Hair','Return'):
        x,y,z=np.moveaxis(p,-1,0)
        p[...,1]-=smooth((y-25)/6)*(.59+.29*sin(.34*x+.18*z))
    if name.startswith(('Head','Hair','Inlay','Lip','Void','Return','Ear')):p=headspace(p)
    p=p.reshape(-1,3)
    v=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    if out is not None and (v*out).sum()<0:f=f[:,::-1];v=-v
    n=np.zeros_like(p)
    for i in range(3):np.add.at(n,f[:,i],v)
    keep=np.linalg.norm(n,axis=-1)>1e-14
    keep[f]=True
    meshes.setdefault(name,[]).append((p[keep],unit(n[keep]),(np.cumsum(keep)-1)[f]))
def sweep(name,path,w=16,h=44,ref=(0,0,1),grooves=0,fn=None):
    # cross sections follow the tangent of the longitudinal anatomical or cloth curve
    u,t=grid(w,h,7);a=2*pi*u
    c=spline(t[:,0],path)
    T=unit(np.gradient(c[:,:3],axis=0))
    X=unit(np.cross(ref,T));Y=np.cross(T,X)
    r=c[:,3,None];s=c[:,4,None] if c.shape[1]>4 else r
    f=1+grooves*(.58*cos(7*a+t*3)+.32*cos(11*a-t*4)+.16*sin(16*a+3*t))
    if fn:f*=fn(a,t)
    p=c[:,None,:3]+(cos(a)*r*f)[...,None]*X[:,None]+(sin(a)*s*f)[...,None]*Y[:,None]
    add(name,p,wrap=True)
def oval(name,center,size,w=24,h=15,fn=None):
    u,v=grid(w,h,7);a=u*2*pi;b=(v-.5)*pi
    p=vec(sin(a)*cos(b),sin(b),cos(a)*cos(b))
    if fn:p=fn(p,a,b)
    add(name,p*np.array(size)+center,wrap=True)

# Facial coordinates. y=0 below chin. Nearly straight nose, broad low cheek planes.
def eye(x):
    d=(abs(x)-4.04)/2.14
    base=15.16-.204*d-.034*np.tanh(x)
    # Short, round medial turn, with a long, flatter lateral descent.
    top,bot=profile(d,[[-1,0,0],[-.94,.56,-.12],[-.75,1.01,-.37],[-.46,1.28,-.56],[-.16,1.33,-.68],[.22,1.20,-.71],[.5,.94,-.60],[.82,.41,-.32],[1,0,0]])
    return d,base,base+top,base+bot
def lips(x):
    a=abs(x)/2.85; b=6.82-.32*a*a+.069*g(a-.43,.27)-.041*g(a,.21)-x*.017
    return a,b,b+.126*sat(1-a*a)**.5,b-.18*sat(1-a*a)**.67
def face(x,y,z):
    a=abs(x)
    d,b,up,lo=eye(x)
    arch=17.86-.53*(d+.09)**2-.04*np.tanh(x)
    # Supraorbital shelf, tear duct and zygomatic arches
    z+=(1.01*g(y-arch,.97)+.23*g(y-arch+.17,.19))*g(d,1.36)-1.73*g(d,1.25)*g(y-b,1.72)
    z-=.54*g(a-2.13,.73)*g(y-14.94,1.16)
    z+=1.05*g(a-5.64,3.38)*g(y-11.77,3.55)+.31*g(a-6.12,2.6)*g(y-12.9,1.85)
    z+=.19*g(d,1.21)*g(y-lo+.24,1.25)-.24*g(y-up-.61,.23)*g(d,1.05)
    z+=.23*g(a-4,3.4)*g(y-19.4,2.05)
    # The long outer corners slope back into the temple. A small rounded
    # step from the lower rim into the cheek is visible on the oblique.
    z-=.76*g(a-6.41,1.27)*g(y-15.11,1.73)+.28*g(a-2.02,.94)*g(y-15.48,1.03)
    z+=.12*g(a-5.12,2.67)*g(y-12.2,2.04)
    # Philtrum, nasolabial turn and muzzle
    z+=.91*g(a,3.75)*g(y-7.42,2.76)+.24*g(a-.55,.32)*g(y-8.57,.85)
    z-=.17*g(a-2.03-.38*(9.85-y),.36)*g(y-9,1.5)
    z+=1.48*g(a,2.95)*g(y-3.32,1.71)-.42*g(y-4.88,.57)*g(a,2.32)
    z-=.23*g(a-2.78,.58)*g(y-6.48,.54)
    # Nose bridge and tip, ala crease, paired nostril recesses
    nose,width=profile(y,[[8.86,0,.65],[9.34,.53,.6],[9.6,1.43,.93],[9.91,2.28,1.1],[10.43,2.73,1.21],[10.97,3.05,1.4],[12.3,2.91,1.39],[14.8,1.94,1.46],[16.5,1.02,1.32],[18.2,.23,1.75],[20,0,2]])
    z+=.85*g(x,1.22)*g(y-10.73,1.11)+nose*g((x+.08*g(y-11,3))/width)**.98+2.30*g(a-1.57,.88)*g(y-10.11,.88)
    z-=.28*g(a-2.43,.19)*g(y-10.05,.59)+1.03*g(a-1.46,.62)*g(y-9.59-.22*(a-1.3),.39)
    return z
rows=[[0,.35,7.3,7],[.55,2.82,9.19,3.87],[1.6,4.57,10.18,.43],[3.25,6.42,10.64,-2.25],[5.15,7.69,10.68,-4.55],[7.15,8.56,10.9,-6.97],[10,9.4,10.77,-9.26],[12.24,9.72,10.86,-10.66],[15.3,9.64,10.93,-11.48],[17.1,9.8,11.31,-11.85],[19.75,10.16,11.04,-12.05],[22.65,10.26,10.32,-11.82],[25.21,9.31,8.94,-10.59],[27.11,7.37,6.55,-8.88],[28.7,4.4,3.2,-5.62],[29.5,.05,-1,-1.1]]
def front(x,y):
    w,z,r=profile(y,rows)
    return face(x,y,z-(z-r)*.5*(1-mx(0,1-(x/w)**2)**.37))
def head():
    u,v=grid(350,275)
    th=(u-.5)*2*pi; y=v*29.5
    w,z,r=profile(y,rows);x=sin(th)*w
    z=np.where(cos(th)>0,front(x,y),.5*(z+r)+.5*(z-r)*cos(th))
    d,b,up,lo=eye(x);s,m,top,bot=lips(x)
    mask=~(((abs(d)<1.006)&(y<up+.073)&(y>lo-.09))|((s<.95)&(y<top)&(y>bot)))
    add('Head',vec(x,y+1.01*g(y,4.4)*smooth((6-z)/8)+.38*g(y,4)*smooth(abs(x)/6.9),z),mask|(cos(th)<0),wrap=True)
    # Inner and outer contours of each lid. Extend rims into the orbit.
    for side in (-1,1):
        walls=[]
        for upper in (True,False):
            u,v=grid(98,17)
            t=2*u-1
            d,b,up,lo=eye(side*(4.04+2.14*t))
            y0=up if upper else lo
            x0=side*(4.04+2.14*t)
            span=sqrt(sat(1-t*t))
            # The flange tapers past the lateral canthus on the upper lid.
            wing=smooth((t-.36)/.64) if upper else 0
            x=x0+side*(.27*t*v+(.63 if side>0 else .31)*wing*smooth(v/.61))
            height=(.48 if upper else .34)*span+.14
            y=y0+(v-.08)*height*(1 if upper else -1)-(.14 if side>0 else .31)*wing*smooth(v/.61)
            relief=(.55 if upper else .085)*(.21+.79*span)
            z=front(x,y)+relief*g(v-.24,.43)-.14*v**4
            add('Head',vec(x,y,z),out=[0,0,1])
            # Use the actual rim vertices for the eye correspondences. The
            # nearest skin point can be well behind the upper lip of the rim.
            rim=meshes['Head'][-1][0][:len(t[0])]
            if upper:
                lid_grids.append((sum(len(p) for p,n,f in meshes['Head'][:-1]),*t.shape))
                lid_anchors[0 if side<0 else 7]=rim[-1]
                lid_anchors[3 if side<0 else 4]=rim[0]
            lid_anchors[(1 if side<0 else 5)+int(not upper)]=rim[round((.47 if upper else .5)*(len(rim)-1))]
            # Return the rim into the hollow socket. Its internal wall and
            # the inset backing are dark, including at grazing angles.
            xe=x0+side*.72*t*v
            ye=y0+(-.08 if upper else .08)*height+v*(.65 if upper else -.65)
            ze=z[:1]-3.42*v
            wall=vec(xe,ye,ze)
            walls.append(wall)
            add('Void',wall.copy(),out=[0,-1 if upper else 1,0])
        for j in [0,-1]:
            add('Void',np.stack([wall[:,j] for wall in walls]),out=[0,0,1])
        add('Void',np.stack([wall[-1] for wall in walls]),out=[0,0,1])
        u,v=grid(72,32);t=u*2-1;x=side*(4.04+t*2.17);d,b,up,lo=eye(x)
        y=lo-.05+v*(up-lo+.1)
        def ez(x,y):
            return 8.69-.19*(abs(x)-3.94)-.084*(abs(x)-3.94)**2-.24*(y-15.16)**2
        add('Inlay',vec(x,y,ez(x,y)),out=[0,0,1])
        for name,r,h in [('InlayIris',1.04,.035),('InlayCore',.43,.055)]:
            a,t=grid(42,9);x=4.02*side+r*sin(a*2*pi)*t;y=15.45-.034*side+r*cos(a*2*pi)*t
            d,_,up,lo=eye(x)
            add(name,vec(x,y,ez(x,y)+h), (y<up)&(y>lo),out=[0,0,1])
        x=side*(1.43+.45*(u*2-1));y=9.62+.17*(abs(x)-1.3)+.22*(v*2-1)
        add('Void',vec(x,y,front(x,y)+.025), ((u*2-1)**2+(v*2-1)**2)<1,out=[0,0,1])
    u,v=grid(88,20)
    x=(2*u-1)*2.89;a,b,up,lo=lips(x)
    for sign in (1,-1):
        upper=sign==1
        H=(1.33+.16*g(a-.43,.28)-.19*g(a,.17) if upper else 1.15)*sat(1-a*a)**.46
        y=(up if upper else lo)+sign*H*v
        z=front(x,y)+(1.01 if upper else .96)*(.81*cos(v*pi*.5)+.29*sin(v*pi))*sat(1-a*a)**(.53 if upper else .91)-.06*v
        add('Lip',vec(x,y,z),out=[0,0,1])
        y0=up if upper else lo
        add('Lip',vec(x,y0,front(x,y0)+.63*sat(1-a*a)**.73-1.6*v),out=[0,-sign,0])
    add('Void',vec(x,lo+(up-lo)*v,front(x,b)+.06),out=[0,0,1])
    for s in [-1,1]:
        u,v=grid(48,23)
        r=v;a=u*2*pi
        add('Ear',vec(s*(9.78+.73*g(r-.75,.24)+.12*sin(a)-.25*cos(a)),11.45+2.02*r*sin(a),.19+1.82*r*cos(a)-.93*sin(a)),out=[s,0,0])
        sweep('Ear',[[s*9.69,10.43,.04,.07],[s*9.96,11.7,.12,.32],[s*9.98,12.11,-.69,.29],[s*10,13,-.61,.04]])
def hair():
    def roll(a,v):
        # Sections running from the centre part, over the ear, to the nape.
        # Each station has the hairline, the fullest point and the fillet seat.
        tracks=[
         [[0,25.07,9.6],[0,27.35,9.24],[0,29.32,7.33]],
         [[1.95,24.54,9.85],[2.06,26.68,9.66],[1.78,29.34,7.28]],
         [[3.85,24.09,9.6],[4.29,26.4,9.64],[3.62,29.03,7.10]],
         [[5.54,23.62,8.97],[6.23,25.89,9.51],[5.34,28.63,6.78]],
         [[6.91,22.39,8.02],[7.91,25.01,9.27],[6.57,28.16,6.15]],
         [[8.18,20.82,6.99],[9.48,24.18,8.83],[7.64,27.54,5.47]],
         [[8.84,19.32,6.05],[10.94,22.94,8.04],[8.65,26.75,4.51]],
         [[9.4,17.51,5.08],[12.13,21.25,7.24],[9.4,25.89,3.22]],
         [[9.62,15.82,4.29],[13.03,19.44,5.68],[10.02,25.02,1.77]],
         [[9.92,13.98,3.35],[13.68,17.81,4.06],[10.48,24.08,.06]],
         [[10.15,12.43,2.22],[13.95,16.38,2.03],[10.63,23.07,-1.5]],
         [[10.16,11.63,.44],[13.97,15.57,.02],[10.6,21.98,-3.19]],
         [[10.29,11.30,-1.18],[13.81,15.01,-2.21],[10.21,20.81,-4.68]],
         [[10.06,10.34,-2.96],[13.31,14.15,-4.37],[9.44,19.66,-6.31]],
         [[9.36,9.09,-4.88],[12.39,13.64,-6.53],[8.19,18.7,-8.13]],
         [[8.29,8.63,-6.97],[10.87,12.94,-8.74],[6.71,17.93,-9.66]],
         [[6.8,8.26,-8.69],[8.71,12.45,-10.76],[5.05,17.35,-10.98]],
         [[4.76,8.22,-10.5],[6.31,12.19,-12.7],[3.35,17.19,-11.73]],
         [[2.54,8.15,-11.95],[3.41,12.18,-13.95],[1.76,17.07,-12.17]],
         [[0,8.16,-12.4],[0,12.23,-14.42],[0,17.04,-12.4]]
        ]
        h=abs(a)/pi
        u=19*h
        inner,crest,band=np.moveaxis(spline(h,np.array(tracks).reshape(-1,9)).reshape(*h.shape,3,3),-2,0)
        # Round the roll transversely. Keep its underside continuous through
        # the temple, with no separate overlapping side or forehead panels.
        side=smooth((u-1)/7)*smooth((19-u)/5)
        t=v+(.5-.5*cos(pi*v)-v)*(.16+.78*side)
        p=inner*(1-t[...,None])+band*t[...,None]+(crest-.5*(inner+band))*sin(v*pi)[...,None]
        # The two banks meet in a furrow. Waves lift at the part, flatten
        # over the brow, dip at the temple and then curl back under the band.
        sign=np.sign(a)
        envelope=smooth(u/1.45)*smooth((19-u)/2.8)
        p[...,1]+=.18*g(u,.66)*(1-v)-.15*g(u-1.8,1.3)
        p[...,1]+=.36*g(u-1.45,2.2)*smooth((v-.42)/.54)
        p[...,0]-=.28*g(u-10.15,1.66)*sin(pi*v)
        p[...,2]+=.34*g(u-6.3,2.1)*(1-v)**2
        p[...,1]+=.27*sign*envelope*g(u-7,3.6)
        p[...,0]-=.33*g(u-7.7,2.25)*(1-v)**2+.58*g(u-6,2.7)*sin(pi*v)
        p[...,2]+=-.77*g(u-9.5,2.84)*(1-v)**2
        p[...,1]-=.52*g(u-12.8,2.1)*(1-v)**2
        p[...,1]+=.21*sin(1.72*u+4*v+.74*sign)*envelope
        p[...,1]-=.71*g(u-9.3,1.5)*sin(pi*v)
        p[...,0]-=.27*g(u-10.9,2.2)*sin(pi*v)
        p[...,0]-=1.12*g(u-8.15,2.68)*sin(pi*v)
        p[...,1]+=.45*g(u-2,2.6)*sin(pi*v)
        p[...,1]+=.48*g(u-5.4,2.7)*(1-v)**2-.63*g(u-12.2,2.6)*sin(pi*v)
        p[...,2]-=.92*g(u-8.55,2.37)*sin(pi*v)
        p[...,0]-=.44*g(u-12,2.6)*sin(pi*v)
        p[...,0]+=.24*g(u-10.6,1.6)*(1-v)
        p[...,2]-=.95*g(u-6.8,2.3)*(1-v)
        p[...,2]+=.58*g(u-5.5,2.9)*sin(pi*v)
        p[...,2]-=.85*g(u-7.9,2.5)*sin(pi*v)
        p[...,1]+=.38*g(u-4.15,2.6)*(1-v)
        p[...,0]-=.34*g(u-4.9,1.7)*(1-v)
        p[...,0]+=.25*g(u-10.9,1.8)*(1-v)
        # Crests read across the three-quarter profile. Heights are measured
        # downwards in the 640 px Yerevan side view. Continue behind the break.
        # x stations 180 .. 580 every 25 pixels. The lock boundaries
        # are interpolated in space, with a separate rhythm on the reverse.
        from registration import axes
        sidecam=axes(.929,.232,.133)
        sx,sy=np.moveaxis((headspace(p)-[1.4,200.7,2])@sidecam.T*19.08+[295.1,588.5],-1,0)
        sx+=.5*(1-sign)*(13*sin(.016*sy)+8*sin(.037*sx+.011*sy))
        sy+=.5*(1-sign)*(12*cos(.04*sx)+8*sin(.045*sx+.028*sy))
        def phase_at(x,y,rows):
            # Smoothly invert the measured heights to an arc coordinate.
            a=spline(sat(x),np.asarray(rows).T)
            mid=a[...,1:-1]
            wid=mx(14,(a[...,2:]-a[...,:-2])*.61)
            return np.sum(.5+.5*np.tanh(1.85*(y[...,None]-mid)/wid),axis=-1)+.5
        # The projecting side waves fork and rejoin. Use the best-defined
        # continuous paths, with uniform padding beyond the visible boundary.
        ridges=[
        [57,62,63,65,63,70,77,91,105,121,141,163,188,209,231,257,283],
        [76,82,86,81,87,94,94,111,134,147,164,185,212,228,244,274,305],
        [93,103,101,109,111,104,122,150,147,140,167,193,211,239,266,303,327],
        [109,119,120,133,128,123,149,168,166,155,188,211,232,253,284,318,344],
        [128,135,140,149,146,145,177,193,186,177,196,227,248,270,301,332,365],
        [145,154,160,168,158,164,202,217,209,190,207,237,263,285,312,349,383],
        [167,172,179,190,184,205,246,267,262,243,222,226,251,262,304,348,391],
        [185,198,205,218,216,239,275,302,300,279,256,259,276,287,320,362,410],
        [210,223,236,248,246,273,313,344,345,333,342,318,301,312,341,378,430],
        [233,249,264,275,280,309,349,383,389,382,363,353,354,363,387,412,452],
        [251,267,284,293,305,321,352,386,404,412,412,405,394,392,411,439,522],
        [280,296,317,344,352,367,383,409,432,449,452,451,434,431,451,468,539],
        [313,328,350,366,381,393,416,446,463,484,493,490,470,473,495,509,557]]
        phase=phase_at((sx-180)/400,sy,ridges)
        # Sparse front-view guides in the Prins frame at 16 px intervals.
        fx=p[...,0]*14.45
        fy=459-14.4*p[...,1]
        frontrows=[[24,25,24,24,27,30,36,46,59,73,91,111,126],
                   [32,34,42,41,37,42,48,58,76,79,100,122,141],
                   [37,48,62,57,51,54,68,81,77,87,111,130,149],
                   [45,63,75,74,68,70,84,94,87,96,124,143,161],
                   [54,76,87,86,84,88,102,108,99,107,135,157,184],
                   [75,94,105,101,102,110,115,124,115,129,161,184,208],
                   [91,114,122,119,129,136,139,146,148,159,186,220,256]]
        ff=phase_at(fx/192,fy+.5*(1-sign)*(4*sin(fx*.11)+3*sin(fx*.043)-2),frontrows)
        blend=smooth((u-2.7)/4.1)
        observed=ff*(1-blend)+phase*blend
        # Interpolate in combing order at foreshortened sections. Preserve
        # spacing where waves merge in the photographs, especially at the ear.
        start,end,turn=profile(u,[
          [0,6.3,2.14,0],[1.2,5.7,.79,-.14],[2.3,6.1,1.14,.21],[3.8,6.14,.91,-.19],
          [5.1,7.65,.6,.07],[6.9,10.7,.62,.56],[8.1,11.36,.87,.12],[9.4,11.6,1.12,-.54],
          [11.3,11.85,1.53,.45],[12.65,12.21,1.86,.8],[14.62,11.55,2.58,-.39],
          [16,12.23,3.32,.22],[17.5,11.3,3.61,-.25],[19,11.81,4.7,.12]])
        amount=v+side*(.47*(.5-.5*cos(pi*v)-v)-.19*sin(pi*v))
        guide=start+(end-start)*amount+turn*sin(pi*v)
        q=guide+(.74-.26*side)*(1-smooth((u-10.6)/3.15))*1.24*np.tanh((observed-guide)/1.24)
        # Follow the side photograph through the projecting temple, where
        # following the angular parameter alone would turn the flutes upright.
        q+=(phase-q)*smooth((u-4.35)/2.5)*(.78-.45*smooth((v-.75)/.19))*(1-smooth((u-12.8)/3.5))
        q+=.095*sin(1.84*u+11*v+.68*sign)+.039*cos(3.5*u-19*v)
        # The forward-facing return above each cheek has a distinct bend.
        q+=side*(.27*sin(1.69*u+2.3*v+.16*sign)+.16*sin(2.31*u-5.7*v))
        # Trace the outward return where the lock turns towards the viewer.
        # Rows are ridge heights at x=325,335,...,425 in the front photograph.
        arc=[
          [54,56,58,63,69,78,84,87,82,76,74],
          [69,66,70,73,81,89,94,96,94,87,83],
          [87,79,78,83,96,104,107,108,105,99,95],
          [99,95,91,96,110,120,123,122,116,111,108],
          [113,110,106,111,126,139,144,143,136,126,117],
          [129,129,125,132,149,162,168,164,156,145,136],
          [143,143,143,151,174,187,192,188,178,168,159],
          [157,157,161,177,199,212,219,218,208,193,185],
          [176,181,186,203,224,240,246,245,236,221,207],
          [203,205,211,231,251,266,272,269,259,248,236],
          [224,231,237,255,272,287,293,289,281,268,255],
          [240,247,256,272,288,305,313,309,302,292,278]]
        tx=215+14.43*p[...,0]-1.19*p[...,2]
        ty=459-14.44*p[...,1]+.51*p[...,0]+.37*p[...,2]
        backbend=phase_at((tx-325)/100,ty+sign*3.8*sin(.089*tx+.029*ty),arc)+.38
        mix=smooth((u-4.4)/2.6)*(1-smooth((u-10.4)/2.7))*(1-smooth((v-.39)/.29))
        q+=.74*mix*(backbend-q)
        q+=.124*sin(1.35*u-7*v+.84*sign)*g(u-2.8,2.4)
        q-=.25*g(u,.55)*sin(pi*v)
        q+=.074*sin(3.36*u+4.12*v+1.45*sign)*g(u-4.3,4.35)
        for _ in range(round(7*Q*Q)):
            q=.5*q+.25*(np.roll(q,-1,1)+np.roll(q,1,1))
        theta=pi*h
        b=2*pi*q
        groove=.5+.26*sin(u*.81-8*v+sign*.72)
        flute=.35*cos(b)-.092*cos(2*b)+.12*sin(2*b+groove*2.8)+.052*sin(3*b+1.1)+.029*sin(4*b+u)
        # Paired channels vary in depth, splitting at the turn into the band.
        flute+=.051*sin(2.18*b+sin(u*2.4)-2.3*v)*(.68+.32*cos(u+6*v))
        flute+=.021*sin(3.86*b+.4*sin(1.93*u)+7*v)
        flute+=.041*sin(3*b+sin(1.6*u+4*v)+2.1*v)*smooth((u-1.3)/4)
        strength=(.395+.54*side)*(.94+.18*sin(2.32*u+5*v))*(.15+.85*smooth(v/.23))
        strength*=1-.42*g(u-10.2,1.68)*g(v-.55,.19)
        # Round the leading edge where the temple roll folds underneath.
        r=flute*strength-.32*g(u,.34)+.14*side*sin(1.47*u+6*v)*envelope
        radial=vec(sin(theta),(t-.41)*.82,cos(theta))
        if np.ptp(v)>0:
            tangent=np.gradient(p,axis=1)*sign[...,None]
            normal=unit(np.cross(tangent,np.gradient(p,axis=0)))
            radial=unit(radial+(normal-radial)*(.86*smooth(u/1.9)*smooth((18.9-u)/1.8)*smooth(v/.39))[...,None])
        p+=radial*(r*(1-smooth((v-.91)/.09)))[...,None]
        p[...,0]*=sign
        if np.ptp(v)>0:
            # Ease the projection at sharp bends without opening the seam.
            for _ in range(max(1,round(2*Q*Q))):
                delta=(np.roll(p,-1,1)+np.roll(p,1,1)-2*p)
                p+=delta*(.175*smooth(v/.13)*smooth((1-v)/.14))[...,None]
        return p
    # full front roll plus beveled boundary
    u,v=grid(636,202);a=2*pi*(u-.5)
    add('Hair',roll(a,v),wrap=True)
    u,v=grid(636,9);a=2*pi*(u-.5)
    for top in (0,1):
        p=roll(a,0*v+top);p[...,1]+=(1 if not top else -1)*(.38*v*v-.11*sin(pi*v))
        p[...,[0,2]]*=1-.24*v[...,None]
        add('Hair',p,flip=not top,wrap=True)
    # band tilted up over central part
    u,v=grid(204,21);a=2*pi*(u-.5);b=2*pi*v
    p=roll(a,v*0+1)
    # smooth band bridging fluting
    for _ in range(18):p=.5*p+.25*(np.roll(p,1,axis=1)+np.roll(p,-1,axis=1))
    R=.43*cos(b)+.12+.044*cos(3*b)
    add('Hair',p+vec(R*sin(a),.47*sin(b),R*cos(a)),wrap=True)
    u,v=grid(326,68);a=2*pi*(u-.5);b=v*pi/2
    p=roll(a,0*v+1)
    for _ in range(25):p=.5*p+.25*(np.roll(p,1,axis=1)+np.roll(p,-1,axis=1))
    p[...,1]+=sin(b)*(30.08-p[...,1])-.51*cos(b)
    # Comb swept across the crown away from a soft sagittal part.
    X=p[...,0]*cos(b);Z=p[...,2]*cos(b)-2.42*sin(b)
    C=Z+.47*sqrt(X*X+.18)+.33*sin(.81*X+.41*Z)+.23*sin(Z*.38+X)
    t=2.65*C+.66*sin(X*.35)
    ribs=.14*sin(t)+.079*sin(2*t-.31)+.037*cos(3*t)-.23*g(X,.38)
    p[...,1]+=ribs*sin(b)
    p[...,0]=(p[...,0]*cos(b)+ribs*sin(a)*cos(b))
    p[...,2]=(p[...,2]+ribs*cos(a))*cos(b)-2.42*sin(b)
    add('Return',p,wrap=True)
    def bun(p,a,b):
        return p*((1+.112*sin(a*13+b*4)*cos(b)+.049*sin(27*a+b*9)*cos(b))[...,None])
    oval('Return', [0,12.94,-11.87],[5.6,4.55,2.26],117,46,bun)
    for s in [-1,1]:
        # A flattened spiral on each side of the neck, with asymmetric bends.
        neckcurl=[[9.17,10.45,-3.8,.28],[9.85,8.76,-3.2,.89],[9.17,8.01,-3.44,.92],[8.96,7.79,-1.51,.88],[8.78,7.92,.19,.92],[8.32,6.94,.57,.81],[8.38,6.18,-.32,.71],[8.57,5.63,-2.01,.91],[8.76,4.5,-2.48,1.12],[8.9,3.54,-1.81,1.01],[8.75,3.41,-.41,.84],[8.53,3.94,.88,.74],[8.59,3.81,1.83,.81],[8.79,2.8,1.82,.98],[9.01,2.1,.84,.89],[9.25,1.53,-.46,.73],[9.47,.64,-.32,.51],[9.54,-.09,.69,.27],[9.6,-.74,.98,.025]]
        sweep('Hair',[[s*(x-(.85 if s<0 else .17)),y+.22*s*sin(y),z+.31*s*cos(y*.71)-.89,r*1.01,.7*r] for x,y,z,r in neckcurl],32,119,(s,0,.21),.19)
        # Comma-shaped wisps turn forward across each cheek, just above the lobe.
        temple=[[9.62,16.41,4.34,.36],[9.68,14.41,4.19,.57],[9.83,13.46,3.58,.64],[9.92,12.21,3.31,.71],[9.81,11.21,3.61,.69],[9.54,10.86,4.58,.61],[9.04,11.08,5.52,.51],[9.04,11.69,6.03,.38],[9.23,12.45,5.78,.19],[9.01,12.91,5.43,.025]]
        sweep('Hair',[[s*(x-.05),y+.05,z-1.24,r*.92,.7*r] for x,y,z,r in temple],32,82,(s,0,.47),.22)
        first=sum(len(p) for p,n,f in meshes['Hair'])
        forelock=[[.11,25.42,.21],[.56,24.64,.21],[1.36,24.04,.24],[2.5,23.67,.2],[3.14,23.08,.18],[3.05,22.51,.17],[2.62,22.21,.145],[2.08,22.24,.017]]
        sweep('Hair',[[s*x,y+.18*s*sin(1.44*x),front(s*x,y-.31)+.052,r*.89] for x,y,r in forelock],18,49,grooves=.17)
        forelocks.append((first,len(meshes['Hair'][-1][0]),max(7,round(18*Q))))
# Indexed triangle groups carry the material semantics through glTF
def combine():
    groups=[]
    for k,parts in meshes.items():
        p,n,f=zip(*parts)
        F=np.concatenate([a+i for a,i in zip(f,np.cumsum([0]+[len(x) for x in p]))])
        groups.append((k,np.concatenate(p),np.concatenate(n),F))
    return groups
def export(groups):
    blob=bytearray()
    js=dict(asset={'version':'2.0','generator':'Anahit Project'},scene=0,scenes=[{'nodes':[]}],meshes=[],nodes=[],buffers=[],bufferViews=[],accessors=[],materials=[])
    def field(array):
        while len(blob)%4:blob.extend(b'\0')
        js['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=array.nbytes))
        blob.extend(array.tobytes())
        acc=dict(bufferView=len(js['bufferViews'])-1,count=len(array),componentType={'f':5126,'I':5125,'H':5123,'B':5121,'b':5120}[array.dtype.char],type='SCALAR' if array.ndim==1 else ('VEC3' if array.shape[1]==3 else 'VEC4'))
        if array.dtype.char in 'bB':acc['normalized']=True
        if array.dtype.char=='f':acc.update(min=array.min(axis=0).tolist(),max=array.max(axis=0).tolist())
        js['accessors'].append(acc)
        return len(js['accessors'])-1
    for i,(k,p,n,f) in enumerate(groups):
        assert np.isfinite(p).all() and np.isfinite(n).all()
        rgb={'Inlay':[.486,.404,.288],'InlayIris':[.096,.046,.018],'InlayCore':[.005]*3,'Void':[.006,.003,.002],'Lip':[.465,.213,.117]}.get(k,[.48,.251,.119])
        js['materials'].append(dict(name=k,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=rgb+[1],metallicFactor=0 if k.startswith(('Inlay','Void')) else .88,roughnessFactor=.39)))
        n[np.linalg.norm(n,axis=1)<.5]=[0,1,0]
        at=dict(POSITION=field((p*.01).astype('f')),NORMAL=field(n.astype('f')))
        if os.path.isfile('tools/bake') and '--fast' not in sys.argv:at['COLOR_0']=field(np.c_[np.repeat(ao[i][:,None],3,axis=1),np.full(len(p),255,'B')])
        if k in colour:at['_GLASS' if k.startswith('Inlay') else '_PATINA']=field(colour[k])
        js['meshes'].append(dict(name=k,primitives=[dict(attributes=at,indices=field(f.ravel().astype('H' if len(p)<65536 else 'I')),material=i)]))
        js['nodes'].append(dict(mesh=i,name=k))
        if k.startswith('Inlay'):
            if len(js['scenes'])<2:js['scenes'].append({'name':'Optional glass study','nodes':[]})
            js['scenes'][1]['nodes'].append(i)
        else:js['scenes'][0]['nodes'].append(i)
    while len(blob)%4:blob.extend(b'\0')
    js['buffers']=[dict(byteLength=len(blob))]
    h=json.dumps(js,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    path={'master':'master/Anahit.glb','web':'site/assets/anahit.glb','lite':'site/assets/lite.glb'}[quality]
    open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,len(h)+28+len(blob),len(h),b'JSON')+h+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
    print(path,len(blob),sum(len(f) for k,p,n,f in groups),'triangles')
if __name__=='__main__':
    head();hair()
    if '--study' not in sys.argv:exec(Path('tools/body.py').read_text())
    from registration import register
    groups,colour=register(combine(),headspace,quality,lid_anchors,(forelocks,lid_grids))
    if "--study" in sys.argv:sys.exit()
    from drapery import fit_mantle
    fit_mantle(groups,Q)
    if quality=="master":groups=[m for m in groups if not m[0].startswith('Inlay')]
    if os.path.isfile('tools/bake') and '--fast' not in sys.argv:
        import subprocess
        xyz=np.concatenate([np.c_[p,n] for k,p,n,f in groups]).astype('f')
        offsets=np.cumsum([0]+[len(p) for k,p,n,f in groups])
        tri=np.concatenate([a[3]+i for a,i in zip(groups,offsets)]).astype('I')
        data=subprocess.check_output(['tools/bake'],input=struct.pack('II',len(xyz),len(tri))+xyz.tobytes()+tri.tobytes())
        ao=np.split(np.frombuffer(data,'B'),offsets[1:-1])
    export(groups)
