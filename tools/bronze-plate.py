"""Studio renders of the exported mesh, using the baked ambient occlusion."""
from study import *
import study
from drapery import SHIFT
verts=[];faces=[];off=0
materials={'Void':1,'Lip':2,'Hair':3,'Return':3}
for xyz,tri,m in zip(study.v,study.f,[m for m in js['meshes'] if not m['name'].startswith('Inlay')]):
    attr=m['primitives'][0]['attributes']
    part=materials.get(m['name'],0)
    view=js['bufferViews'][js['accessors'][attr['COLOR_0']]['bufferView']]
    ao=np.frombuffer(data,'B',count=len(xyz)*4,offset=28+L+view['byteOffset'])[::4]/255
    verts.append(np.c_[xyz,ao,np.full(len(xyz),part)])
    faces.append(tri.reshape(-1,3).astype(int)-tri.min()+off)
    off+=len(xyz)
# The mount is furniture. It does not enter the archaeological mesh.
for r,base,height,part in [(70.4,.04,3.9,4),(69,-3.86,.6,5),(68.4,-4.46,3,4),(71.1,-7.46,1.2,4),(73,-8.66,3.2,4)]:
    angle=np.linspace(0,2*pi,320,endpoint=False)
    for radius,y,ny,nr in [(0,base,1,0),(r-.23,base,1,0),(r,base-.23,0,1),(r,base-height,0,1)]:
        normal=unit(vec(sin(angle)*nr,ny,cos(angle)*nr/.765))
        points=vec(5.1+sin(angle)*radius,y,8+cos(angle)*radius*.765)
        verts.append(np.c_[points,normal,np.ones(len(angle)),np.full(len(angle),part)])
        if radius>0:
            ids=np.arange(len(angle))+off
            right=np.roll(ids,-1)
            faces.extend([np.c_[ids-320,ids,right],np.c_[ids-320,right,right-320]])
        off+=len(angle)
mesh=np.concatenate(verts).astype('f')
tri=np.concatenate(faces).astype('I')
def proof(file,w,h,params,angles=()):
    header=' '.join(map(str,[2*w,2*h,len(mesh),len(tri),*params]))+'\n'
    img=subprocess.check_output(['tools/bronze-plate',*map(str,angles)],input=header.encode()+mesh.tobytes()+tri.tobytes())
    Image.open(io.BytesIO(img)).save(file)
for name,w,h,camera in [
    ('Bronze',1440,2280,[4,110,6,.15,.068,266]),
    ('Portrait',1260,1560,[1,212,3,-.115,-.01,43.2]),
    ('Coiffure',1260,1500,[1.5,214,2,.44,.146,41]),
    ('Tendrils',1280,880,[1.6,223,9,-.15,.09,12.4]),
    ('Nape',1280,1450,[1.6,211.4,1,1.14,.135,43.8]),
    ('Profile',1200,1430,[1.5,212,2,1.34,.091,42]),
    ('ProfileDetail',1050,1120,[.7,212.6,12,1.27,.047,19.5]),
    ('Foot',1120,880,[-15,4,21,.1,.51,16]),
    ('Toes',1500,870,[1,8.2,24,-.11,.414,32.5]),
    ('Mouth',1000,910,[.3,208,14,-.122,-.03,10.4]),
    ('MouthTurn',990,960,[.3,208,14,.642,.052,12.2]),
    ('Grip',1060,1240,[*(SHIFT+[42.6,117.6,34]),-.42,-.21,30.5]),
    ('GripReturn',950,970,[*(SHIFT+[43.4,116.25,32.7]),2.93,-.26,26.2]),
    ('Stance',1250,1460,[1,52,7,-.17,.061,124]),
    ('Reverse',1210,1660,[1.8,63,6,-2.81,.083,146]),
    ('Step',1390,820,[1,14,8,-.53,.24,49]),
    ('HandProfile',1120,1240,[-12,109,25,.78,-.18,32.4]),
    ('RestingHand',1060,1240,[-12,109,25,-.26,.09,31.4])]:
    proof('qa/plates/'+name+'.png',w,h,camera)
proof('qa/plates/Mantle.png',680,790,[21,111,19,0,.085,86],[-.53,.08,1.28,2.64])
proof('qa/plates/Whole.png',970,1620,[5.1,110,8,0,.071,272],[-1.18,.109,2.61])
