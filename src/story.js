// Each chapter pairs a photograph or rendering with its own sources.
// Keep archaeological evidence separate from the choices in the 3D study.
import {photos} from './references.js'

const history=['Acquisition records|Ձեռքբերման պատմությունը','https://academic.oup.com/jhc/article/34/2/219/6356843']
const museum=['British Museum|Բրիտանական թանգարան','https://artsandculture.google.com/asset/bronze-head-of-a-goddess-probably-aphrodite/nQFiN_HgwxQc2A']
const yerevan=['Yerevan exhibition|Երևանի ցուցահանդեսը','https://armenpress.am/en/article/1216889/amp']
const chapters=[
 {
   id:'anahit',tab:'Goddess|Աստվածուհի',photo:'Turn',
   caption:'The bronze head in Yerevan, 2025|Բրոնզե գլուխը Երևանում, 2025 թ․',
   title:'Who was Anahit?|Ո՞վ էր Անահիտը',
   paragraphs:[
     'In pre-Christian Armenia, people turned to Anahit for healing and fertility. Armenian writers called her the “Golden Mother” and “the Lady”. One of her great sanctuaries stood at Erez, in the region of Ekeghiats.|Նախաքրիստոնեական Հայաստանում մարդիկ Անահիտից բժշկություն և պտղաբերություն էին հայցում։ Հայ մատենագիրները նրան կոչել են «Ոսկեմայր» և «Տիկին»։ Նրա գլխավոր սրբավայրերից մեկը Եկեղյաց գավառի Երիզայում էր։',
     'Look at the two curls on the forehead and the waves gathered at the temples. These features recall Greek sculptures of Aphrodite. A worshipper in Armenia could have recognised Anahit in the same face.|Նայեք ճակատին իջնող երկու գանգուրներին ու քունքերի մոտ հավաքված ալիքավոր մազերին։ Այս դիմագծերը հիշեցնում են Աֆրոդիտեի հունական քանդակները։ Հայաստանում այդ նույն դեմքի մեջ կարող էին ճանաչել Անահիտին։',
     'In 1890, the Armenian scholar Ghevont Alishan identified this bronze as Anahit in his book Ayrarat. It has since appeared on Armenian stamps and banknotes. We still cannot say with certainty what name its first viewers used.|1890 թվականին հայագետ Ղևոնդ Ալիշանն իր «Այրարատ» գրքում այս գլուխը ներկայացրեց որպես Անահիտի պատկեր։ Հետագայում այն հայտնվեց հայկական նամականիշների և թղթադրամների վրա։ Մինչ օրս հաստատ չգիտենք, թե ինչ անունով էին նրան կոչում հնում։'
   ],
   sources:[['Encyclopaedia Iranica|«Իրանիկա» հանրագիտարան','https://www.iranicaonline.org/articles/armenia-iii/'],museum,history,yerevan]
 },
 {
   id:'discovery',tab:'Discovery|Գյուտը',photo:'Side',
   caption:'Profile showing the break at the neck|Կիսադեմը և պարանոցի կոտրված եզրը',
   title:'A pickaxe struck bronze|Քլունգը դիպավ բրոնզին',
   timeline:[
    ['1872','Near the village of Sadak in present-day northeastern Türkiye, a farmer named Youssouf was digging an irrigation trench. About 60 cm below the surface, his pickaxe struck metal. He uncovered a head broken at the neck. A bronze left hand lay against it.|Այսօրվա Թուրքիայի հյուսիսարևելքում՝ Սադաք գյուղի մոտ, Յուսուֆ անունով մի գյուղացի ոռոգման առու էր փորում։ Մոտ 60 սմ խորության վրա քլունգը դիպավ մետաղի։ Հողի տակից դուրս եկավ պարանոցի մասում կոտրված գլուխը։ Դրան հպված էր բրոնզե ձախ ձեռքը։'],
    ['1873–75','The fragments passed through Ottoman officials and the antiquities trade. The British Museum bought the head from the collector Alessandro Castellani in 1873. In 1874, Alfred Biliotti visited the field and recorded Youssouf’s account. Castellani gave the museum the hand in 1875.|Բեկորներն անցան օսմանյան պաշտոնյաների ու հնավաճառների ձեռքով։ 1873-ին Բրիտանական թանգարանը գլուխը գնեց հավաքորդ Ալեսանդրո Կաստելանիից։ 1874-ին Ալֆրեդ Բիլիոտտին այցելեց դաշտը և գրի առավ Յուսուֆի պատմածը։ 1875-ին Կաստելանին թանգարանին նվիրեց նաև ձեռքը։'],
    ['2024–25','On loan from London, the two fragments went on display together at the History Museum of Armenia in Yerevan. Nearly 56,000 people visited the exhibition.|Լոնդոնից ժամանակավոր ցուցադրության բերված երկու բեկորները միասին ներկայացվեցին Երևանում՝ Հայաստանի պատմության թանգարանում։ Ցուցահանդեսն ունեցավ շուրջ 56 հազար այցելու։'],
    ['2026','Rem Darbinyan began a digital reconstruction of the statue of Anahit, starting with the surviving bronze head and left hand.|Ռեմ Դարբինյանը սկսեց Անահիտի արձանի թվային վերակազմությունը՝ հիմք ընդունելով պահպանված բրոնզե գլուխն ու ձախ ձեռքը։']
   ],
   sources:[history,yerevan]
 },
 {
   id:'bronze',tab:'Bronze|Բրոնզը',photo:'Prins',
   caption:'Frontal photograph used to fit the model|Մոդելի համադրման համար օգտագործված դիմահայաց լուսանկարը',
   title:'What survives?|Ի՞նչ է պահպանվել',
   paragraphs:[
     'A pickaxe damaged the crown, but the face is remarkably well preserved. The artist cast the head as a thin bronze shell, shaping individual locks and leaving sockets for inlaid eyes. Stone or glass paste may have caught the light. A thin layer of copper may once have warmed the lips.|Քլունգի հարվածից վնասվել է գլխի գագաթը, իսկ դեմքը լավ է պահպանվել։ Վարպետը գլուխը ձուլել է բարակապատ բրոնզից՝ կերտելով առանձին մազափնջեր ու աչքերի ներդիրների համար խոռոչներ թողնելով։ Ներդիրները հավանաբար քարից կամ ապակեզանգվածից էին։ Շուրթերը գուցե ծածկված էին պղնձի բարակ շերտով։',
     'The head is 38.1 cm high. The museum dates it to the first century BCE and the 29.21 cm hand to 200–100 BCE. The thin casting points to the late Hellenistic period, but the precise date remains open.|Գլխի բարձրությունը 38,1 սմ է։ Թանգարանը գլուխը թվագրում է մ․թ․ա․ առաջին դարով, իսկ 29,21 սմ երկարությամբ ձեռքը՝ մ․թ․ա․ 200–100 թվականներով։ Բարակապատ ձուլվածքը բնորոշ է ուշ հելլենիստական շրջանին։ Ճշգրիտ թվականն անհայտ է։',
     'A fold of cloth survives between the fingers. Was she wearing it or lifting it from a nearby support, like the Aphrodite of Knidos? The rest of the figure has never been recovered.|Մատների միջև պահպանվել է կտորի մի ծալք։ Նա այն կրո՞ւմ էր, թե՞ վերցնում էր կողքի հենարանից, ինչպես Կնիդոսի Աֆրոդիտեն։ Արձանի մնացած մասը չի գտնվել։'
   ],
   actions:[['head','Inspect head|Դիտել գլուխը'],['hand','Inspect hand|Դիտել ձեռքը']],
   sources:[museum,['Head record|Գլխի տվյալները','https://www.britishmuseum.org/collection/object/G_1873-0820-1'],['Hand record|Ձեռքի տվյալները','https://www.britishmuseum.org/collection/object/G_1875-1201-1']]
 },
 {
   id:'model',tab:'3D study|3D մոդել',
   caption:'Proposed figure · digital bronze, 2.32 m|Առաջարկվող կերպարը · թվային բրոնզ, 2,32 մ',
   title:'From fragments to figure|Բեկորներից մինչև արձան',
   paragraphs:[
    'In 2026, Rem Darbinyan decided to use the latest AI technologies to reconstruct the original statue of Anahit in 3D and bring it to life on this site.|2026 թվականին Ռեմ Դարբինյանը որոշեց արհեստական բանականության նորագույն տեխնոլոգիաների օգնությամբ եռաչափ մոդելով վերականգնել Անահիտի արձանի նախնական տեսքն ու այն կենդանացնել այս կայքում։',
    'The model starts with five photographs of the head. We matched the curves of the lids, curls and lips in 3D, then compared the shadows pixel by pixel. Turn the head to see how the same nose and cheekbones look in profile. We used twelve points on a museum photograph to model the left hand.|Մոդելի հիմքում գլխի հինգ լուսանկար է։ Եռաչափ մոդելում համադրել ենք կոպերի, գանգուրների ու շուրթերի կորերը, ապա պիքսել առ պիքսել համեմատել ստվերները։ Պտտեք գլուխը՝ տեսնելու, թե ինչ տեսք ունեն քիթն ու այտոսկրերը կողքից։ Ձախ ձեռքը մոդելավորելիս օգտվել ենք թանգարանային լուսանկարի վրա նշված տասներկու կետերից։',
    'In our reconstruction, her left hand gathers the mantle wrapped around her waist. Its folds fall beside her long chiton. The right hand, stance, height and amber-brown eyes are artistic choices. The photographs alone cannot settle these questions.|Մեր վերակազմության մեջ նա ձախ ձեռքով հավաքում է գոտկատեղին փաթաթված թիկնոցի ծալքերը, որոնք իջնում են երկար խիտոնի կողքով։ Աջ ձեռքը, կեցվածքը, հասակն ու սաթնագույն աչքերը գեղարվեստական ընտրություն են։ Միայն լուսանկարներով այդ հարցերին պատասխանել հնարավոր չէ։',
    'Choose Evidence to see which parts survive. The portraits of a possible sitter and the setting at Garni are imagined. No evidence places this statue at Garni.|«Փաստեր» բաժնում գույներով նշված են պահպանված հատվածները։ Հնարավոր բնորդի դիմանկարներն ու Գառնիի միջավայրը երևակայական են։ Վկայություն չկա, որ այս արձանը կանգնած է եղել Գառնիում։'
   ],
   actions:[['evidence','Evidence|Փաստեր'],['method','Making of|Ստեղծումը']],
   sources:[['Compare the photographs|Համեմատել լուսանկարները','Face-match.html']]
 }
]

export function story({asset,t,visit}){
 const get=id=>document.getElementById(id)
 const dialog=get('story'),text=get('storyText'),image=get('storyPhoto')
 const cache=new Map()
 let current=0
 function show(index){
   current=index
   const chapter=chapters[index],photo=photos[chapter.photo]
   const file=photo?.file||'Bronze.png'
   const imageTitle=t(chapter.caption)
   image.hidden=true
   image.alt=imageTitle
   dialog.dataset.chapter=chapter.id
   if(!cache.has(file)){
     cache.set(file,asset(file).then(data=>URL.createObjectURL(new Blob([data],{type:photo?'image/jpeg':'image/png'}))))
   }
   cache.get(file).then(url=>{
     if(current!==index)return
     image.src=url
     image.hidden=false
   }).catch(()=>cache.delete(file))
   get('storyCaption').innerHTML=imageTitle+(photo?'<a target="_blank" rel="noopener" href="'+photo.source+'">'+photo.credit+' ↗</a>':'')
   get('storyNav').innerHTML=chapters.map((c,i)=>'<button data-chapter="'+i+'" aria-pressed="'+(i===index)+'">'+t(c.tab)+'</button>').join('')
   get('storyTitle').textContent=t(chapter.title)
   get('storyCopy').innerHTML=chapter.timeline?'<dl>'+chapter.timeline.map(([year,description])=>'<dt>'+year+'</dt><dd>'+t(description)+'</dd>').join('')+'</dl>':chapter.paragraphs.map(s=>'<p>'+t(s)+'</p>').join('')
   get('storyActions').innerHTML=(chapter.actions||[]).map(([id,label])=>'<button data-visit="'+id+'">'+t(label)+' ↗</button>').join('')
   get('storyLinks').innerHTML=chapter.sources.map(([label,url])=>{
     const href=url==='Face-match.html'&&document.documentElement.lang==='hy'?url+'?lang=hy':url
     return '<a href="'+href+'" rel="noopener" target="_blank">'+t(label)+' ↗</a>'
   }).join('')
   get('storyPage').textContent='0'+(1+index)+'　/　0'+chapters.length
   get('storyNext').textContent=index+1<chapters.length?t(chapters[index+1].tab)+' →':t('Explore in 3D ↗|Դիտել 3D ↗')
   get('storyPrev').disabled=index===0
   text.scrollTop=0
   if(!dialog.open)dialog.showModal()
   get('storyTitle').focus({preventScroll:true})
 }
 get('storyNav').onclick=e=>{if(e.target.dataset.chapter!==undefined)show(+e.target.dataset.chapter)}
 get('storyClose').onclick=()=>dialog.close()
 dialog.onclick=e=>{if(e.target===dialog)dialog.close()}
 get('storyPrev').onclick=()=>show(current-1)
 get('storyNext').onclick=()=>current+1<chapters.length?show(current+1):go('figure')
 function go(id){dialog.close();visit(id)}
 get('storyActions').onclick=e=>{if(e.target.dataset.visit)go(e.target.dataset.visit)}
 dialog.addEventListener('keydown',e=>{
   if(e.key==='ArrowLeft'&&current>0)show(current-1)
   if(e.key==='ArrowRight'&&current<chapters.length-1)show(current+1)
 })
 return key=>show(Math.max(0,chapters.findIndex(c=>c.id===key)))
}
