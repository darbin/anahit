// Portable export-only storyboard. Timings follow the ten bars of the score.
// Keep captions in the central phone-safe area even over the two photographs.
export const socialChapters = [
 ['ԱՆԱՀԻՏ', 'What did Anahit\nlook like?'],
 ['1872  ·  THE DISCOVERY', 'A farmer unearthed\na bronze head.'],
 ['THE SECOND FRAGMENT', 'Beside it lay a left hand\nclutching a fold of cloth.'],
 ['2026  ·  THE RECONSTRUCTION', 'Rem Darbinyan used AI\nto rebuild the statue in 3D.'],
 ['ONE POSSIBLE POSE', 'That fold suggested\nhow her mantle fell.'],
 ['THE PORTRAIT', 'Five photographs helped\nshape her features.'],
 ['AN IMAGINED SITTER', 'Who might have posed\nfor the sculptor?'],
 ['AN IMAGINED SETTING', 'We pictured her at\nArmenia’s Garni Temple.'],
 ['ANCIENT ARMENIA', 'People turned to Anahit\nfor healing and fertility.'],
 ['EXPLORE IN 3D', 'anahit.online', 'Anahit Project  ·  by Rem Darbinyan']
]

export async function prepareSocial({chapters,duration}){
 const el=id=>document.getElementById(id)
 const css=document.createElement('style')
 css.textContent=`
  .filmExport #curtain, .filmExport #filmTitle, .filmExport #filmSitter {display:none!important}
  #scene {mask-image:none!important}
  #social {position:absolute;inset:0;overflow:hidden;isolation:isolate}
  #social #filmBust,#social #filmStanding {position:absolute;display:block;max-width:none;max-height:none;
     left:50%;transform:translateX(-50%);object-fit:contain;opacity:0}
  #social #filmBust{width:1950px;height:2925px;top:0}
  #social #filmStanding{width:720px;height:1080px;top:90px;box-shadow:0 30px 65px #0008;outline:1px solid #e0cda08c;outline-offset:14px}
  #socialArt {position:absolute;inset:0;opacity:0;background:radial-gradient(ellipse at 50% 38%,#634e36,#171614 65%,#0d0c0b)}
  #socialShade{position:absolute;inset:0;
    background:linear-gradient(180deg,#09080872,transparent 17%,transparent 47%,#100e0d49 57%,#0a0909d4 68%,#090909f2 83%,#090909),
      radial-gradient(ellipse 79% 67% at 48% 39%,transparent 46%,#0c0b0a57 98%)}
  #socialCopy {position:absolute;left:86px;top:1218px;width:828px;text-shadow:0 3px 20px #0009}
  #socialLabel{display:flex;align-items:center;color:#eec78c;font:500 32px/48px Inter,Hay,sans-serif;
    letter-spacing:.135em;white-space:nowrap}
  #socialLabel:before{content:"";display:block;height:2px;width:62px;background:currentColor;margin-right:23px}
  #socialCopy.open #socialLabel {font:500 36px/48px Hay;letter-spacing:.31em}
  #socialLine{display:block;margin-top:20px;font:400 82px/1.025 EB,serif;letter-spacing:-.018em;
    white-space:pre;color:#fff3dd}
  #socialCopy.open #socialLine{font-size:100px}
  #socialCopy.last #socialLine{font-size:125px;line-height:1;margin:8px 0 22px}
  #socialCredit{font:400 34px/1.2 Inter,sans-serif;color:#e7d6b9;letter-spacing:.012em}
  #socialSign{position:absolute;left:80px;top:1214px;color:#f7cd93}
  #socialSign svg{width:58px;height:58px}
  #socialCopy:is(.open,.last) #socialLabel:before{visibility:hidden}
 `
 document.head.append(css)
 const layer=document.createElement('div')
 layer.id='social'
 layer.innerHTML='<div id="socialArt"></div><div id="socialShade"></div><div id="socialSign"></div><div id="socialCopy"><div id="socialLabel"></div><div id="socialLine"></div><div id="socialCredit"></div></div>'
 el('stage').append(layer)
 const seal=el('seal').cloneNode(true)
 seal.removeAttribute('id')
 el('socialSign').append(seal)
 el('socialArt').append(el('filmBust'),el('filmStanding'))
 await Promise.all([document.fonts.load('80px EB'),document.fonts.load('29px Inter'),document.fonts.load('36px Hay')])
 const clamp=x=>Math.min(1,Math.max(0,x))
 const ease=x=>clamp(x)**2*(3-2*clamp(x))
 const lerp=(a,b,x)=>a+(b-a)*x
 const pose=(a,b,x)=>a.map((v,i)=>lerp(v,b[i],x))
 const bar=duration/chapters.length
 const hero=[.004,2.122,.049,.616,.405,.028]
 const copy=el('socialCopy'),label=el('socialLabel'),line=el('socialLine')
 const check=()=>{
   const box=document.createRange()
   for(const item of [label,line,el('socialCredit')]){
     if(!item.textContent)continue
     box.selectNodeContents(item)
     const b=box.getBoundingClientRect()
     if(b.right>931||b.bottom>1540||b.x<70)throw Error('Caption outside safe area '+item.textContent+' '+[b.x,b.right,b.bottom])
   }
 }
 let last=-1
 window.renderSocialFrame=time=>{
   const i=Math.min(chapters.length-1,Math.floor((time+1e-6)/bar))
   const u=clamp(time/bar-i),d=u*bar
   const r=(a,b)=>ease((u-a)/(b-a))
   const progress=.43*u+.57*ease(u)
   const shot={pose:hero,age:0,build:1,light:-42,exposure:1.07,day:0,x:.019,y:.108}
   function move(from,to,p=progress){shot.pose=pose(from,to,p)}
   switch(i){
    case 0:
     move(hero,[.008,2.117,.063,.574,-.095,-.025])
     shot.age=r(.64,1);shot.y=.108
     break
    case 1:
     move([.019,2.115,.045,.818,1.175,-.066],[.003,2.11,.047,.754,.38,.01])
     shot.build=0;shot.age=1;shot.exposure=1.22;shot.y=.128
     break
    case 2:
     move([.363,1.187,.212,.681,-.91,.19],[.345,1.187,.205,.626,-.215,.277])
     shot.build=0;shot.age=1;shot.exposure=1.32;shot.light=-51;shot.y=.119
     break
    case 3:
     move([.006,2.018,.05,1.08,.5,-.037],[.047,1.172,.075,4.56,.022,.022],r(.025,1))
     shot.build=.14+.86*r(.02,.93);shot.age=1-r(.16,.99);shot.y=.129
     break
    case 4:
     move([.24,1.143,.204,1.09,-.26,.11],[.067,1.19,.058,4.15,-.476,.072],r(.07,1))
     shot.y=.118
     break
    case 5:
     move([.006,2.13,.064,.572,-.476,.025],[.001,2.126,.038,.765,.215,.043])
     break
    case 6:case 7:
     move([.001,2.126,.038,.765,.215,.043],[.043,1.166,.086,4.11,.515,-.027],(i-6+u)*.5)
     shot.day=r(.03,.63)*(i===7?1:0)
     break
    case 8:
     move([.043,1.166,.086,4.11,.515,-.027],[.047,1.318,.09,3.32,.063,-.05])
     shot.day=1;shot.y=.119
     break
    case 9:
     move([.005,2.063,.055,.932,.008,-.083],hero)
     break
   }
   window.renderFilmFrame(time,shot)
   const reveal=ease((time-6*bar+.13)/.26)*(1-ease((time-8*bar+.13)/.26))
   const standing=Number(i>=7)
   el('socialArt').style.opacity=reveal
   el('filmBust').style.opacity=1-standing
   el('filmStanding').style.opacity=standing
   const enter=i===0?1:ease(d/.21)
   const exit=ease((bar-d)/.182)
   const visibility=enter*exit
   copy.style.opacity=visibility
   copy.style.transform='translateY('+((1-enter)*14-(1-exit)*7)+'px)'
   el('socialSign').style.opacity=(i===0||i===9)?visibility:0
   el('socialSign').style.transform=copy.style.transform
   if(i!==last){
     const [kicker,headline,byline='']=chapters[i]
     copy.className=i===0?'open':i===9?'last':''
     label.textContent=kicker;line.textContent=headline;el('socialCredit').textContent=byline
     line.style.fontSize=''
     const rect=document.createRange()
     rect.selectNodeContents(line)
     const width=rect.getBoundingClientRect().width
     if(width>823)line.style.fontSize=Math.floor(parseFloat(getComputedStyle(line).fontSize)*823/width)+'px'
     last=i
   }
   check()
   return {i,visibility,headline:line.textContent,px:parseFloat(getComputedStyle(line).fontSize)}
 }
}
