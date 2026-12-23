import {wire} from './wire.js'
import {story} from './story.js'
import {photos} from './references.js'
import {registeredCamera,plot} from './fit.js'
import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { bronze, uniforms as U } from './bronze.js'
import { gallery } from './gallery.js'
import { GROUND } from './garni.js'

const $=id=>document.getElementById(id), all=q=>[...document.querySelectorAll(q)]
const body=document.body, param=new URLSearchParams(location.search)
const duration=Number($('time').max)
const exporting=param.has('film-export')
let hy=param.get('lang')==='hy'
const t=s=>s.split('|')[hy?1:0]??s
const icons={
 fullscreen:'M3 9V3H9M15 3H21V9M3 15V21H9M15 21H21V15',
 settings:'M3 6H7M11 6H21M3 12H14M18 12H21M3 18H6M10 18H21M7 4V8H11V4ZM14 10V14H18V10ZM6 16V20H10V16Z',
 spin:'M18 9L22 12 19 16M22 12C22 5 2 5 2 12S20 19 21 15M11 1V22',
 reset:'M4 11A8 8 0 1 1 5 17M4 4V11H11',
 zoomIn:'M5 12H19M12 5V19',zoomOut:'M5 12H19',
 play:'M7 4L20 12 7 20Z',pause:'M8 5V19M16 5V19',replay:'M4 11A8 8 0 1 1 5 17M4 4V11H11M11 9L15 12 11 15Z'
}
function icon(key){
 return '<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.45" fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="'+icons[key]+'"/></svg>'
}
$('seal').innerHTML=Array.from({length:16},(_,i)=>'<path d="M0 -2L-2.1 -11 0 -'+(i%2?18:23)+' 1 -9Z" fill="currentColor" transform="rotate('+i*22.5+')"/>').join('')
const labels={play:'Play or pause|Նվագարկել կամ դադարեցնել',settings:'Lighting and materials|Լույս և նյութեր',spin:'Auto rotate|Ինքնապտույտ',reset:'Reset camera|Սկզբնական դիրք',zoomIn:'Zoom in|Մոտեցնել',zoomOut:'Zoom out|Հեռացնել',fullscreen:'Fullscreen|Ամբողջ էկրան',prev:'Previous fragment|Նախորդ բեկորը',next:'Next fragment|Հաջորդ բեկորը',language:'Հայերեն|English',time:'2,000 years of history|2 000 տարվա պատմություն',back:'Previous step|Նախորդ քայլը',close:'Close|Փակել'}
const views=['Full figure|Կերպարը','Face|Դեմքը','Left hand|Ձախ ձեռք','Front|Դիմացից','Side|Կողքից','Rear|Հետևից','Evidence|Փաստեր','Surface|Մակերես','Right hand|Աջ ձեռք','Legs|Ոտքեր']
const titles=['Bronze head|Բրոնզե գլուխ','Left hand|Ձախ ձեռք']
let which=0,mode='cover',playing=false,seconds=0,section='',currentView=-1,step=0
let studyLight,comparison,studyOrbit,aligned=false,shape,renderer,camera,scene,orbit,updateGallery,transition,frameId,loadId=0
let azimuth=-44,intensity=1,day=0,quality='balanced',environment='auto',fpsTime=0,frames=0,scale=1
const isGarni=()=>['garni','portico'].includes(environment)
const mobile=()=>matchMedia('(orientation:portrait) and (max-width:760px)').matches
const clamp=x=>Math.min(1,Math.max(0,x)),mix=(a,b,x)=>a+(b-a)*x
function ease(x){x=clamp(x);return x*x*(3-2*x)}
const button=(n,x,active=false)=>'<button data-i="'+n+'" class="'+(active?'active':'')+'">'+t(x)+'</button>'
function translate(){
 document.documentElement.lang=hy?'hy':'en'
 all('[data-t]').forEach(el=>el.textContent=t(el.dataset.t))
 all('[data-t-label]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.tLabel)))
 for(const [id,label] of Object.entries(labels)){
   $(id).title=t(label);$(id).setAttribute('aria-label',t(label))
   if(icons[id])$(id).innerHTML=icon(id)
 }
 $('scene').setAttribute('aria-label',t('Anahit Project, interactive bronze sculpture|Անահիտ․ բրոնզե քանդակի եռաչափ մոդել'))
 $('views').innerHTML=[0,1,2,8,9,3,4,5,6,7].map(i=>button(i,views[i],i===viewButton(currentView))).join('')
 syncSurfaceControls()
 $('caption').innerHTML='<b>0'+(which+1)+' / 02</b>'+t(titles[which])
 $('load').querySelector('small').textContent=t('Preparing the exhibition|Պատրաստվում է ցուցադրությունը')
 ui()
 if(section)panel(section)
 if(mode==='process'){
  const value=document.querySelector('#steps input')?.value
  explain()
  const slider=document.querySelector('#steps input')
  if(slider && value!=null){slider.value=value;slider.oninput()}
 }
}
function ui(){
 body.className=mode+(playing?' playing':'')
 $('play').innerHTML=icon(playing?'pause':seconds>=duration?'replay':'play')
 $('making').hidden=mode!=='process'
 $('spin').classList.toggle('active',!!orbit?.autoRotate)
 $('skip').hidden=seconds>=duration
 $('time').value=seconds
 progress($('time'))
 $('clock').textContent='0:'+String(Math.floor(seconds)).padStart(2,'0')
 document.documentElement.style.setProperty('--focus',mode==='cover'||mode==='process'?(mobile()?'50%':'69%'):'50%')
}
function progress(el){el.style.setProperty('--pos',(el.value-el.min)/(el.max-el.min)*100+'%')}
function projection(){
 const {clientWidth:w,clientHeight:h}=$('stage'),portrait=mobile()
 const intro=mode==='cover'||mode==='process'
 let dx=intro&&!portrait?-.192:environment==='garni'&&currentView===0&&!portrait?.128:0
 let dy=intro?(portrait?.198:0):isGarni()&&currentView===0?.055:.071
 // Leave the controls outside the usable camera frame on both layouts.
 camera.zoom=1
 if(section&&mode==='inspect'){
  const panel=$('panel').getBoundingClientRect()
  if(matchMedia('(max-width:680px) and (orientation:portrait)').matches){
   const reserve=panel.height+Math.max(0,h-panel.bottom-120)
   dy+=reserve/(2*h)
   camera.zoom=Math.min(1-reserve/(h*.745),1-(reserve+34)/h)
  }else{
   const inset=w-panel.left
   dx+=inset/(2*w)
   camera.zoom=Math.min(1,(w-inset-62)/(.83*h))
  }
 }
 if(mode==='film'){
   const fade=sitterAmount(seconds)
   dx=portrait?0:.215*fade-(exporting?.175*(1-ease((seconds-3.55)/2)):0)
   dy=exporting?0:.055
 }
 camera.aspect=w/h
 camera.setViewOffset(w,h,dx*w,dy*h,w,h)
 camera.updateProjectionMatrix()
}
function size(){
 tick.lastFrame=null
 const {clientWidth:w,clientHeight:h}=$('stage')
 const max=quality==='ultra'?2.25:quality==='balanced'?1.6:1
 renderer.setPixelRatio(Math.min(devicePixelRatio,max,Math.sqrt((quality==='ultra'?7800000:quality==='balanced'?3700000:1380000)/w/h))*scale)
 renderer.setSize(w,h,false)
 projection()
}
// Poses use vertical frame span in metres, orbit azimuth and elevation in radians.
function viewButton(n){return n===10?8:n===15?9:n>=11?1:n}
function pose(n) {
 const portrait=mobile(),intro=mode==='cover'||mode==='process'
 const faceSpan=portrait&&intro?.94:portrait?.83:innerWidth/innerHeight<1.15&&intro?.81:.52
 const fullSpan=intro&&portrait?5.65:playing?3.05:portrait?3.87:innerHeight<710?3.72:3.61
 return [
  [.05,1.156,.09,fullSpan,environment==='portico'?.91:.205,environment==='garni'?-.06:.024],[.005,2.116,.016,faceSpan,-.061,-.012],
  U.build.value===0 ? [.357,1.194,.215,faceSpan*.79,-.66,.27]
                    : [.315,1.152,.211,faceSpan*.95,-.38,.14],
  [.03,1.16,.1,fullSpan,0,.012],[.04,1.16,.08,fullSpan,Math.PI/2,.012],[.02,1.16,.08,fullSpan,Math.PI,.018],
  [.08,1.57,.14,2.23,.32,.025],null,
  [-.119,1.094,.255,faceSpan*.72,-.215,.103],
  [.014,.515,.09,portrait?Math.max(1.78,1.14*innerHeight/innerWidth):1.48,-.17,.061],
  [-.12,1.09,.25,faceSpan*.76,.78,-.18],
  [.015,2.126,.038,faceSpan*.879,.44,.146],
  [.065,2.041,.018,faceSpan*.61,1.08,.095],
  [.016,2.243,.112,faceSpan*.27,-.138,.135],
  [.006,2.113,.113,faceSpan*.548,1.322,.062],
  [portrait?.044:.016,.069,.241,Math.max(.35,(portrait?.609:.557)*innerHeight/innerWidth),-.115,.412],
  [.004,2.072,.134,faceSpan*.378,-.127,.024],
  [.005,2.14,.089,faceSpan*.684,-.112,-.018]
 ][n]
}
function place([x,y,z,span,a,e]){
 orbit.target.set(x,y,z)
 camera.position.setFromSphericalCoords(span/(2*Math.tan(camera.fov*Math.PI/360)),Math.PI/2-e,a).add(orbit.target)
 camera.lookAt(orbit.target)
}
function stopSpin(){orbit.autoRotate=false;$('spin').classList.remove('active')}
function fly(p,instant=false){
 releaseStudy()
 stopSpin()
 const sphere=new T.Spherical().setFromVector3(camera.position.clone().sub(orbit.target))
 const start=[...orbit.target.toArray(),sphere.radius*(2*Math.tan(camera.fov*Math.PI/360)),sphere.theta,Math.PI/2-sphere.phi]
 start[4]+=Math.round((p[4]-start[4])/Math.PI/2)*Math.PI*2
 transition=instant?null:{start,p,t:0}
 if(instant)place(p)
 else $('scene').dataset.view='moving'
}
function look(n,instant=false){
 currentView=n
 projection()
 fly(pose(n),instant)
 all('#views button').forEach(b=>b.classList.toggle('active',viewButton(n)===+b.dataset.i||(+b.dataset.i===6&&U.diagram.value===1)))
}
function syncSurfaceControls(){
 for(const control of all('#views [data-i="7"], #settings, #ageTitle')){
  control.setAttribute('aria-controls','panel')
  control.setAttribute('aria-expanded',String(!$('panel').hidden))
 }
}
function toggleSurface(){
 if($('panel').hidden)panel('settings')
 else hidePanel()
}
function hidePanel(){
 $('panel').hidden=true;section=''
 syncSurfaceControls()
 if(camera)projection()
}
function diagram(v){
 anchors=[]
 U.diagram.value=v
 shape?.traverse(m=>{if(m.isMesh)wire(m,v===3)})
 document.querySelector('.legend').hidden=v!==1
 document.querySelector('#views [data-i="6"]')?.classList.toggle('active',v===1)
 $('marks').replaceChildren()
}
function change(next){
 releaseStudy()
 $('trace').hidden=true;hidePanel();mode=next;playing=false;transition=null
 $('filmSitter').hidden=true
 stopSpin();diagram(0);U.handLight.value=1;$('curtain').style.opacity=0
 $('scene').style.maskImage='none';ui();projection()
}
function cover(){
 change('cover');seconds=0;day=0;environment='auto';intensity=1;azimuth=-44
 U.build.value=0;U.age.value=1;U.insets.value=0
 which=0;translate();look(1,true)
}
function viewer(){
 change('inspect');environment='museum';azimuth=-39;setTime(duration,false);look(0);ui();panel('settings')
}
function sitterAmount(time){
 return ease((time-22.45)/1.45)*(1-ease((time-30.45)/1.6))
}
function setTime(time,move=true){
 seconds=time;const r=(a,b)=>ease((time-a)/(b-a))
 U.build.value=r(9,18);U.age.value=1-r(17,24);day=r(31.5,37);U.handLight.value=move?r(4.4,7):1
 $('time').value=time;progress($('time'));$('clock').textContent='0:'+String(Math.floor(time)).padStart(2,'0')
 if(!move)return
 const amount=sitterAmount(time)
 const frame=$('filmSitter')
 frame.hidden=amount<=0
 if(amount>0){
   frame.style.opacity=amount
   // Keep the first portrait behind the second until the dissolve ends.
   $('filmBust').style.opacity=time<27.96?1:0
   $('filmStanding').style.opacity=r(26.94,27.96)
 }
 if(exporting){
   $('filmTitle').hidden=time>5.5
   $('filmTitle').style.opacity=r(.28,1.85)*(1-r(3.5,5.4))
 }
 projection()
 const zoom=mobile()?1.35:1
 const keys=[
   [0,.01,2.125,.04,.424*zoom,.7,.12],[5,0,2.123,.02,.51*zoom,.084,-.018],
   [7,.19,1.69,.16,1.66,.23,.15],[9.6,.349,1.205,.209,.49*zoom,-.57,.24],
   // Widen around both fragments before following the emerging torso.
   [11.7,.206,1.682,.161,1.88,-.51,.138],[13.45,.056,1.88,.085,1.29,-.59,.1],
   [17,.08,1.218,.12,3.28,-.42,.044],
   [20.6,.01,2.092,.06,.55*zoom,.02,-.08],[23.85,0,2.03,.1,.81*zoom,.32,-.037],
   [26.05,.01,1.97,.08,1.025*zoom,.242,-.01],[28.42,.05,1.16,.07,2.86,.067,.007],
   [31.7,.05,1.162,.069,2.96,-.14,.008],[35.54,.05,1.183,.062,3.18,.34,-.041],
   [duration,.05,1.156,.09,3.51,.265,.019]]
 const i=Math.max(1,keys.findIndex(p=>p[0]>=time)),a=keys[i-1],b=keys[i]
 place(a.slice(1).map((x,j)=>mix(x,b[j+1],ease((time-a[0])/(b[0]-a[0])))))
 $('curtain').style.opacity=1-r(0,2.05)
 $('scene').style.maskImage=time<4?'radial-gradient(ellipse '+(5+100*r(0,4))+'% 105% at 50% 42%, black 32%, transparent)':'none'
}
function play(){
 if(playing){pause();return}
 preparePortraits().catch(console.error)
 change('film');azimuth=-44;intensity=1;environment='auto';U.insets.value=0
 playing=true;setTime(seconds>=duration?0:seconds);ui();projection()
}
function pause(){
 if(!playing)return
 playing=false;ui();projection();U.handLight.value=1
 $('curtain').style.opacity=0;$('scene').style.maskImage='none'
}
function selectView(i){
 pause()
 if(mode==='film'){change('inspect');environment='museum';ui();projection()}
 if(i===7){toggleSurface();return}
 if(i===6){
  if(U.diagram.value===1){diagram(0);look(currentView<6?currentView:0);if(section)panel(section);return}
  U.build.value=1;U.age.value=0;seconds=duration;ui()
  diagram(1);look(0);if(section)panel(section)
  document.querySelector('#views [data-i="6"]').classList.add('active')
  markers([[.1,2.14,.09],[.353,1.175,.265],[.1,1.33,.21]],['01','02','03'],j=>openStory(j===2?'model':'bronze'))
  return
 }
 if(U.build.value===0&&![1,2].includes(i)){setTime(duration,false);ui();if(section)panel(section)}
 look(i)
}
let anchors=[]
function markers(points,labels,cb){
 $('marks').replaceChildren()
 anchors=points.map((p,i)=>{
  const el=document.createElement('button')
  el.className='tag';el.textContent=labels[i];el.onclick=()=>cb(i)
  $('marks').append(el)
  return {el,p:new T.Vector3(...p)}
 })
}
function tick(now,shot){
 if(($('portraits').open||$('story').open) && tick.prev!==undefined){
   tick.prev=now
   frameId=requestAnimationFrame(tick)
   return
 }
 const dt=Math.min(.1,(now-(tick.prev||now))/1000)
 tick.prev=now
 if(exporting&&shot){
  // Alternate compositions use the same camera, bronze and lighting as
  // the exhibition, with a separate shot list in the export tools.
  U.age.value=shot.age;U.build.value=shot.build;U.handLight.value=1
  day=shot.day;azimuth=shot.light;intensity=shot.exposure
  environment='auto'
  const {clientWidth:w,clientHeight:h}=renderer.domElement
  camera.setViewOffset(w,h,shot.x*w,shot.y*h,w,h)
  place(shot.pose)
 }else if(playing){
  const time=exporting?seconds:Math.min(duration,seconds+dt)
  const chapters=['Discovery|Հայտնաբերում','The left hand|Ձախ ձեռքը','A possible pose|Հնարավոր դիրք','Restoring bronze|Բրոնզի վերականգնում','The sitter|Բնորդը','A proposed sanctuary|Ենթադրյալ սրբավայրը']
  const idx=[5,10,18,22.8,31.5,duration+1].findIndex(a=>time<a)
  $('chapter').textContent='0'+(idx+1)+'　/　'+t(chapters[idx])
  setTime(time)
  if(!exporting&&seconds>=duration)viewer()
 }else if(transition){
  transition.t+=dt/1.24
  const {start,p,t}=transition
  place(start.map((x,i)=>mix(x,p[i],ease(t))))
  if(t>=1)transition=null
 }
 // Keep the visitor above the pavement at Garni.
 const lowest=(GROUND+.12-orbit.target.y)/camera.position.distanceTo(orbit.target)
 orbit.maxPolarAngle=isGarni()?Math.acos(Math.max(-1,Math.min(1,lowest))):Math.PI
 if(studyOrbit)studyOrbit.update(dt)
 else orbit.update(dt)
 body.toggleAttribute('data-garni',isGarni())
 const sun=environment==='auto'?day:environment==='temple'?1:0
 const portrait=(mode==='process'&&step<=1)||(mode==='cover'&&currentView===1)
 if((portrait||U.build.value===1) && (tick.azimuth!==azimuth||tick.shape!==shape||tick.quality!==quality)){renderer.shadowMap.needsUpdate=true;tick.azimuth=azimuth;tick.shape=shape;tick.quality=quality}
 const palm=mode==='process'&&step===4&&comparison
 updateGallery(sun,azimuth,intensity,now/1000,quality!=='performance',U.build.value,camera,!!palm,portrait,studyLight,reference,(environment==='museum'||isGarni())&&U.build.value===1,shape,environment)
 const lens=comparison||camera
 // Museum and Garni have no moving dust. Leave the last frame on screen
 // until the lens, geometry, backdrop or finish changes.
 const still=mode==='inspect' && !playing && !transition && !orbit.autoRotate &&
             (environment==='museum'||isGarni()) && U.build.value===1
 const frame=still?[...lens.position.toArray(),...lens.quaternion.toArray(),
   ...lens.projectionMatrix.elements,shape.id,quality,environment,body.dataset.terrace,
   azimuth,intensity,U.age.value,U.insets.value,U.diagram.value,U.handLight.value].join(','):null
 if(still&&scale<1){scale=1;size()}
 if(frame!==null && frame===tick.lastFrame){
   frameId=requestAnimationFrame(tick)
   return
 }
 renderer.render(scene,lens)
 $('scene').dataset.view=transition?'moving':environment
 tick.lastFrame=frame
 for(const {el,p} of anchors){
   if(!el.isConnected)continue
   const v=p.clone().project(lens)
   el.hidden=v.z>1||v.z< -1||Math.abs(v.x)>1||Math.abs(v.y)>1
   el.style.left=(50+v.x*50)+'%';el.style.top=(50-v.y*50)+'%'
 }
 fpsTime+=dt;frames++
 if(fpsTime>2.4){
   const old=scale
   if(!still&&quality!=='ultra')scale=T.MathUtils.clamp(scale+(frames/fpsTime<24?-.12:frames/fpsTime>51?.065:0),.67,1)
   if(old!==scale)size()
   frames=0;fpsTime=0
 }
 if(!exporting)frameId=requestAnimationFrame(tick)
}
async function asset(name){
 if(window.packed?.[name]){
   const raw=Uint8Array.from(atob(window.packed[name]),c=>c.charCodeAt(0))
   return await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 }
 const response=await fetch('./assets/'+name)
 if(!response.ok)throw Error('Asset unavailable: '+name)
 return response.arrayBuffer()
}
async function model(q){
 const id=++loadId
 const file=q==='performance'?'lite-view.glb':'anahit-view.glb'
 if(shape?.userData.file===file)return
 const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(await asset(file),'')
 if(loadId!==id)return
 if(shape){scene.remove(shape);shape.traverse(m=>{if(m.isMesh){m.geometry.dispose();m.material.dispose()}})}
 shape=gltf.scene;shape.userData.file=file
 if(gltf.scenes[1])shape.add(gltf.scenes[1])
 shape.traverse(m=>{if(m.isMesh){bronze(m);wire(m,U.diagram.value===3)}})
 scene.add(shape);renderer.shadowMap.needsUpdate=true
}
async function start(){
 translate()
 const canvas=$('scene'),bar=document.querySelector('progress')
 renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance',preserveDrawingBuffer:exporting||param.has('qa')})
 renderer.debug.onShaderError=(gl,prog,v,f)=>{throw Error(gl.getProgramInfoLog(prog)+gl.getShaderInfoLog(f)+gl.getShaderInfoLog(v))}
 renderer.toneMapping=T.ACESFilmicToneMapping
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 renderer.shadowMap.enabled=true
 quality=mobile()||navigator.hardwareConcurrency<=4?'performance':'balanced'
 bar.value=20
 scene=new T.Scene()
 camera=new T.PerspectiveCamera(30,1,.003,54)
 orbit=new OrbitControls(camera,canvas)
 orbit.enableDamping=true;orbit.dampingFactor=.084;orbit.rotateSpeed=.56;orbit.minDistance=.11;orbit.maxDistance=9;orbit.autoRotateSpeed=.66
 orbit.addEventListener('start',()=>{pause();transition=null;stopSpin()})
 size()
 const init=model('performance')
 const url=URL.createObjectURL(new Blob([await asset('alloy.webp')],{type:'image/webp'}))
 const atlas=await new T.TextureLoader().loadAsync(url)
 URL.revokeObjectURL(url)
 atlas.wrapS=atlas.wrapT=T.RepeatWrapping
 U.atlas.value=atlas
 updateGallery=gallery(renderer,scene,atlas,asset)
 bar.value=56
 await init;cover()
 bind()
 const inspect={figure:0,face:1,left:2,front:3,side:4,back:5,right:8,legs:9,profile:10,hair:11,neck:12,curls:13,nose:14,toes:15,lips:16,eyes:17,garni:0,portico:0,sitter:0}
 const view=param.get('inspect')
 if(param.has('embed')||Object.hasOwn(inspect,view)){
  viewer()
  if(view==='garni'||view==='portico')environment=view
  if(view==='eyes'||param.get('inlays')==='1')U.insets.value=1
  look(Object.hasOwn(inspect,view)?inspect[view]:0,true)
  if(param.has('wire'))diagram(3)
  if(view==='sitter')await showSitter(param.get('pose')==='full')
  else panel('settings')
 }
 if(param.has('process'))await making(param.get('view')==='MuseumHand'?4:Object.hasOwn(museumViews,param.get('view'))?3:0)
 if(param.has('story'))openStory(param.get('story'))
 if(param.get('qa')==='angles'){
  // Fixed-scale study views for the local Playwright inspection sheets.
  // The standard perspective camera foreshortens the two hands differently.
  hidePanel()
  quality='ultra'
  await model(quality)
  window.studyAngle=([x,y,z,span,a,e,part],finish)=>{
   diagram(finish)
   shape.traverse(m=>{if(m.isMesh)m.visible=!part||m.name===part})
   const lens=new T.OrthographicCamera(-span/2,span/2,span/2,-span/2,.001,10)
   const target=new T.Vector3(x,y,z)
   lens.position.setFromSphericalCoords(3,Math.PI/2-e,a).add(target)
   lens.lookAt(target)
   renderer.shadowMap.needsUpdate=true
   renderer.render(scene,lens)
   return canvas
  }
 }
 if(exporting){
  // One deterministic full-resolution render per capture. No interactive
  // controls, variable frame steps or live quality changes during export.
  quality='ultra';scale=1;size()
  await Promise.all([model(quality),preparePortraits(),document.fonts.ready])
  document.documentElement.classList.add('filmExport')
  seconds=0;play()
  window.renderFilmFrame=(time,shot)=>{
   seconds=Math.max(0,Math.min(duration,time))
   tick(seconds*1000,shot)
  }
 }
 bar.value=89
 tick(exporting?0:performance.now())
 bar.value=100;$('load').classList.add('done')
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();cancelAnimationFrame(frameId);fail(Error('WebGL context lost'))})
 if(!exporting&&quality!=='performance')model(quality).catch(console.warn)
}
function fail(e){
 console.error(e)
 $('load').classList.remove('done')
 $('load').innerHTML='<div>ԱՆԱՀԻՏ</div><p>'+t('The sculpture needs WebGL 2. Try a browser with hardware acceleration enabled.|Քանդակը դիտելու համար անհրաժեշտ է WebGL 2։')+'</p><small><a href="https://www.britishmuseum.org/collection/object/G_1873-0820-1">British Museum ↗</a> · <button onclick="location.reload()">↻</button></small>'
 const reason=document.createElement('small');reason.textContent=String(e).slice(0,260);$('load').append(reason)
}
const showStory=story({asset,t,visit(id){
 if(id==='method'){making(0);return}
 viewer()
 if(id==='evidence'){selectView(6);return}
 if(id==='head'||id==='hand'){
   U.insets.value=0
   setTime(0,false)
   look(id==='head'?1:2,true)
   ui();panel('settings')
 }
}})
function openStory(key){
 pause();stopSpin();hidePanel()
 showStory(key)
}
const portraits=new Map()
function portraitURL(key){
 if(!portraits.has(key))portraits.set(key,asset(key).then(data=>URL.createObjectURL(new Blob([data],{type:'image/png'}))))
 return portraits.get(key)
}
async function preparePortraits(){
 await Promise.all(['filmBust','filmStanding'].map(async(id,i)=>{
  const img=$(id)
  if(!img.hasAttribute('src'))img.src=await portraitURL(i?'Sitter-full.png':'Sitter.png')
  await img.decode()
 }))
}
let poseIndex=0
async function showSitter(full){
 pause();stopSpin();hidePanel()
 const key=full?'Sitter-full.png':'Sitter.png'
 const n=++poseIndex
 const url=await portraitURL(key)
 if(n!==poseIndex)return
 $('portraitImage').src=url
 $('portraitImage').alt=t(full?'Imagined full figure at Garni|Երևակայական կերպարը Գառնիում':'Imagined sitter at Garni|Երևակայական բնորդը Գառնիում')
 $('bust').setAttribute('aria-pressed',String(!full))
 $('standing').setAttribute('aria-pressed',String(full))
 if(!$('portraits').open)$('portraits').showModal()
}
function bind(){
 const toggle=$('navToggle')
 const closeMenu=()=>toggle.setAttribute('aria-expanded','false')
 toggle.onclick=()=>toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded')!=='true'))
 document.addEventListener('click',e=>{if(!toggle.contains(e.target))closeMenu()})
 document.addEventListener('focusin',e=>{if(!toggle.contains(e.target)&&!$('chapters').contains(e.target))closeMenu()})
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&toggle.getAttribute('aria-expanded')==='true'){
   closeMenu();toggle.focus();e.stopImmediatePropagation()
  }
 })
 $('sitter').onclick=$('bust').onclick=()=>showSitter(false)
 $('standing').onclick=()=>showSitter(true)
 $('dismissPortrait').onclick=()=>$('portraits').close()
 $('portraits').onclick=e=>{if(e.target===$('portraits'))$('portraits').close()}
 $('atGarni').onclick=()=>{$('portraits').close();viewer();environment='garni';body.toggleAttribute('data-garni',true);U.insets.value=1;look(0,true);panel('settings')}
 $('home').onclick=cover
 $('begin').onclick=()=>{seconds=0;play()}
 $('exploreTop').onclick=$('explore').onclick=viewer
 $('play').onclick=play
 $('skip').onclick=viewer
 $('language').onclick=()=>{hy=!hy;translate()}
 $('prev').onclick=$('next').onclick=()=>{which=1-which;look(1+which);translate()}
 $('notes').onclick=$('storyLink').onclick=()=>openStory('anahit')
 $('method').onclick=()=>making(0)
 $('settings').onclick=$('ageTitle').onclick=toggleSurface
 $('views').onclick=e=>{if(e.target.dataset.i)selectView(+e.target.dataset.i)}
 $('close').onclick=hidePanel
 $('fullscreen').onclick=async()=>{
  const el=document.documentElement
  if(document.fullscreenElement||document.webkitFullscreenElement)await (document.exitFullscreen||document.webkitExitFullscreen).call(document)
  else if(el.requestFullscreen||el.webkitRequestFullscreen)await (el.requestFullscreen||el.webkitRequestFullscreen).call(el)
  else body.classList.toggle('clean')
 }
 $('showUI').onclick=()=>body.classList.remove('clean')
 $('spin').onclick=()=>{transition=null;orbit.autoRotate=!orbit.autoRotate;ui()}
 $('reset').onclick=()=>look(U.build.value>0?0:1)
 for(const [id,f] of [['zoomIn',.72],['zoomOut',1.38]])$(id).onclick=()=>{
  transition=null;camera.position.sub(orbit.target).multiplyScalar(f).add(orbit.target);orbit.update()
 }
 $('time').oninput=e=>{
  if(section)hidePanel()
  const at=+e.target.value
  pause();stopSpin();diagram(0)
  change('film');environment='auto';U.insets.value=0
  preparePortraits().catch(console.error)
  setTime(at)
  ui()
 }
 addEventListener('keydown',e=>{
  if($('portraits').open||$('story').open||e.defaultPrevented)return
  if(e.key==='Escape'&&section){
   const inside=$('panel').contains(document.activeElement)
   hidePanel()
   if(inside)$('settings').focus({preventScroll:true})
   return
  }
  if(e.target.matches('button,input,select,a'))return
  if(e.key==='Escape')cover()
  if(e.code==='Space'){e.preventDefault();play()}
 })
 addEventListener('resize',()=>{size();if(mode==='cover')look(currentView,true);if(mode==='process')making(step)})
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
}

const steps=[
 ['The reference|Բնօրինակը','Choose a photograph. Move the slider to overlay it on the bronze. Drag the head to turn it.|Ընտրեք լուսանկարը։ Սահիչով համադրեք պատկերը բրոնզի հետ։ Պտտեք գլուխը։',1,0,0],
 ['Facial landmarks|Դիմագծերը','Move the slider to compare points before and after fitting. The chart uses the web mesh. The bronze colour on the face is estimated from the photograph.|Շարժեք սահիչը՝ կետերը հարմարեցումից առաջ և հետո համեմատելու համար։ Ցուցադրված է վեբ մոդելը։ Դեմքի բրոնզի գույնը գնահատվել է լուսանկարից։',1,0,0],
 ['Building the surface|Մակերեսի կառուցումը','Cross-sections define the cranium. Curved surfaces form the lids, the parted lips and the ridges of the hair. Rotate to see how the mesh wraps around the face.|Գանգի ձևը ստացվում է հատույթներից։ Կոր մակերեսներով ձևավորվում են կոպերը, կիսաբաց շուրթերն ու մազերի ալիքները։ Պտտեք ցանցը։',1,1,3],
 ['The clay study|Կավե էտյուդը','Compare one mesh from five museum angles. Follow the line from brow to chin and the turn of the hair above the ear. Each link opens the matching photograph.|Համեմատեք նույն մոդելը հինգ դիտանկյունից։ Հետևեք հոնքից կզակ ձգվող գծին և ականջի վերևի մազերի ալիքներին։ Հղումները բացում են համապատասխան լուսանկարը։',1,1,2],
 ['The gesture|Ձեռքի դիրքը','Look beneath the fingertips for the surviving fold. The broken wrist edge is approximate. Turn the hand to see how the thumb holds the cloth.|Մատների տակ երևում է կտորի պահպանված ծալքը։ Դաստակի կոտրված եզրը մոտավոր է։ Պտտեք ձեռքը՝ տեսնելու, թե ինչպես է բթամատը պահում կտորը։',2,0,2],
 ['Where evidence ends|Վկայության սահմանը','Green locates the surviving regions. Amber marks inferred repairs. Grey shows how much of this figure is an artistic proposal. The borders are estimates.|Կանաչով նշված են պահպանված հատվածները, սաթագույնով՝ ենթադրվող լրացումները, մոխրագույնով՝ գեղարվեստական վարկածը։ Սահմանները մոտավոր են։',0,1,1],
 ['Casting light|Լույսը բրոնզի վրա','Polish and oxidation change how light scatters across the metal. The lost inlays are omitted by default. Try the optional glass study in Surface.|Փայլեցումն ու օքսիդացումը փոխում են լույսի ցրումը մետաղի վրա։ Աչքերի կորած ներդիրները լռելյայն անջատված են։ Կարող եք փորձել ապակու տարբերակը «Մակերես» բաժնում։',0,1,0]
]
const museumViews={MuseumFront:'Front|Դիմացից',MuseumOblique:'Three-quarter|Երեք քառորդ',MuseumProfile:'Left-facing|Դեպի ձախ',MuseumReverse:'Right-facing|Դեպի աջ',MuseumAbove:'Above|Վերևից'}
let museumView=Object.hasOwn(museumViews,param.get('view'))?param.get('view'):'MuseumProfile'
const portraitUrls={}
let reference=Object.hasOwn(photos,param.get('view'))?param.get('view'):'Prins'
let requestId=0
function updateAlignButton(){
 const btn=document.querySelector('#steps .align')
 if(btn)btn.textContent=aligned?t('Free view|Ազատ դիտում'):t('Align view|Համադրել')
}
function releaseStudy(){
 if(!studyOrbit)return
 studyOrbit.dispose()
 studyOrbit=null;comparison=null;aligned=false
 orbit.enabled=true
 $('scene').style.touchAction='none'
 updateAlignButton()
}
function align(key){
 releaseStudy()
 const {cam,H,target}=registeredCamera(key,$('stage').clientWidth,$('stage').clientHeight,mobile())
 comparison=cam;aligned=true
 // Freeze the estimated light in world space for free rotation. The viewer
 // and the fitted plates both use the vertical axis of the selected photo.
 const source=({Prins:[-.07,.868,.49],Low:[-.57,.69,.44],Turn:[-.50,.79,.35],Side:[-.76,.47,.38],Detail:[-.55,.74,.39]})[key]
 studyLight=source?new T.Vector3(...source).normalize().applyQuaternion(cam.quaternion):null
 renderer.shadowMap.needsUpdate=true
 // Orbit in the photograph's own frame, including the inverted palm view.
 orbit.enabled=false
 studyOrbit=new OrbitControls(cam,$('scene'))
 studyOrbit.target.copy(target)
 studyOrbit.minZoom=.4;studyOrbit.maxZoom=6;studyOrbit.rotateSpeed=.56
 studyOrbit.update()
 studyOrbit.addEventListener('start',()=>{
   aligned=false;updateAlignButton()
   $('trace').hidden=true
   const slider=document.querySelector('.overlay input')
   if(slider){slider.value=0;progress(slider)}
 })
 updateAlignButton()
 $('trace').style.height=H+'px'
}
function explain(){
 const [title,text]=steps[step]
 $('trace').hidden=true
 const portraitUrl=portraitUrls[reference],ref=photos[reference]
 const photo=step===0?'<figure><img alt="'+t(ref.title)+'" src="'+portraitUrl+'"><figcaption><a href="'+ref.source+'" target="_blank" rel="noopener">'+ref.credit+' ↗</a></figcaption></figure>':''
 $('making').classList.toggle('comparison',step===0)
 $('steps').innerHTML='<div class="num">'+t('Making of|Ստեղծումը')+' &nbsp; / &nbsp; 0'+(step+1)+' — 07</div><h3>'+t(title)+'</h3>'+photo+'<p>'+t(text)+'</p><div class="progress">'+steps.map(([name],i)=>'<button aria-label="'+t(name)+'" title="'+t(name)+'" data-i="'+i+'" class="'+(i<=step?'active':'')+'"></button>').join('')+'</div>'
 const key=({1:reference,3:museumView,4:'MuseumHand'})[step]
 $('making').classList.toggle('withFit',!!key)
 if(key){
  const chart=plot(key,portraitUrl,t)
  $('steps').querySelector('h3').after(chart)
  if(step===3){
   const tabs=document.createElement('div')
   tabs.className='angles'
   for(const [id,name] of Object.entries(museumViews)){
    const tab=document.createElement('button')
    tab.textContent=t(name)
    tab.setAttribute('aria-pressed',String(museumView===id))
    tab.onclick=()=>{museumView=id;align(id);explain()}
    tabs.append(tab)
   }
   chart.before(tabs)
  }
  const view=document.createElement('button')
  view.className='align'
  view.onclick=()=>{if(aligned)releaseStudy();else align(key)}
  chart.querySelector('.fitrow>div').append(view)
  updateAlignButton()
 }
 if(step===0){
  const tabs=document.createElement('div')
  tabs.className='angles photos'
  for(const [id,p] of Object.entries(photos)){
   const tab=document.createElement('button')
   tab.textContent=t(p.title)
   tab.setAttribute('aria-pressed',String(id===reference))
   tab.onclick=()=>{reference=id;making(0)}
   tabs.append(tab)
  }
  $('steps').querySelector('figure').before(tabs)
  $('trace').src=portraitUrl
  const slider=document.createElement('label')
  slider.className='overlay'
  slider.textContent=t('Photo overlay|Լուսանկարի շերտ')
  const el=document.createElement('input')
  el.type='range';el.value=0;el.min=0;el.max=100
  el.oninput=()=>{if(!aligned && +el.value>0)align(reference);progress(el);$('trace').hidden=el.value==0;$('trace').style.opacity=el.value/100}
  slider.append(el)
  $('steps').querySelector('p').after(slider)
  const audit=document.createElement('a')
  audit.className='audit';audit.href='./Face-match.html?view='+reference+(hy?'&lang=hy':'');audit.target='_blank';audit.rel='noopener'
  audit.textContent=t('Pixel comparison ↗|Պիքսելային համեմատություն ↗')
  slider.after(audit)
 }
 $('back').onclick=()=>step?making(step-1):cover()
 $('forward').textContent=(step===6?t('Enter viewer|Դիտել'):t('Next step|Հաջորդ քայլը'))+'  →'
 $('forward').onclick=()=>step===6?viewer():making(step+1)
 $('steps').onclick=e=>{if(e.target.dataset.i)making(+e.target.dataset.i)}
}
async function making(i){
 change('process');step=i;U.insets.value=0
 const attempt=++requestId,ref=reference
 if(!portraitUrls[ref]){
   const data=await asset(photos[ref].file)
   if(attempt!==requestId||mode!=='process')return
   portraitUrls[ref]=URL.createObjectURL(new Blob([data],{type:'image/jpeg'}))
 }
 const [,,n,b,diag]=steps[i]
 day=i===6?1:0;environment='auto';intensity=1;azimuth=-42
 U.build.value=b;U.age.value=+(i<=1);diagram(diag)
 currentView=n
 const dest=pose(n)
 if(i===0||i===1){dest[4]=-.058;dest[5]=-.031;dest[0]=.019;dest[1]=2.118;dest[3]=mobile()?.94:.604}
 if(i===2||i===3){dest[4]=i===2?.47:1.27;dest[1]=2.156;dest[3]=mobile()?.96:.473}
 fly(dest)
 if(i===0||i===1)align(reference)
 if(i===3)align(museumView)
 if(i===4)align('MuseumHand')
 if(i===1){
  const pts=[[-.002,2.241,.124],[.034,2.166,.119],[-.019,2.111,.161],[-.011,2.077,.143]]
  markers(pts,['01','02','03','04'],j=>fly([...pts[j],mobile()?.52:.264,-.09,0]))
 }
 explain()
}
function panel(whichPanel){
 pause()
 if(mode==='film'){change('inspect');environment='museum';ui()}
 section=whichPanel
 const p=$('panel'),content=$('content')
 p.hidden=false
 syncSurfaceControls()
 projection()
 const options=(id,label,values,current)=>'<label>'+t(label)+'<select id="'+id+'">'+Object.entries(values).map(([k,v])=>'<option value="'+k+'" '+(current===k?'selected':'')+'>'+t(v)+'</option>').join('')+'</select></label>'
 const range=(id,label,value,min,max)=>'<label>'+t(label)+'<input type="range" id="'+id+'" min="'+min+'" max="'+max+'" value="'+value+'"></label>'
 content.innerHTML=
 options('finish','Study|Տարբերակ',{'0':'Metal|Մետաղ','1':'Evidence|Փաստեր','2':'Clay|Կավ','3':'Wireframe|Ցանց'},String(U.diagram.value))+
 '<h4>'+t('Geometry|Կառուցվածք')+'</h4>'+button(0,'Fragments|Բեկորներ',U.build.value===0)+button(1,'Proposed figure|Ենթադրյալ կերպար',U.build.value===1)+
 '<h4>'+t('Bronze|Բրոնզ')+'</h4>'+['Polished bronze|Փայլեցված բրոնզ','Aged bronze|Հնացած','Archaeological present|Ներկայիս'].map((x,i)=>button(i+2,x,U.age.value===i/2&&U.diagram.value===0)).join('')+
 range('patina','Oxidation|Օքսիդացում',U.age.value*100,0,100)+
 '<label>'+t('Speculative eye inlays|Աչքերի ենթադրյալ ներդիրներ')+'<input type="checkbox" id="glass" '+(U.insets.value?'checked':'')+'></label>'+
 '<div class="detailLinks"><button id="visitLips">'+t('Lips|Շուրթեր')+'</button><button id="visitEyes">'+t('Eyes with inlays|Աչքեր՝ ներդիրներով')+'</button></div>'+
 '<p id="settingNote">'+t('Garni is an imagined setting. The lost eyes are shown in warm glass when enabled.|Գառնին երևակայական միջավայր է։ Ներդիրները միացնելիս աչքերը պատկերվում են տաք երանգի ապակով։')+'</p>'+
 '<h4>'+t('Lighting|Լուսավորություն')+'</h4>'+options('room','Setting|Միջավայր',{auto:'Timeline|Ըստ ժամանակի',museum:'Museum|Թանգարան',temple:'Sanctuary|Սրբավայր',garni:'Garni Temple|Գառնիի տաճար',portico:'Garni portico|Գառնիի սյունասրահ'},environment)+range('angle','Direction|Ուղղություն',azimuth,-180,180)+range('power','Exposure|Պայծառություն',intensity*100,35,175)+
 options('quality','Quality|Որակ',{ultra:'Ultra|Գերազանց',balanced:'Balanced|Հավասարակշռված',performance:'Performance|Արագ'},quality)+
 '<p>'+t('Orbit by dragging. Pinch or scroll to zoom. Pan with two fingers or the right mouse button.|Քաշեք՝ պտտելու համար։ Երկու մատով մոտեցրեք կամ տեղաշարժեք։ Մկնիկի աջ կոճակով կարող եք տեղաշարժել։')+'</p>'
 content.scrollTop=0
 content.onclick=e=>{
   if(!e.target.dataset.i)return
   const i=+e.target.dataset.i
   diagram(0)
   if(i<2){setTime(i*duration,false);look(i===0?6:0);ui()}
   else {U.age.value=(i-2)/2;if(i===2&&U.build.value===0){setTime(duration,false);ui();look(1)}}
   panel('settings')
 }
 $('patina').oninput=e=>{diagram(0);$('finish').value='0';U.age.value=e.target.value/100;all('#content button').slice(2).forEach(b=>b.classList.remove('active'));progress(e.target)}
 $('angle').oninput=e=>{azimuth=+e.target.value;progress(e.target)}
 $('power').oninput=e=>{intensity=e.target.value/100;progress(e.target)}
 $('visitLips').onclick=()=>{hidePanel();diagram(0);setTime(duration,false);look(16);ui()}
 $('visitEyes').onclick=()=>{hidePanel();diagram(0);setTime(duration,false);U.insets.value=1;look(17);ui()}
 $('room').onchange=e=>{
   environment=e.target.value
   if(isGarni()){setTime(duration,false);diagram(0);ui();hidePanel();look(0)}
   else projection()
 }
 $('finish').onchange=e=>{diagram(+e.target.value);all('#content button[data-i]').slice(2).forEach((b,i)=>b.classList.toggle('active',U.diagram.value===0&&U.age.value===i/2))}
 $('glass').onchange=e=>{U.insets.value=+e.target.checked;if(U.insets.value){diagram(0);setTime(duration,false);ui();look(1);panel('settings')}}
 $('quality').onchange=async e=>{quality=e.target.value;scale=1;size();await model(quality)}
 all('#content input[type=range]').forEach(progress)
}
start().catch(fail)
