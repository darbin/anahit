import {leftWrist} from './bronze.js'
import {photos} from './references.js'
import * as T from 'three'
const data=__FIT__
const frames={
 Prins:{box:[0,0,473,600],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5,7,6,4],[8,9,10,11,12],[13,14,15],[27,25,29,26,28],[20,18,17,19,21]]},
 MuseumFront:{box:[827,311,454,485],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5,7,6,4],[8,9,10],[11,12,13],[21,19,23,20,22]]},
 MuseumOblique:{box:[797,216,525,640],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5,7,6,4],[8,9,10],[11,12,13],[14,15,20]]},
 MuseumReverse:{box:[708,215,570,636],center:[.014,2.007,.02],lines:[[10,0,1,3,4,5,6,7],[2,8,9]]},
 MuseumProfile:{box:[847,233,533,610],center:[.014,2.007,.02],lines:[[10,0,1,3,4,5,6,7],[2,8,9]]},
 MuseumAbove:{box:[771,214,570,660],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5,7,6,4],[8,9,10],[11,12,13],[18,20,19]]},
 Low:{box:[0,0,640,916],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5,7,6,4],[8,9,10,11,12],[13,14,15],[20,22,21]]},
 Turn:{box:[0,0,640,956],center:[.014,2.007,.02],lines:[[0,1,2],[3,4,6,5,3],[7,8,9,10,11],[12,13],[18,20,19]]},
 Detail:{box:[0,0,960,640],center:[.014,2.007,.02],lines:[[0,1,2],[3,4,6,5,3],[7,8,9,10,11],[12,13]]},
 Side:{box:[0,0,640,785],center:[.014,2.007,.02],lines:[[0,1,3,2,0],[4,5],[6,7],[11,10,6,4,8,9]]},
 MuseumHand:{box:[796,140,530,740],center:leftWrist,lines:[[0,2,3,8,4,5,6,7,11,1],[8,9,10],[9,5],[10,6]]}
}
// The fit is orthographic. Use exactly those axes in the live comparison
// so that the front photograph and its projection share the same crop.
export function registeredCamera(key,w,h,portrait){
 const [az,el,roll,scale,dx,dy]=data[key].camera
 const {box:[x,y,width,height],center}=frames[key]
 const H=Math.min(h*(portrait?.466:.803),w*(portrait?1.05:.65),w*(portrait?.97:.591)*height/width)
 const span=height/(scale*100)*h/H
 const cam=new T.OrthographicCamera(-span/2*w/h,span/2*w/h,span/2,-span/2,.003,54)
 const right=new T.Vector3(Math.cos(az),0,-Math.sin(az))
 const normal=new T.Vector3().setFromSphericalCoords(1,Math.PI/2-el,az)
 right.applyAxisAngle(normal,roll)
 const up=normal.clone().cross(right)
 cam.position.set(...center)
 cam.position.addScaledVector(right,(x+width*.5-dx)/(scale*100))
 cam.position.addScaledVector(up,-(y+height*.5-dy)/(scale*100))
 const target=cam.position.clone()
 cam.position.addScaledVector(normal,1.4)
 cam.up.copy(up)
 cam.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(right,up,normal))
 cam.setViewOffset(w,h,portrait?0:-.192*w,portrait?.198*h:0,w,h)
 return {cam,H,target}
}
export function plot(key,url,t){
 const src=data[key],{box,lines}=frames[key]
 const photo=photos[key]?'<image href="'+url+'" width="'+box[2]+'" height="'+box[3]+'" opacity=".73"/>':''
 const points=src.observed.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="9" fill="#1c1612aa" stroke="#f8d297" stroke-width="2.8"/>').join('')
 const guides=lines.map(path=>'<polyline points="'+path.map(i=>src.observed[i].join(',')).join(' ')+'" fill="none" stroke="#f8d297" stroke-width="1.5" opacity=".64"/>').join('')
 const [slide,imageID]=({MuseumHand:['03',386205001],MuseumProfile:['04',1613277629],MuseumReverse:['05',1613277630],MuseumOblique:['06',384321001],MuseumAbove:['07',371548001],MuseumFront:['09',483561001]})[key]||[]
 const link=photos[key]?.source||'https://www.britishmuseum.org/collection/object/G_'+(key==='MuseumHand'?'1875-1201-1':'1873-0820-1')+'?selectedImageId='+imageID
 const label=photos[key]?.credit||'British Museum · '+slide
 const root=document.createElement('div')
 root.className='fit'
 root.innerHTML='<div class="fitrow"><svg viewBox="'+box.join(' ')+'">'+photo+guides+points+'<g></g></svg><div><small>'+t('Point error|Կետերի շեղում')+'</small><strong></strong><div>'+src.observed.length+t(' fitted points| ընտրված կետ')+'</div><span class="observed">○ '+t('Reference|Բնօրինակ')+'</span><br><span class="mesh">● '+t('Mesh|Ցանց')+'</span><br><a target="_blank" rel="noopener" href="'+link+'">'+label+' ↗</a></div></div><label>'+t('Before|Նախքան')+'<input type="range" min="0" max="100" value="100">'+t('Fitted|Հետո')+'</label>'
 const slider=root.querySelector('input')
 function draw(){
  const v=slider.value/100
  let sum=0
  root.querySelector('g').innerHTML=src.fit.map(([x,y],i)=>{
   const [a,b]=src.initial[i],[u,w]=src.observed[i],px=a+(x-a)*v,py=b+(y-b)*v
   sum+=(px-u)**2+(py-w)**2
   return '<path d="M'+u+' '+w+'L'+px+' '+py+'" stroke="#86f5d5" stroke-width="2"/><circle cx="'+px+'" cy="'+py+'" r="5.5" fill="#86f5d5" stroke="#172725" stroke-width="1"/>'
  }).join('')
  root.querySelector('strong').textContent=Math.sqrt(sum/src.fit.length).toFixed(1)+' px RMS'
  slider.style.setProperty('--pos',v*100+'%')
 }
 slider.oninput=draw
 draw()
 return root
}
