import * as T from 'three'
import {garni} from './garni.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

// Project the lowest vertices onto the actual elliptical mount. The two
// sweeps estimate distance to the metal, including the air gap under the
// hem. This keeps contact shading when the mobile shadow map is disabled.
function contactMap(root){
 const w=512,h=392,dx=1.408/w,dz=1.408*.765/h
 const dist=new Float32Array(w*h).fill(.2)
 for(const part of ['Chiton','Feet','Fall']){
  const pos=root.getObjectByName(part).geometry.attributes.position
  for(let i=0;i<pos.count;i++){
   const height=pos.getY(i)
   if(height>.15)continue
   const x=Math.floor(w/2+(pos.getX(i)-.051)/dx)
   const y=Math.floor(h/2-(pos.getZ(i)-.08)/dz)
   const k=x+y*w
   if(x>=0&&x<w&&y>=0&&y<h)dist[k]=Math.min(dist[k],height)
  }
 }
 const diag=Math.hypot(dx,dz)
 for(const dir of [1,-1]){
  const start=dir===1?w+1:w*h-w-2
  for(let i=0,k=start;i<w*h-2*w-2;i++,k+=dir){
   const row=k-dir*w
   dist[k]=Math.min(dist[k],dist[k-dir]+dx,dist[row]+dz,dist[row-1]+diag,dist[row+1]+diag)
  }
 }
 const alpha=Uint8Array.from(dist,d=>Math.round(255*Math.exp(-Math.max(0,d-.004)*32)))
 const texture=new T.DataTexture(alpha,w,h,T.RedFormat)
 texture.magFilter=texture.minFilter=T.LinearFilter
 texture.needsUpdate=true
 return texture
}

export function gallery(renderer,scene,atlas,asset) {
 const place=garni(scene,atlas,asset)
 const studio=new RoomEnvironment()
 const pm=new T.PMREMGenerator(renderer)
 const probe=pm.fromScene(studio,.055)
 studio.dispose();pm.dispose()
 scene.environment=probe.texture
 const sun=new T.DirectionalLight(0xffe2ba,3.4),rim=new T.DirectionalLight(0xffd29c,4)
 const cool=new T.DirectionalLight(0xb6d5df,1)
 scene.add(sun,sun.target,rim,cool)
 rim.position.set(1,.55,-1)
 cool.position.set(1,.4,.68)
 sun.target.position.set(0,1.3,0)
 Object.assign(sun.shadow.camera,{near:.35,far:12,left:-1.6,right:1.6,top:1.65,bottom:-1.65})
 sun.shadow.mapSize.set(2048,2048)
 sun.shadow.bias=-.00012;sun.shadow.normalBias=.0015
 sun.castShadow=true
 const room=new T.Group()
 scene.add(room)
 const stone=new T.MeshStandardMaterial({color:0x8c7054,roughness:.89,bumpMap:atlas,bumpScale:.019})
 stone.onBeforeCompile=s=>{
    s.uniforms.rock={value:atlas}
    s.vertexShader='varying vec3 worldStone;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nworldStone=(modelMatrix*vec4(position,1.)).xyz;')
    s.fragmentShader='varying vec3 worldStone;uniform sampler2D rock;\n'+s.fragmentShader.replace('#include <color_fragment>',`
      vec2 q=worldStone.xy+vec2(.741,.28)*worldStone.z;
      float strata=texture2D(rock,q*.54).r*.57+texture2D(rock,q*2.).b*.43;
      float edge=worldStone.x+worldStone.z*.61+worldStone.y*.78;
      float band=smoothstep(-.37,.14,sin(edge*2.71)+.14*strata);
      diffuseColor.rgb*=(.14+.30*band)*(.41+1.22*strata)*(.84+.31*smoothstep(0.,3.,worldStone.y));
    `)
 }
 function solid(geo,x,y,z,mat=stone){
   const m=new T.Mesh(geo,mat);m.position.set(x,y,z);m.receiveShadow=true;room.add(m);return m
 }
 // Concentric stylobate and tapered fluted shafts, deliberately generic.
 const cyl=(r,h,s=56)=>new T.CylinderGeometry(r,r,h,s)
 solid(cyl(7,.18),0,-.38,0)
 for(let j=0;j<3;j++)solid(cyl(1.26-.13*j,.10),0,-.25+j*.1,0)
 for(let j=0;j<14;j++){
   const a=j*Math.PI/7,x=4.25*Math.sin(a),z=4.25*Math.cos(a)
   for(const [r,y,h] of [[.52,-.21,.18],[.47,-.07,.14],[.42,.03,.07],[.43,4.19,.15],[.5,4.31,.1]])
     solid(cyl(r,h),x,y,z)
   const shaft=new T.CylinderGeometry(.333,.397,4.12,120,4)
   const p=shaft.attributes.position
   for(let i=0;i<p.count;i++){
     const f=1-.04*(1-Math.cos(Math.atan2(p.getX(i),p.getZ(i))*20))
     p.setXYZ(i,p.getX(i)*f,p.getY(i),p.getZ(i)*f)
   }
   shaft.computeVertexNormals()
   solid(shaft,x,2.07,z)
   solid(new T.BoxGeometry(1.02,.2,1.02),x,4.44,z).rotation.y=a
   solid(new T.BoxGeometry(2,.47,.94),x,4.76,z).rotation.y=a+Math.PI/14
 }
 const air=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{day:{value:0}},vertexShader:`
 varying vec3 pos;
 void main(){pos=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
 `,fragmentShader:`
 varying vec3 pos;
 uniform float day;
 void main(){
 vec3 d=normalize(pos-cameraPosition);
 float glow=pow(max(dot(d,normalize(vec3(-.68,.35,-1.))),0.),5.);
 float h=atan(d.x,d.z);
 float ridge=.012*sin(33.*h)+.019*cos(19.*h)+.027*sin(12.*h)+.004*cos(h*81.);
 vec3 col=vec3(.057,.056,.051)+vec3(.097,.056,.022)*exp(-abs(d.y)*5.)+glow*vec3(.53,.334,.168);
 col*=.61+.39*smoothstep(-.065,.01,d.y-ridge);
 col*=.71+.29*smoothstep(-.077,-.054,d.y+.42*ridge);
 col+=.064*pow(max(0.,cos(h*13.+d.y*3.)),12.)*glow;
 
 gl_FragColor=vec4(col*day,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`})
 solid(new T.SphereGeometry(32,32,20),0,0,0,air)
 const shade=new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:'varying vec2 st;void main(){st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 st;void main(){gl_FragColor=vec4(.04,.02,.01,.78*exp(-dot(st-.5,st-.5)*19.));}'})
 solid(new T.PlaneGeometry(1.84,1.82),.05,.002,.08,shade).rotation.x=-Math.PI/2
 const dust=new T.BufferGeometry(),arr=[]
 for(let i=0;i<1500;i++)arr.push(Math.random()*6-3,Math.random()*4-.35,Math.random()*3-.21-2)
 dust.setAttribute('position',new T.Float32BufferAttribute(arr,3))
 const motes=new T.Points(dust,new T.PointsMaterial({size:.0024,transparent:true,opacity:.29,depthWrite:false,color:0xe7c394}))
 scene.add(motes)
 // Low dark stone mount with a fine metal fillet. Keep the display
 // hardware outside the archaeological model and the evidence marks.
 const mount=new T.Group()
 scene.add(mount)
 const graphite=new T.MeshStandardMaterial({color:0x35332f,roughness:.54,metalness:.19,bumpMap:atlas,bumpScale:.003})
 const brass=new T.MeshStandardMaterial({color:0xb18a51,metalness:.85,roughness:.35})
 for(const [r,y,h,mat] of [[.704,-.019,.039,graphite],[.69,-.041,.006,brass],[.684,-.058,.03,graphite],[.711,-.078,.012,graphite],[.73,-.1,.032,graphite]]){
    const m=new T.Mesh(cyl(r,h,144),mat)
    m.scale.z=.765
    m.position.set(.051,y,.08)
    m.receiveShadow=true
    mount.add(m)
 }
 const floorShade=new T.ShaderMaterial({
    uniforms:{trace:{value:null}},transparent:true,depthWrite:false,
    vertexShader:shade.vertexShader,
    fragmentShader:`varying vec2 st;
      uniform sampler2D trace;
      void main(){
        float radius=length(2.*st-1.);
        float base=.71*exp(-4.1*radius*radius);
        float tight=.89*texture2D(trace,st).r;
        float density=(base+tight*(1.-base))*(1.-smoothstep(.962,1.,radius));
        gl_FragColor=vec4(.009,.007,.005,density);
      }`
 })
 const contact=new T.Mesh(new T.PlaneGeometry(1.408,1.408*.765),floorShade)
 contact.rotation.x=-Math.PI/2;contact.position.set(.051,.00072,.08)
 mount.add(contact)
 let modelId
 return (day,light,level,t,shadow,geometry,camera,palm,portrait,studyLight,reference,display,model,environment)=>{
    place(environment,camera)
    if(display&&model&&model.id!==modelId){
      const trace=floorShade.uniforms.trace
      trace.value?.dispose()
      trace.value=contactMap(model)
      modelId=model.id
    }
    mount.visible=display&&camera.position.y>-.1
    const angle=light*Math.PI/180
    sun.position.set(4.2*Math.sin(angle),4.38,4.2*Math.cos(angle))
    if(palm)sun.position.set(-2.5,-2.6,-4.2)
    scene.environmentIntensity=.32+.067*day
    sun.intensity=3.37+day*.24;rim.intensity=3.8-day*1.9;cool.intensity=.69+.35*day
    sun.color.setHex(portrait?0xfff5e9:0xffe2ba)
    // The Prins study was lit from nearly overhead. Concentrate the
    // shadow map around the face to resolve the lids and lip edges.
    if(portrait){
      sun.position.set(-.69,6.42,2.51)
      if(studyLight){sun.position.copy(studyLight).multiplyScalar(5);sun.position.y+=2.12}
      const front=reference==='Prins',bright=reference==='Side'||reference==='Detail'
      sun.intensity=front?4.39:bright?5.02:3.94
      rim.intensity=front?1.15:1.38
      cool.intensity=front?.29:bright?.93:.54
      scene.environmentIntensity=front?.24:bright?.46:.29
    }
    if(display){
      sun.color.setHex(0xffeed8)
      sun.intensity=3.64
      cool.intensity=1.04
      rim.intensity=4.21
      scene.environmentIntensity=.44
    }
    if(environment==='garni'||environment==='portico'){
      sun.color.setHex(0xffdfaf)
      sun.intensity=environment==='garni'?3.88:2.78
      cool.intensity=1.52;rim.intensity=3.06
      scene.environmentIntensity=.51
    }
    sun.target.position.y=portrait?2.12:1.3
    const span=portrait?.34:1.65
    if(sun.shadow.camera.top!==span){
      Object.assign(sun.shadow.camera,{left:-span,right:span,top:span,bottom:-span})
      sun.shadow.camera.updateProjectionMatrix()
      sun.shadow.normalBias=portrait?.00049:.0015
      sun.shadow.bias=portrait?-.000023:-.00012
      renderer.shadowMap.needsUpdate=true
    }
    room.visible=day>.003
    if(room.visible)for(const m of room.children){
      const p=m.position
      // Keep the viewing semicircle open on every orbit, including low angles.
      if(p.x*p.x+p.z*p.z>8)m.visible=(camera.position.x*p.x+camera.position.z*p.z<0)
      else if(m.material!==air)m.visible=camera.position.y>0
    }
    air.uniforms.day.value=day
    stone.color.set(0x977c62).multiplyScalar(.2+.8*day)
    renderer.toneMappingExposure=level*(1.03-.16*day)
    renderer.shadowMap.enabled=shadow
    sun.castShadow=shadow&&(portrait||geometry>=.999)
    motes.visible=!display
    motes.rotation.y=t*.013;motes.position.y=.07*Math.sin(t*.28)
 }
}
