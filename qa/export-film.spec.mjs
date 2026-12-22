// Capture the exhibition timeline at exact frame times in a clean local
// browser. Set ANAHIT_EXPORT=1 to render the complete sequence into the
// Playwright output folder. The short version checks all six chapters.
import {test,expect} from 'playwright/test'
import {chromium} from 'playwright'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

test.setTimeout(1800000)
test('exhibition film',async({},info)=>{
 const full=process.env.ANAHIT_EXPORT==='1'
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-gpu',...(process.platform==='darwin'?['--use-angle=metal']:[])]})
 const page=await browser.newPage({viewport:{width:1920,height:1080}})
 const errors=[]
 page.on('pageerror',err=>errors.push(err.message.slice(0,300)))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
 try{
  await page.goto(pathToFileURL(resolve('Anahit.html')).href+'?film-export')
  await page.waitForFunction(()=>typeof window.renderFilmFrame==='function'||document.querySelector('#load a'),undefined,{timeout:90000})
  expect(errors).toEqual([])
  const fps=30
  const count=Number(await page.locator('#time').getAttribute('max'))*fps
  const frames=full?Array.from({length:count},(_,i)=>i):[2.8,6,9.6,10.5,11,11.7,12.5,13,17,21,24.7,27.4,29.6,33.6,37.9].map(t=>Math.round(t*fps))
  for(const i of frames){
   await page.evaluate(time=>window.renderFilmFrame(time),i/fps)
   if(i>=300&&i<=384&&i%3===0){
    const lit=await page.evaluate(()=>{
      const tiny=document.createElement('canvas')
      tiny.width=160;tiny.height=90
      const ctx=tiny.getContext('2d')
      ctx.drawImage(document.getElementById('scene'),0,0,160,90)
      const pixels=ctx.getImageData(0,0,160,90).data
      let count=0
      for(let y=9;y<81;y++)for(let x=12;x<148;x++)
       if(pixels[(y*160+x)*4]>92)count++
      return count
    })
    expect(lit,'Keep the fragments in frame at '+i/fps+' s').toBeGreaterThan(24)
   }
   if(i===741||i===888){
    await expect(page.locator('#filmSitter')).toBeVisible()
    await expect(page.locator('#filmStanding')).toHaveCSS('opacity',i===888?'1':'0')
   }
   await page.screenshot({path:info.outputPath(String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:98})
   if(i%150===0)console.log(i,'of',count)
   expect(errors).toEqual([])
  }
 }finally{await browser.close()}
})

import {prepareSocial,socialChapters} from '../tools/social-film.mjs'
test('social film',async({},info)=>{
 const full=process.env.ANAHIT_SOCIAL==='1'
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-gpu',...(process.platform==='darwin'?['--use-angle=metal']:[])]})
 const page=await browser.newPage({viewport:{width:1080,height:1920}})
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
 try{
  await page.goto(pathToFileURL(resolve('Anahit.html')).href+'?film-export')
  await page.waitForFunction(()=>typeof window.renderFilmFrame==='function',undefined,{timeout:90000})
  const duration=Number(await page.locator('#time').getAttribute('max'))
  const count=duration*30
  await page.evaluate(prepareSocial,{chapters:socialChapters,duration})
  const bar=count/socialChapters.length
  const sample=socialChapters.flatMap((_,i)=>[i*bar,i*bar+bar/2,(i+1)*bar-1])
  const seen=new Set()
  for(const i of full?Array.from({length:count},(_,k)=>k):sample){
   const state=await page.evaluate(t=>window.renderSocialFrame(t),i/30)
   expect(state.i).toBe(Math.floor(i/bar))
   expect(state.px).toBeGreaterThanOrEqual(62)
   if(i%bar===bar/2){
    expect(state.visibility).toBe(1)
    expect(state.headline).toEqual(socialChapters[state.i][1])
    seen.add(state.i)
   }
   await page.screenshot({path:info.outputPath(String(i).padStart(5,'0')+'.jpg'),type:'jpeg',quality:98})
   if(i%bar===0)console.log('Social scene',state.i+1,Math.round(state.px)+'px')
   expect(errors).toEqual([])
  }
  expect(seen.size).toBe(socialChapters.length)
 }finally{await browser.close()}
})
