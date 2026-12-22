"""Model the lower legs and feet in the same centimetre frame as the chiton."""
def planted_foot(side):
    # Local +x always points to the little toe. The two legs have different
    # turnout and lean. Concentrate the sampling on the phalanges and sole.
    angle=.131 if side<0 else .224
    co,si=cos(angle),sin(angle)
    ax,az=(-13,2) if side<0 else (14,10)
    step=.111/Q
    axes=[
        np.arange(-9.52,9.52,step),
        np.r_[np.arange(-1.2,6.12,step),np.arange(6.12,27.4,step*3.32)],
        np.r_[np.arange(12.1-2.49*step,-9.6,-2.49*step)[::-1],np.arange(12.1,25.16,step)]
    ]
    X,Y,Z=np.ix_(*(a.astype('f') for a in axes))
    def join(a,b,k):
        return mn(a,b)-.25*k*sat(1-abs(a-b)/k)**2
    # Width, medial shift, plantar line and dorsum, heel through forefoot.
    w,xc,bottom,top=profile(Z,[
        [-7.58,.21,.08,3.91,4.32],[-6.62,2.91,.17,1.18,7.24],
        [-4.85,4.26,.28,.02,9.81],[-2.3,4.88,.24,-.21,10.66],
        [1,4.94,.39,-.07,11.26],[5.67,4.86,.78,.46,10.07],
        [9,5.53,.62,.32,8.44],[12.66,6.59,.3,-.04,6.88],
        [14.8,7.03,.13,-.23,5.68],[16.78,6.6,-.36,-.16,4.87],
        [18.49,5.28,-.95,.34,3.91],[19.87,2.47,-2,1.19,2.93],
        [20.46,.13,-2.5,1.85,2.09]]).astype('f')
    u=(X-xc)/w
    bottom=bottom+2.04*g(Z-6.4,5.09)*smooth((.36-u)/1.16)
    top=top-1.37*g(Z-9,6.83)*u-.55*u*u*g(Z-14,5)
    # Shallow extensor relief across the instep.
    for x in [-4.45,-1.47,1.31,3.86]:
        top+=.158*g(X-x*(.44+.032*Z)+.52,.53)*g(Z-11.4,5.55)
    half=mx((top-bottom)/2,.14)
    v=(Y-(top+bottom)*.5)/half
    foot=((abs(u)**2.48+abs(v)**2.27)**.428-1)*mn(w,half)
    foot=mx(foot,mx(Z-20.4,-7.57-Z))
    # Taper the Achilles tendon into the heel, with the lateral ankle bone
    # lower and further back than the medial one.
    rx,rz,rw,rd,lx,lz,lw,ld=supporting_curves(Y)
    cx,cz,r,d=(rx,rz,rw,rd) if side<0 else (lx,lz,lw,ld)
    x=co*X+si*Z-side*(cx-ax)
    z=co*Z-si*X-(cz-az)
    r=(r-.74-.58*g(Y-15.1,3.82)).astype('f')
    d=(d-.28-.41*g(Y-14.7,4.29)).astype('f')
    ankle=(sqrt((x/r)**2+((z+.63*g(Y-8.7,6.1))/d)**2)-1)*r
    ankle-=.79*g(Y-9.54,1.77)*g(z+1.31,2.13)*smooth(x/3.5)
    ankle-=.64*g(Y-11.43,1.85)*g(z-.35,2.05)*smooth(-x/3.5)
    ankle-=.56*g(Y-14,5.74)*g(x-.16,1.92)*smooth(-z/4)
    ankle=mx(ankle,mx(4-Y,Y-25.3))
    field=join(foot,ankle.astype('f'),2.39)
    # Distal centres, length, breadth and pad thickness. The loaded foot
    # spreads at the ball. The advancing foot turns the smaller toes in.
    for j,(cx,tip,width,thick) in enumerate([
        (-4.986,23.08,1.926,1.85),(-1.469,23.59,1.384,1.494),
        (1.23,22.46,1.257,1.354),(3.62,21.09,1.086,1.186),(5.77,19.52,.967,1.075)]):
        tip+=side*[.069,-.096,-.143,-.192,-.11][j]
        cx+=side*[.086,.036,-.024,-.067,-.115][j]
        sl=tuple(slice(*np.searchsorted(a,limits)) for a,limits in zip(axes,[
            [cx-4.32,cx+4.32],[-1,6.94],[10,25.2]]))
        x,y,z=np.ix_(*(a[w].astype('f') for a,w in zip(axes,sl)))
        tail=tip-z
        bend=[-.36,.069,.18,.23,.235][j]
        joint=[3.81,3.34,3.09,2.85,2.56][j]
        shift=bend*g(tail-joint,1.97)+[.52,-.16,-.29,-.55,-.76][j]*smooth((tail-2.86)/4.64)
        r=width*(1+.17*smooth((tail-2)/4.24)-.071*g(tail-.68*joint,.815)+.053*g(tail-joint,.72))
        r*=1-[.018,.049,.064,.073,.079][j]*g(tail,1.34)
        u=(x-cx-shift)/r
        tilt=[.081,-.043,-.111,-.206,-.29][j]
        roll=tilt*u*smooth((6-tail)/3.24)
        h=thick*(.769+.136*smooth(tail/3.47)+.178*smooth((tail-3.02)/3.98)
                 +.052*g(tail-joint,.77)-.028*g(tail-.64*joint,.545))
        mid=h-.19+(.48+.062*j)*g(tail-joint-.32,1.562)+.316*smooth((tail-3.8)/3.51)
        v=(y-mid)/h-roll
        # Compressed lower pad, sloping upper facet, oblique end to each toe.
        slope=[-.162,.127,.234,.266,.35][j]
        end=mx(0,1-(tail/width-slope*u)/1.038+.139*v)
        root=mx(0,(tail-4.92)/2.92)
        digit=((abs(u)**2.52+abs(v)**2.29+end**2.63+root**2)**.415-1)*width
        # Distinct short nail beds. Rotate the transverse arch towards the
        # outer edge of the foot. The two smallest plates sit more laterally.
        q=(tail-slope*u*width)/width
        nail=(.781-q)/[.471,.406,.379,.353,.34][j]
        lateral=(u+.42*roll/(abs(u)+.46))/[.676,.634,.62,.588,.567][j]
        digit+=chased_nail(lateral,nail,v,min(1.36,width*1.077))
        digit+=.42*(v-.935+.114*nail+.122*u*u)*smooth((1.16-abs(nail))/.44)*smooth((.776-abs(u))/.282)*smooth(v)
        fold=tail-joint+.175*u*u-slope*u
        relief=.071*g(fold,.115)+.034*g(fold+.292,.106)-.034*g(fold-.151,.414)
        digit+=relief*g(u,.701)*smooth((v-.138)/.646)
        field[sl]=join(field[sl],digit,.055+1.68*smooth((tail-1.82)/3.92))
    # Filter the smallest chased edges on the regular portion of the grid.
    # This avoids notches where a fine nail groove falls between samples.
    local=field[:,:(axes[1]<5.9).sum(),(axes[2]<12.18).sum():]
    for axis in range(3):
        left,centre,right=(np.moveaxis(local,axis,0)[i] for i in (slice(None,-2),slice(1,-1),slice(2,None)))
        centre[:]=.136*left+.728*centre+.136*right
    # All pads share the ground plane, including the underside of the heel.
    field=-join(-field,Y-.008,.185)
    p,n,f=polygonise(axes,field)
    def turn(a):
        x,y,z=a.T
        return vec(side*(x*co+z*si),y,z*co-x*si)
    meshes.setdefault('Feet',[]).append((turn(p)+[ax,0,az],turn(n),f if side>0 else f[:,::-1]))
for side in [-1,1]:planted_foot(side)
