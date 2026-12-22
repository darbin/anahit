# The bearing leg is on the figure's right. Weight shifts through the ilium.
# One continuous section field describes the collarbones, trapezius, neck and insertion.
u,v=grid(145,94); a=(u-.5)*2*pi;y=167+v*48
w,d,zc,xc=profile(y,[[167,20,13.4,0,1],[178,23,13.7,0,1],[184,25,12.4,0,1.6],[187,25.57,11,0,1.7],[189.5,23.25,9.85,0,1.74],[191,18.6,9.25,0,1.75],[193.8,11.37,8.55,.25,1.67],[196.8,8.94,8.03,.54,1.53],[201,8.18,7.62,1.04,1.37],[205,8.02,7.43,1.7,1.15],[211,8.37,7.91,2.11,1.16],[215,6.97,6.13,1.33,1.13]])
x=w*sin(a);z=d*cos(a)
z+=smooth(cos(a)*3)*(.54*g(abs(x)-3.4-(y-194)*.29,1.47)*g(y-198,9)-1.17*g(x,2.26)*g(y-187.4,2.51)+.62*g(y-186-.22*abs(x),.81)*g(abs(x)-9,9))
# Sweep the trapezius upwards on the side kept in the bronze fragment.
rise=smooth((x-3)/6)*g(y-198,5.9)
add('Neck',vec(x+xc+1.12*rise,y-.054*x+.95*rise,z+zc),wrap=True)
# The chiton is gathered at the shoulders and cinched below the chest.
# Below the mantle the channels turn around the advanced knee.
u,v=grid(388,239);a=(u-.5)*2*pi
s=sin(a);c=cos(a);A=abs(s);C=abs(c)
ymax=189.8-9.94*mx(c,0)**3-4.3*mx(-c,0)**3-6*smooth((A-.71)/.29)-s*1.2
# Three-dimensional stations on the legs below the outer mantle. The
# weight-bearing tibia falls nearly vertically. The relaxed left knee
# projects in front of the shin and slightly toward the centre.
def supporting_curves(y):
    return profile(y,[
       [0,-13,2,6.5,6,14,10,6.6,6.5],
       [11,-13,2,5.8,6.1,14,10,5.9,6.4],
       [22,-13.1,2.2,5.9,6.8,13.75,10.7,6.4,7.15],
       [36,-13.32,2.85,8.5,9.15,13.45,12.4,8.84,9.06],
       [44,-13.15,3.31,9.18,9.69,12.39,14.3,9.31,9.98],
       [54,-12.76,4.57,8.14,8.65,11.93,17.4,8.47,8.54],
       [61,-12.63,5.14,8.12,8.3,11.65,18.55,8.63,8.91],
       [66,-12.36,5.13,8.82,9.48,11.62,18.71,9.05,9.81],
       [73,-12.48,4.67,9.33,10.06,11.48,17.24,9.37,10.62],
       [86,-13.05,3.04,11.62,12.79,10.88,12.43,11.62,12.74],
       [103,-14.32,.8,13.48,14.87,9.06,5.44,13.32,14.62],
       [120,-14.9,0,14.75,15.98,8.93,1.02,14.98,15.95]])
# The hem brushes the plinth at the sides and rear and lifts at each
# instep. Its folds converge in the space between the ankles.
hem=.93+.52*sin(5*a+.8)+.55*sin(9*a-.24)+.26*cos(15*a)
hem+=5.83*g(a+.467,.332)+6.53*g(a-.553,.324)+.84*g(a-.28,.16)
hem=mx(hem+.89*g(a+.251,.119),.38)
# Let some of the cloth rest on the mount behind the supporting heel.
hem=mx(.292,hem-.67*smooth((-c+.12)/.81)*(.68+.32*sin(3*a+.9)))
y=hem+v*(ymax-hem)
w,d,zc,xc=profile(y,[[0,36.6,27.1,-1.23,-1],[9,34.73,24.12,-1.1,-1.37],[21,30.43,20.1,-.94,-1.68],[36,27.6,18.32,.07,-2.11],[52,26.1,16.96,1.05,-2.15],[65,25,17.3,1.4,-2.48],[79,26.72,18.79,1.2,-3.41],[94,29,20.15,0,-3.89],[113,30.15,20.67,-1,-4.3],[128,26.6,18,0,-2.8],[139,20.35,14.9,0,-.82],[146,20.65,15,0,-.2],[152,21.5,15.86,.2,.15],[155,21,15.22,.27,.25],[161,22.25,16.82,1,.5],[169,23.94,16.35,1,1],[179,24.93,14.8,.64,1.43],[186,26.21,12.73,.26,1.66],[192,26.7,10.27,0,1.69]])
F=smooth(c*5)
bust=F*4.31*g(abs(s)-.5,.355)*g(y-167,9.3)
low=1-smooth((y-107)/36)
# Linen goes slack at the supporting side and stretches smoothly over
# the other knee. Alternate tubular folds with very narrow incised pleats.
rx,rz,rw,rd,lx,lz,lw,ld=supporting_curves(y)
w+=4.65*g(y-66,26)*g(s+.95,.47)
hip=xc+w*s
front=F*(1-smooth((y-86)/15))
contact=exp(-((hip-lx)/(lw+3.46))**4-((y-54)/37)**6)*front
k=a+.036*sin(.054*y+3*a)+.033*cos(a*5+y*.031)+.021*sin(8*a-.023*y)
k+=.109*g(y-30,28)*sin(2*a+.24)-.116*g(y-63,32)*g(a-.29,.47)
k+=.075*sin(7*a-.08*y)*g(y-5,8)
rear=smooth((-c+.04)/.47)
# A diagonal pull travels from the gathered side across the backs of
# the knees. The longest fold curves around the weight-bearing calf.
k+=rear*(.129*sin(3*a+.3)*g(y-54,38)+.099*g(y-33-12*s,27))
k+=.093*g(a+1.43,.44)*g(y-50,21)
p=28*k+.67*sin(8*a+.039*y)+.67*cos(13*a-.017*y)
pleat=1.34*cos(p)+.51*sin(2*p+.36)+.17*cos(p*3+.1)+.83*sin(k*12+.46*sin(5*a))+.32*cos(1.5*p+2*a)
pleat*=1+.35*cos(5*a-.62)*g(y-32,46)+.25*sin(7*a+.018*y)
pleat*=1-.99*contact
pleat*=1-.38*g(a-.09,.42)*g(y-42,32)
pleat*=1-.72*front*g(hip-rx,8.72)*g(y-61,14.13)
pleat*=1-.43*rear*g(hip-rx,9.7)*g(y-43,20)
pleat*=low
# A deeper fluted fall between the legs is pulled out towards the bent
# knee. The front edge turns under itself in two nested diagonal arcs.
centre=.019+.072*sin(.068*y-.7)+.135*g(y-77,27)
inside=a-centre
cascade=(2.67*g(inside+.088,.114)-1.87*g(inside-.029,.051)+2.43*g(inside-.096,.082))
pleat+=cascade*g(y-45,55)*(1-.83*contact)
pleat+=1.76*(g(a+.95,.154)-g(a+.82,.056))*g(y-37,38)
pleat+=1.04*sin(11*a+.09*y)*g(y-6.7,6.6)
# A fan of unequal depths comes to rest around the back and side hems.
heel_pull=g(y-4.1,7.76)*smooth((.57-c)/.63)
pleat+=heel_pull*(1.32*cos(14*k+.31*y)+.68*sin(6*k-.29*y))
pleat+=rear*(1.71*g(hip-rx,8.31)*g(y-42,15.61)-2.6*g(hip-lx,10.7)*g(y-54,28))
for level,width,strength in [(24,2.75,.86),(34,3.77,.93),(49,4.01,1.05)]:
    curve=(y-level-12.2*s-19.21*s*s)/width
    pleat+=strength*rear*g(s-.34,.71)*(g(curve)-.63*g(curve-1.42,.72))
folds=0
for j,(height,lift,size,strength) in enumerate([(13.6,17,1.63,.89),(20,15,2.15,.67),(69.5,18,2.65,.71),(75.7,19,2.37,.86),(83,22,2.23,.9)]):
    line=height+lift*(a-(.77 if j<2 else 1.13))**2+2.3*sin(a*3+.4*j)
    q=(y-line)/size
    shape=g(a-.77,.52 if j<2 else .63)
    folds+=strength*shape*(g(q)-.58*g(q-1.38,.69))
# A rounded knee cap and a shin ridge underneath the textile. Use a
# smooth maximum to transition into the straighter suspended cloth.
def leg_plane(x,cx,cz,width,depth):
    u=(x-cx)/(width+1.04)
    return cz+depth+.76-depth*(.45*u*u+.046*u**4)
leftplane=leg_plane(hip,lx,lz,lw,ld)
leftplane+=.95*g(hip-lx-1.85,4.72)*g(y-41,14)+1.41*g(y-64.04,4.51)*g(hip-lx,5.61)+.74*g(hip-lx+1.22,3.71)*g(y-41,12.71)
rightplane=leg_plane(hip,rx,rz,rw,rd)
rightplane+=1.17*g(hip-rx,4.31)*g(y-63.11,6)
def tension(base,plane,k):
    return base+.25*mx(0,k-abs(base-plane))**2/k+mx(0,plane-base)
base=zc+d*c
contour=tension(tension(base,leftplane,10.6),rightplane+1.83,9.31)
knee=front*(contour-base+folds)
# Cloth comes forward again on the supporting knee, with a quieter
# shin than on the advanced leg. The tucked fold turns to the outside.
knee+=front*(1.93*g(hip-rx,6.31)*g(y-60.7,8.25)+1.05*g(hip-rx,5.09)*g(y-40,20))
knee+=front*.73*g(hip-rx-3.6,6.74)*g(y-55+.74*(hip-rx),2.61)
# Long tapered ridges fan down from the inner knee. Compress the short
# folds under the kneecap where the slack linen turns back to the ankle.
slope=hip-(lx-5.59+.105*(y-51))
knee+=front*g(y-36.6,18.25)*(1.62*g(slope,2.19)-.87*g(slope+2.26,1.28))
knee+=front*g(y-40.7,17.15)*(.71*g(hip-lx+1.04,3.23)-.93*g(hip-lx-6.71,2.97))
knee+=front*g(hip-lx+4.3,4.56)*(.52*g(y-58.4-.51*(hip-lx+3),2.04)-.37*g(y-56.3-.59*(hip-lx+3),1.61))
# The gathered hem splits into a pair of arches above the toes.
knee+=front*g(y-8,9.02)*(-3.06*g(a+.48,.323)+5.88*g(a-.57,.35))
# The inner folds run in arcs between shoulder fastenings. Finer vertical
# folds issue from the girdle and disappear over the chest.
drop=ymax-y
lift=smooth((y-153)/26)
angle=a-.28*sin(2*a)*lift+.031*sin(8*a+.15*y)
p=27*angle+1.23*cos(6*a-2*lift)+.71*cos(11*a+4*lift)+.24*sin(16*a+y*.11)
upper=(.86*cos(p)+.32*sin(2*p)+.12*sin(3*p)+.52*cos(14*angle+.08*y))*(1-low)
upper*=1-.87*g(abs(s)-.48,.39)*g(y-167,12)*F
upper*=1-.86*g(y-154.4,2.17)
upper*=1-.72*F*g(y-170,11.67)*g(s,.35)
arc=drop+1.7*s*sin(.19*drop)+.61*sin(4*a-.55*drop)-4.7*A**2
drape=(1.21*g(arc-3.6,1.51)+.71*g(arc-7.36-3*s,1.33)+.58*g(arc-12.4-2*sin(a*4),1.6)+.18*sin(arc*1.54+.5))*(1-smooth((drop-10)/16))*C
drape+=.69*g(arc-17+6*s,2.6)*C**3
r=(pleat+upper)*(.98-.74*smooth((y-77)/27)*(1-smooth((y-127)/12)))+drape
r+=.53*g(y-hem,1.35)-.16*g(y-hem-1.05,.47)+.78*g(y-151+1.1*s,1.4)
r=r*(1-.98*g(v-1,.023))+1.18*g(v-1,.024)
cloth=vec(hip+r*s*(1-.78*front*g(a-.61,.58)),y,zc+(d+r)*c+knee+bust)
# Let the lower folds round over in the last inch. Their rolled edge
# follows the same smoothed line so it cannot clip across a sharp turn.
band=cloth[:round(130*Q)]
loop=band[:,:-1]
weight=.19*smooth((92-loop[...,1:2])/18)
for _ in range(max(2,round(5.3*Q**2))):
    band[:,:-1]+=weight*(np.roll(loop,1,axis=1)+np.roll(loop,-1,axis=1)-2*loop)
    band[:,-1]=band[:,0]
for i in range(8):cloth[-1]=.5*cloth[-1]+.25*(np.roll(cloth[-1],1,axis=0)+np.roll(cloth[-1],-1,axis=0))
add('Chiton',cloth,wrap=True)
ihem=cloth[:round(37*Q)].copy()
ihem[...,[0,2]]*=np.linspace(.982,.75,len(ihem))[:,None,None]
add('Chiton',ihem,flip=True,wrap=True)
u2,v2=grid(388,8)
add('Chiton',(1-v2[...,None])*ihem[-1][None,:,:]+v2[...,None]*vec(0,37,0),flip=True,wrap=True)
def border(name,path,r):
    data=path[::max(1,len(path)//172)]
    data=np.vstack([data,path[-1]]) if np.linalg.norm(data[-1]-path[-1])>.001 else data
    sweep(name,np.c_[data,np.full(len(data),r)],11,len(data)*2,(0,1,0))
# Return the edge into the body, leaving a small rolled selvedge.
u1,v1=grid(388,18)
p=cloth[-1][None,:,:].copy()
lip=(1-.74*v1[...,None])*p+.74*v1[...,None]*vec(xc[-1],y[-1]+1.53,0)
lip[...,1]+=sin(pi*v1)*2.11
add("Chiton",lip,wrap=True)
border('Chiton',cloth[-1],.41);border('Chiton',cloth[0],.245)
# A narrow folded sash. Both tails tuck against the blouse.
u,v=grid(236,26);a=(u-.5)*2*pi
t=2*pi*v
y=154.42-.79*sin(a)+.62*cos(2*a)
r=.82*cos(t)+.12*cos(3*t)+.068*sin(6*t)
sash=vec(.21+(22.11+r)*sin(a),y+1.34*sin(t),.18+(16.47+r)*cos(a)+.94*g(abs(sin(a))-.5,.37)*smooth(4*cos(a)))
add('Chiton',sash,wrap=True)
for side in (-1,1):
    path=[(0,0,0,.47),(1.85,.59,.49,.54),(3.41,1.14,.39,.51),(4.24,.58,-.12,.42),(3.17,-.44,-.04,.5),(1.26,-.6,.41,.54),(.5,.61,.6,.63),(1.35,-.87,.86,.61),(1.68,-3,1.44,.52),(2.43,-5.87,.7,.54),(2.04,-8.18,-.33,.43),(1.27,-9.33,-1.24,.14)]
    sweep('Chiton',[[.34+side*x,155+y+.17*side*x,17.53+z,r,r*.74] for x,y,z,r in path],16,75,grooves=.086)
oval('Chiton',[.38,155.02,18.23],[1.16,1.15,.75])
# The heavier himation crosses the hips on the diagonal. A deep hanging
# arc on the right is pulled up towards the cloth held in the left hand.
u,v=grid(319,137);a=(u-.5)*2*pi;s=sin(a);c=cos(a)
top=138.65+3*s-6.68*c*c+1.95*sin(2*a-.24)
bottom=79.64+23.3*s+4.4*sin(a+.9)+11.2*s*s+2.63*sin(3*a-.6)
y=bottom+(top-bottom)*v
w,d,xc=profile(y,[[60,33.9,25.87,-2.6],[90,33.5,25.1,-3.4],[115,32.93,24,-4.1],[128,30.55,22,-2.6],[139,24.47,18,-.76],[148,23.87,18,-.32]])
# Vary the span and depth of the compressed and suspended folds.
t=v+.072*sin(pi*v)*sin(3*a+.7)+.034*sin(2*pi*v)*cos(2*a-.4)
r=.0
for j,(at,width,depth) in enumerate([(0,.047,1.64),(.137,.053,2.31),(.322,.082,2.43),(.526,.054,1.98),(.641,.048,1.47),(.797,.064,1.79),(.945,.058,2.3)]):
    q=t-at-(.031*sin(4*a+j*1.32)+.012*cos(7*a-.83*j))*sin(pi*at)
    gain=.81+.26*sin(2*a+j*1.92)+.13*cos(5*a-j)
    r+=gain*depth*(g(q,width)-.49*g(q+width*1.13,width*.74)+.24*g(q-width*.46,width*.36))
r+=.61+.55*sin(4*a-3*v)+.31*sin(15*a-6*v)*g(v-.9,.18)-1.19*g(1-v,.024)
r*=1-.34*abs(s)**5
# Turn both hems inward so there is no open shell at either edge.
r-=.74*g(v,.027)+2.35*g(1-v,.048)
r+=1.81*g(v,.089)*g(s+.55,.52)+.97*g(v,.063)
y+=1.78*g(1-v,.05)-.88*g(v,.035)
# The low side of the mantle hangs against the supporting thigh.
w-=3.18*g(s+.97,.52)*g(y-64,12.7)
# On the reverse the heavy cloth describes the hip then returns toward
# the leg, instead of standing away from the knee like a rigid skirt.
reverse=smooth((-c+.07)/.55)
d+=reverse*(3.23*g(y-109,16)*g(s+.45,.54)-5.27*g(y-66,19))
d+=reverse*(1.36*g(y-103,13)*g(s-.28,.45)-1.72*g(y-114,16)*g(s+.025,.202))
r+=reverse*(.89*g(t-.45-.11*s,.045)-.52*g(t-.399-.11*s,.031))
wrap=vec(xc+(w+r)*s,y,(d+r)*c+6.46*g(y-76,19)*g(s-.54,.36)*smooth(c*6))
# The raised fold is compressed under the resting palm and fingertips.
pressure=g((wrap[...,0]+10)-.55*(108-y),9)*g(y-110,11)*smooth(c*4)
wrap[...,2]-=pressure*2.08*smooth((wrap[...,2]-23)/3)
wrist=g(wrap[...,0]+18+.48*(y-119),6.6)*g(y-121,7.8)
wrap[...,2]-=.49*g(wrap[...,0]+9.21,3.04)*g(y-100.96,3.33)*smooth(c*5)
wrap[...,2]-=.72*g(wrap[...,0]+13.67,3.31)*g(y-101.11,3.18)*smooth(c*5)
wrap[...,2]-=wrist*3.58*smooth((wrap[...,2]-16)/5)
add('Mantle',wrap,wrap=True)
for edge,depth in [(0,10),(-1,-8)]:
    u0,v0=grid(319,12)
    tucked=wrap[edge][None].copy()
    tuck=vec(-1,tucked[...,1]+depth,0)
    add('Mantle',tucked*(1-v0[...,None]*.44)+tuck*v0[...,None]*.44,wrap=True,flip=edge==0)

# Anatomical paths, radius in the transverse and depth directions
def limb(a,t):return 1+.061*cos(a*2+.3)*sin(t*pi)+.045*cos(3*a+2*t)*g(t-.61,.27)+.027*sin(a*5)*g(t-.9,.11)
leftPath=[[20,183,-.04,3],[24.3,180,0,8.07],[26,175,1.44,8.86],[29,167,2,7.94],[33.2,155,3.85,7],[36,146,6.35,6.34],[37.94,141.33,10.82,5.98],[40.35,137.35,16.32,6.36],[42.37,134.32,21.36,5.95],[43.3,131.68,25.71,5.22],[43.58,128.52,30.72,4.47],[44,127,32.4,4.6]]
# Folded chiton on the upper arms. At the shoulder the pleats fan out
# from a pair of small rosette clasps, then turn under at the lower edge.
for side in [-1,1]:
    u,v=grid(146,62);a=(u-.5)*2*pi
    y=169+v*21-1.3*side+(1-v)**3*(1.5*cos(a*3+.45)-3.15*side*sin(a))
    gather=a+.088*side*sin(a*3+v*2)+.12*cos(a*2-2*v)
    fold=.94*cos(8*gather+2*v)+.67*cos(a*5-v)+.37*sin(16*gather+4*v)+.29*sin(11*a+v*5)
    r=(11.43+1.37*(1-v)**1.7+fold)*(1-v**6)**.47
    sleeve=vec(1.58+side*(18.94+(1-v)*(5.74+1.14*side))+sin(a)*r,y+sin(a)*side*(-2.4)*(1-v**4),cos(a)*r*1.12+1.16)
    # Gather the sleeve underneath the fastening and keep the rim clear.
    pin=g(sleeve[...,0]-(1.58+side*18.12),4.95)*g(sleeve[...,1]-(184.62-1.17*side),4.4)
    sleeve[...,2]-=2.14*pin*smooth((sleeve[...,2]-5)/5)
    add('Chiton',sleeve,wrap=True)
    border('Chiton',sleeve[0],.36)
    rim=sleeve[0]
    u1,v1=grid(146,10)
    foldback=(1-v1[...,None]*.46)*rim[None]+v1[...,None]*.46*vec(1.58+side*(24.5+side),176,2)
    add('Chiton',foldback,wrap=True,flip=True)
    # One shallow cast disc with chased petals and a beaded rim.
    u1,v1=grid(92,31)
    b=2*pi*u1;radius=.018+3.04*v1
    X=cos(b)*radius;Y=sin(b)*radius
    depth=1.05*g(radius,.95)+.67*g(radius-2.72,.17)+(.49+.36*cos(10*b))*g(radius-1.64,.75)-.93*v1**18
    centre=np.array([1.58+side*18.12,184.62-1.17*side,13.81])
    axis1=np.array([.956,0,-side*.293])
    axis2=np.array([-.092*side,.95,-.30])
    normal=unit(np.cross(axis1,axis2))
    p=centre+X[...,None]*axis1+Y[...,None]*axis2+depth[...,None]*normal
    add('Chiton',p,flip=True,wrap=True)
    oval('Chiton',centre-2.04*normal,[2.96,3.03,2.56],38,22)

# Right hand resting obliquely over the outer folds. Distinct metacarpal arch and tapered phalanges.
exec(Path("tools/hands.py").read_text())
# The cloth compressed between the thumb and fingers widens below the
# hand. A lifted edge spirals across the fall and pools toward the figure.
u,v=grid(198,166);a=(u-.5)*2*pi
hem=2.38+1.42*sin(3*a)+.75*cos(4*a)+1.36*g(a-.46,.87)
# Broad fabric gathers at the mount below the moving end. Preserve
# the hanging folds higher up, especially the measured grip.
y=hem+v*(118-hem)
y+=(mx(.568,.62+.19*sin(4*a+.76)+1.68*g(a-.17,.53)+.8*g(a+1.84,.5))-hem)*g(y-hem,11.72)
w,d,xc,zc=profile(y,[[0,20,16,44,21],[8,18,15,44,21],[28,14.7,13,41,20.7],[47,12.6,12,40.9,20.1],[73,11.32,10,39.9,23.5],[85,11.3,10,39.86,24.86],[99,10.21,8.7,41.47,27.8],[105,8.65,6.52,42.58,29.9],[110,7.61,3.21,43.52,31.56],[113,6.53,2.46,43.78,34.26],[117,5.24,2.12,43.9,34.7],[118,5,2.54,43.6,34.7]])
twist=a+.33*sin(4.2*v+.81)+.134*sin(2*a-3.64*v)+.42*v
p=10*twist+.46*sin(y*.074+3*a)+.51*sin(a*4)
r=(1.84*cos(p)+.72*sin(2*p)+.37*cos(3*p)+.77*sin(5*a-v*10))*(1-.74*v**6)
r+=1.31*g(a+.42-.67*v,.59)*sin(y*.28+4*sin(a-.41))*g(y-53,37)
r+=g(y-4.9,6.1)*(.96*sin(7*a+.49*y)+.41*cos(4*a-.91*y))
# Leave breathing room along the outside shin, and keep the loose
# folds clear of the edge of the mount.
xc+=1.41*g(y-42,29)*smooth((92-y)/20)+.68*g(y,14)
fall=vec(xc+sin(a)*(w+r),y,zc+cos(a)*(d+r))
# The hem turns inward beneath the bent fingers. Compress the back of
# the loose cloth where the phalanges pass around its gathered end.
fx,fy,fz=fall.transpose(2,0,1)
rise=smooth((fy-103.6)/7.8)*smooth((118-fy)/4.5)
width=smooth((fx-36.7)/3.7)*smooth((50.3-fx)/3.7)
back=smooth((35.7-fz)/5.9)
fall[...,2]+=rise*width*back*3.52
add('Fall',fall,wrap=True);border('Fall',fall[0],.399)
u1,v1=grid(198,11)
add('Fall',(1-v1[...,None])*fall[-1][None,:,:]+v1[...,None]*vec(43.6,118,34.7),wrap=True)
add('Fall',(1-v1[...,None])*fall[0][None,:,:]+v1[...,None]*vec(44,4,21),wrap=True,flip=True)
# A folded textile caught inside the grip, visible from the broken side.
def pinch(a,t):
    return 1+.13*cos(5*a-1.41*t)+.065*sin(8*a+2*t)+.058*cos(3*a+3*t)
sweep('Grip',[[35.97,116.46,33.4,.14],[37.41,115.4,34.43,2.03],[40.58,116.31,34.92,2.98],[45.34,116.52,34.63,2.68],[48.46,115.94,33.84,1.76],[49.21,116.42,34.36,.08]],72,62,fn=pinch)
sweep('Grip',[[37.2,115.43,33.44,.13],[38.16,117.43,32.42,.73],[40.81,118.38,32.44,1.29],[44.55,118.43,32.98,1.13],[47.91,117.86,33.15,.19]],32,48,grooves=.15)
exec(Path("tools/legs.py").read_text())
