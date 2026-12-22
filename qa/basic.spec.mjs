import {test} from 'playwright/test';
test("render WebGL",async({page})=>{console.log(await page.evaluate(()=>!!document.createElement('canvas').getContext('webgl2')))})
