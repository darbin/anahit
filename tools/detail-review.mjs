// Pack the two matched WebGL studies into a portable, offline proof.
import {readFileSync as read,writeFileSync as write} from 'node:fs'
const sheets=['qa/history/detail-v17','qa/screenshots/angles'].map(dir=>
 ['portrait','detail'].map(area=>'data:image/jpeg;base64,'+read(dir+'/'+area+'-bronze.jpg').toString('base64')))
write('Changes.html',read('src/detail-review.html','utf8').replace('/*SHEETS*/',()=>JSON.stringify(sheets)))
