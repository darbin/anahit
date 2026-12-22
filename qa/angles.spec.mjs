// Orthographic views keep the projected scale constant along the whole arm.
// Use the same GLB, lighting and material shaders as the exhibition.
import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'

const right=[-.117,1.099,.252,.322],left=[.352,1.178,.228,.322]
const thumb=[-.076,1.146,.258,.178]
const hands=[
 ['Right · back',...right,0,0,'Right'],['Left · back',...left,0,0,'Hand'],
 ['Right · palm',...right,Math.PI,0,'Right'],['Left · palm',...left,Math.PI,0,'Hand'],
 ['Right · turned',...right,.88,-.22,'Right'],['Left · turned',...left,-.88,-.22,'Hand'],
 ['Right · below',...right,-.6,-1.03,'Right'],['Left · below',...left,.6,-1.03,'Hand']
]
const detail=[
 ['Thumb · back',...thumb,0,0,'Right'],['Thumb · side',...thumb,.98,.45,'Right'],
 ['Thumb · palm',...thumb,Math.PI,-.1,'Right'],['Thumb · tip',...thumb,1.18,-.91,'Right'],
 ['Wrist · side',...right,-1.18,-.45,'Right'],['Wrist · above',...right,.09,.95,'Right'],
 ['Resting on cloth',...right,-.19,.02],['Gathering cloth',...left,-.51,.12],
 ...[-.53,.08,1.28,2.64].map(a=>['Mantle · '+Math.round(a*180/Math.PI)+'°',.212,1.11,.197,.85,a,.085])
]
const portrait=[
 ['Jaw · left',.087,2.05,.028,.207,1.55,-.065],
 ['Jaw · right',-.061,2.05,.022,.207,-1.52,-.1],
 ['Jaw · below',.006,2.034,.065,.25,.43,-.61],
 ['Jaw · turned',.058,2.055,.048,.259,1.06,-.22],
 ...[-.68,-.112,.56,1.14].map(a=>['Lips · '+Math.round(a*180/Math.PI)+'°',.002,2.078,.142,.128,a,-.042]),
 ...[-.69,-.107,.51,1.02].map(a=>['Brow · '+Math.round(a*180/Math.PI)+'°',.006,2.234,.118,.115,a,.135])
]
const figure=[
 ...[0,.74,1.57,2.32,Math.PI,-2.32,-1.57,-.74].map(a=>['Figure · '+Math.round(a*180/Math.PI)+'°',.052,1.135,.06,2.62,a,.03]),
 ...[0,.72,-.72,Math.PI].map(a=>['Arms · '+Math.round(a*180/Math.PI)+'°',.036,1.45,.15,1.056,a,.01]),
 ...[-1.43,-.1,.8,1.59].map(a=>['Head · '+Math.round(a*180/Math.PI)+'°',.005,2.124,.025,.44,a,.018]),
 ...[-.84,.02,.86,2.92].map(a=>['Feet · '+Math.round(a*180/Math.PI)+'°',.023,.13,.077,.627,a,.37])
]

test('multi-angle sculpture review',async({page},info)=>{
 test.setTimeout(200000)
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
 await page.setViewportSize({width:800,height:800})
 await page.goto(pathToFileURL(resolve('Anahit.html')).href+'?inspect=figure&qa=angles')
 await expect(page.locator('#load')).toHaveClass(/done/,{timeout:80000})
 for(const [label,finish] of [['bronze',0],['clay',2],['wire',3]]){
  for(const [name,views] of [['hands',hands],['detail',detail],['portrait',portrait],['figure',figure]]){
   const {jpg,contrasts}=await page.evaluate(({views,finish})=>{
    const board=document.createElement('canvas'),w=500,h=538
    board.width=4*w;board.height=h*Math.ceil(views.length/4)
    const c=board.getContext('2d',{willReadFrequently:true})
    c.fillStyle='#121211';c.fillRect(0,0,board.width,board.height)
    c.fillStyle='#e5cfac';c.font='17px Georgia'
    c.imageSmoothingQuality='high'
    const contrasts=[]
    views.forEach(([title,...view],i)=>{
     const x=w*(i%4),y=h*Math.floor(i/4)
     c.drawImage(window.studyAngle(view,finish),x,y,w-2,w-2)
     c.fillText(title,x+15,y+w+24)
     const rgba=c.getImageData(x+50,y+50,w-100,w-100).data
     let lo=255,hi=0
     for(let j=0;j<rgba.length;j+=16){lo=Math.min(lo,rgba[j]);hi=Math.max(hi,rgba[j])}
     contrasts.push(hi-lo)
    })
    return {jpg:board.toDataURL('image/jpeg',.96).split(',')[1],contrasts}
   },{views,finish})
   writeFileSync(info.outputPath(name+'-'+label+'.jpg'),Buffer.from(jpg,'base64'))
   expect(errors).toEqual([])
   expect(Math.min(...contrasts)).toBeGreaterThan(36)
  }
 }
})

test('paired close-ups in the portable review',async({page},info)=>{
 const errors=[]
 page.on('pageerror',err=>errors.push(err.message))
 await page.goto(pathToFileURL(resolve('Changes.html')).href)
 await expect(page.locator('#view')).toContainText('Three-quarter')
 await expect(page.locator('figcaption').first()).toHaveText('Before · 18')
 for(const [i,count] of [4,4,5,4,4].entries()){
  await page.locator('nav button').nth(i).click()
  const start=await page.locator('#view').textContent()
  for(let j=0;j<count;j++){
   const delta=await page.evaluate(()=>{
    const [a,b]=Array.from(document.querySelectorAll('canvas'),c=>c.getContext('2d').getImageData(0,0,498,498).data)
    let different=0
    for(let k=0;k<a.length;k+=16)if(Math.abs(a[k]-b[k])>10)different++
    return different
   })
   expect(delta).toBeGreaterThan(50)
   await page.locator('#next').click()
  }
  await expect(page.locator('#view')).toHaveText(start)
  await expect(page.locator('#orbit')).toHaveAttribute('href','Anahit.html?inspect='+['neck','lips','right','curls','left'][i])
 }
 await page.setViewportSize({width:1070,height:880})
 await page.locator('nav button').last().click()
 await page.screenshot({path:info.outputPath('mantle.jpg')})
 await page.locator('nav button').first().click()
 await page.screenshot({path:info.outputPath('comparison.jpg')})
 await page.setViewportSize({width:375,height:812})
 await page.locator('nav button').nth(2).click()
 await page.keyboard.press('ArrowLeft')
 await expect(page.locator('#view')).toContainText('Tip')
 expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBe(375)
 expect(errors).toEqual([])
})
