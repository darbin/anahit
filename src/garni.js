import * as T from 'three'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'

// Height of the pavement under the plinth, in metres.
export const GROUND=-.1155

// Interpretive display environments. The panorama is a generated view of the
// terrace, while the portico is modelled in metres with the sculpture at zero.
export function garni(scene,atlas,asset){
 const uniforms={plate:{value:null},around:{value:null},atlas:{value:atlas},inside:{value:0},ready:{value:0},narrow:{value:0}}
 const sky=new T.Mesh(new T.SphereGeometry(38,48,26),new T.ShaderMaterial({
  depthWrite:false,side:T.BackSide,uniforms,
  vertexShader:`
   varying vec3 ray;
   void main(){
     ray=position;
     gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+position,1.);
   }`,
  fragmentShader:`
   varying vec3 ray;
   uniform sampler2D plate,around,atlas;
   uniform float inside,ready,narrow;
   const float GROUND=${GROUND.toFixed(4)},EDGE=11.,TURN=6.2831853;
   // Texture units per radian around the terrace and per metre of height.
   const float ACROSS=.457,RISE=.0759,FOOT=.363;
   // The plate spans the front of the terrace. A second picture, built from the
   // same mountains by tools/garni-around.py, closes the circle behind the visitor.
   const float START=.89,WIDTH=TURN*ACROSS-START;
   vec3 panorama(float a,float y){
     float x=a*ACROSS+mix(.389,.514,narrow);
     if(x<0.)x+=TURN*ACROSS;
     y=clamp(y,.018,.989);
     if(x<START)return textureLod(plate,vec2(x,y),0.).rgb;
     return textureLod(around,vec2((x-START)/WIDTH,1.-(1.-y)*887./640.),0.).rgb;
   }
   float random(vec2 p){return fract(sin(dot(p,vec2(41.7,289.3)))*4375.85);}
   vec3 paving(vec2 p){
     p=mat2(.96,.28,-.28,.96)*p;
     float row=floor(p.y/.71),wide=.86+.5*random(vec2(row,3.));
     float along=p.x/wide+random(vec2(row,7.));
     vec2 cell=vec2(floor(along),row),q=vec2(fract(along)*wide,fract(p.y/.71)*.71);
     float gap=min(min(q.x,wide-q.x),min(q.y,.71-q.y)),soft=max(length(fwidth(p)),.004);
     float joint=(1.-smoothstep(.005,.008+soft,gap))*min(1.,.016/soft);
     vec3 grit=texture2D(atlas,p*.31).rgb,fine=texture2D(atlas,p*1.37).rgb;
     float tone=.74+.3*random(cell)+.42*(grit.r-.5)+.34*(fine.g-.5);
     return vec3(.35,.277,.247)*tone*(1.-.55*joint);
   }
   void main(){
     vec3 d=normalize(ray),cloud;
     if(inside>.5){
       float a=atan(d.x,-d.z)+.205,y=.591+1.346*d.y;
       cloud=texture2D(plate,vec2(.231+.19*sin(a*2.+.7),clamp(y,.018,.989))).rgb;
       cloud=mix(cloud,vec3(.142,.36,.69),smoothstep(.86,1.22,y));
       cloud=mix(cloud,vec3(.204,.155,.123),1.-smoothstep(-.07,.13,y));
     }else{
       // A stone terrace lies under the sculpture. The view stands at its edge,
       // so both turn together and meet along the same line from any angle.
       vec2 eye=cameraPosition.xz;
       float down=d.y<0.?(GROUND-cameraPosition.y)/d.y:1e5;
       vec2 stone=eye+d.xz*down;
       float across=dot(d.xz,d.xz),b=dot(eye,d.xz);
       float far=(-b+sqrt(max(0.,b*b-across*(dot(eye,eye)-EDGE*EDGE))))/max(across,1e-5);
       bool floor_=down>0.&&down<far;
       vec2 at=floor_?stone:eye+d.xz*far;
       float a=atan(at.x,-at.y)+.205;
       a=atan(sin(a),cos(a));
       float height=cameraPosition.y+d.y*far-GROUND;
       float y=FOOT+(floor_?-.012*(EDGE-length(stone)):RISE*height);
       cloud=panorama(a,y);
       cloud=mix(cloud,vec3(.142,.36,.69),smoothstep(.86,1.22,y));
       vec3 slabs=paving(at);
       if(floor_)cloud=mix(slabs,cloud,smoothstep(EDGE*.45,EDGE*.97,length(stone)));
     }
     vec3 light=mix(vec3(.105,.098,.086),cloud,ready);
     gl_FragColor=vec4(light*.792,1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
   }`
 }))
 sky.frustumCulled=false;sky.renderOrder=-10;sky.visible=false;scene.add(sky)
 const penumbra=new T.Mesh(new T.PlaneGeometry(3.9,2.55),new T.ShaderMaterial({
  transparent:true,depthWrite:false,
  vertexShader:'varying vec2 t;void main(){t=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 t;void main(){
    vec2 s=t-.5;
    float contact=1.-smoothstep(.15,.258,length(s*vec2(1.,.89)));
    float penDistance=length((s-vec2(.115,.061))*vec2(.74,1.23));
    gl_FragColor=vec4(.033,.023,.018,.65*contact+.41*exp(-penDistance*penDistance*23.));
  }`
 }))
 penumbra.rotation.x=-Math.PI/2;penumbra.position.set(.051,GROUND,.08);penumbra.visible=false;scene.add(penumbra)
 let portico,pending
 async function picture(file,type){
   const url=URL.createObjectURL(new Blob([await asset(file)],{type}))
   try{
     const map=await new T.TextureLoader().loadAsync(url)
     map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
     return map
   }finally{URL.revokeObjectURL(url)}
 }
 async function load(){
   [uniforms.plate.value,uniforms.around.value]=await Promise.all([picture('Garni.png','image/png'),picture('Garni-around.jpg','image/jpeg')])
   uniforms.ready.value=1
   document.body.dataset.terrace='ready'
 }
 return (where,camera)=>{
    const inside=where==='portico',active=inside||where==='garni'
    sky.visible=active
    penumbra.visible=active&&camera.position.y>0
    if(portico)portico.visible=inside
    if(!active)return
    if(!pending)pending=load()
    uniforms.inside.value=inside?1:0
    uniforms.narrow.value=camera.aspect<.92?1:0
    if(!inside)return
    if(!portico){portico=buildPortico(atlas);scene.add(portico)}
    const side=camera.position.z<0
    for(const child of portico.children){
      if(child.name==='cella')child.visible=!side
      if(child.name==='floor')child.visible=camera.position.y>-.1
      if(child.name==='column'){
        const p=child.position
        child.visible=p.x*camera.position.x+p.z*camera.position.z<.68*(p.x*p.x+p.z*p.z)
      }
    }
 }
}

function buildPortico(atlas){
 const room=new T.Group()
 const stone=new T.MeshStandardMaterial({color:0x817968,roughness:.89})
 stone.onBeforeCompile=s=>{
   s.uniforms.grit={value:atlas}
   s.vertexShader='varying vec3 rock;varying vec3 face;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nrock=(modelMatrix*vec4(position,1.)).xyz;face=mat3(modelMatrix)*normal;')
   s.fragmentShader='varying vec3 rock;varying vec3 face;uniform sampler2D grit;\n'+s.fragmentShader.replace('#include <color_fragment>',`
    vec3 w=abs(normalize(face));vec2 st=w.y>.58?rock.xz:(w.z>w.x?rock.xy:rock.zy);
    vec3 fine=texture2D(grit,st*.723).rgb;
    float mottling=.68*texture2D(grit,st*.134).r+.32*texture2D(grit,st*.343).g;
    float block=fract(sin(dot(floor(rock*vec3(.84,1.81,.67)),vec3(34.23,65.1,2.37)))*4478.12);
    float indirect=.41+.59*smoothstep(-3.25,1.48,rock.z);
    if(rock.y<-.1){
      // Ambient shadow of the drums, doorway and plinth on the pavement.
      vec2 grid=mod(rock.xz-vec2(0.,1.462)+vec2(0.,1.0585),2.117)-1.0585;
      float pc=length(grid);
      if(rock.z>.33 || abs(rock.x)>4.24)indirect*=.52+.48*smoothstep(.52,1.28,pc);
      indirect*=.37+.63*smoothstep(.3,1.78,length(rock.xz));
    }
    vec3 basalt=mix(vec3(.056,.054,.051),vec3(.173,.162,.154),mottling);
    diffuseColor.rgb=basalt*(.66+.27*fine.r+.19*fine.g)*(.91+.13*block);
    diffuseColor.rgb*=indirect*(.42+.58*smoothstep(-.085,.53,rock.y));
   `)
 }
 const metal=new T.MeshStandardMaterial({color:0x896039,metalness:.79,roughness:.6})
 const dark=new T.MeshStandardMaterial({color:0x100c09,roughness:.88})
 const wood=new T.MeshStandardMaterial({color:0x241a14,roughness:.78,metalness:.19})
 // Assemble in local coordinates so the columns share one geometry.
 const parts=[]
 const add=(g,x,y,z,spin=0)=>{g.rotateX(spin);g.translate(x,y,z);parts.push(g.index?g.toNonIndexed():g)}
 const box=(w,h,d,x,y,z)=>add(new T.BoxGeometry(w,h,d),x,y,z)
 const drum=(a,b,h,y)=>add(new T.CylinderGeometry(a,b,h,56),0,y,0)
 function mesh(name,material=stone){
    const obj=new T.Mesh(mergeGeometries(parts.splice(0)),material)
    obj.name=name;obj.receiveShadow=true;return obj
 }
 for(let i=-6;i<=6;i++)for(let j=-4;j<=5;j++)box(1.177,.239,1.47,i*1.187+.47*(j%2),-.236,j*1.482)
 room.add(mesh('floor'))
 box(1.153,.204,1.153,0,-.017,0)
 drum(.349,.423,5.957,3.021)
 for(const [r,h,y] of [[.553,.071,.103],[.51,.094,.179],[.442,.111,.277],[.479,.066,.353],[.439,.058,.415]])drum(r,r,h,y)
 for(const [r,y] of [[.48,.17],[.417,.31],[.406,5.95],[.474,6.08]])
    add(new T.TorusGeometry(r,.046,10,54),0,y,0,Math.PI/2)
 for(let j=0;j<6;j++)drum(.44-.012*(j+1),.44-.012*j,.904,.892+.913*j)
 drum(.459,.367,.161,5.99)
 drum(.513,.466,.119,6.127)
 box(1.211,.133,.976,0,6.246,0)
 box(1.344,.129,1.118,0,6.391,0)
 for(const sign of [-1,1]){
    add(new T.CylinderGeometry(.228,.228,.953,40),.47*sign,6.134,0,Math.PI/2)
    for(const z of [-.48,.48]){
      const path=Array.from({length:72},(_,i)=>{
        const a=i*.181,r=.203-.00254*i
        return new T.Vector3(sign*(.47+r*Math.cos(a)),6.134+r*Math.sin(a),z)
      })
      add(new T.TubeGeometry(new T.CatmullRomCurve3(path),72,.021,6,false),0,0,0)
    }
 }
 const column=mesh('column')
 for(let i=0;i<6;i++)for(let j=0;j<8;j++){
   if(i>0&&i<5&&j>0&&j<7)continue
   const copy=column.clone()
   copy.position.set((i-2.5)*2.117,0,1.462-j*2.117)
   room.add(copy)
 }
 // Dark stone cella, recessed doorway, stepped jambs and coffered lintel.
 for(const sign of [-1,1]){
   box(2.723,6.49,.468,2.59*sign,3.115,-3.143)
   for(let j=0;j<12;j++){
      box(2.754,.529,.76,2.59*sign,.15+.54*j,-3.065)
      if(j<8)box(.281,.53,.43,1.285*sign,.151+.54*j,-2.483)
   }
   for(const x of [1.036,1.169,1.427])box(.069,4.353,.112,x*sign,2.05,-2.225)
 }
 for(let i=0;i<4;i++)box(2.412,.53,.761,0,4.47+i*.54,-3.066)
 box(3.4,.216,1.,0,4.29,-2.591)
 box(3.661,.12,1.11,0,4.466,-2.565)
 room.add(mesh('cella'))
 box(2.445,4.57,.251,0,2.09,-3.461)
 room.add(mesh('cella',dark))
 for(const s of [-1,1]){
   for(let i=0;i<3;i++){
     const y=.589+i*1.377
     for(let j=0;j<6;j++)box(.151,1.218,.079,(.203+.157*j)*s,y,-3.31)
     for(const h of [y-.582,y+.582])box(.958,.052,.062,.597*s,h,-3.252)
     for(const x of [.157,1.047])box(.047,1.132,.055,s*x,y,-3.249)
   }
   for(const x of [.069,1.147])box(.12,4.273,.155,x*s,2.021,-3.282)
   for(let j=0;j<=3;j++)box(1.093,.148,.129,.591*s,-.101+j*1.376,-3.284)
 }
 room.add(mesh('cella',wood))
 for(const s of [-1,1]){
   for(let j=0;j<10;j++)for(const x of [1.147,.069])add(new T.SphereGeometry(.027,10,8),s*x,.102+.425*j,-3.202)
   add(new T.TorusGeometry(.097,.017,8,34),.302*s,1.562,-3.188)
   add(new T.SphereGeometry(.046,12,10),.302*s,1.657,-3.204)
 }
 room.add(mesh('cella',metal))
 box(12.06,.334,16.174,0,6.611,-5.955)
 for(let i=-23;i<=23;i++)box(.142,.191,.258,i*.253,6.852,2.172)
 box(12.411,.181,16.615,0,7.037,-5.955)
 room.add(mesh('lintel'))
 return room
}
