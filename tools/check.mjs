import {photos} from '../src/references.js'
import assert from 'node:assert/strict'
import {readFileSync as read} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {Vector3} from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import {wire} from '../src/wire.js'
import {bronze} from '../src/bronze.js'

const fits=JSON.parse(read('docs/registration.json'))
globalThis.__FIT__=fits
const {registeredCamera}=await import('../src/fit.js')
for(const [name,record] of Object.entries(fits)){
 const {camera,observed,fit,initial,beforeRMS,afterRMS}=record
 const rms=points=>Math.sqrt(points.reduce((sum,[x,y],i)=>sum+(x-observed[i][0])**2+(y-observed[i][1])**2,0)/observed.length)
 assert.ok(Math.abs(rms(fit)-afterRMS)<.01 && Math.abs(rms(initial)-beforeRMS)<.01,name)
 assert.ok(afterRMS<beforeRMS,name)
 for(const [w,h,portrait] of [[1440,900,false],[390,844,true]]){
  const {cam,H,target}=registeredCamera(name,w,h,portrait)
  cam.updateMatrixWorld()
  const v=target.clone().project(cam)
  assert.ok(Math.abs(v.x-(portrait?0:.384))<1e-6&&Math.abs(v.y-(portrait?.396:0))<1e-6)
  if(name==='Prins'){
   const origin=new Vector3(.014,2.007,.02).project(cam)
   assert.ok(Math.abs((origin.x-v.x)*w/2-(camera[4]-236.5)*H/600)<1e-6)
   assert.ok(Math.abs((v.y-origin.y)*h/2-(camera[5]-300)*H/600)<1e-6)
  }
 }
}
assert.ok(fits.Prins.afterRMS<2.5)
assert.equal(Object.keys(fits).length,11)
let previous=0
for(const file of ['site/assets/lite.glb','site/assets/lite-view.glb','site/assets/anahit.glb','site/assets/anahit-view.glb','master/Anahit.glb']){
 const raw=read(file)
 const {scene,scenes}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'')
 assert.equal(scenes.length,file.startsWith('master')?1:2)
 assert.ok(!scene.getObjectByName('Inlay'))
 if(scenes[1])assert.deepEqual(scenes[1].children.map(o=>o.name).sort(),['Inlay','InlayCore','InlayIris'])
 for(const name of ['Head','Hair','Ear','Lip','Void','Neck','Hand','Right','Grip','Return','Feet','Chiton','Mantle','Fall'])assert.ok(scene.getObjectByName(name),name)
 let triangles=0
 for(const root of scenes) root.traverse(mesh=>{
  if(!mesh.isMesh)return
  bronze(mesh)
  const {attributes:a,index}=mesh.geometry
  if(!file.startsWith('master')){
    wire(mesh,true)
    if(mesh.name==='Right'){
      assert.equal(a.edgeCode.itemSize,3)
      assert.equal(index.count%384,0)
    }else assert.ok(a.edgeCode.array.every(x=>x>=1&&x<=8),mesh.name)
    wire(mesh,false)
  }
  assert.equal(a.position.count,a.normal.count)
  assert.equal(a.color.count,a.position.count)
  assert.ok(a.position.array.every(Number.isFinite)&&a.normal.array.every(Number.isFinite))
  if(['Head','Lip','Hair'].includes(mesh.name)){
   assert.equal(a._patina.count,a.position.count)
   assert.ok(a._patina.normalized&&a._patina.itemSize===4&&a._patina.array.some((v,i)=>i%4===3&&v>128))
  }
  if(mesh.name.startsWith('Inlay')){
   assert.equal(a._glass.itemSize,4)
   assert.equal(a._glass.count,a.position.count)
   assert.ok(a._glass.array.every(Number.isFinite))
  }
  assert.equal(index.count%3,0)
  assert.ok(index.array.every(i=>i<a.position.count))
  triangles+=index.count/3
 })
 if(file.endsWith('-view.glb')){
  // The viewer's copy must come from the current model. Otherwise run npm run compact.
  const {asset}=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)))
  assert.equal(asset.extras.source,createHash('sha256').update(read(file.replace('-view',''))).digest('hex'),file+' is out of date')
  assert.equal(triangles,previous)
 }else assert.ok(triangles>previous)
 previous=triangles
 console.log(file,triangles,'triangles')
}
const offline=read('Anahit.html','utf8')
assert.match(offline,/<title>Anahit Project<\/title>/)
for(const page of [offline,read('Face-match.html','utf8')])assert.doesNotMatch(page.slice(0,page.indexOf('<style>')),/<link[^>]+href="\//,'offline pages cannot load files from the site root')
const packed=JSON.parse(offline.match(/<script>window\.packed=(.*?)<\/script>/s)[1])
for(const f of ['anahit-view.glb','lite-view.glb','alloy.webp','Bronze.png','Sitter.png','Sitter-full.png','Garni.png','Garni-around.jpg',...Object.values(photos).map(p=>p.file)])assert.ok(gunzipSync(Buffer.from(packed[f],'base64')).equals(read('site/assets/'+f)),f)
for(const prefix of ['','site/']){
 const page=read(prefix+'Face-match.html','utf8')
 assert.ok(page.includes('"viewer":"'+(prefix?'index':'Anahit')+'.html"')&&!page.includes('/*DATA*/'))
 for(const name of ['Mask','Target','Before','Sculpt','MuseumFront','MuseumProfile','MuseumReverse','MuseumOblique','MuseumAbove']){
  assert.ok(page.includes(read('qa/plates/'+name+'.png').toString('base64')),name)
 }
}
for(const prefix of ['','site/']){
 const comparison=read(prefix+'Face-match.html','utf8')
 assert.ok(comparison.includes(read('qa/history/head-v10/Sculpt.png').toString('base64')))
 for(const id of ['Front','Back','LeftHand','RightHand','RightProfile','Legs','MuseumHand','Step','RestingHand']){
   const stage=['RightHand','RightProfile','RestingHand'].includes(id)?'right-v16':['Legs','Step'].includes(id)?'profile-v14':'portrait-v15'
   for(const path of ['qa/history/'+stage+'/','qa/plates/']){
    assert.ok(comparison.includes(read(path+id+'.png').toString('base64')),path+id)
   }
 }
 assert.ok(comparison.includes(JSON.stringify(JSON.parse(read('docs/focus.json')))))
 for(const id of ['','Low','Turn','Side','Detail']){
   assert.ok(comparison.includes(read('qa/history/head-v11/'+id+'Sculpt.png').toString('base64')),id)
   assert.ok(comparison.includes(read('qa/history/profile-v14/'+id+'Sculpt.png').toString('base64')),id)
   assert.ok(comparison.includes(read('qa/history/portrait-v15/'+id+'Sculpt.png').toString('base64')),id)
   if(['','Side'].includes(id))assert.ok(comparison.includes(read('qa/plates/'+id+'ProfileFit.png').toString('base64')),id)
   assert.ok(comparison.includes(read('qa/history/hair-v13/'+id+'Sculpt.png').toString('base64')),id)
 }
 new Function(comparison.split('<script>')[1].split('</script>')[0])
 for(const [key,photo] of Object.entries(photos)){
  assert.ok(comparison.includes(photo.source)&&comparison.includes(read('site/assets/'+photo.file).toString('base64')),key)
  for(const name of ['Mask','Hair','Target','Before','Sculpt','Fixed']){
   const path='qa/plates/'+(key==='Prins'?'':key)+name+'.png'
   assert.ok(comparison.includes(read(path).toString('base64')),path)
  }
 }
}
execFileSync('python3',['-c',`
import numpy as np,json
from PIL import Image
def plate(name):return np.array(Image.open('qa/plates/'+name+'.png'),float)
target=plate('Target')
assert np.array_equal(target,np.array(Image.open('site/assets/prins.jpg').convert('L')))
roi=plate('Mask')>0
report=json.load(open('docs/pixels.json'))
assert target.shape==(600,473) and roi.sum()==report['pixels']==61171
for key,name in [('before','Before'),('after','Sculpt')]:
    e=np.abs(target-plate(name))[roi]
    assert abs(e.mean()-report[key]['mae'])<.02
    assert abs(np.sqrt((e*e).mean())-report[key]['rmse'])<.02
assert report['after']['mae']<16 and report['after']['mae']<report['before']['mae']
assert report['socketIoU']['after']>.94 and report['socketIoU']['after']>report['socketIoU']['before']
# The profile comparison must use one camera for both surfaces. Verify the
# ridge coordinates and both crop scores against the PNGs in the release.
profile=json.load(open('docs/profile.json'))
ridge=profile['ridge']
assert ridge['rows']==list(range(275,391,5))
def trace(image):
    lit=image[ridge['rows'],40:151]>57
    hits=lit[:,1:]&lit[:,:-1]
    assert hits.any(1).all()
    return 40+hits.argmax(axis=1)
assert np.array_equal(trace(plate('SideTarget')),ridge['photo'])
for name,stem in [('Side','Side'),('Prins','')]:
    record=profile[name]
    x,y,w,h=record['box']
    photo=plate(stem+'Target')
    old=np.asarray(Image.open('qa/history/profile-v14/'+stem+'Sculpt.png'),float)
    for stage,image in [('previous',old),('current',plate(stem+'ProfileFit'))]:
        assert abs(np.abs(image-photo)[y:y+h,x:x+w].mean()-record[stage])<.001
        if name=='Side':
            line=trace(image)
            assert np.array_equal(line,ridge[stage]['x'])
            assert abs(np.abs(line-ridge['photo']).mean()-ridge[stage]['mean'])<.001
assert ridge['current']['mean']<ridge['previous']['mean']
focus=json.load(open('docs/focus.json'))
previous=np.asarray(Image.open('qa/history/head-v11/Sculpt.png'),float)
for name,r in focus.items():
    if name=='face':crop=roi
    else:
        x,y,w,h=r['box']
        crop=np.s_[y:y+h,x:x+w]
    for result,frame in [('previous',previous),('current',plate('Sculpt'))]:
        assert abs(np.abs(target-frame)[crop].mean()-r[result])<.001
    assert r['current']<r['previous'],name
revision=json.load(open('docs/revision.json'))
assert all(region['current']<region['previous'] for region in revision.values())
assert abs(revision['face']['current']-report['after']['mae'])<.02
assert set(report['views'])=={'Low','Turn','Side','Detail'}
for view,measurement in [('',report),*report['views'].items()]:
    target=plate(view+'Target')
    if view:assert np.array_equal(target,np.asarray(Image.open('site/assets/views/'+view+'.jpg').convert('L')))
    fixed=json.load(open('docs/coiffure.json'))
    previous=np.asarray(Image.open('qa/history/hair-v13/'+view+'Sculpt.png'),float)
    for checkpoint,frame in [('previous',previous),('current',plate(view+'Fixed'))]:
        error=np.abs(target-frame)
        hair=fixed[view or 'Prins']
        field=plate(view+'Hair')>0
        assert hair['pixels']==field.sum() and abs(error[field].mean()-hair[checkpoint])<.001
        if not view:
            x,y,w,h=fixed['curls']['box']
            assert abs(error[y:y+h,x:x+w].mean()-fixed['curls'][checkpoint])<.001
    for key,name in [('before','Before'),('after','Sculpt'),('hair','Sculpt')]:
        field=plate(view+('Hair' if key=='hair' else 'Mask'))>0
        assert field.sum()==(measurement['hair'] if key=='hair' else measurement)['pixels']
        e=np.abs(target-plate(view+name))[field]
        assert abs(e.mean()-measurement[key]['mae'])<.03
        assert abs(np.sqrt((e*e).mean())-measurement[key]['rmse'])<.03

`])
console.log('Model, camera, reference pixel and offline asset checks passed.')
