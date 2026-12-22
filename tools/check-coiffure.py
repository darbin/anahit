"""Compare the three binary exports to the approved face and body."""
import hashlib
import subprocess
from jaw import blend_jaw
import json
import struct
from pathlib import Path
import numpy as np
from angles import projection
from registration import axes
from dense import ORIGIN,PARTS,render,sample
from PIL import Image
from portrait import tune_lips

def check_model(path,scale,camera,baseline=None):
    d=Path(path).read_bytes()
    n=struct.unpack_from('<I',d,12)[0]
    doc=json.loads(d[20:20+n])
    def fingerprint(mesh):
        # Hash geometry and topology. Light baking is expected to vary.
        prim=mesh['primitives'][0]
        digest=hashlib.sha256()
        for i in (prim['attributes']['POSITION'],prim['attributes']['NORMAL'],prim['indices']):
            view=doc['bufferViews'][doc['accessors'][i]['bufferView']]
            k=28+n+view['byteOffset']
            digest.update(memoryview(d)[k:k+view['byteLength']])
        return digest.hexdigest()
    def array(i):
        attr=doc['accessors'][i]
        view=doc['bufferViews'][attr['bufferView']]
        dtype={5123:'H',5125:'I',5126:'f'}[attr['componentType']]
        return np.frombuffer(d,dtype,offset=28+n+view['byteOffset'],count=attr['count']*(3 if attr['type']=='VEC3' else 1)).reshape(-1,3)
    meshes={m['name']:m for m in doc['meshes']}
    def project(name):
        prim=meshes[name]['primitives'][0]
        p=array(prim['attributes']['POSITION']).astype(float)*100
        return (p-ORIGIN)@camera[0].T+camera[1],array(prim['indices'])
    # The first latitude forms the small oval on the underside of the chin.
    # Every edge of this patch must have exactly one opposite edge.
    width=round(350*scale)
    chin=array(meshes['Head']['primitives'][0]['indices']).astype(np.int64)
    edges=np.vstack([chin[:,[i,(i+1)%3]] for i in range(3)])
    edges=edges[edges.max(1)<width]
    assert len(edges)==2*(2*width-3),(path,len(edges))
    codes=edges[:,0]*width+edges[:,1]
    assert len(np.unique(codes))==len(edges)
    assert np.array_equal(np.sort(codes),np.sort(edges[:,1]*width+edges[:,0]))
    print('Chin closed along',width,'rim edges')
    if baseline is not None:
        # Keep the eyes and nose fixed. Only the lower jaw and the depth
        # around the mouth may differ on the facial shell.
        for name in ('Head','Void'):
            prev=baseline[name]
            current=array(meshes[name]['primitives'][0]['attributes']['POSITION'])
            assert prev.shape==current.shape
            changed=np.any(prev!=current,axis=1)
            assert changed.any()
            if name=='Void':
                length=(round(88*scale)+1)*(round(20*scale)+1)
                assert not np.any(changed[:-length])
                continue
            x,y,z=((prev[changed].astype(float)*100-ORIGIN)@camera[0].T+camera[1]).T
            X,Y,Z=prev[changed].astype(float).T*100
            r=np.hypot(X-2.04,Z-1.32)
            jaw=(Y>197.79)&(Y<210.91)&(r>5.09)&(r<10.71)
            mouth=(x>141.999)&(x<269.001)&(y>326.999)&(y<392.001)&(z>140.999)
            assert np.all(mouth|jaw), (path,np.sum(~(mouth|jaw)))
            delta=(current[changed].astype(float)-prev[changed])*100@camera[0].T
            shift=np.linalg.norm(delta[~jaw,:2],axis=1).max()
            assert shift<.001,(path,name,shift)
            print(name,len(x),'vertices adjusted in the mouth or jaw. Max shift outside jaw',round(shift,6),'pixels')
        # Replay the full mouth solve from the previous float32 export.
        expected,actual,labels,faces=[],[],[],[]
        start=0
        for i,name in enumerate(PARTS[:7],1):
            points,tri=project(name)
            old=points
            if name in baseline:
                old=(baseline[name].astype(float)*100-ORIGIN)@camera[0].T+camera[1]
            expected.append(old)
            actual.append(points)
            labels.append(np.full(len(points),i))
            faces.append(tri.astype(np.int32)+start)
            start+=len(points)
        expected=np.concatenate(expected)
        image=np.asarray(Image.open('qa/plates/Target.png'),float)
        tune_lips(expected,np.concatenate(labels),np.concatenate(faces),image,scale)
        # Replay the rounded transition on the earlier neck surface too.
        labels=np.concatenate(labels)
        union=[]
        for name in ('Head','Neck'):
            ids=labels==PARTS.index(name)+1
            pos=(expected[ids]-camera[1])@np.linalg.inv(camera[0].T)+ORIGIN
            tri=project(name)[1]
            # The chin is sealed after the relief and jaw passes.
            if name=='Head':
                assert np.all(tri[-(width-2):]<width)
                tri=tri[:-(width-2)]
            union.append((name,pos,np.zeros_like(pos),tri))
        blend_jaw(union)
        for name,pos,_,_ in union:
            expected[labels==PARTS.index(name)+1]=(pos-ORIGIN)@camera[0].T+camera[1]
        dz=np.abs(expected-np.concatenate(actual))
        # Allow for quantization when reading the earlier float32 mesh.
        print('Maximum replay coordinate difference',round(float(dz.max()),6),'pixels')
        assert dz.max()<.01,(path,dz.max())
    # Sample the interpolated normals in the actual exports across the
    # head/neck boundary in each profile, without the occluding ringlets.
    for side in (-1,1):
        attrs=[];facets=[];offset=0
        for i,name in enumerate(('Head','Neck')):
            m=meshes[name]['primitives'][0]
            attr=m['attributes']
            x,y,z=array(attr['POSITION']).astype(float).T*100
            nx,ny,nz=array(attr['NORMAL']).T
            attrs.append(np.c_[256+side*(z-1.32)*22,256+(204-y)*22,x*side,nz*side,-ny,nx*side,np.full(len(x),i+1)])
            facets.append(array(m['indices']).astype(np.int32)+offset)
            offset+=len(x)
        xyz=np.vstack(attrs).astype('f')
        triangles=np.vstack(facets).astype('I')
        payload=f'512 512 {len(xyz)} {len(triangles)}\n'.encode()+xyz.tobytes()+triangles.tobytes()
        raw=subprocess.check_output(['tools/raster'],input=payload)
        buf=np.frombuffer(raw,'f').reshape(512,512,5)
        turns=[]
        for axis in (0,1):
            adjacent=np.roll(buf,1,axis=axis)
            mask=(buf[:,:,4]*adjacent[:,:,4]==2)&(np.abs(buf[:,:,0]-adjacent[:,:,0])<.12)
            mask[:128]=False
            mask[357:]=False
            dot=(buf[:,:,1:4]*adjacent[:,:,1:4]).sum(2)
            turns.extend(np.rad2deg(np.arccos(dot[mask].clip(-1,1))))
        assert len(turns)>100,(path,side,len(turns))
        print('Profile',side,'jaw normal turn, median and 95th percentile',np.round(np.percentile(turns,[50,95]),2))
        assert np.percentile(turns,95)<12,(path,side)
    # Check the entire section of each curl against the actual forehead.
    # The underside intersects the skin and the crest remains above it.
    head,tri=project('Head')
    z=render(head,tri,np.full(len(head),1))[0]
    hair,_=project('Hair')
    def count(size):return round(size*scale)
    length=count(18)*(count(49)+1)
    block=count(32)*(count(119)+count(82)+2)+length
    for i,tip in enumerate([(176,138),(236,137)]):
        curl=hair[-(2-i)*block:][:block][-length:].reshape(-1,count(18),3)
        delta=curl[:,:,2]-sample(z,curl[:,:,:2].reshape(-1,2)).reshape(curl.shape[:2])
        assert np.all(delta.min(1)<.22) and np.all(delta.max(1)>-.22),(path,i)
        assert np.linalg.norm(curl[-1,:,:2].mean(0)-tip)<1,(path,i)
    return {name:fingerprint(mesh) for name,mesh in meshes.items()}

if __name__=='__main__':
    approved=json.loads(Path('qa/history/hair-v13/geometry.json').read_text())
    prior=Path('qa/history/profile-v14')
    reference=json.loads((prior/'geometry.json').read_text())
    previous=Path('qa/history/portrait-v15')
    portrait=json.loads((previous/'geometry.json').read_text())
    face=np.load(previous/'face.npz')
    last=json.loads(Path('qa/history/detail-v17/geometry.json').read_text())
    drape=json.loads(Path('qa/history/drape-v18/geometry.json').read_text())
    neck=np.load('qa/history/detail-v17/neck.npz')
    # The initial registration selects slightly different vertices on each grid.
    cameras=json.loads((prior/'cameras.json').read_text())
    for key,path in [('web','site/assets/anahit.glb'),('lite','site/assets/lite.glb'),('master','master/Anahit.glb')]:
        camera=projection(cameras[key],axes)
        current=check_model(path,{'web':1,'lite':.58,'master':1.65}[key],camera,{name:face[key+name] for name in ('Head','Void','Lip')}|{'Neck':neck[key]})
        assert current.keys()==approved[key].keys(),key
        changes={k for k,v in drape[key].items() if last[key][k]!=v}
        assert changes=={'Right','Head','Lip','Void','Neck','Hair'},(key,changes)
        posed={k for k,v in current.items() if drape[key][k]!=v}
        assert posed=={'Hand','Grip','Mantle','Fall'},(key,posed)
        print('Only the left arm and its drapery changed since edition 18')
        changed={name for name in reference[key] if reference[key][name]!=approved[key][name]}
        assert changed=={'Hair','Return','Neck'},(key,changed)
        changed={name for name in portrait[key] if portrait[key][name]!=reference[key][name]}
        assert changed=={'Head','Void','Right','Feet'},(key,changed)
        changed={name for name in current if current[name]!=portrait[key][name]}
        expected={'Head','Lip','Void','Right','Hand','Grip','Fall','Mantle','Neck','Hair'}
        if key!='master':expected.update(('Inlay','InlayIris','InlayCore'))
        assert changed==expected,(key,changed)
        print(key,'identical geometry on',len(current)-len(changed),'meshes. Changed only',sorted(changed))
