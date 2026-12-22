// Draws the pictures that link previews show for anahit.online:
//   site/assets/preview.jpg   1200×630, for WhatsApp, Telegram, Facebook, X, LinkedIn
//   site/icon.svg, site/apple-touch-icon.png
// Not part of `npm run build`: run `node tools/share-card.mjs` by hand. The portrait is
// the opening frame of the social film, saved as Anahit-Social-Cover.jpg.
// Platforms cache the picture by its address, so give a changed card a new file name
// and update the og:image and twitter:image tags in src/index.html and src/comparison.html.
import {chromium} from 'playwright'
import {readFileSync as read,writeFileSync as write} from 'node:fs'

const [cover='Anahit-Social-Cover.jpg',card='site/assets/preview.jpg',size='1200x630']=process.argv.slice(2)
const [width,height]=size.split('x').map(Number)
// The part of the 1080×1920 cover above its caption, scaled to the height of the card.
const crop={x:80,y:70,w:1000,h:1120},scale=height*1.04/crop.h
const url=(file,type)=>`data:${type};base64,${read(file).toString('base64')}`
const rays=Array.from({length:16},(_,i)=>`<path d="M0 -2L-2.1 -11 0 -${i%2?18:23} 1 -9Z" transform="rotate(${i*22.5})"/>`).join('')
const seal=(fill,extra='')=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 -24 48 48"${extra}><g fill="${fill}">${rays}</g></svg>`

// The tab icon: the seal from the page header, on the page's dark colour.
const icon=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 -24 48 48"><rect x="-24" y="-24" width="48" height="48" rx="9" fill="#10100f"/><g fill="#e8c893" transform="scale(.86)">${rays}</g></svg>\n`
write('site/icon.svg',icon)

const page=`<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:EB;src:url(${url('fonts/roman.woff2','font/woff2')})}
@font-face{font-family:Inter;src:url(${url('fonts/sans.woff2','font/woff2')})}
@font-face{font-family:Hay;src:url(${url('fonts/armenian.woff2','font/woff2')});font-weight:100 900}
*{margin:0;box-sizing:border-box}
body{width:${width}px;height:${height}px;overflow:hidden;position:relative;background:radial-gradient(ellipse 70% 95% at 66% 42%,#3a2e22,#141210 62%,#0b0a09)}
#bust{position:absolute;right:${width*-.017}px;top:${height*-.016}px;width:${crop.w*scale}px;height:${crop.h*scale}px;
 background:url(${url(cover,'image/jpeg')}) ${-crop.x*scale}px ${-crop.y*scale}px/${1080*scale}px auto no-repeat;
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 22%),linear-gradient(180deg,#000 72%,transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
#copy{position:absolute;left:${width*.062}px;top:50%;transform:translateY(-54%);width:${width*.46}px;text-shadow:0 3px 18px #000a}
#label{display:flex;align-items:center;gap:${width*.016}px;color:#eec78c;font:500 ${height*.042}px/1 Hay;letter-spacing:.31em}
#label svg{width:${height*.066}px;height:${height*.066}px}
h1{margin-top:${height*.04}px;font:400 ${height*.128}px/1.02 EB,serif;letter-spacing:-.018em;color:#fff3dd}
p{margin-top:${height*.045}px;font:400 ${height*.04}px/1.35 Inter,sans-serif;color:#e7d6b9;letter-spacing:.01em}
#site{margin-top:${height*.06}px;font:500 ${height*.033}px/1 Inter,sans-serif;color:#eec78c;letter-spacing:.16em;text-transform:uppercase}
#site:before{content:"";display:inline-block;vertical-align:middle;width:${width*.04}px;height:2px;background:currentColor;margin:-3px ${width*.014}px 0 0}
#touch:not([hidden]){width:180px;height:180px;display:grid;place-items:center;background:#10100f}
#touch svg{width:150px;height:150px}
</style>
<div id="bust"></div>
<div id="copy">
 <div id="label">${seal('currentColor')}<span>ԱՆԱՀԻՏ</span></div>
 <h1>What did Anahit<br>look like?</h1>
 <p>A bronze head and hand survive.<br>Explore one possible reconstruction in 3D.</p>
 <div id="site">anahit.online</div>
</div>
<div id="touch" hidden>${seal('#e8c893')}</div>`

const browser=await chromium.launch()
try{
 const tab=await browser.newPage({viewport:{width,height},deviceScaleFactor:1})
 await tab.setContent(page)
 await tab.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))})
 await tab.screenshot({path:card,type:'jpeg',quality:88})
 if(card==='site/assets/preview.jpg'){
  await tab.evaluate(()=>{document.body.replaceChildren(touch);touch.hidden=false;document.body.style.background='#10100f'})
  await tab.locator('#touch').screenshot({path:'site/apple-touch-icon.png'})
 }
}finally{await browser.close()}
console.log('wrote',card)
