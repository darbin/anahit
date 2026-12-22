from sculpt import *
from PIL import Image
import subprocess,io
data=Path(os.environ.get('ANAHIT_GLTF','site/assets/anahit.glb')).read_bytes()
L=struct.unpack_from('<I',data,12)[0]
js=json.loads(data[20:20+L])
def array(i):
 a=js['accessors'][i]
 b=js['bufferViews'][a['bufferView']]
 return np.frombuffer(data,{'5123':'H','5125':'I','5126':'f'}[str(a['componentType'])],offset=28+L+b['byteOffset'],count=a['count']*(1 if a['type']=='SCALAR' else 3))
v=[];f=[];n=0
for m in js['meshes']:
 if m['name'].startswith('Inlay'):continue
 a=m['primitives'][0]; p=a['attributes']
 xyz=np.c_[array(p['POSITION']).reshape(-1,3)*100,array(p['NORMAL']).reshape(-1,3)]
 if m['name']=='Void':xyz[:,3:]=0
 v.append(xyz);f.append(n+array(a['indices']).astype('I'));n+=len(xyz)
def study(name,target,angle=-.21,sz=600,el=0):
 payload=struct.pack('II',n,sum(map(len,f))//3)+np.concatenate(v).tobytes()+np.concatenate(f).tobytes()
 b=subprocess.check_output(['tools/bake',*map(str,[sz,*target,angle,el])],input=payload)
 Image.open(io.BytesIO(b)).save('qa/'+name+'.png')
head=[1,217,1,40]
full=[4,117,0,252]
from drapery import SHIFT
hand=[*(SHIFT+[43,119,33]),38]
if __name__=='__main__':exec(sys.argv[1])
