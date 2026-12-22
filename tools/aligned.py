"""Orthographic model plates for the front and museum camera fits. No photographic pixels are copied."""
from study import *
from drapery import WRIST
from registration import axes
fits=json.loads(Path('docs/registration.json').read_text())
def plate(key,crop,center,sz):
    az,el,roll,scale,dx,dy=fits[key]['camera']
    x,y,w=crop
    R=axes(az,el,roll)
    T=np.array([R[0],-R[1],np.cross(R[1],R[0])])
    xyz=[];tri=[];idx=0
    for k,vs,fs in zip([m['name'] for m in js['meshes'] if not m['name'].startswith('Inlay')],v,f):
        if key=='MuseumHand' and k not in ('Hand','Grip'):continue
        m=(vs[:,:3]-center)@T.T
        m[:,0]+=(dx-x-w/2)/scale
        m[:,1]-=(dy-y-w/2)/scale
        xyz.append(np.c_[m,vs[:,3:]@T.T])
        ids=fs.reshape(-1,3).astype(int)-fs.min()
        if key=='MuseumHand' and k=='Hand':
            # Match the viewer's approximate break in local wrist axes, without shader noise.
            xx,yy,zz0=(vs[ids,:3].mean(axis=1)-center).T
            along=.59*yy-.79*zz0
            across=xx
            depth=.8*yy+.6*zz0
            lost=(yy>-6.35-.24*across)&(depth<-.87+.19*across-1.8*smooth((-across-2)/2))
            ids=ids[(along<7.46-.13*across)&~lost]
        tri.append(ids+idx);idx+=len(vs)
    zz=np.concatenate(xyz).astype('f');ff=np.concatenate(tri).astype('I')
    payload=struct.pack('II',len(zz),len(ff))+zz.tobytes()+ff.tobytes()
    b=subprocess.check_output(['tools/bake',*map(str,[sz,0,0,0,w/scale,0,0])],input=payload)
    Image.open(io.BytesIO(b)).save('qa/plates/'+key+'.png')
plate('MuseumHand',[693,125,750],WRIST,750)
plate('Prins',[-63.5,0,600],[1.4,200.7,2],600)
plate('MuseumProfile',[846,229,554],[1.4,200.7,2],554)

plate('MuseumFront',[813,295,480],[1.4,200.7,2],480)
plate('MuseumReverse',[694,209,582],[1.4,200.7,2],582)
plate('MuseumOblique',[772,205,575],[1.4,200.7,2],575)
plate('MuseumAbove',[755,212,602],[1.4,200.7,2],602)
