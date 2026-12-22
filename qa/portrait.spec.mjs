import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const local=pathToFileURL(resolve('Anahit.html')).href
test.setTimeout(290000)
test.describe.configure({mode:"parallel"})
for(const [view,width,height] of [['eyes',1024,823],['sitter',1130,840],['garni',1200,820],['portico',1100,800],['left',980,790],['lips',960,780],['mobile',390,844],['home',1100,800]]){
 test('exhibition '+view,async({page},info)=>{
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,350))})
  await page.setViewportSize({width,height})
  await page.goto(local+'?inspect='+(view==='mobile'?'sitter&lang=hy':view))
  await expect(page.locator('#load')).toHaveClass(/done/,{timeout:85000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
  await expect(page).toHaveTitle(/Anahit Project/)
  expect(await page.locator('body').innerText()).not.toMatch(/Satala/i)
  async function snap(name){
   if(['terrace','garni','portico'].includes(name))await expect(page.locator('body')).toHaveAttribute('data-terrace','ready',{timeout:45000})
   await page.waitForFunction(()=>new Promise(ok=>{let n=0;function advance(){if(++n>=3)ok(true);else requestAnimationFrame(advance)}advance()}),undefined,{timeout:85000})
   await page.screenshot({path:info.outputPath(name+'.png'),timeout:40000})
  }
  if(view==='sitter'||view==='mobile'){
   await expect(page.locator('#portraits')).toBeVisible()
   await page.locator('#portraitImage').evaluate(img=>img.decode())
   await expect(page.locator('#portraitImage')).toHaveJSProperty('naturalWidth',1024)
   await snap(view)
   await page.locator('#standing').click()
   await expect(page.locator('#standing')).toHaveAttribute('aria-pressed','true')
   await page.locator('#portraitImage').evaluate(img=>img.decode())
   await snap('full')
   await page.locator('#atGarni').click()
   await expect(page.locator('#portraits')).toBeHidden()
   await expect(page.locator('body')).toHaveAttribute('data-garni','',{timeout:45000})
   await snap('terrace')
   if(view==='mobile'){
    await expect(page.locator('#settings')).toHaveAttribute('aria-expanded','true')
    await page.locator('#room').selectOption('portico')
    await expect(page.locator('#panel')).toBeHidden()
    await expect(page.locator('#scene')).toHaveAttribute('data-view','portico',{timeout:85000})
    await snap('colonnade')
   }
  }else{
   if(['garni','portico'].includes(view))await expect(page.locator('body')).toHaveAttribute('data-garni','',{timeout:45000})
   await snap(view)
   if(view==='eyes'){
     await expect(page.locator('#settings')).toHaveAttribute('aria-expanded','true')
     await expect(page.locator('#glass')).toBeChecked()
     await page.locator('#glass').uncheck()
     await expect(page.locator('#glass')).not.toBeChecked()
     await page.locator('#close').click()
     await snap('hollow')
   }
  }
  expect(errors).toEqual([])
 })
}
test('mouth and grip comparison',async({page},info)=>{
 await page.setViewportSize({width:1150,height:865})
 await page.goto(pathToFileURL(resolve('Face-match.html')).href+'#mouth')
 const mouth=page.locator('#mouth')
 await expect(mouth.locator('canvas')).toHaveCount(3)
 await page.waitForFunction(()=>[...document.querySelectorAll('#mouth canvas')].every(c=>c.getContext('2d').getImageData(2,2,1,1).data[3]===255))
 for(const id of ['lips','eyes','garni','portico','left','sitter']){
   await expect(page.locator('[data-orbit="'+id+'"]')).toHaveAttribute('href',new RegExp('inspect='+id))
 }
 await mouth.screenshot({path:info.outputPath('comparison.png')})
 for(const i of [7,8]){
   await page.locator('#pose button').nth(i).click()
   for(const id of ['prior','latest'])await expect(page.locator('#'+id)).toHaveJSProperty('naturalWidth',i===7?960:750)
   const data=await page.locator('#gesture img').evaluateAll(nodes=>nodes.map(img=>img.src))
   expect(data[0]!==data[1]).toBe(true)
 }
})
