// Render only edges of the visible surface. The indexed triangles keep
// their shared vertices and the fragment shader antialiases the lines.
import {BufferAttribute} from 'three'

// The right arm is a Catmull-Clark surface. Each quad produces four
// children in cyclic corner order, each split along the 0–2 diagonal.
// Recover distance to the actual parent edges at three refinement levels.
function loops(geometry){
 const faces=geometry.index.array
 const values=new Uint8Array(geometry.attributes.position.count*3)
 const mid=([x,y],[u,v])=>[(x+u)*.5,(y+v)*.5]
 const template=[]
 function split(corners,level){
   if(!level){template.push(corners);return}
   const centre=mid(corners[0],corners[2])
   const edges=corners.map((p,i)=>mid(p,corners[(i+1)%4]))
   corners.forEach((p,i)=>split([p,edges[i],centre,edges[(i+3)%4]],level-1))
 }
 split([[0,0],[8,0],[8,8],[0,8]],3)
 for(let i=0;i<faces.length;i+=6){
   const quad=template[i/6%64]
   for(let k=0;k<4;k++){
     const [x,y]=quad[k],offset=3*faces[i+(k===3?5:k)]
     for(let j=0;j<3;j++){
       const period=8>>j
       values[offset+j]=Math.round(510*Math.min(x%period,period-x%period,y%period,period-y%period)/period)
     }
   }
 }
 return new BufferAttribute(values,3,true)
}

// Give adjacent vertices different basis vectors. At each triangle
// exactly three channels interpolate from zero to one, so the shader
// has the barycentric weights without duplicating every vertex.
function colours(geometry){
 const index=geometry.index.array,n=geometry.attributes.position.count
 const tags=new Uint8Array(n),start=new Uint32Array(n+1),faces=new Uint32Array(index.length)
 for(const v of index)start[v]++
 let count=0
 for(let i=0;i<=n;i++){count+=start[i];start[i]=count}
 for(let i=0;i<index.length;i++)faces[--start[index[i]]]=i-i%3
 for(let v=0;v<n;v++){
   let used=1
   for(let i=start[v];i<start[v+1];i++){
     const a=faces[i]
     used|=(1<<tags[index[a]])|(1<<tags[index[a+1]])|(1<<tags[index[a+2]])
   }
   tags[v]=31-Math.clz32(~used&-~used)
 }
 return new BufferAttribute(tags,1)
}

export function wire(mesh,on){
 const g=mesh.geometry,mat=mesh.material
 const type=mesh.name==='Right'?'QUAD_LOOPS':'TRI_EDGES'
 if(!g.hasAttribute('edgeCode'))g.setAttribute('edgeCode',type==='QUAD_LOOPS'?loops(g):colours(g))
 if(!!mat.defines[type]===on)return
 if(on){
   mat.defines[type]=1
 }else delete mat.defines[type]
 mat.needsUpdate=true
}

export const edgeVaryings=`
#ifdef QUAD_LOOPS
 varying vec3 loopDistance;
#elif defined(TRI_EDGES)
 varying vec4 faceA,faceB;
#endif
`
export const edgeInputs=edgeVaryings+`
#ifdef QUAD_LOOPS
 attribute vec3 edgeCode;
#elif defined(TRI_EDGES)
 attribute float edgeCode;
#endif
`
export const edgeVertex=`
#ifdef QUAD_LOOPS
 loopDistance=edgeCode;
#elif defined(TRI_EDGES)
 faceA=1.-step(.5,abs(vec4(1.,2.,3.,4.)-edgeCode));
 faceB=1.-step(.5,abs(vec4(5.,6.,7.,8.)-edgeCode));
#endif
`
export const edgeFragment=`
#if defined(QUAD_LOOPS) || defined(TRI_EDGES)
 vec3 base=outgoingLight*vec3(.071,.081,.087)+vec3(.006,.007,.007);
 // Match the contrast of the two hands as the projected triangles
 // shrink below a pixel. At inspection distance keep each edge distinct.
 float footprint=1000.*sqrt(length(cross(dFdx(P),dFdy(P)))*max(.06,abs(normal.z)));
 float distant=smoothstep(.68,2.85,footprint);
 vec3 gold=vec3(.9,.652,.333)*(.37+.64*ao)*(.55+.45*abs(normal.z));
 #ifdef QUAD_LOOPS
   vec3 dd=max(vec3(.0001),fwidth(loopDistance));
   vec3 grid=(1.-smoothstep(vec3(.025),vec3(.98),loopDistance/dd));
   grid*=1.-smoothstep(vec3(.2,.103,.078),vec3(1.3,.44,.27),dd);
   float loopAlpha=max(grid.x,max(.84*grid.y,.64*grid.z));
   outgoingLight=mix(base*1.16,gold,mix(loopAlpha,.21*loopAlpha+.023,distant));
 #else
   vec4 wa=max(vec4(.00001),fwidth(faceA)),wb=max(vec4(.00001),fwidth(faceB));
   vec4 interior=smoothstep(vec4(.015),vec4(.91),faceA/wa)+smoothstep(vec4(.015),vec4(.91),faceB/wb);
   float line=clamp(3.-dot(interior,vec4(1.)),0.,1.);
   float density=dot(wa+wb,vec4(.5));
   line=mix(line,.081,smoothstep(.24,1.18,density));
   line=mix(line,.21*line+.072,distant);
   outgoingLight=mix(base,gold,line*(part==12.||part==13.?mix(.095,.62,distant):.71));
 #endif
#endif
`
