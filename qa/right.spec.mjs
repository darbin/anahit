import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

test.setTimeout(200000)
for(const view of ['right','profile']){
 test('study '+view,async({page},info)=>{
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))})
  await page.setViewportSize({width:1090,height:845})
  await page.goto(pathToFileURL(resolve('Anahit.html')).href+'?inspect='+view+'&qa')
  await expect(page.locator('#load')).toHaveClass(/done/,{timeout:70000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
  await expect(page.locator('#views .active')).toHaveAttribute('data-i','8')
  await expect(page.locator('#panel')).toBeVisible()
  await page.screenshot({path:info.outputPath('controls.png')})
  for(const [finish,name] of [['3','wire'],['2','clay'],['0','metal']]){
   if(name!=='wire')await page.locator('#settings').click()
   await expect(page.locator('#panel')).toBeVisible()
   await page.locator('#finish').selectOption(finish)
   if(name==='wire'){
    await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))))
    await page.screenshot({path:info.outputPath('panel-wire.png')})
   }
   await page.locator('#close').click()
   await page.evaluate(()=>new Promise(ok=>{let frames=0;function next(){if(++frames>=6)ok(true);else requestAnimationFrame(next)}next()}))
   await page.screenshot({path:info.outputPath(name+'.png'),timeout:35000})
   expect(errors).toEqual([])
  }
 })
}
test('film follows the sitter and returns to the figure',async({page},info)=>{
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.setViewportSize({width:1240,height:810})
 await page.goto(pathToFileURL(resolve('Anahit.html')).href)
 await expect(page.locator('#load')).toHaveClass(/done/,{timeout:80000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
 await page.locator('#begin').click()
 await expect(page.locator('body')).toHaveClass(/playing/)
 for(const [second,label] of [[25,'bust'],[30,'figure']]){
   await page.locator('#time').evaluate((slider,t)=>{slider.value=t;slider.dispatchEvent(new Event('input'))},second)
   await expect(page.locator('#filmSitter')).toBeVisible()
   await expect(page.locator('#views')).toBeHidden()
   await expect(page.locator('#tools')).toBeHidden()
   const pic=page.locator(second===25?'#filmBust':'#filmStanding')
   await pic.evaluate(img=>img.decode())
   await expect(pic).toHaveCSS('opacity','1')
   await page.screenshot({path:info.outputPath(label+'.png')})
 }
 await page.locator('#play').click()
 await expect(page.locator('body')).toHaveClass(/playing/)
 await page.locator('#skip').click()
 await expect(page.locator('#filmSitter')).toBeHidden()
 await expect(page.locator('#panel')).toBeVisible()
 await expect(page.locator('#views .active')).toHaveAttribute('data-i','0')
 expect(errors).toEqual([])
})
