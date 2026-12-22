import {edgeInputs,edgeVertex,edgeVaryings,edgeFragment} from './wire.js'
import * as T from 'three'

// Material categories match named glTF primitives. Age = 1 means the find condition.
// Inlays, interior recesses and evidence colours intentionally have distinct optics.
const ids = ['Head','Hair','Ear','Lip','Void','Return','Inlay','InlayIris','InlayCore','Neck','Hand','Grip','Chiton','Mantle','Right','Fall','Feet']
export const uniforms = Object.fromEntries(Object.entries({age:1,build:0,diagram:0,atlas:null,handLight:1,insets:0}).map(([k,value])=>[k,{value}]))
// Fitted wrist centre in metres after the arm is posed in drapery.py.
export const leftWrist = [.363,1.255,.209]
const defs = `
varying vec3 P;
varying vec3 N;
varying vec4 patina;varying vec4 glass;
uniform float age,build,diagram,part,handLight,insets;
uniform sampler2D atlas;
vec3 grain(vec3 p){
 vec3 w=pow(abs(N),vec3(4.0));
 w/=max(.001,w.x+w.y+w.z);
 return w.x*texture2D(atlas,p.yz).rgb+w.y*texture2D(atlas,p.zx).rgb+w.z*texture2D(atlas,p.xy).rgb;
}
`
const surface = `
vec3 noiseA=grain(P*1.82);
vec3 noiseB=grain(P*6.2+vec3(.61,.37,.18));
float grainField=(noiseA.r*.42+noiseA.g*.18+noiseB.r*.31+noiseB.b*.09);
float breakNoise=(noiseA.g-.5)*.012+(noiseB.g-.5)*.005+.004*sin(P.x*127.)*sin(P.y*155.);
bool headpiece=part<5. || (part==5. && P.y>2.18 && P.z>-.104);
bool eye=part>=6. && part<=8.;
// Approximate the open palm-side wall in museum views 3 and 5.
// Use wrist coordinates so the cut stays fixed when the camera moves.
vec3 wrist=P-vec3(${leftWrist.join(',')});
float along=dot(wrist.yz,vec2(.59,-.79));
float depth=dot(wrist.yz,vec2(.8,.6));
float edge=-.0087+.19*wrist.x-.018*smoothstep(.02,.04,-wrist.x);
bool missingWall=wrist.y>-.0635-.24*wrist.x+breakNoise*.46 && depth<edge+breakNoise*.59;
bool wristPiece=part==10. && along<.0746-.13*wrist.x+breakNoise*.56;
bool hand=part==11. || (wristPiece && !missingWall);
bool bronzeBack=P.z<-.096+breakNoise+abs(P.x)*.14-.016*smoothstep(2.10,2.23,P.y);
// Match the asymmetric break in coiffure.fragment. Keep the cut and
// the small rectangular opening local to the surviving-fragment view.
float angle=atan(P.x-.02,P.z-.01);
float baseEdge=1.9403+.098*smoothstep(.59,1.28,-angle)+.0205*smoothstep(1.29,2.43,-angle)
  +.0597*smoothstep(.32,1.66,angle)+.0514*smoothstep(1.63,1.88,angle)+.0102*smoothstep(2.25,3.11,angle)
  +.0016*sin(19.*angle)+.00099*sin(35.*angle)+breakNoise*.39;
vec2 hole=P.xy-vec2(.0235,1.9795);
bool repair=abs(hole.x+.14*hole.y)<.0136+breakNoise*.18 && abs(hole.y-.144*hole.x)<.0058+breakNoise*.13 && P.z>.06;
bool neck=part==9. && P.y>baseEdge && !repair;
bool known=((headpiece||neck)&& !bronzeBack && P.y<2.312-.012*smoothstep(.025,.09,P.x)-.006*sin(24.*P.z)+breakNoise*.36) || hand;
float wave=(2.37-P.y)/2.42+.032*sin(P.x*13.+P.y*19.+P.z*11.)+.091*(grainField-.5);
float sweep=build*1.23-.078-wave;
if(build<.9999 && !known && (sweep<0. || build<.002))discard;
if(eye && (insets==0. || age>.82)) discard;
float ao=vColor.r;
float stain=grainField+.16*(1.-ao);
float tarnish=smoothstep(.38,.77,stain+age*.78-.38);
float oxide=smoothstep(.42,.69,stain+age*.84-.66);
float bloom=smoothstep(.52,.84,noiseA.r*.75+noiseB.g*.25);
vec3 bronze=mix(vec3(.372,.184,.081),vec3(.494,.26,.12),noiseA.r);
// A narrow copper-rich zone crosses the mesh join continuously.
// Coordinates are measured on the casting in the frontal fitting frame.
float copper=0.;
if((part==0.||part==3.)&&P.z>.109&&abs(P.y-2.076)<.026){
 vec2 xy=vec2(dot(P,vec3(1438.042,45.298,170.644))-101.934,
              dot(P,vec3(47.427,-1447.983,-15.303))+3007.42);
 float u=xy.x/40.43;
 float v=xy.y-1.78*u-2.*u*u+2.86*exp(-pow(abs(abs(u)-.42)*3.84,2.));
 float band=length(vec2(u,(v+.23)/17.5));
 copper=1.-smoothstep(.61,1.097,band);
 bronze*=mix(vec3(1.),vec3(1.,.84,.867),copper);
}
vec3 brown=mix(vec3(.083,.039,.023),vec3(.29,.145,.062),noiseA.g);
vec3 green=mix(vec3(.062,.059,.04),vec3(.186,.163,.106),noiseB.r);
green=mix(green,vec3(.126,.199,.164),.09+bloom*.5);
vec3 tint=mix(mix(bronze,brown,tarnish),green,oxide);
// Relative reflectance estimated at visible vertices of the photographed face.
float painted=patina.a*smoothstep(.52,1.,age);
vec3 alloyBase=vec3(.145,.137,.107)*(.89+.24*noiseA.g);
vec3 reflectance=alloyBase*pow(max(patina.rgb*2.,vec3(.1)),vec3(1.72));
tint=mix(tint,reflectance,painted*.88);
if(part==1. || part==5.) tint*=mix(1.,.74,age);
float rough=.44+.085*(noiseA.g-.45)+.109*tarnish+.216*oxide;
float metal=.88-.18*tarnish-.42*oxide;
// Worn ridges of the casting retain a tighter highlight than the corroded recesses.
float worn=painted*smoothstep(.49,.88,ao)*(.55+.45*noiseB.g);
rough-=.23*worn;
metal+=.11*worn;
rough+=.094*copper*(1.-age);
metal-=.065*copper;
if(eye){
 // Convex glass with a warm stone white, a dark limbal ring and a
 // streaked amber iris. The two discs are occluded by the bronze rims.
 vec2 uv=(glass.xy-vec2(.116-.094*glass.z,.015+.061*glass.z))/1.219;
 float radius=length(uv);
 float theta=atan(uv.y,uv.x);
 float stria=sin(theta*57.+4.*radius+sin(theta*19.))*.34+
             sin(theta*103.-radius*6.)*.16+sin(theta*28.+radius*5.)*.26;
 float fiber=smoothstep(.355,.68,radius)*(1.-smoothstep(.74,1.,radius));
 float umber=clamp(.37+.21*uv.y+.32*stria*fiber+.11*noiseB.r,0.,1.);
 vec3 iris=mix(vec3(.047,.018,.009),vec3(.246,.112,.033),umber);
 iris+=vec3(.063,.036,.016)*exp(-pow(abs(radius-.51)*8.,2.));
 iris=mix(iris,vec3(.019,.012,.009),smoothstep(.795,.985,radius));
 vec3 sclera=mix(vec3(.215,.166,.097),vec3(.408,.325,.214),.52+.22*noiseB.b);
 float penumbra=.28+.72*smoothstep(-.54,.363,uv.y);
 tint=mix(vec3(.0036,.0022,.0019),iris,smoothstep(.377,.42,radius));
 tint=mix(tint,sclera,smoothstep(.951,1.022,radius))*penumbra;
 tint*=1.-smoothstep(1.28,2.52,radius)*.51;
 rough=.386+.035*smoothstep(.912,1.04,radius);
 metal=.04;
 ao=.54+.46*ao;

}
if(diagram==1.){
 tint=known?vec3(.09,.38,.32):((part==5.||eye||part==9.||wristPiece)?vec3(.7,.39,.13):vec3(.175,.162,.155));
 metal=.27;rough=.53;
}
if(diagram>=2.){tint=vec3(.49,.431,.353);metal=0.;rough=.8;}
if(part==4.){tint=vec3(.0004);rough=1.;metal=.0;}
diffuseColor.rgb=tint*(.82+.27*noiseA.g+.10*noiseB.b)*ao;
if(diagram>=1.)diffuseColor.rgb=tint*ao;
if(wristPiece && !gl_FrontFacing && build<1.)diffuseColor.rgb*=mix(.24,1.,build);
if(!known&&build<.99) totalEmissiveRadiance+=vec3(.34,.156,.048)*exp(-sweep*148.);
`
const normals=`
// Screen-space gradient of a triplanar height field on the actual surface.
vec3 qx=dFdx(-vViewPosition),qy=dFdy(-vViewPosition);
vec3 ta=cross(qy,normal),tb=cross(normal,qx);
float det=dot(qx,ta);
float h=(noiseA.b*.44+noiseB.g*.31+noiseA.g*.24)*(.000104+.00023*oxide);
vec3 grad=sign(det)*(dFdx(h)*ta+dFdy(h)*tb);
if(diagram==0. && !eye) normal=normalize(max(abs(det),1.e-13)*normal-grad);
`
export function bronze(mesh) {
 const id=ids.indexOf(mesh.name)
 if(id<0)throw Error('Unknown mesh '+mesh.name)
 const mat=mesh.material
 mat.vertexColors=true
 mat.side=T.DoubleSide
 const hasGlass=mesh.geometry.hasAttribute('_glass')
 mat.customProgramCacheKey=()=>hasGlass?'inlay':mesh.geometry.hasAttribute('_patina')?'bronze-face':'bronze'
 mat.onBeforeCompile=s=>{
   Object.assign(s.uniforms,uniforms,{part:{value:id}})
   const hasColour=mesh.geometry.hasAttribute('_patina')
   const declarations=(hasGlass?'attribute vec4 _glass;':'')+(hasColour?'attribute vec4 _patina;':'')+'varying vec4 patina;varying vec4 glass;varying vec3 P;varying vec3 N;\n'
   s.vertexShader=edgeInputs+declarations+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+edgeVertex+'P=position;N=normal;glass='+(hasGlass?'_glass':'vec4(0.)')+';patina='+(hasColour?'_patina':'vec4(0.)')+';')
   s.fragmentShader=edgeVaryings+defs+s.fragmentShader.replace('#include <color_fragment>',surface)
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=rough;')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=metal;')
     .replace('#include <normal_fragment_maps>',normals)
     .replace('#include <opaque_fragment>',`outgoingLight*=mix(.43,1.,ao);
       if (hand)outgoingLight*=handLight;
       // A little reflected copper light reaches the shallow mouth recess.
       // Keep the deeper nostrils and eye sockets dark.
       if(part==4. && P.y<2.088 && diagram==0.){
         float spill=smoothstep(.119,.143,P.z)*(.94+.12*noiseA.g);
         outgoingLight+=vec3(.018,.008,.0035)*spill*(1.-.72*age);
       }
       if(eye && diagram==0.){
         // Softbox reflection moves across the polished insert with the camera.
         outgoingLight*=.672;
         vec3 ray=reflect(-normalize(vViewPosition),normal);
         float glint=pow(max(dot(ray,normalize(vec3(-.38,.55,.88))),0.),234.);
         outgoingLight+=vec3(.21,.193,.161)*glint;
       }
       ${edgeFragment}
       #include <opaque_fragment>`)
 }
 mesh.receiveShadow=true
 mesh.castShadow=!mesh.name.startsWith("Inlay")
}
