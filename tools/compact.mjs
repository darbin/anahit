// Write the compact models that the viewer loads: lite-view.glb and anahit-view.glb.
// They hold the same triangles, colours and finish as lite.glb and anahit.glb,
// stored with EXT_meshopt_compression. The originals stay for download, because
// some 3D programs cannot open the compressed form.
// Each file is read back through the viewer's own loader and compared here.
import {MeshoptEncoder as E} from 'meshoptimizer/encoder'
import {readFileSync as read,writeFileSync as write} from 'node:fs'
import {createHash} from 'node:crypto'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js'
await E.ready
// Positions are rounded to 2^-18 m, under 0.004 mm. A coarser grid shows as
// streaks in the wireframe view.
const GRID=18,NORMAL=14
async function compact(src,dst){
const raw=read(src),jl=raw.readUInt32LE(12),js=JSON.parse(raw.subarray(20,20+jl)),bin=raw.subarray(28+jl)
const width={SCALAR:1,VEC3:3,VEC4:4},T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}
const get=i=>{const a=js.accessors[i],v=js.bufferViews[a.bufferView],C=T[a.componentType];return new C(new Uint8Array(bin.subarray(v.byteOffset,v.byteOffset+v.byteLength)).buffer)}
const chunks=[],views=[],accessors=[];let size=0,full=0;const kept=[]
function add(bytes,count,stride,mode,filter,acc){
 const enc=E.encodeGltfBuffer(bytes,count,stride,mode,0)
 const ext={buffer:0,byteOffset:size,byteLength:enc.length,byteStride:stride,count,mode};if(filter)ext.filter=filter
 const v={buffer:1,byteOffset:full,byteLength:count*stride,extensions:{EXT_meshopt_compression:ext}}
 if(mode==='ATTRIBUTES'&&stride!==undefined&&acc.type!=='SCALAR')v.byteStride=stride
 views.push(v);full+=count*stride+3&~3
 chunks.push(Buffer.from(enc),Buffer.alloc(-enc.length&3));size+=enc.length+3&~3
 accessors.push({...acc,bufferView:views.length-1});return accessors.length-1
}
const bytes=a=>new Uint8Array(a.buffer,a.byteOffset,a.byteLength)
for(const m of js.meshes){
 const p=m.primitives[0],ia=js.accessors[p.indices],n=js.accessors[p.attributes.POSITION].count
 let idx=Uint32Array.from(get(p.indices)),remap
 const ordered=m.name==='Right' // wire.js reads its quads from the triangle order
 if(ordered){remap=new Uint32Array(n).fill(~0);let k=0;for(const v of idx)if(remap[v]===0xffffffff)remap[v]=k++;for(let v=0;v<n;v++)if(remap[v]===0xffffffff)remap[v]=k++;idx=idx.map(v=>remap[v])}
 else{const [r,used]=E.reorderMesh(idx,true,true);let k=used;remap=new Uint32Array(n).fill(~0);remap.set(r);for(let v=0;v<n;v++)if(remap[v]===0xffffffff)remap[v]=k++}
 const at={}
 for(const [name,i] of Object.entries(p.attributes)){
  const a=js.accessors[i],w=width[a.type],s=get(i),o=new s.constructor(s.length)
  for(let v=0;v<n;v++)for(let c=0;c<w;c++)o[remap[v]*w+c]=s[v*w+c]
  const {min,max,bufferView,...acc}=a
  if(name==='POSITION'){
   const q=new Int32Array(o.length),lo=[1/0,1/0,1/0],hi=[-1/0,-1/0,-1/0]
   o.forEach((x,k)=>{const r=Math.round(x*2**GRID);q[k]=(-GRID<<24)|(r&0xffffff);const f=r/2**GRID;lo[k%3]=Math.min(lo[k%3],f);hi[k%3]=Math.max(hi[k%3],f)})
   at[name]=add(bytes(q),n,12,'ATTRIBUTES','EXPONENTIAL',{...acc,min:lo,max:hi})
  }else if(name==='NORMAL'){
   const v4=new Float32Array(n*4);for(let v=0;v<n;v++){const l=Math.hypot(o[v*3],o[v*3+1],o[v*3+2]);for(let c=0;c<3;c++)v4[v*4+c]=o[v*3+c]/l}
   at[name]=add(E.encodeFilterOct(v4,n,8,NORMAL),n,8,'ATTRIBUTES','OCTAHEDRAL',{count:n,componentType:5122,normalized:true,type:'VEC3'})
  }else at[name]=add(bytes(o),n,w*o.BYTES_PER_ELEMENT,'ATTRIBUTES',null,acc)
 }
 const I=T[ia.componentType].from(idx),{bufferView,...acc}=ia
 kept.push({name:m.name,p,remap,ordered})
 m.primitives=[{...p,attributes:at,indices:add(bytes(I),I.length,I.BYTES_PER_ELEMENT,ordered?'INDICES':'TRIANGLES',null,acc)}]
}
const out={...js,asset:{...js.asset,extras:{...js.asset.extras,source:createHash('sha256').update(raw).digest('hex')}},extensionsUsed:['EXT_meshopt_compression','KHR_mesh_quantization'],extensionsRequired:['EXT_meshopt_compression','KHR_mesh_quantization'],bufferViews:views,accessors,buffers:[{byteLength:size},{byteLength:full,extensions:{EXT_meshopt_compression:{fallback:true}}}]}
let h=Buffer.from(JSON.stringify(out));h=Buffer.concat([h,Buffer.alloc(-h.length&3,32)])
const head=Buffer.alloc(20);head.write('glTF');[2,28+h.length+size,h.length].forEach((x,i)=>head.writeUInt32LE(x,4+4*i));head.write('JSON',16)
const bh=Buffer.alloc(8);bh.writeUInt32LE(size,0);bh.write('BIN\0',4)
write(dst,Buffer.concat([head,h,bh,...chunks]))
// Compare with the original through the viewer's own loader.
const f=read(dst),g=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.length),'')
const meshes={};g.scenes.forEach(s=>s.traverse(o=>{if(o.isMesh)meshes[o.name]=o.geometry}))
let mm=0,deg=0,exact=true,tris=true
const canon=(I,map)=>{const a=[];for(let i=0;i<I.length;i+=3){let t=[I[i],I[i+1],I[i+2]].map(map);const k=t.indexOf(Math.min(...t));a.push(t[k]+'_'+t[(k+1)%3]+'_'+t[(k+2)%3])}return a}
js.accessors=JSON.parse(raw.subarray(20,20+jl)).accessors;js.bufferViews=JSON.parse(raw.subarray(20,20+jl)).bufferViews
for(const {name,p,remap,ordered} of kept){
 const geo=meshes[name];if(!geo)throw Error('missing '+name)
 for(const [k,i] of Object.entries(p.attributes)){
  const s=get(i),w=width[js.accessors[i].type],A=geo.attributes[{POSITION:'position',NORMAL:'normal',COLOR_0:'color'}[k]||k.toLowerCase()]
  for(let v=0;v<A.count;v++){const r=remap[v]
   if(k==='POSITION')mm=Math.max(mm,1000*Math.hypot(A.getX(r)-s[v*3],A.getY(r)-s[v*3+1],A.getZ(r)-s[v*3+2]))
   else if(k==='NORMAL'){const x=[A.getX(r),A.getY(r),A.getZ(r)],y=[s[v*3],s[v*3+1],s[v*3+2]],c=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];deg=Math.max(deg,Math.atan2(Math.hypot(...c),x[0]*y[0]+x[1]*y[1]+x[2]*y[2])*57.29578)}
   else for(let c=0;c<w;c++){const raws=A.isInterleavedBufferAttribute?A.data.array[r*A.data.stride+A.offset+c]:A.array[r*w+c];if(raws!==s[v*w+c])exact=false}
  }}
 let a=canon(get(p.indices),v=>remap[v]),b=canon(geo.index.array,v=>v)
 if(!ordered){a.sort();b.sort()}
 if(a.length!==b.length||a.some((t,i)=>t!==b[i]))tris=false
}
if(!(mm<.004&&deg<.02&&exact&&tris))throw Error(dst+' differs from '+src+': '+JSON.stringify({mm,deg,exact,tris}))
console.log(dst,(raw.length/1e6).toFixed(1)+' MB to '+(f.length/1e6).toFixed(1)+' MB, position error',mm.toFixed(4)+' mm, normal error',deg.toFixed(3)+'°')
}
for(const name of ['lite','anahit'])await compact('site/assets/'+name+'.glb','site/assets/'+name+'-view.glb')
