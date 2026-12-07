import { chromium } from 'playwright';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const base = 'http://127.0.0.1:8787';
const xml = await readFile('public/sitemap.xml', 'utf8');
const urls = [...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>new URL(m[1]).pathname);
const widths=[390,768,1024,1440,1728], results=[];
const browser=await chromium.launch({headless:true});
await mkdir('qa-output',{recursive:true});
try {
  for(const width of widths) {
    const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
    for(const path of urls) {
      const page=await context.newPage(), errors=[];
      const id=(path==='/'?'home':path.replaceAll('/',''))+'-'+width;
      page.on('pageerror',e=>errors.push(e.message));
      try {
        const response=await page.goto(base+path,{waitUntil:'domcontentloaded'});
        if(response?.status()!==200) errors.push('Non-200 response');
        await page.locator('h1').first().waitFor();
        await page.evaluate(async()=>{
          for(const image of document.images) image.loading='eager';
          await document.fonts.ready;
          await Promise.allSettled([...document.images].map(i=>i.decode()));
        });
        const reject=page.getByRole('button',{name:'Reject',exact:true});
        if(await reject.isVisible()){
          if(path==='/') await page.screenshot({path:'qa-output/consent-'+width+'.png'});
          await reject.click();
        }
        const links=await page.locator('header nav a').evaluateAll(els=>els.map(a=>[a.textContent.trim(),a.getAttribute('href')]));
        if(JSON.stringify(links)!==JSON.stringify([['How it works','/#how-it-works'],['Packs','/#packs'],['Rules','/how-to-play-celebrity-salad/'],['Guides','/guides/']]))errors.push('Inconsistent primary navigation');
        const favicon=await page.locator('link[rel="icon"]').first().getAttribute('href');
        if(favicon!=='/favicon.svg?v=plush-2')errors.push('Incorrect favicon');
        if(width<600){
          // The accessible name changes from Open to Close after activation;
          // keep the same stable locator for the state assertions.
          const toggle=page.locator('header .mobile-nav-toggle');
          if(await toggle.getAttribute('aria-label')!=='Open navigation')errors.push('Incorrect closed menu label');
          await toggle.click();
          if(await toggle.getAttribute('aria-expanded')!=='true'||await toggle.getAttribute('aria-label')!=='Close navigation')errors.push('Menu failed to open');
          const menu=page.locator('header .site-nav');
          if(!await menu.isVisible())errors.push('Mobile navigation not visible');
          const menuLinks=await menu.locator('a').evaluateAll(links=>links.map(a=>{const r=a.getBoundingClientRect();const e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!e&&(e===a||a.contains(e));}));
          if(menuLinks.some(v=>!v))errors.push('Mobile navigation link obscured');
          await page.keyboard.press('Escape');
          if(await toggle.getAttribute('aria-expanded')!=='false'||await toggle.getAttribute('aria-label')!=='Open navigation'||!await toggle.evaluate(e=>e===document.activeElement))errors.push('Escape failed to close or restore focus');
        }
        if(path==='/'){
          const alignment=await page.locator('.plush-stage .v3-stage-card').evaluate(card=>{
            const r=card.getBoundingClientRect(), center=r.left+r.width/2;
            return [...card.children].map(e=>{const b=e.getBoundingClientRect();return {name:e.className,offset:Math.abs(b.left+b.width/2-center),text:getComputedStyle(e).textAlign};});
          });
          if(alignment.some(a=>a.offset>1.5||a.text!=='center'))errors.push('Sample game card content not centred: '+JSON.stringify(alignment));
        }
        if(path==='/'&&width>=840){
          const rows=await page.locator('.v3-round').evaluateAll(els=>els.map(e=>Math.round(e.getBoundingClientRect().top)));
          if(rows.length!==3||new Set(rows).size!==1)errors.push('Desktop round cards do not share a row');
        }
        await page.mouse.move(1,1);
        const colours=await page.locator('header nav a').evaluateAll(els=>els.map(a=>({label:a.textContent,colour:getComputedStyle(a).color,current:a.hasAttribute('aria-current'),hover:a.matches(':hover'),focus:a.matches(':focus-visible')})));
        if(colours.some(a=>a.colour!==((a.current||a.hover||a.focus)?'rgb(201, 255, 59)':'rgb(250, 249, 252)')))errors.push('Inconsistent navigation colours: '+JSON.stringify(colours));
        const brandBox=await page.locator('header .brand').boundingBox();
        if(!brandBox||brandBox.width<(width<600?170:width<840?185:215)||brandBox.y<12)errors.push('Header wordmark size or top padding');
        if(await page.locator('[data-festive-generator]').count()){
          const tool=page.locator('[data-festive-generator]');
          const count=Number(await tool.locator('[data-count]').inputValue());
          await tool.locator('[data-shuffle]').click();
          const prompts=await tool.locator('[data-results] span').allTextContents();
          if(prompts.length!==count||new Set(prompts).size!==count)errors.push('Generator prompt count or uniqueness');
        }
        if(await page.locator('[data-game-finder]').count()){
          const f=page.locator('[data-game-finder]');
          await f.locator('[data-group]').selectOption('large'); await f.locator('[data-find]').click();
          if((await f.locator('[data-recommendation]').textContent())!=='Team Christmas quiz')errors.push('Finder exceeds player limit');
          await f.locator('[data-group]').selectOption('supported'); await f.locator('[data-find]').click();
          if((await f.locator('[data-recommendation]').textContent())!=='Celebrity Salad')errors.push('Finder failed supported group');
        }
        if(await page.locator('[data-quiz-score]').count()){
          const boxes=page.locator('.quiz-mark input'); if(await boxes.count()!==24)errors.push('Quiz score count');
          await boxes.first().check();
          if(!((await page.locator('[data-score]').textContent()).startsWith('1 / 24')))errors.push('Quiz scoring failed');
          await page.locator('[data-reset-score]').click();
          if(await boxes.first().isChecked())errors.push('Quiz reset failed');
        }
        await page.evaluate(()=>window.scrollTo(0,0));
        const visual=await page.evaluate(()=>({
          overflow:document.documentElement.scrollWidth>innerWidth+1,
          brokenImages:[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.src),
          brand:document.querySelector('meta[name="celebrity-salad-brand"]')?.content,
          heading:document.querySelectorAll('h1').length,
          inter:document.fonts.check('700 16px Inter'),
          fontFamily:getComputedStyle(document.querySelector('h1')).fontFamily,
          transferBytes:performance.getEntriesByType('resource').reduce((sum,r)=>sum+r.transferSize,0)
        }));
        if(!visual.inter||!visual.fontFamily.toLowerCase().includes('inter'))errors.push('Inter missing');
        if(visual.overflow) errors.push('Horizontal overflow');
        if(visual.brokenImages.length) errors.push('Broken images: '+visual.brokenImages.join(', '));
        if(visual.brand!=='plush-2026-12'||visual.heading!==1)errors.push('Brand or H1 missing');
        await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
        const axe=await page.evaluate(async()=>{
          const report=await window.axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}});
          return report.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}));
        });
        await page.screenshot({path:'qa-output/'+id+'.png',fullPage:true,animations:'disabled'});
        results.push({path,width,errors,visual,axe});
      }catch(error){results.push({path,width,errors:[...errors,String(error)],axe:[]});}
      await page.close();
    }
    await context.close();
  }
}finally{await browser.close();await writeFile('qa-output/report.json',JSON.stringify(results,null,2));}
const failed=results.filter(r=>r.errors.length||r.axe.some(v=>['serious','critical'].includes(v.impact)));
console.log('Checked '+results.length+' page/viewport combinations; '+failed.length+' need attention.');
if(failed.length){
  const grouped=new Map();
  for(const r of failed){
    for(const e of r.errors){const key='Error: '+e;grouped.set(key,(grouped.get(key)||0)+1);}
    for(const v of r.axe.filter(v=>['serious','critical'].includes(v.impact))){
      for(const n of v.nodes){const key=v.id+' '+JSON.stringify(n.target)+' '+n.summary;grouped.set(key,(grouped.get(key)||0)+1);}
    }
  }
  for(const [key,count] of grouped)console.log(count+' occurrence(s): '+key);
  process.exitCode=1;
}
