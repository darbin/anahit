import {photos} from '../src/references.js'
import './detail-review.mjs'
import {build} from 'esbuild'
import {gzipSync} from 'node:zlib'
import {readFileSync as read,writeFileSync as write,copyFileSync} from 'node:fs'
const {outputFiles}=await build({entryPoints:['src/main.js'],define:{__FIT__:read('docs/registration.json','utf8')},minify:true,bundle:true,write:false,target:'es2022'})
const code=outputFiles[0].text
const creator=read('src/creator.html','utf8')
const byline=creator.replace('Created by|Նախագծի հեղինակ','by|Հեղինակ՝').replace('>Created by<','>by<')
const template=name=>read('src/'+name+'.html','utf8').replace('<!--CREATOR-->',creator).replace('<!--BYLINE-->',byline)
const page=template('index').replace('</body>',()=>'<script type="text/plain" id="notice">'+read('site/NOTICE.txt','utf8')+'</script></body>').replace('/*STYLE*/',read('src/style.css','utf8').replace(/url\((\w+\.woff2)\)/g,(_,file)=>'url(data:font/woff2;base64,'+read('fonts/'+file).toString('base64')+')'))
// The offline pages are opened as files, so they carry the tab icon themselves.
const offline=html=>html.replace('href="/icon.svg"',()=>'href="data:image/svg+xml;base64,'+read('site/icon.svg').toString('base64')+'"').replace('<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n','')
write('site/viewer.js',code)
write('site/index.html',page.replace('<!--SCRIPT-->','<script src="./viewer.js"></script>'))
copyFileSync('qa/plates/Bronze.png','site/assets/Bronze.png')
const files=['Bronze.png','Garni.png','Garni-around.jpg','Sitter.png','Sitter-full.png','lite-view.glb','alloy.webp','anahit-view.glb',...Object.values(photos).map(p=>p.file)]
const packed=Object.fromEntries(files.map(f=>[f,gzipSync(read('site/assets/'+f),{level:4}).toString('base64')]))
write('Anahit.html',offline(page).replace('<!--SCRIPT-->',()=>'<script>window.packed='+JSON.stringify(packed)+'</script><script>'+code.replace(/<\/script/gi,'<\\/script')+'</script>'))


// Keep the same grayscale samples used in the solver, including the exact
// grayscale conversion and binary mask. No external requests when opened locally.
const study=template('comparison')
const metrics=JSON.parse(read('docs/pixels.json'))
const revision=JSON.parse(read('docs/revision.json'))
const focus=JSON.parse(read('docs/focus.json'))
const fits=JSON.parse(read('docs/registration.json'))
const png=name=>'data:image/png;base64,'+read('qa/plates/'+name+'.png').toString('base64')
const plates=Object.fromEntries(Object.keys(fits).filter(k=>k.startsWith('Museum')&&k!=='MuseumHand').map(key=>[key,png(key)]))
for(const [key,p] of Object.entries(photos)){
 const prefix=key==='Prins'?'':key
 plates[key]=Object.fromEntries(['Target','Before','Sculpt','Mask','Hair','Fixed'].map(id=>[id,png(prefix+id)]))
 plates[key].Previous=png('../history/portrait-v15/'+prefix+'Sculpt')
 plates[key].ProfileStudy=png('../history/profile-v14/'+prefix+'Sculpt')
 plates[key].HairStudy=png('../history/hair-v13/'+prefix+'Sculpt')
 if(['Side','Prins'].includes(key))plates[key].ProfileFit=png(prefix+'ProfileFit')
 plates[key].FaceStudy=png('../history/head-v11/'+prefix+'Sculpt')
 plates[key].photo='data:image/jpeg;base64,'+read('site/assets/'+p.file).toString('base64')
}
const details={}
for(const id of ['Front','LeftHand','RightHand','RightProfile','Legs','Back','MuseumHand','Step','RestingHand']){
 const stage=['RightHand','RightProfile','RestingHand'].includes(id)?'right-v16':['Legs','Step'].includes(id)?'profile-v14':'portrait-v15'
 details[id]=[png('../history/'+stage+'/'+id),png(id)]
}
plates.Prins.Earlier='data:image/png;base64,'+read('qa/history/head-v10/Sculpt.png').toString('base64')
for(const [prefix,viewer] of [['','Anahit.html'],['site/','index.html']]){
 write(prefix+'Face-match.html',(prefix?study:offline(study)).replace('/*DATA*/',()=>JSON.stringify({metrics,plates,fits,viewer,photos,revision,focus,details})))
}
