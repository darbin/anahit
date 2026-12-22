"""Fuse the surviving left palm, metacarpals and phalanges using smooth implicit unions.
Nonuniform sampling concentrates grid cells at the fingertips.
Case table taken at build time from the installed Three.js source (MIT).
"""
import re
tab=Path("node_modules/three/examples/jsm/objects/MarchingCubes.js").read_text().split('const triTable = new Int32Array( [')[1].split(']')[0]
cases=np.array([int(t) for t in re.findall(r'-?\d+',tab.replace('- ', '-'))]).reshape(256,16)
offset=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
links=np.array([[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]])
def fuse(name,curves):
    spacing=.127/Q
    def axis(a,b,c,d):
        return np.r_[np.arange(a-spacing*2.74,-500,-spacing*2.74)[::-1][np.arange(a-spacing*2.74,-500,-spacing*2.74)[::-1]>c],np.arange(a,b,spacing),np.arange(b+spacing,d,3.04*spacing)]
    axes=[axis(33,52,10,56),axis(105,126,100,198),axis(29,42,-16,46)]
    shape=tuple(map(len,axes))
    field=np.full(shape,100,dtype='f')
    for j,path in enumerate(curves):
        A=np.array(path,float)
        pathlen=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A[:,:3],axis=0),axis=1))]
        path=spline(np.interp(np.linspace(0,pathlen[-1],round(pathlen[-1]/.22)),pathlen,np.linspace(0,1,len(path))),path)
        tangent=unit(np.gradient(path[:,:3],axis=0))
        first=unit(np.cross((0,0,1),tangent));second=np.cross(tangent,first)
        temp=np.full(shape,100,dtype='f')
        for k,(p,X,Y,Z) in enumerate(zip(path,first,second,tangent)):
            rad=max(p[3],p[4],.52)
            window=tuple(slice(*np.searchsorted(a,[b-rad-1.6,b+rad+1.6])) for a,b in zip(axes,p))
            coords=np.ix_(*[(a[r]-b).astype('f') for a,r,b in zip(axes,window,p)])
            def project(b):
                return sum(i*t for i,t in zip(coords,b.astype('f')))
            # longitudinal brush axis controls taper at tips
            a,b=mx(p[3:5],.025)
            c=.73*min(a,b) if not j else .78*min(a,b)
            dd=(sqrt((project(X)/a)**2+(project(Y)/b)**2+(project(Z)/c)**2)-1)*min(a,b)
            temp[window]=mn(temp[window],dd)
        if j:
            # Use a wider blending zone only near the branching of the fingers.
            blend=.23+(1.79 if j==5 else .85)*smooth((axes[1][None,:,None]-116)/5)
            field=mn(field,temp)-.25*blend*sat(1-abs(field-temp)/blend)**2
        else:field=temp
    for _ in range(2):
        field=.4*field+.1*sum(np.roll(field,d,axis=i) for i in range(3) for d in [-1,1])
    # Tendons fan over the back of the left hand. Model in the local plane of
    # the wrist to keep the palm smooth on the other side of the casting.
    for j,path in enumerate(curves[1:5]):
        a=np.array(path)
        wrist=np.array([44+(j-1.45)*1.15,127,32.4])
        end=a[1,:3]*.68+a[2,:3]*.32
        T=unit(end-wrist)
        D=unit(np.cross(T,(0,0,1)))
        N=np.cross(D,T)
        length=np.linalg.norm(end-wrist)
        window=tuple(slice(*np.searchsorted(axis,[min(start,last)-5,max(start,last)+5])) for axis,start,last in zip(axes,wrist,end))
        coords=np.ix_(*[(line[r]-b).astype('f') for line,r,b in zip(axes,window,wrist)])
        def dist(b):return sum(i*t for i,t in zip(coords,b.astype('f')))
        t=dist(T)/length
        lateral=dist(D)
        ridge=(.119*g(lateral,.41)+.066*g(lateral,.839))*g(t-.55,.33)
        joint=.211*g(lateral,.796)*g(t-.911,.098)
        field[window]-=(ridge+joint)*smooth((dist(N)-.28)/1.28)
    # Carve the nail crescent and rounded side walls into the distal joint.
    for j,curve in enumerate(curves[1:]):
        A=np.array(curve)
        T=unit(A[-1,:3]-A[-3,:3])
        dorsal=[(-.26,-.37,1),(0,-1,-.63),(0,-1,-.63),(0,-1,-.55),(-.93,.04,-.395)][j]
        D=unit(np.cross(T,dorsal))
        N=np.cross(D,T)
        size=A[-2,3]
        center=A[-1,:3]-.71*size*T
        window=tuple(slice(*np.searchsorted(a,[b-3,b+3])) for a,b in zip(axes,center))
        coords=np.ix_(*[(a[r]-b).astype('f') for a,r,b in zip(axes,window,center)])
        def dist(b):return sum(i*t for i,t in zip(coords,b.astype('f')))
        u,v=dist(D)/(.66*size),dist(T)/(.91*size)
        contour=(v**4+(u*(1+.04*v))**4)**.25
        depth=dist(N)
        relief=chased_nail(u,v,depth/size,.61)
        relief+=.09*(depth-.85*size)*smooth((1-contour)/.26)
        field[window]+=relief*smooth(depth/(.59*size))
    # Paired shallow folds over the two moving joints, confined to the
    # dorsal half. The middle and index fingers flex to different angles.
    for j,curve in enumerate(curves[1:]):
        A=np.array(curve)
        for k in [2,4]:
            center=A[k,:3]
            T=unit(A[k+1,:3]-A[k-1,:3])
            ref=(0,-1,.26) if 0<j<4 and k==4 else ((-.91,.1,-.35) if j==4 else (0,0,1))
            D=unit(np.cross(T,ref))
            N=np.cross(D,T)
            window=tuple(slice(*np.searchsorted(a,[b-2.4,b+2.4])) for a,b in zip(axes,center))
            coords=np.ix_(*[(a[r]-b).astype('f') for a,r,b in zip(axes,window,center)])
            u=dist(D)/A[k,3];v=dist(T)+.23*u*u
            field[window]+=(.063*g(v,.142)+.032*g(v+.322,.135)-.04*g(v-.184,.364))*g(u,.68)*smooth(dist(N)/A[k,3])
    meshes.setdefault(name,[]).append(polygonise(axes,field))

def polygonise(axes,field):
    """Extract the surface using the field gradient for smooth normals."""
    shape=field.shape
    cube=np.zeros(np.array(shape)-1,'B')
    for i,c in enumerate(offset):
        cube|=(field[tuple(slice(t,None if t else -1) for t in c)]<0).astype('B')<<i
    ijk=np.argwhere((cube!=0)&(cube!=255))
    table=cases[cube[tuple(ijk.T)]]
    rows,cols=np.nonzero(table>=0)
    es=links[table[rows,cols]]
    edges=ijk[rows,None,:]+offset[es]
    keys=np.ravel_multi_index(np.moveaxis(edges,-1,0),shape)
    keys.sort(axis=1)
    key,ix=np.unique(keys[:,0]*np.int64(field.size)+keys[:,1],return_inverse=True)
    ends=[np.unravel_index(i,shape) for i in (key//field.size,key%field.size)]
    a,b=(field[k] for k in ends)
    t=a/(a-b)
    pos,norm=[],[]
    for i,line in enumerate(axes):
        def interp(x,y):return x+(y-x)*t
        pos.append(interp(*(line[k[i]] for k in ends)))
        grad=np.gradient(field,line,axis=i)
        norm.append(interp(*(grad[k] for k in ends)))
    p=vec(*pos);n=unit(vec(*norm))
    f=ix.reshape(-1,3)[:,::-1]
    return p,n,f

def finger(curves,path,rad):
    sizes=[1.216,1.035,.952,.834,.853,.788,.743]
    curves.append([list(x)+[r*rad,r*rad*.925] for x,r in zip(path,sizes)])

def chased_nail(u,v,dorsal,scale):
    """Recessed margins, arched plate, slightly projecting distal lip."""
    q=v+.107*u*u
    border=(abs(u*(1-.058*v))**3.24+abs(q)**3.03)**(1/3.15)
    line=border-1
    side=.51+.49*smooth((abs(u)-.38)/.43)
    ledge=.106*g(line,.142)*(.84+.28*side+.21*smooth(v))
    rim=-.032*g(line-.244,.183)*(.74+.51*side)
    plate=-.046*smooth(-line/.24)-.021*g(v-.72,.19)*smooth((.86-abs(u))/.18)
    return (ledge+rim+plate)*scale*smooth((dorsal-.26)/.34)

from right_hand import cast_right
meshes["Right"]=[cast_right(quality)]
left=[[q+[q[-1]] for q in leftPath[:-2]]+[[43.58,128.52,30.72,4.58,4.17],[44,127,32.4,4.62,3.83],[44.6,124,35.13,5.24,3.07],[44.48,120.5,37.22,5.212,2.743],[44,118,37.79,5.03,1.86],[44,116.8,37.31,4.22,1.49],[44,116.5,36.42,1,.5]]]
for i in range(4):
    x=40.16+i*2.73;y=120.41+.23*i;z=38.54-.23*i
    if i==0:
        finger(left,[(40.51,123,36.93),(39.96,118.3,39.22),(39.39,114.85,39.79),(38.78,112.54,39.12),(38.39,111.34,38.17),(38.32,109.99,37.13),(38.58,109.14,35.92)],1.386)
        continue
    # Returned fingers close obliquely around the bunched cloth. The small
    # finger sits higher in the cascade and has the shortest terminal joint.
    bend=[0,.09,.46,.99][i]
    finger(left,[(x+.58,y+2.7,z-1.59),(x-.14,y-2.4,z+.97),(x-.61,y-6.53+i*.38+.25*bend,z+1.626-.43*bend),
                 (x-.87,y-8.51+.57*i+.21*bend,z-.78),(x-1.235,y-9.27+.66*i,z-3.75+.19*bend),
                 (x-1.65,y-8.12+.63*i,z-7.56+.12*bend),(x-1.93,y-6.37+.62*i-.84*bend,z-8.84+.28*bend)],1.545-i*.071)
finger(left,[(42.35,125.22,33.27),(39.95,123.6,32.9),(38.26,121.07,33.23),(37.28,118.56,33.31),(36.41,116.06,33.19),(35.88,113.66,32.74),(35.67,112.03,32.54)],1.625)
fuse('Hand',left)
