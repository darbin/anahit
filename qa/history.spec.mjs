import {expect,test} from 'playwright/test'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

async function checkCreator(page,container='header'){
 const scope=page.locator(container)
 const link=scope.locator('.byline a')
 await expect(link).toBeVisible()
 await expect(link).toContainText('Rem Darbinyan')
 await expect(link).toHaveAttribute('href','https://www.facebook.com/RemDarbinyan/')
 await expect(link).toHaveAttribute('target','_blank')
 await expect(link).toBeInViewport({ratio:1})
 await link.click({trial:true,timeout:35000})
}
const local=name=>pathToFileURL(resolve(name)).href
test.setTimeout(220000)
test.describe.configure({mode:'parallel'})
for(const [lang,width,height] of [['en',1140,800],['hy',390,844],['en',375,667]]){
 test('story '+lang+' '+width,async({page},info)=>{
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,250))})
   await page.setViewportSize({width,height})
   await page.goto(local('Anahit.html')+'?lang='+lang)
   await expect(page.locator('#load')).toHaveClass(/done/,{timeout:80000})
  await expect(page.locator('#load')).toBeHidden({timeout:15000})
   await checkCreator(page)
   await checkCreator(page,'main')
   if(lang==='en')await expect(page.locator('header .byline')).toContainText('by Rem Darbinyan')
   await expect(page.locator('#exploreTop')).toBeVisible()
   if(lang==='en')await expect(page.locator('#exploreTop')).toHaveText('Explore in 3D')
   const geometry=await page.evaluate(()=>{
     const rect=q=>document.querySelector(q).getBoundingClientRect()
     return rect('#brand .byline').right<=rect('nav').left && rect('nav').right<=innerWidth+1
   })
   expect(geometry).toBe(true)
   await page.screenshot({path:info.outputPath('intro.png'),timeout:50000})
   if(width<780&&width!==375)await page.locator('#navToggle').click()
   await page.locator(width===375?'#storyLink':'#notes').click()
   await expect(page.locator('#story')).toBeVisible()
   for(const id of ['anahit','discovery','bronze','model']){
     await expect(page.locator('#story')).toHaveAttribute('data-chapter',id)
     await page.waitForFunction(()=>{const a=document.querySelector('#storyPhoto');return !a.hidden&&a.naturalWidth>0})
     await page.locator('#storyPhoto').evaluate(el=>el.decode())
     await expect(page.locator('#storyLinks a').first()).toHaveAttribute('href',/^(https:|Face-match)/)
     await page.screenshot({path:info.outputPath(id+'.png'),timeout:30000})
     for(const selector of ['#story','#storyReader','#storyNav','#storyText','#storyFoot']){
       expect(await page.locator(selector).evaluate(el=>el.scrollWidth-el.clientWidth),selector).toBeLessThan(2)
     }
     if(id==='discovery'){
       await expect(page.locator('#storyCopy')).toContainText('1872')
       await expect(page.locator('#storyCopy dt').last()).toHaveText('2026')
     }
     if(id==='model'){
       const opening=page.locator('#storyCopy p').first()
       await expect(opening).toContainText('2026')
       await expect(opening).toContainText(lang==='hy'?'Ռեմ Դարբինյանը':'Rem Darbinyan')
       await expect(opening).toContainText(lang==='hy'?'արհեստական բանականության':'AI technologies')
     }
     if(id!=='model')await page.locator('#storyNext').click()
   }
   await page.locator('#storyPrev').click()
   await expect(page.locator('#story')).toHaveAttribute('data-chapter','bronze')
   await page.locator('[data-visit="hand"]').click()
   await expect(page.locator('#story')).toBeHidden()
   await expect(page.locator('#views .active')).toHaveAttribute('data-i','2')
   await page.locator('#exploreTop').click()
   await expect(page.locator('#views .active')).toHaveAttribute('data-i','0')
   await expect(page.locator('#panel')).toBeVisible()
   await expect(page.locator('#finish')).toHaveValue('0')
   await expect(page.locator('#scene')).toHaveAttribute('data-view','museum',{timeout:60000})
   expect(await page.evaluate(()=>{
     const box=id=>document.getElementById(id).getBoundingClientRect()
     return innerWidth<680?box('panel').bottom<=box('views').top:box('panel').left>=box('dock').right
   })).toBe(true)
   await page.screenshot({path:info.outputPath('panel.png')})
   await page.locator('#close').click()
   await expect(page.locator('#panel')).toBeHidden()
   await page.locator('#home').click({timeout:12000})
   await expect(page.locator('body')).toHaveClass(/cover/)
   await page.locator('#exploreTop').click()
   await expect(page.locator('#panel')).toBeVisible()
   expect(errors).toEqual([])
 })
}
test('creator on comparison',async({page},info)=>{
 for(const lang of ['hy','en']){
   await page.goto(local('Face-match.html')+'?lang='+lang)
   await checkCreator(page)
   await expect(page.locator('#open')).toHaveAttribute('href',/\?inspect=figure(?:&lang=hy)?$/)
   await page.locator('header').screenshot({path:info.outputPath('credit-'+lang+'.png')})
 }
})

for(const [lang,width,height] of [['en',1280,800],['hy',390,844]]){
 test.describe('Surface '+lang,()=>{
  test.use({hasTouch:width<680,viewport:{width,height}})
  test('toggles the default panel and preserves the finish',async({page},info)=>{
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   const press=b=>width<680?b.tap():b.click()
   await page.goto(local('Anahit.html')+'?lang='+lang)
   await expect(page.locator('#load')).toBeHidden({timeout:85000})
   await press(page.locator('#exploreTop'))
   const surface=page.locator('#views').getByRole('button',{name:lang==='en'?'Surface':'Մակերես',exact:true})
   const panel=page.locator('#panel'),icon=page.locator('#settings')
   await expect(panel).toBeVisible()
   await expect(surface).toBeInViewport({ratio:.99})
   await press(surface)
   await expect(panel).toBeHidden({timeout:1800})
   for(const b of [surface,icon])await expect(b).toHaveAttribute('aria-expanded','false')
   await press(surface)
   await expect(panel).toBeVisible()
   for(const b of [surface,icon]){
    await expect(b).toHaveAttribute('aria-controls','panel')
    await expect(b).toHaveAttribute('aria-expanded','true')
   }
   await page.locator('#finish').selectOption('2')
   await press(icon)
   await expect(panel).toBeHidden()
   await press(icon)
   await expect(panel).toBeVisible()
   await expect(page.locator('#finish')).toHaveValue('2')
   await press(page.locator('#close'))
   await expect(surface).toHaveAttribute('aria-expanded','false')
   await press(surface)
   await expect(page.locator('#finish')).toHaveValue('2')
   await page.screenshot({path:info.outputPath('surface.png')})
   await page.keyboard.press('Escape')
   await expect(panel).toBeHidden()
   await expect(page.locator('body')).toHaveClass(/inspect/)
   expect(errors).toEqual([])
  })
 })
}

test('Surface stays inside the dock in portrait and landscape',async({page})=>{
 await page.goto(local('Anahit.html')+'?inspect=figure')
 await expect(page.locator('#load')).toBeHidden({timeout:85000})
 const sizes=[[320,568],[375,667],[390,844],[430,920],[540,720],[568,320],[640,360],[667,375],[680,844],[681,844],[740,393],[768,1024],[800,900],[900,600],[911,680],[960,736],[1000,700],[1024,768],[1110,750],[1180,820],[1440,900]]
 for(const lang of ['en','hy']){
  if(lang==='hy')await page.locator('#language').click()
  for(const [width,height] of sizes){
   await page.setViewportSize({width,height})
   const states=await page.evaluate(()=>{
    const button=document.querySelector('#views [data-i="7"]')
    return [true,false].map(open=>{
     const {x,y,width,height}=button.getBoundingClientRect()
     const {right,left}=button.parentElement.getBoundingClientRect()
     const clear=document.elementFromPoint(x+width/2,y+height/2)===button
     const matches=button.getAttribute('aria-expanded')===String(open)
     document.querySelector('#settings').click()
     return matches&&clear&&width>10&&x+width<=right+1&&x>=left-1
    })
   })
   expect(states,[lang,width,height].join(' ')).toEqual([true,true])
  }
 }
})
