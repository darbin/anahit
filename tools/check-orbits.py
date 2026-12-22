"""Independent front aperture measurements on the serialized meshes."""
from pathlib import Path
import json,struct
import numpy as np
from angles import projection
from registration import axes
from dense import PARTS,ORIGIN,render,socket_mask,H,W

# A single camera from the web model is used across all three levels of
# detail, the same way the offline viewer's alignment works.
R,o=projection(json.loads(Path('docs/registration.json').read_text())['Prins']['camera'],axes)
Y,X=np.mgrid[:H,:W]
traced=socket_mask()
def measure(filename):
    data=Path(filename).read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    gltf=json.loads(data[20:20+length])
    def vec3(i):
        attr=gltf['accessors'][i]
        view=gltf['bufferViews'][attr['bufferView']]
        count=attr['count']*(3 if attr['type']=='VEC3' else 1)
        return np.frombuffer(data,{5123:'H',5125:'I',5126:'f'}[attr['componentType']],
            offset=28+length+view['byteOffset'],count=count).reshape(-1,3)
    verts=[];faces=[];parts=[];offset=0
    for m in gltf['meshes']:
        if m['name'] not in PARTS[:7]:continue
        prim=m['primitives'][0]
        p=vec3(prim['attributes']['POSITION']).astype('d')*100
        verts.append((p-ORIGIN)@R.T+o)
        faces.append(vec3(prim['indices']).astype('I')+offset)
        parts.append(np.full(len(p),1+PARTS.index(m['name'])))
        offset+=len(p)
    aperture=render(np.concatenate(verts),np.concatenate(faces),np.concatenate(parts))[4]==3
    result={}
    for name,lo,hi in [('imageLeft',107,212),('imageRight',212,327),('combined',107,327)]:
        area=(Y>194)&(Y<250)&(X>lo)&(X<hi)
        union=int((area&(traced|aperture)).sum())
        match=int((area&traced&aperture).sum())
        result[name]=dict(intersection=match,union=union,different=union-match,iou=round(match/union,6))
    return result

if __name__=='__main__':
    results={k:measure(f) for k,f in [('web','site/assets/anahit.glb'),('lite','site/assets/lite.glb'),('master','master/Anahit.glb')]}
    print(json.dumps(results,indent=2))
    expected=json.loads(Path('docs/pixels.json').read_text())['socketIoU']['after']
    assert abs(results['web']['combined']['iou']-expected)<.001
    assert all(results['web'][name]['iou']>.98 for name in ['imageLeft','imageRight'])
    Path('docs/apertures.json').write_text(json.dumps(results,indent=2)+'\n')
