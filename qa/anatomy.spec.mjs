import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

test.setTimeout(105000)
const study=pathToFileURL(resolve('Face-match.html')).href
for(const [view,width,height,lang] of [['nose',1100,820,'en'],['toes',1090,770,'en'],['toes',390,844,'hy']]){
 test('offline '+view+' '+lang,async({page},info)=>{
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,220))})
  await page.setViewportSize({width,height})
  await page.goto(study+'?lang='+lang+(view==='nose'?'#profile':'#gesture'))
  await expect(page.locator('#profilecuts canvas')).toHaveCount(6)
  await page.waitForFunction(()=>[...document.querySelectorAll('#profilecuts canvas')].every(c=>
    c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data[3]===255))
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true)
  const link=page.locator('a[data-orbit="'+view+'"]')
  await expect(link).toHaveAttribute('href',new RegExp('inspect='+view))
  if(view==='nose')await page.locator('#profile').screenshot({path:info.outputPath('comparison.png')})
  else {
   for(const [i,w] of [[2,1060],[3,1390]]){
    await page.locator('#pose button').nth(i).click()
    for(const selector of ['#prior','#latest'])await expect(page.locator(selector)).toHaveJSProperty('naturalWidth',w)
   }
   await expect(page.locator('#inspect')).toHaveAttribute('href',/inspect=toes/)
  }
  await link.click()
  await expect(page.locator('#load')).toHaveClass(/done/,{timeout:45000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
  await expect(page.locator('#views .active')).toHaveAttribute('data-i',view==='nose'?'1':'9')
  await page.waitForFunction(()=>new Promise(ok=>{let frames=0;function next(){if(++frames>=6)ok(true);else requestAnimationFrame(next)}next()}),undefined,{timeout:45000})
  await page.screenshot({path:info.outputPath(view+'.png'),timeout:30000})
  expect(errors).toEqual([])
 })
}
