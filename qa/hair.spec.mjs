import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

test.setTimeout(105000)
const study=pathToFileURL(resolve('Face-match.html')).href
test('compare earlier and revised hair from every camera',async({page})=>{
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.goto(study)
 const model=page.locator('#model')
 for(const [index,width] of [473,640,640,640,960].entries()){
  await page.locator('#views button').nth(index).click()
  await expect(page.locator('#credit a').first()).toHaveAttribute('href',/^https:/)
  await expect(model).toHaveAttribute('width',String(width))
  for(const id of ['Previous','FaceStudy','Sculpt','Split']){
   await page.locator('#'+id).click()
   await expect(page.locator('#'+id)).toHaveAttribute('aria-pressed','true')
  }
  await expect(page.locator('#wipe')).toBeVisible()
 }
 expect(errors).toEqual([])
})
for(const [view,width,height,lang] of [['hair',1100,820,'en'],['curls',1100,780,'en'],['neck',390,844,'hy']]){
 test('offline '+view,async({page},info)=>{
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,220))})
  await page.setViewportSize({width,height})
  await page.goto(study+'?lang='+lang+'#hair')
  await expect(page.locator('#haircuts canvas')).toHaveCount(15)
  await expect(page.locator('#cuts canvas')).toHaveCount(6)
  await page.waitForFunction(()=>[...document.querySelectorAll('#haircuts canvas')].every(c=>
    c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data[3]===255))
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
  const link=page.locator('#closeups a[href*="inspect='+view+'"]')
  await expect(link).toHaveCount(1)
  if(view==='hair')await page.locator('#hair').screenshot({path:info.outputPath('comparison.png')})
  await link.click()
  await expect(page.locator('#load')).toHaveClass(/done/,{timeout:45000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
  await expect(page.locator('#views .active')).toHaveAttribute('data-i','1')
  await page.waitForFunction(()=>new Promise(ok=>{let frames=0;function next(){if(++frames>=6)ok(true);else requestAnimationFrame(next)}next()}),undefined,{timeout:45000})
  await page.screenshot({path:info.outputPath(view+'.png'),timeout:30000})
  expect(errors).toEqual([])
 })
}
