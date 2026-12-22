// Stage site/ into dist/ for Cloudflare Workers static assets.
// Workers serve at most 25 MiB per asset, so larger files (the 48 MB web model)
// are split into parts; worker/index.js streams them back as one response.
// The site itself is unchanged: it still requests ./assets/anahit.glb.
import {createHash} from 'node:crypto'
import {cpSync,mkdirSync,readFileSync,rmSync,statSync,writeFileSync,readdirSync} from 'node:fs'
import {join,relative,sep} from 'node:path'

const SOURCE='site',OUT='dist',LIMIT=25*1024*1024,PART=24*1024*1024
const types={'.glb':'model/gltf-binary','.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8'}

rmSync(OUT,{recursive:true,force:true})
mkdirSync(OUT,{recursive:true})
const split={}
const walk=dir=>readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(join(dir,e.name)):[join(dir,e.name)])
for(const file of walk(SOURCE)){
  const rel=relative(SOURCE,file),target=join(OUT,rel),size=statSync(file).size
  mkdirSync(join(target,'..'),{recursive:true})
  if(size<=LIMIT){cpSync(file,target);continue}
  const data=readFileSync(file),parts=[]
  for(let offset=0,i=0;offset<data.length;offset+=PART,i++){
    const name=`${target}.part${i}`
    writeFileSync(name,data.subarray(offset,offset+PART))
    parts.push('/'+relative(OUT,name).split(sep).join('/'))
  }
  const path='/'+rel.split(sep).join('/'),ext=path.slice(path.lastIndexOf('.'))
  split[path]={size,parts,etag:createHash('sha256').update(data).digest('hex').slice(0,32),type:types[ext]||'application/octet-stream'}
  console.log(`split ${path} (${(size/1048576).toFixed(1)} MB) into ${parts.length} parts`)
}
// Read by the Worker at build time; kept out of the public assets by .assetsignore.
writeFileSync(join(OUT,'split.json'),JSON.stringify(split,null,1)+'\n')
writeFileSync(join(OUT,'.assetsignore'),'split.json\n')
const routes=Object.keys(split).sort(),configured=JSON.parse(readFileSync('wrangler.jsonc','utf8').replace(/^\s*\/\/.*$/gm,'')).assets.run_worker_first.sort()
if(JSON.stringify(routes)!==JSON.stringify(configured)){
  console.error(`wrangler.jsonc assets.run_worker_first must list exactly: ${JSON.stringify(routes)}`)
  process.exit(1)
}
console.log(`staged ${walk(OUT).length} files in ${OUT}/`)
