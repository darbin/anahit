"""Sculpt hair and neck after registration. Work in the orthonormal
front camera frame, where relief and lateral distances share one unit.
The underlying face and the body below the collar are kept fixed.
"""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,maximum as mx,minimum as mn
from sculpt import smooth,unit,vec,profile,spline,g,sat
from dense import render,sample,ORIGIN

def soften(p,sx,sy):
    # Heat kernel around the continuous roll. Extend both ends of the
    # cross-section with their first derivative, keeping the lip intact.
    h,w=p.shape[:2]
    n=min(h-1,max(1,round(2.9*sy)))
    ext=np.concatenate([2*p[0]-p[n:0:-1],p,2*p[-1]-p[-2:-2-n:-1]])
    ax=np.fft.rfftfreq(w)[None,:]*sx
    ay=np.fft.fftfreq(len(ext))[:,None]*sy
    kernel=exp(-2*pi*pi*(ax**2+ay**2))
    return np.fft.irfft2(np.fft.rfft2(ext,axes=(0,1))*kernel[...,None],s=ext.shape[:2],axes=(0,1))[n:n+h]

def frame(p):
    along=np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)
    # The frontal frame uses +Y down.
    n=unit(np.cross(np.gradient(p,axis=0),along))
    return n

def banks(p,A,o):
    h,w=p.shape[:2]
    a,v=np.meshgrid(np.arange(w)/w*2-1,np.linspace(0,1,h))
    u=abs(a)*19
    s=np.sign(a)
    # Reconstruct the envelope, then recut the waves as uninterrupted
    # bands running from the parting round the temples to the nape.
    x=soften(p,w*.011,h*.05)
    x+=.49*(x-soften(x,w*.008,h*.035))
    taper=smooth(u/.48)*smooth((19-u)/2.1)
    x[...,1]+=smooth((u-8)/6)*g(v,.53)*6
    x[...,0]-=s*5.3*smooth((u-10)/5)*sin(v*pi)
    # Tilt of the central part, two asymmetric temple returns and a
    # slightly higher root on the viewer's right.
    x[...,0]+=2.7*g(u,.69)*(1-v)+5.4*g(u,.86)*sin(pi*v)
    x[...,0]+=s*(4.73+.72*s)*g(u-9.73,2.8)*g(x[...,1]-221,61)
    x[...,1]-=3.1*g(u-2,1.06)*(1-v)
    x[...,1]+=3.1*g(u-1.27,.7)*g(v,.21)
    x[...,2]+=3.38*g(u-1.39,1.1)*g(v,.22)
    x[...,2]+=1.6*g(u,.63)*g(v,.25)
    x[...,2]+=14.12*g(u,2.67)*g(v-.562,.53)*smooth(v/.27)
    x[...,1]+=5.1*g(u-3.95,1)*(1-v)*(1+.44*s)
    x[...,1]+=2.92*g(u,.23)*(1-v)
    x[...,1]-=3.07*g(u-5.59,1.34)*(1-v)
    x[...,1]+=4.14*g(u-7.9,1.6)*(1-v)*s
    x[...,2]+=6.8*g(u-6.4,2.6)*(1-v)**2
    x[...,1]-=3.64*g(u-11.6,1.55)*sin(v*pi)
    # The fillet drops behind the ear, rising above the central parting.
    x[...,1]-=(3.7*g(u-2.4,1.65)-.56*g(u,1.8))*v**3
    x[...,1]+=9.8*g(u-11.5,2.6)*v**2
    x[...,2]-=8*g(u-13.22,2.15)*v**2
    # Ridge centre heights in the first and fourth reference frames. Each
    # row runs down one column, from the fillet to the hair above the ear.
    # Continue the end samples into the fold (hidden by the next wave).
    right=[
        [211,44,51,59,69,80,91,108,135,167,195,216],
        [220,43,52,62,73,84,95,114,143,172,196,218],
        [229,46,58,69,81,91,101,118,148,173,198,221],
        [245,52,65,78,89,98,107,123,151,178,200,229],
        [261,55,68,80,90,101,111,128,157,183,207,235],
        [280,54,65,76,88,99,111,134,158,189,214,234],
        [293,57,66,79,91,103,117,134,157,184,211,230],
        [314,65,78,91,105,119,129,146,168,195,218,243],
        [328,70,80,94,106,118,131,151,173,200,224,248],
        [342,77,88,99,113,125,139,159,183,211,235,255],
        [351,74,85,95,107,119,133,155,181,209,236,254],
        [361,82,91,102,114,127,143,166,196,221,248,271],
        [371,90,101,114,129,143,162,188,213,239,263,285],
        [386,112,127,141,155,173,190,212,237,260,279,298],
        [399,113,126,142,154,172,191,211,236,260,278,299],
        [411,104,119,135,148,160,179,200,225,251,274,294],
        [425,113,124,135,145,158,171,192,216,240,266,292],
        [441,117,128,140,156,173,191,212,234,254,274,303]]
    left=[
        [0,44,53,60,70,82,94,111,139,165,193,224],
        [12,48,59,70,81,91,103,118,143,169,198,228],
        [32,53,68,82,93,102,111,128,149,174,202,231],
        [48,61,75,84,95,105,118,134,160,190,221,251],
        [65,68,79,88,99,111,123,141,166,201,228,254],
        [81,73,82,90,101,113,125,149,171,204,230,256],
        [94,76,84,96,109,122,137,158,184,210,235,263],
        [108,77,88,101,118,134,151,171,192,217,243,266],
        [120,86,100,115,132,148,164,184,203,227,250,271],
        [131,84,96,107,123,140,156,175,202,224,247,271],
        [141,92,103,116,132,149,168,189,214,233,256,275],
        [152,106,120,136,152,172,194,214,235,254,271,288],
        [164,111,124,142,159,181,201,220,239,256,273,292],
        [176,102,118,134,150,172,193,211,232,252,271,291],
        [191,106,120,135,150,166,181,204,222,243,265,288]]
    profileRows=[
        [160,72,87,99,110,125,143,165,186,212,235,260],
        [181,78,91,102,114,129,149,171,194,219,244,275],
        [205,82,99,113,126,142,158,182,205,234,260,302],
        [231,93,107,123,141,155,167,187,216,239,274,310],
        [254,104,117,132,143,156,174,198,224,253,289,325],
        [274,103,113,126,139,157,180,202,234,262,301,343],
        [293,111,126,143,159,181,202,232,264,296,330,362],
        [309,117,137,160,181,211,236,268,302,336,365,391],
        [328,114,134,158,183,210,251,287,319,351,380,409],
        [346,121,152,177,202,231,270,304,340,380,415,439],
        [361,132,160,184,210,243,271,306,343,385,416,443],
        [379,145,172,192,214,244,264,297,343,385,415,446],
        [394,159,171,187,203,222,245,281,334,379,414,447],
        [414,172,184,198,210,219,240,266,316,371,405,445],
        [429,183,196,211,225,237,251,269,307,362,397,438],
        [451,203,218,234,247,259,273,292,320,358,398,444],
        [478,222,239,256,270,289,303,317,339,348,389,427],
        [503,249,266,284,302,317,331,346,360,373,406,434],
        [527,262,285,309,326,342,357,374,389,406,432,455],
        [548,281,307,329,346,363,381,398,414,432,450,473],
        [576,293,315,335,355,371,389,404,424,443,466,489]]
    def phase(xx,yy,rows):
        # Smooth interpolation in the local spacing of the locks. Use
        # centred differences at each crest, even where two locks meet.
        tab=np.array(rows,float)
        t=np.interp(xx,tab[:,0],np.arange(len(tab))/(len(tab)-1))
        r=spline(t,tab[:,1:])
        i=np.clip((yy[...,None]>=r).sum(-1)-1,0,r.shape[-1]-2)
        def grab(j):return np.take_along_axis(r,j[...,None],axis=-1)[...,0]
        f=grab(i)
        return i+(yy-f)/mx(grab(i+1)-f,6.8)
    X,Y,Z=x.transpose(2,0,1)
    fr=np.where(a>=0,phase(X,Y,right),phase(215-X,Y,left))
    # Project the two sides separately. Shift the turns on the reverse so
    # the two banks have different lengths and curl in different rhythms.
    from registration import axes
    from angles import projection
    R,t=projection([1.027,.233,.113,18.903,312.827,587.819],axes)
    reflected=x.copy()
    reflected[...,0]=215+abs(X-215)
    sx,sy,sz=((reflected-o)@np.linalg.inv(A.T)@R.T+t).transpose(2,0,1)
    ss=phase(sx+mn(s,0)*(9*sin(1.3*u+v*4)+10),sy+mn(s,0)*10*sin(u*.74-2*v),profileRows)
    m=smooth((u-3.9)/3.91)*smooth((v-.135)/.56)
    m+=(1-m)*smooth((u-8.22)/3.11)
    q=fr+(ss-fr)*m
    q+=.43*g(u-10.23,1.64)*g(v-.45,.286)
    # Turn the ridges along the back of the skull before they converge.
    # Match derivatives across the return using a gradual loss of pitch.
    back=10.38-7.18*v+.26*sin(1.46*u+4*v)*taper+.22*cos(2.4*u-4.5*v)*taper
    q+=(back-q)*smooth((u-13.64)/2.6)
    q+=.095*sin(2.16*u+9.41*v)*taper+.047*cos(3.74*u-5.1*v+.26*s)*taper
    # Interpolate phase around the bend instead of allowing a row to turn
    # back on itself as the surface becomes tangent to the side camera.
    along=soften(q[...,None],w*.0102,h*.030)[...,0]
    steps=mx(-np.diff(along,axis=0),4.55/h)
    arc=np.concatenate([np.zeros((1,w)),np.cumsum(steps,axis=0)])
    locked=along[0]-arc+.28*arc[-1]+.28*(along[-1]-along[0])
    mix=smooth((u-5.2)/3.5)*smooth((17.7-u)/3.9)
    q=soften(q[...,None],w*.0062,h*.018)[...,0]
    q+=(locked-q)*mix*.92
    q-=.14
    t=2*pi*q
    wave=g(u-8.43,3.82)
    b=sin(pi*v)
    # Lower ridges undercut broad locks with double chased lines.
    # Secondary branches open up, run partway around a bend and fade.
    split=.78*sin(1.57*u-5*v+.48*s)+.51*sin(2.27*u+7.76*v)
    rise=.81*cos(t)+.16*sin(2*t+.74*split)-.17*cos(2*t)
    chase=.143*cos(2.65*t+split)+.084*sin(3*t-2.1*split)
    chase+=.125*sin(2*t+.94*u-5*v)+.077*sin(3.4*t+.36*u+4*v)
    level=(1.41+3.38*smooth((u-1)/6)-1.78*smooth((u-14)/4))
    level*=.88+.193*sin(u*1.12+v*9.17)+.081*sin(2.42*u-2.2*v)
    level*=1-.25*g(u-6,1.86)
    level*=1+.14*g(u-10.22,2.7)
    fade=(.18+.82*smooth(v/.168))*(1-smooth((v-.89)/.11))
    ridge=(rise+chase*(1-.57*mix))*level*fade*(1-.69*g(u,.166))
    ridge-=3.72*g(u,.18)*(1-.68*v)
    ridge+=1.1*g(u-.24,.14)
    ridge+=1.49*wave*sin(u*2.23+5.13*v)*b
    # Retain small differences in the cast surface from the photometric fit.
    old=soften(p,w*.0016,h*.006)-soften(p,w*.0068,h*.024)
    N=frame(x)
    ridge+=.22*(N*old).sum(-1)
    x+=N*ridge[...,None]
    x[...,1]-=1.94*g(u-2.8,1.59)*sin(pi*v)
    x[...,2]+=6.2*smooth((u-11.3)/5)
    x[...,1]+=4.14*smooth((u-13)/4)
    return soften(x,w*.002,h*.0065)

def loop_sample(curve,n):
    t=np.arange(n)/n*len(curve)
    i=t.astype(int)
    return curve[i]+(curve[(i+1)%len(curve)]-curve[i])*(t-i)[:,None]

def fillet(band,roll,cap):
    # An oval fillet runs right across the join. Rotate its section with
    # the slope of the head rather than holding it horizontal at the ear.
    boundary=soften(roll,len(roll[0])*.008,2)[-1]
    axis=loop_sample(boundary,band.shape[1])
    S=unit(np.roll(axis,-1,axis=0)-np.roll(axis,1,axis=0))
    R=unit((axis-[223,238,-19])*[.96,.88,1.])
    B=unit(np.cross(S,R))
    N=unit(np.cross(B,S))
    u=np.arange(len(axis))[None]/len(axis)*2*pi-pi
    b=np.linspace(0,2*pi,len(band))[:,None]
    radius=5.13+.4*sin(5*u)+.38*cos(9*u)+.31*sin(3*b+.33)
    band[:]=axis[None]+B*(radius*1.22*sin(b))[...,None]+N*(radius*cos(b)-1.31)[...,None]
    # Reconstruct the crown as a low dome with curving, combed sections
    # drawn back over the skull. Its displaced boundary fits under the band.
    h,w=cap.shape[:2]
    a,v=np.meshgrid(np.arange(w)*2*pi/w-pi,np.linspace(0,1,h))
    edge=loop_sample(boundary,w)
    crown=soften(cap,w*.009,h*.045)
    crown+=(edge-crown[0])[None]*(1-v[...,None])**2
    crown[...,1]-=4.03*smooth(v/.26)
    crown+=smooth((v-.27)/.42)[...,None]*(soften(crown,w*.033,h*.088)-crown)*.96
    crown[...,2]-=4.66*smooth((-crown[...,2]+9)/86)*sin(pi*v)
    X,Y,Z=crown.transpose(2,0,1)
    r=X-231
    path=Z+.53*sqrt(r*r+12)+5.2*sin(.032*Z+.06*r)+3.8*cos(.047*r-.021*Z)
    phase=path*.177+1.41*sin(.017*Z+.036*r)
    ribs=(2.47*cos(phase)+.55*sin(2*phase-.32)+.36*sin(3.18*phase+.91*cos(.075*r)))
    ribs+=.85*cos(1.71*phase-.03*Z)
    ribs-=3.18*g(r,3.4)
    cap[:]=crown+unit((crown-[224,251,-25])*[1,.78,1.13])*(ribs*smooth(v/.092))[...,None]
    cap[:]=soften(cap,w*.0043,h*.015)
    cap[-1]=cap[-1].mean(0)

def finish(points,tri,part,Q,A,o):
    hair=points[part==4]
    indices=np.flatnonzero(part==4)
    markers={}
    def count(n):return round(n*Q)
    def take(w,h):
        nonlocal cursor
        n=count(w)*(count(h)+1)
        block=hair[cursor:cursor+n].reshape(-1,count(w),3)
        cursor+=n
        return block
    cursor=0
    roll=take(636,202)
    midline=indices[:cursor].reshape(roll.shape[:2])[:,count(636)//2]
    roll[:]=banks(roll,A,o)
    for k in [0,-1]:
        lip=take(636,9)
        lip[:]+=(roll[k]-lip[0])[None]
    band=take(204,21)
    crown=points[part==6]
    cap=crown[:count(326)*(count(68)+1)].reshape(-1,count(326),3)
    fillet(band,roll,cap)
    if np.any(part==7):
        neck=(points[part==7]-o)@np.linalg.inv(A.T)+ORIGIN
        neck_contour(neck.reshape(-1,count(145),3))
        points[part==7]=(neck-ORIGIN)@A.T+o
    skin=render(points,tri[part[tri[:,0]]==1],part)[0]
    for i,s in enumerate((-1,1)):
        def crest(n,t):
            return indices[cursor+round(t*count(n))*count(32)+count(32)//4]
        # Back edge of the middle coil beneath each ear.
        markers[33-2*i]=crest(119,.42 if s>0 else .485)
        if s>0:front_bend=crest(119,.681)
        spiral=take(32,119)
        if s==1:markers[36]=crest(82,.687)
        temple=take(32,82)
        forelock=take(18,49)
        if np.any(part==7):
            lateral(spiral,NAPE,points,tri,part,s,A,o,'nape',Q)
        lateral(temple,TEMPLE,points,tri,part,s,A,o,'temple',Q)
        relief(forelock,FRINGE[i],skin,s,'brow')
    assert cursor==len(hair)
    points[part==6]=crown
    points[part==4]=hair
    fit_detail(points,tri,part,A,o,roll,Q)
    # Re-evaluate silhouette extrema at the two measured image heights.
    # Follow the parting and the outer bends of the carved ringlets.
    for j,s,y in [(27,-1,226),(28,1,219)]:
        markers[j]=indices[np.argmax(s*points[indices,0]-.18*(points[indices,1]-y)**2)]
    markers[29]=midline[np.argmin(abs(points[midline,1]-61))]
    return markers,front_bend

def fragment(x,y,z):
    """Estimated break along the surviving bronze, in centimetres."""
    a=np.arctan2(x-2,z-1)
    base=194.03+9.8*smooth((-a-.59)/.69)+2.05*smooth((-a-1.29)/1.14)
    base+=5.97*smooth((a-.32)/1.34)+5.14*smooth((a-1.63)/.25)+1.02*smooth((a-2.25)/.86)
    base+=.16*sin(19*a)+.099*sin(35*a)
    slot=(abs(x-2.35+.14*(y-197.95))<1.36)&(abs(y-197.95-.144*(x-2.35))<.58)&(z>6)
    return (y>base)&~slot

def fit_detail(points,tri,part,A,o,roll,Q):
    """Refine shallow relief on the existing surface. The silhouettes are
    controlled by the paths. Only move vertices visible to a camera, in its
    viewing direction. Give the camera facing each temple most of the weight.
    """
    from PIL import Image
    from dense import blur,L,light
    from registration import axes
    from angles import LIGHT,projection,photo,basis
    lamps={'Turn':[49.17,10,86.6,24],'Side':[92.05,10,77.44,24],
           'Low':[72.23,10,85.32,24],'Detail':[94.4,10,75.37,24]}
    hair=np.flatnonzero(part==4)[:roll.shape[0]*roll.shape[1]]
    ids=np.flatnonzero((part==4)|(part==1)|(part==6))
    idx=np.full(len(part),-1)
    idx[ids]=np.arange(len(ids))
    tris=idx[tri[idx[tri[:,0]]>=0]]
    subset=part[ids]
    ix=idx[hair]
    a,v=np.meshgrid(abs(np.arange(roll.shape[1])*2/roll.shape[1]-1)*19,np.linspace(0,1,len(roll)))
    margin=smooth((1-v)/.13)*smooth(v/.08)*smooth((16-a)/2.5)
    for key,pose in [
      ('Turn',[.356,-.088,.205,21.223,237.949,754.572]),
      ('Low',[-.243,-.137,.217,20.275,249.31,698.874]),
      ('Detail',[.45552,-.0781,.2061,28.253,442.46,756.54]),
      ('Side',[1.025,.231,.113,18.903,312.827,587.819]),
      ('Prins',None)]:
        main=key=='Prins'
        R,t=(A,o) if main else projection(pose,axes)
        M=np.linalg.inv(A.T)@R.T
        p=(points[ids]-o)@M+t
        ref=np.asarray((Image.open('site/assets/prins.jpg') if main else photo(key)).convert('L'),float)
        lightDir=np.asarray(L if main else LIGHT[key])
        lightDir/=np.linalg.norm(lightDir)
        params=p[ix,:2]
        start=p[ix,2].copy()
        hit=margin.copy()
        if key in ('Detail','Side'):
            hit*=(np.arange(roll.shape[1])[None,:]>=roll.shape[1]/2)*smooth((a-1.1)/3.)
        if key=='Detail':hit*=smooth((params[:,0].reshape(hit.shape)-410)/177)
        if key=='Low':hit*=1-.52*smooth((a-4)/7)
        accum=np.zeros(len(ix))
        for r in ([10,9,8,7,6,5,5,4,4,3,3,3,3,2,2,2,2,2,2,1,1,1,1,1,1,1] if main else [9,7,6,5,4,4,3,3,2,2,2,2,1,1]):
            buf=render(p,tris,subset,*ref.shape[::-1])
            z,x,y,nz,mat=buf
            if main:
                I=light(buf)
            elif r>=6:
                basis0=basis(buf,key)
                I=basis0@lamps[key]
                fill=basis0[...,0]
            else:
                ambient,sky,keylight,spec=lamps[key]
                direct=mx(x*lightDir[0]+y*lightDir[1]+nz*lightDir[2],0)
                I=fill*(ambient+nz*sky+keylight*direct)+spec*sat((direct+nz)/sqrt(2+2*lightDir[2]))**31
            dot=x*lightDir[0]+y*lightDir[1]+nz*lightDir[2]
            stable=smooth((nz-.02)/.46)*(.25+.75*smooth((dot+.19)/.23))
            err=(ref-I).clip(-86,86)*(mat==4)*stable*nz
            dx=lightDir[0]-x*(dot+.18)
            dy=lightDir[1]-y*(dot+.18)
            slope=np.gradient(err*dx,axis=1)+np.gradient(err*dy,axis=0)
            inc=blur(slope,r)*r*r*(.017 if main else .024)
            visible=smooth((p[ix,2]-sample(z,params)+6)/6)
            visible*=sample(blur(1.*(mat==4),2),params)
            dz=visible*sample(.99*np.tanh(inc/.99),params)
            acc=accum+dz*hit.ravel()
            field=acc.reshape(roll.shape[:2])
            for _ in range(max(1,round(Q*Q))):
                field+=.096*(np.roll(field,1,0)+np.roll(field,-1,0)+np.roll(field,1,1)+np.roll(field,-1,1)-4*field)
            accum=acc.clip(-5.63,5.63)
            p[ix,2]=start+accum
        # Weight relief by angle and filter it along the surface to keep
        # bright reflections from embossing a second set of channels.
        strength=.93-.61*smooth((a-7.6)/4.3) if main else {'Turn':.52,'Low':.50,'Detail':.73,'Side':.57}[key]
        strength*=1-.45*g(a-11.6,2.6)
        inc=soften(accum.reshape(*a.shape,1),(1.16 if main else 1.82)*Q,1.46*Q)[...,0]*strength
        points[hair]+=inc.reshape(-1,1)*np.linalg.inv(M)[2]

# Calibrated centre lines. The forks in the two brow wisps have different
# lengths. Each station specifies location, half width and relief in pixels.
FRINGE=[
 [[213.7,74,4.86,2],[213.5,85,4.22,3.26],[212,94,4.11,3.04],[205.8,100.5,3.06,1.76],
  [196.7,104,2.64,1.56],[185,105.6,3.6,2.06],[175.5,108.4,4.13,2.49],
  [168.61,114.3,4.25,2.96],[165.16,121,3.71,3.11],[165.4,128.7,3.84,3.23],
  [169.14,134.56,3.16,2.93],[173.27,137.13,1.82,1.9],[176.21,137.92,.14,.09]],
 [[218.1,75.6,4.48,1.87],[220.7,86.6,3.71,3.32],[223.05,95.7,3.66,2.71],
  [230.6,103,3.08,1.68],[241.6,107.58,3.26,1.86],[251.8,112.28,4.18,2.92],
  [257.66,119.69,4.74,3.57],[258.01,126.51,4.06,3.11],[253.67,132.09,3.83,2.21],
  [250.84,135.24,3.27,2.66],[245.92,136.73,3.26,3.01],[240.27,136.9,2.06,1.84],
  [236.06,136.82,.09,.06]]]

def relief(p,trace,surface,side,kind):
    # Closed, low oval section. The lower half is embedded, the upper
    # half feathered at both edges and tooled with a shallow double groove.
    t=np.linspace(0,1,len(p))[:,None]
    x,y,w,h=spline(t,trace).transpose(2,0,1)
    if kind=='brow':
        # The longer curl in the right half of the photograph narrows
        # at the part, then widens as it turns back along the forehead.
        # Fair the centreline before sweeping the tool around its bend.
        for _ in range(max(2,round(5*(len(p)/50)**2))):
            for curve in (x,y):
                curve[1:-1]=.25*(curve[2:]+curve[:-2])+.5*curve[1:-1]
        if side>0:
            # One continuous arc into the return. Match the tangent at
            # the apex and turn it up a fraction at the pointed end.
            q=np.clip((t-.34)/.66,0,1)
            a=q*1.628
            b=1-np.minimum(a,1)
            xx=b**3*239+3*b*b*(1-b)*250+3*b*(1-b)**2*257.6+(1-b)**3*257.6
            yy=b**3*105.42+3*b*b*(1-b)*109.82+3*b*(1-b)**2*114.17+(1-b)**3*122.96
            c=np.maximum(0,(a-1)/.628)
            xx-=3*(1-c)*c*c*8.7+c**3*21.54
            yy+=3*(1-c)**2*c*9.51+3*(1-c)*c*c*16.52+c**3*13.86
            weight=smooth((t-.295)/.135)
            x+=weight*(xx-x)
            y+=weight*(yy-y)
            for _ in range(max(1,round(6*(len(p)/50)**2))):
                for curve in (x,y):
                    curve[1:-1]=.26*(curve[2:]+curve[:-2])+.48*curve[1:-1]
            w=profile(t,[[0,4.4],[.22,3.31],[.41,2.18],[.62,3.49],[.76,2.91],
                         [.86,3.2],[.926,2.62],[1,.093]])[0]
            h=profile(t,[[0,1.56],[.2,2.56],[.4,1.16],[.64,2.33],[.76,1.89],
                         [.866,2.41],[.944,1.41],[1,.073]])[0]
        else:
            x+=.86*g(t-.68,.242)
            y+=.42*g(t-.6,.24)-.59*g(t-.827,.1)
            w*=.98-.22*g(t-.29,.21)
            h*=.989
    dx,dy=np.gradient(x,axis=0),np.gradient(y,axis=0)
    norm=np.hypot(dx,dy)
    a=2*pi*np.arange(p.shape[1])[None,:]/p.shape[1]
    # Resolve the shallow chased channels on the top at all mesh densities.
    a=a-.36*sin(a-pi/2)
    c=cos(a)
    X=x+w*c*dy/norm
    Y=y-w*c*dx/norm
    S=sample(surface,np.stack([X,Y],-1).reshape(-1,2)).reshape(X.shape)
    if S.min()<-900:raise ValueError((kind,float(S.min()),X[S.argmin()//X.shape[1],0]))
    k=side*c
    if kind=='brow':
        split=.12+.14*sin(4.21*t+.47*side)
        trail=.281+.067*g(t-.59,.229)
        if side>0:
            split-=.41*g(t-.78,.194)
            trail*=1-.82*smooth((t-.63)/.27)
        groove=trail*g(k-split,.242)+.12*g(k+.52,.207)*g(t-.5,.23)
        r=1.18*sin(a)-.18-.29*k*k-.68*groove
        r*=.77+.195*smooth((t-.53)/.31)
        r-=.11*g(t-.23,.156)
    else:
        groove=.43*g(k-.25-.12*sin(t*18),.14)+.28*g(k+.46+.07*cos(t*28),.124)
        r=1.24*sin(a)-.24-.19*k*k-groove+.066*sin(10*k-31*t)
        if kind=='nape':
            r=mx(r,-.48)
            r*=.91+.22*g(t-.665,.07)+.09*sin(t*33.1)
    if kind=='nape':
        # The neck is convex. Displace the ridges partly along the surface
        # normal so that they also stand proud in the frontal view.
        uv=np.stack([X,Y],-1).reshape(-1,2)
        nx=-sample(np.gradient(surface,axis=1),uv).reshape(X.shape)
        ny=-sample(np.gradient(surface,axis=0),uv).reshape(X.shape)
        normal=unit(vec(nx,ny,np.ones_like(nx)))
        N=.84*normal+.16*np.array([0,0,1])
        p[:]=vec(X,Y,S)+N*(h*r)[...,None]
    else:
        p[:]=vec(X,Y,S+h*r)

def neck_contour(p):
    # Sections from the clavicles to the base of the skull. Offset the
    # throat from the axis of the turned head. The raised trapezius is
    # broader on the side with the larger surviving shoulder fragment.
    y=p[...,1]
    a=np.arange(p.shape[1])/p.shape[1]*2*pi-pi
    t=sin(a)
    c=cos(a)
    height=y-1.58*smooth((t-.1)/.88)*g(y-196.6,6.9)
    left,right,depth,x0,z0=profile(height,[
      [181,25.4,25.4,13.8,1.5,.04],[186,25.7,25.7,11.7,1.64,-.04],
      [188,23.2,23.72,10.47,1.74,-.04],[190,17.4,19.6,9.16,1.78,-.02],
      [192,11.78,15.84,8.52,1.91,.22],[194,9.16,12.02,8.04,2.05,.53],
      [196.8,8.07,10.21,7.66,2.26,.68],[200,7.71,8.86,7.57,2.41,.92],
      [203.2,7.82,8.41,7.51,2.32,1.06],[206,8.08,8.49,7.54,2.11,1.08],
      [209.4,8.28,8.05,7.92,1.74,.9],[213,7.28,6.91,6.71,1.54,.75]])
    w=np.where(t<0,left,right)
    # Two flat cords descend from behind the ears. They turn toward
    # different insertions either side of the suprasternal notch.
    turns=.29+.96*smooth((y-188.4)/17.8)-.108*t
    r=.42*g(abs(a)-turns,.184)*g(y-197.81,9.46)
    r-=.125*g(abs(a)-turns-.262,.25)*g(y-197.24,7.3)
    r+=.22*g(a+.126,.27)*g(y-197,3.43)
    r-=.044*g(y-196.56-.54*sin(a-.34)-.42*cos(a*2),.365)*g(a,.98)
    r-=.43*g(a+.056,.21)*g(y-189.05,1.7)
    r+=.14*g(abs(a)-2.61,.38)*g(y-198,7.21)
    x=x0+(w+r)*t
    z=z0+(depth+r)*c
    blend=smooth((y-187.75)/4.63)
    p[:]+=(vec(x,y,z)-p)*blend[...,None]

# Stations of the spiral under the ear in the Yerevan side photograph.
# The upper crook turns back against the ear. A second carved channel
# makes a C below it, finishing in a taper over the shoulder.
NAPE=[
 [426,461,8,2],[434,481,11,8],[434,497,11.7,10],[426,506,11.64,11],
 [411,506,9,10],[394,499,8.66,8.46],[380,502,7.44,7.79],[374,514,7.78,8.24],
 [378,524,8.38,8.38],[394,530,9.87,9.41],[410,538,10,10.2],
 [420,552,10.5,11.81],[419,568,11.44,12],[411,579,12.68,13.81],
 [396,581,12.71,14.2],[382,575,11.14,13.45],[373,563,9.31,11.52],
 [360,560,9.79,10.5],[349,566,11.03,12.43],[345,579,12.16,13.16],
 [349,593,11.81,12.63],[361,601,10.94,10.1],[370,610,8.96,9],
 [369,623,7.42,7.81],[363,633,4.14,4.77],[354,640,.19,.13]]
TEMPLE=[
 [338,331,9,4],[341,350,10,7],[349,366,10,9],[360,379,10.47,11],
 [368,396,11.63,12.83],[364,410,11.74,12.44],[353,421,12.11,13.52],
 [339,425,11.97,12.3],[324,423,10.41,10.9],[315,413,7.53,7.05],
 [314,402,4.34,4.62],[319,395,.24,.16]]

def lateral(p,trace,points,tri,part,s,A,o,kind,Q):
    from registration import axes
    from angles import projection
    R,t=projection([1.027,.233,.113,18.903,312.827,587.819],axes)
    M=np.linalg.inv(A.T)@R.T
    if s<0:M[0]*=-1
    mat=1 if kind=='temple' else 7
    vertices=points[part==mat].copy()
    if s<0:vertices[:,0]-=24 if mat==7 else 6
    index=np.flatnonzero(part==mat)
    fa=tri[part[tri[:,0]]==mat]-index[0]
    if mat==7:
        # Use all the complete neck sections, even below the fracture.
        w=round(145*Q)
        assert len(vertices)%w==0
        j=np.arange(len(vertices)-w)
        b=j+1-(j%w==w-1)*w
        fa=np.r_[np.c_[j,b,j+w],np.c_[j+w,b,b+w]]
    surf=render((vertices-o)@M+t,fa,np.full(len(vertices),mat),640,785)[0]
    trace=np.array(trace,float)
    if kind=='nape':
        # Set the lower turn farther back along the neck than the upper
        # taper. The middle coil is broader where it crosses the tendon.
        trace[:,0]+=.77-(17.4 if s<0 else 7.3)*g(trace[:,1]-546,79)
        trace[:,1]+=4.6
        if s>0:
            turn=g(np.arange(len(trace))-10.4,2.87)
            trace[:,0]-=13.2*turn
            trace[:,1]+=4.1*g(trace[:,1]-575,44)+4.6*turn
        trace[:,2]*=1.05+.27*g(trace[:,1]-578,26)
        trace[:,3]*=1.21+.21*g(trace[:,1]-547,53)
    if s<0:
        trace[:,0]+=3*np.sin(.098*trace[:,1])
        if kind=='nape':
            trace[:,0]+=19.7*g(trace[:,1]-571,71)+14.6*g(trace[:,1]-497,27)
            trace[:,0]+=22*g(trace[:,1]-473,27)
            trace[:,1]+=16.6*g(trace[:,1]-505,39)-9*g(trace[:,1]-464,17)
        trace[:,1]+=4.1
        trace[:,2:]*=.87
    relief(p,trace,surf,s,kind)
    p[:]=(p-t)@np.linalg.inv(M)+o
    if s<0:p[...,0]+=24 if mat==7 else 6
