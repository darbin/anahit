import {test,expect} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

test.setTimeout(105000)
const local=name=>pathToFileURL(resolve(name)).href
for(const [view,width,height,lang] of [['right',1100,800,'en'],['legs',390,844,'hy'],['profile',960,735,'en']]){
 test('offline '+view,async({page},info)=>{
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,220))})
  await page.setViewportSize({width,height})
  await page.goto(local('Face-match.html')+'?lang='+lang+'#gesture')
  await expect(page.locator('#pose button')).toHaveCount(9)
  await page.locator('#pose button').nth(['right','profile','bronze','toes','legs'].indexOf(view)).click()
  const link=page.locator('#inspect')
  await expect(link).toHaveAttribute('href',new RegExp('inspect='+view))
  await expect(page.locator('#latest')).toHaveJSProperty('naturalWidth',960)
  await link.click()
  await expect(page.locator('#load')).toHaveClass(/done/,{timeout:40000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
  await expect(page.locator('#views .active')).toHaveAttribute('data-i',view==='legs'?'9':'8')
  await expect(page.locator('#views button')).toHaveCount(10)
  const overflow=await page.locator('#views').evaluate(n=>[n,...n.children].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent))
  expect(overflow).toEqual([])
  await page.waitForFunction(()=>new Promise(ok=>{let frames=0;function next(){if(++frames>=5)ok(true);else requestAnimationFrame(next)}next()}),undefined,{timeout:45000})
  await page.screenshot({path:info.outputPath(view+'.png'),timeout:30000})
  expect(errors).toEqual([])
 })
}
