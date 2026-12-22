"""The proposed right arm. A continuous quad cage from the sleeve to the nails.

Distances are in cm. Local +s runs down the third metacarpal, +t towards
the thumb, +z away from the dress. The left-hand photo solve is independent.
"""
import numpy as np

def unit(p):
    return p/np.maximum(1e-12,np.linalg.norm(p,axis=-1,keepdims=True))

def g(x,w):
    return np.exp(-(x/w)**2)

def ease(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

def refine(p,q):
    """One Catmull-Clark step, keeping every junction welded."""
    a=q.ravel()
    b=np.roll(q,-1,axis=1).ravel()
    key=np.minimum(a,b)*len(p)+np.maximum(a,b)
    order=np.argsort(key).reshape(-1,2)
    left,right=order.T
    assert np.array_equal(a[left],b[right]) and np.array_equal(b[left],a[right])
    centres=p[q].mean(axis=1)
    mid=(p[a[left]]+p[b[left]])*.5
    edges=.5*mid+.25*(centres[left//4]+centres[right//4])
    total=np.zeros_like(p)
    valence=np.bincount(a)[:,None]
    np.add.at(total,a,centres.repeat(4,axis=0)+p[a]+p[b])
    updated=p+(total/valence-3*p)/valence
    ids=np.empty_like(a)
    ids[left]=ids[right]=np.arange(len(edges))+len(p)
    ends=ids.reshape(-1,4)
    centre=np.broadcast_to((np.arange(len(q))+len(p)+len(edges))[:,None],q.shape)
    # Each child faces its parent's centre. This diagonal also allows
    # recovery of the original edge loops in the wireframe study.
    quad=np.stack((q,ends,centre,np.roll(ends,1,axis=1)),axis=-1).reshape(-1,4)
    return np.vstack((updated,edges,centres)),quad

# Little through index, followed by the thumb. Each station is the centre,
# half-width and half-depth of a cross-section normal to the finger.
# Extra sections near the interphalangeal joints carry the lateral condyles.
digits=[
 [(10.58, -3.57, 26.05, 0.856833, 1.026129),(11.504287, -3.595, 25.983, 0.781712, 0.955527),(12.48869, -3.71, 25.763, 0.782437, 0.95577),
  (13.092357, -3.69, 25.672, 0.737944, 0.902337),(14.337263, -3.744, 25.238, 0.736586, 0.825122),(15.311647, -3.769, 24.841, 0.811224, 0.827954),
  (15.885256, -3.767, 24.615, 0.790559, 0.819781),(17.019949, -3.747, 24.417, 0.780227, 0.89398),(18.114565, -3.692, 24.164, 0.766868, 0.928079)],
 [(11.7, -1.49, 26.7, 1.018, 1.2),(13.316711, -1.529, 26.525, 0.987086, 1.127247),(14.312369, -1.582, 26.177, 0.967682, 1.120199),
  (14.834842, -1.59, 25.951, 0.961006, 1.055324),(16.372689, -1.553, 25.159, 0.866045, 0.974608),(17.289484, -1.491, 24.856, 0.84235, 0.915589),
  (17.821814, -1.386, 24.707, 0.80564, 0.840652),(18.916051, -1.309, 24.602, 0.800678, 0.817),(19.990574, -1.2, 24.57, 0.79534, 0.784548)],
 [(12.37, 0.854, 27.081, 1.088167, 1.245951),(13.927836, 0.831, 26.933, 1.056426, 1.236966),(15.316989, 0.77, 26.742, 1.108598, 1.2831),
  (15.862728, 0.737, 26.596, 1.078527, 1.242408),(17.480101, 0.696, 25.867, 1.032524, 1.170214),(18.5815, 0.695, 25.468, 1.060159, 1.187009),
  (19.137162, 0.734, 25.391, 1.01793, 1.131216),(20.417167, 0.807, 25.337, 0.996317, 1.057332),(21.518568, 0.875, 25.327, 0.974682, 1.002077)],
 [(11.91, 3.25, 26.91, 1.070393, 1.205466),(13.43, 3.465, 26.94, 1.024786, 1.142916),(14.473339, 3.591, 26.811, 1.062462, 1.144768),
  (15.025104, 3.59, 26.701, 1.026103, 1.084844),(16.459694, 3.611, 26.148, 1.011557, 1.004829),(17.493001, 3.632, 25.687, 1.105755, 1.042972),
  (18.044766, 3.605, 25.587, 1.075463, 0.997249),(19.228553, 3.523, 25.518, 1.04368, 0.936069),(20.281924, 3.339, 25.451, 1.016656, 0.889544)],
 [(4.93,4.82,25.27,2.1,1.82),(6.5,5.99,25.38,1.69,1.61),
  (7.65,6.777,25.47,1.39,1.48),(8.297,7.17,25.484,1.193,1.313),
  (9.38,7.63,25.443,1.083,1.197),(10.126,7.908,25.412,1.157,1.326),
  (10.796,8.09,25.406,1.081,1.233),(11.802,8.269,25.348,1.017,1.212),
  (12.786,8.4,25.39,1.012,1.202)]]

def rotation(j,k):
    if j==4:
        return .423+.474*ease((k-1)/5.4)
    return [-.31,-.155,.054,.209][j]*ease((k+.6)/5)

frame=np.array([[.604,-.797,0],[.797,.604,0],[0,0,1.]])
origin=np.array([-18.65,118.46,0.])
def world(p):
    return origin+np.asarray(p)@frame

def axes(tangent,roll):
    across=unit(np.cross([0,0,1],tangent))
    normal=np.cross(tangent,across)
    return (np.cos(roll)*across-np.sin(roll)*normal,
            np.sin(roll)*across+np.cos(roll)*normal)

def cage(controls=digits):
    pts=[]
    faces=[]
    def add(p):
        pts.append(p)
        return len(pts)-1
    def join(a,b,skip=()):
        for i in range(len(a)):
            j=(i+1)%len(a)
            if i not in skip:faces.append([a[i],b[i],b[j],a[j]])
    def cap(ring,point):
        m=add(point)
        for i in range(0,len(ring),2):
            faces.append([ring[i],ring[i-1],m,ring[(i+1)%len(ring)]])
    # Sweep the upper arm through the elbow. Change to flatter sections at
    # the distal radius and let the ulnar styloid show at the little finger.
    # The fitted bone axes meet in a rounded elbow. The upper arm stays inside
    # the sleeve, and the radius passes in front of the mantle at the waist.
    stations=np.array([
        [-17,184,0,2],[-21,181,0,7.65],[-23.09,176,.58,8.34],
        [-24.96,168,1.67,7.36],[-27.94,157,6.54,6.52],
        [-30.43,149,10.76,5.41],[-32.26,144.48,13.2,5.12],
        [-32.24,141.32,15.24,5.43],[-30.28,136.64,18.22,5.645],
        [-27.18,131.34,20.96,4.99],[-23.62,125.86,22.72,4.275],
        [-21.56,122.64,23.47,3.96],[-20.19,120.46,24.11,3.83],
        [-19.15,119.11,24.68,3.76]])
    for i,(*p,r) in enumerate(stations):
        direction=unit(stations[min(len(stations)-1,i+1),:3]-stations[max(0,i-1),:3])
        x,y=axes(direction,.064*g(i-9,2))
        theta=(np.arange(20)-4)*np.pi/10
        flatten=ease((i-8)/5)
        relief=(1+.044*np.cos(theta*2+.3)*g(i-4,2.2)+.036*np.sin(3*theta-.35)*g(i-8.2,1.83))
        relief+=.061*g(theta+1.26,.38)*g(i-12.6,.87)
        # Tendon planes and the outside of the elbow break the symmetry
        # of circular sections. Leave the crease on the flexor side shallow.
        relief+=.078*g(2*np.cos(theta/2),.62)*g(i-6.65,.78)
        relief-=.05*g(theta-.26,.84)*g(i-6.64,.77)
        relief+=.054*g(theta-1.05,.61)*g(i-8.2,1.24)
        relief-=.037*g(theta+1.17,.64)*g(i-10,1.72)
        relief+=.041*g(theta-.17,.6)*g(i-4.27,1.16)
        relief-=.023*g(theta+.85,.49)*g(i-4.54,1.6)
        relief+=.022*g(theta+.95,.52)*g(i-7.7,1.1)
        coords=p+(1.02*r*relief)[:,None]*(np.sin(theta)[:,None]*x+np.cos(theta)[:,None]*y*(1-.231*flatten))
        ring=list(map(add,coords))
        if i:join(prev,ring)
        else:cap(ring[::-1],p-direction*1.5)
        prev=ring

    # Twenty points around the palm. Dorsal and palmar arcs have separate
    # heights so the arch of the knuckles does not inflate the heel.
    def palm(s,t,d,v,side):
        upper=[add(world(q)) for q in zip(np.broadcast_to(s,9),t,d)]
        lower=[add(world(q)) for q in zip(np.broadcast_to(s,9),t,v)]
        return upper+[add(world(side[1]))]+lower[::-1]+[add(world(side[0]))]
    a=palm(1.47,[-3.66,-3.11,-2.26,-1.27,-.12,1.04,2.09,2.97,3.55],
           [26.07,27.11,27.56,27.89,28.06,28.04,27.73,27.23,26.44],
           [24.42,23.71,23.15,22.79,22.67,22.76,23.02,23.54,24.09],
           [(1.48,-4.01,25.14),(1.55,3.94,25.17)])
    b=palm(4.75,[-4.15,-3.63,-2.77,-1.59,-.38,.83,2.05,3.03,3.66],
           [26.37,27.12,27.49,27.86,27.95,28.06,27.94,27.71,27.21],
           [24.73,24.26,23.88,23.65,23.53,23.25,23.02,22.98,23.6],
           [(4.7,-4.56,25.49),(4.7,4.07,25.29)])
    c=palm([7.28,7.61,7.94,8.18,8.3,8.56,8.37,8.3,8.18],
           [-4.37,-3.46,-2.44,-1.38,-.21,.88,2.05,3.13,4.03],
           [26.79,27.45,27.59,27.99,28.01,28.39,28.02,28.14,27.33],
           [25.01,24.46,24.45,24.07,24.05,23.8,24.15,24.04,24.45],
           [(7.25,-4.69,25.88),(8.22,4.33,25.76)])
    join(prev,a)
    join(a,b,(8,9))
    join(b,c,(8,9))
    knuckles=palm([8.84,9,9.51,9.96,10.25,10.61,10.48,10.19,10.06],
           [-4.31,-3.41,-2.415,-1.419,-.26,.865,2.004,3.08,4.065],
           [26.85,27.48,27.29,28.31,27.78,28.76,27.83,28.47,27.47],
           [25.26,24.61,24.99,24.29,24.97,24.12,24.98,24.12,24.83],
           [(8.98,-4.68,26.01),(10.07,4.636,26.26)])
    join(c,knuckles)
    web=palm([9.71,9.73,10.09,10.97,11.36,11.61,11.34,11.22,11.05],
           [-4.22,-3.47,-2.46,-1.48,-.285,.88,2.04,3.16,4.03],
           [26.76,27.19,26.9,28.03,27.31,28.42,27.3,28.19,27.42],
           [25.29,24.73,25.57,24.75,25.99,24.79,26.15,24.81,25.55],
           [(9.74,-4.525,26.03),(11.05,4.448,26.53)])
    join(knuckles,web)
    seams=[web[-1]]+[add(world(p)) for p in [(10.24,-2.476,26.25),(11.6,-.295,26.63),(11.71,2.03,26.74)]]+[web[9]]
    bases=[web[2*j:2*j+3]+[seams[j+1]]+web[16-2*j:19-2*j]+[seams[j]] for j in range(4)]
    bases.append([c[8],b[8],a[8],a[9],a[10],b[10],c[10],c[9]])
    # Fingertips narrow faster on the nail side, leaving a cushion below.
    for j,path in enumerate(controls):
        data=np.array(path)
        prev=bases[j]
        for k,(s,t,z,w,h) in enumerate(path):
            tip=np.array([s,t,z])
            tangent=unit(data[min(k+1,8),:3]-data[max(0,k-1),:3])
            roll=.14 if j==4 else rotation(j,k)
            X,Y=axes(tangent,roll)
            top=.796-.046*ease((k-5)/3)
            coords=[(-top,.79),(0,1.097),(top,.79),(1.1,-.012),(.805,-.764),(0,-1.123),(-.805,-.764),(-1.1,-.012)]
            def section(p,a,b):
                return [add(world(p+x*a*X+y*b*Y)) for x,y in coords]
            if j==4 and k<2:
                # The first web is a saddle between two diverging rays.
                patches=[
                 [(7.62,4.67,27.11),(5.13,4.98,27.29),(3.24,4.69,26.65),
                  (2.45,4.56,25.12),(3.29,4.64,23.54),(5.41,4.81,23.61),
                  (7.65,4.74,24.21),(8.755,4.852,25.64)],
                 [(7.92,5.29,26.62),(6.32,6.11,27.08),(5.04,6.49,26.53),
                  (4.86,6.48,25.03),(5.38,6.34,23.86),(6.84,5.81,23.77),
                  (8.065,5.275,24.40),(8.835,5.48,25.61)]]
                ring=[add(world(p)) for p in patches[k]]
            else:ring=section(tip,w,h)
            join(prev,ring)
            prev=ring
        for length,width,height,shift in [(.47,.902,.857,-.054),(.834,.584,.536,-.106)]:
            ring=section(tip+w*(length*tangent+shift*Y),w*width,h*height)
            join(prev,ring)
            prev=ring
        cap(prev,world(tip+w*(1.154*tangent-.129*Y)))
    # The centre vertex of the thumb opening isn't part of the surface.
    ids,q=np.unique(np.asarray(faces).ravel(),return_inverse=True)
    return np.asarray(pts)[ids],q.reshape(-1,4)

def chase(p,controls=digits):
    """Carve the nail beds and shallow folds into the subdivided skin."""
    mask=(p[:,1]<127)&(p[:,2]>18)
    local=(p[mask]-origin)@np.linalg.inv(frame)
    s,t,z=local.T
    relief=np.zeros(len(local))
    # Each dorsal tendon runs into the head of a metacarpal. The ring
    # finger sits between two more prominent extensor tendons.
    for j,path in enumerate(controls[:4]):
        first=path[0]
        base=[-.98,-.34,.58,1.44][j]
        mcp=[9.04,9.92,10.46,10.11][j]
        centre=base+(first[1]-base)*np.clip((s+3.2)/(first[0]+3.2),0,1)
        d=t-centre
        back=ease((z-25.99)/1.04)
        band=g(s-5.55,4.29)
        relief+=back*(([.064,.084,.092,.087][j]*g(d,.405)+.045*g(d,.811))*band+.127*g(d,.756)*g(s-mcp,.963))
        relief-=back*.058*g(d+.91,.431)*g(s-mcp+1.05,1.93)
    relief+=.092*g(s+.91,.991)*g(t+2.45,.81)*ease((z-26.26)/.91)
    relief-=.127*g(s-2.32,2.06)*g(t-2.81,.793)*ease((z-25.52)/.971)
    # The first dorsal interosseous rises between metacarpals I and II.
    # Its ridge ends inside the web. On the palm a broader thenar pad
    # sweeps back towards the wrist, separated by the flexion crease.
    radial=t-(1.94+.536*s)
    relief+=.298*g(s-5.47,2.62)*g(radial+.76,1.06)*ease((z-25.76)/1.39)
    relief-=.142*g(s-4.19,2.41)*g(radial+.01,.59)*ease((z-25.59)/1.25)
    pad=t-(.682+.55*s)
    relief+=(-.364*g(pad,1.667)+.122*g(pad+1.60,.354))*g(s-4.09,3.47)*ease((25.1-z)/1.19)
    local[:,2]+=relief
    for j,path in enumerate(controls):
        stations=np.asarray(path)
        for k in ([5,8] if j==4 else [2,5,8]):
            centre=stations[k,:3]
            w,h=stations[k,3:]
            if j==4:w,h=h,w
            T=unit(stations[min(8,k+1),:3]-stations[k-1,:3])
            X,Y=axes(T,rotation(j,k))
            diff=local-centre
            u=diff@X/w
            v=diff@Y/h
            q=diff@T/w
            if k==8:
                # Short rounded nail with a shallow cuticle, curved edges
                # and a slightly raised free margin. No separate shells.
                a=(u+.031*q)/(.676 if j==4 else .705)
                b=(q+.489+.133*a*a)/(.902 if j==4 else 1.061)
                border=(np.abs(a*(1-.067*b))**2.74+np.abs(b)**2.55)**.38
                r=border-1
                cut=.04*g(r,.173)-.012*g(r-.236,.235)
                arch=(.024-.034*a*a+.023*g(b-.63,.29))*ease(-r/.269)
                depth=(arch-cut)*w*ease((v-.45)/.31)
            else:
                line=q+.151*u*u+.063*u*(-1 if j<2 else 1)
                mark=(.024*g(line-.096,.151)+.015*g(line+.221,.137)-.033*g(line-.14,.468))
                depth=-mark*g(u,.695)*ease((v-.222)/.41)
                depth+=.054*g(q+.12,.143)*ease((-v-.38)/.46)*g(u,.71)
            local+=depth[:,None]*Y
    p[mask]=world(local)

def repose(p):
    """Taper the forearm into a flatter carpus. Cup the metacarpals
    towards the ring finger while leaving the thumb in opposition."""
    stz=(p-origin)@np.linalg.inv(frame)
    s,t,z=stz.T
    heel=ease((s+14)/13)
    fan=ease((s+.79)/10)
    end=ease((s-10)/9)
    thumb=ease((t-4.12)/1.56)*ease((s-4)/4.5)
    outer=ease((-t-2.14)/1.063)*end
    width=1+.145*heel+.047*fan+.021*end
    t[:]=t*width+.205*outer+.013*heel*(1-fan)*t/4
    centre=25.32+.42*np.minimum(s,0)+.45*fan-.82*end
    flatten=.132*heel-.106*fan-.021*end
    z[:]-=(z-centre)*flatten+.354*g(s-6.25,6.37)*heel+.067*end
    z[:]+=.246*end+.024*outer+.034*thumb
    z[:]-=.203*g(s-1.57,4.08)
    p[:]=world(stz)

def cast_right(quality,controls=digits):
    p,q=cage(controls)
    for _ in range({'lite':3,'web':3,'master':4}[quality]):
        p,q=refine(p,q)
    chase(p,controls)
    repose(p)
    tri=q[:,[0,1,2,0,2,3]].reshape(-1,3)
    normal=np.zeros_like(p)
    N=np.cross(p[q[:,2]]-p[q[:,0]],p[q[:,3]]-p[q[:,1]])
    for i in q.T:np.add.at(normal,i,N)
    return p,unit(normal),tri

def shape_left_arm(p,f,n):
    """Model only the inferred arm above the museum fragment. The grip,
    knuckles, fingertips and the registration on the wrist stay fixed."""
    x,y,z=p.astype(float).T
    # Use an oblique axis to take sections across the bent elbow instead
    # of cutting the forearm horizontally. Radii follow the free arm.
    h=y-.542*z
    v=z+.542*y
    keys=np.array([
      # h, old x, old y, old z, horizontal & depth change, lateral offset
      [109.44,44,127,32.4,1.,1.,0],
      [111.95,43.58,128.52,30.72,.965,.963,-.07],
      [117.73,43.3,131.68,25.71,.858,.88,-.375],
      [122.82,42.37,134.32,21.21,.838,.847,-.72],
      [127.5,40.35,136.34,16.32,.87,.87,-.62],
      [135.46,37.94,141.33,10.82,.875,.847,-.07],
      [142.56,36,146,6.35,.826,.83,.34],
      [153.76,33.2,155.85,3.85,.875,.913,.11],
      [165.92,30,167,2,.935,.93,0],
      [175.22,26,176,1.44,1,1,0],
      [185,21,185,0,1,1,0]])
    from sculpt import profile
    cx,cy,cz,width,depth,shift=profile(h,keys)
    weight=ease((h-111.2)/8.93)*ease((y-127)/5.18)
    along=v-(cz+.542*cy)
    move=(depth-1)*along*weight/1.293764
    result=p.astype(float).copy()
    result[:,0]+=weight*((width-1)*(x-cx)+shift)
    result[:,1]+=.542*move
    result[:,2]+=move
    tri=np.cross(result[f[:,1]]-result[f[:,0]],result[f[:,2]]-result[f[:,0]])
    normals=np.zeros_like(result)
    for i in f.T:np.add.at(normals,i,tri)
    # Blend in the previously fitted normals at the boundary.
    return result,np.where(weight[:,None]>0,unit(n+(unit(normals)-n)*weight[:,None]),n)
