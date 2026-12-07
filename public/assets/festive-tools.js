(() => {
const event=(name,params={})=>{if(typeof window.celebritySaladTrack==='function')window.celebritySaladTrack(name,params)};
document.querySelectorAll('[data-festive-generator]').forEach(tool=>{
const list=[...document.querySelectorAll('article.article ul.names li')].map(e=>e.textContent.trim()).filter(Boolean);
const unique=[...new Set(list)]; const output=tool.querySelector('[data-results]'),status=tool.querySelector('[data-status]'),count=tool.querySelector('[data-count]');let selected=[];
function shuffle(){const pool=[...unique];for(let i=pool.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]]}selected=pool.slice(0,Number(count.value));output.replaceChildren(...selected.map(name=>{const span=document.createElement('span');span.textContent=name;return span}));status.textContent=selected.length+' prompts ready.';}
shuffle();
tool.querySelector('[data-shuffle]').addEventListener('click',()=>{shuffle();event('festive_tool_use',{tool:tool.dataset.festiveGenerator,action:'shuffle'})});
count.addEventListener('change',shuffle);
tool.querySelector('[data-copy]').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(selected.join('\n'));status.textContent='Copied '+selected.length+' prompts.';event('festive_tool_use',{tool:tool.dataset.festiveGenerator,action:'copy'})}catch{status.textContent='Copy unavailable. Select the prompts manually or print cards.'}});
tool.querySelector('[data-print]').addEventListener('click',()=>{tool.classList.add('printing');document.body.classList.add('print-festive');event('festive_tool_use',{tool:tool.dataset.festiveGenerator,action:'print'});window.print()});
window.addEventListener('afterprint',()=>{tool.classList.remove('printing');document.body.classList.remove('print-festive')});
});
const score=document.querySelector('[data-quiz-score]');
if(score){const answers=[...document.querySelectorAll('article.article ol li details')];const boxes=answers.map((answer,i)=>{const label=document.createElement('label');label.className='quiz-mark';const box=document.createElement('input');box.type='checkbox';label.append(box,document.createTextNode(' Mark question '+(i+1)+' correct'));answer.after(label);return box});const update=()=>{score.querySelector('[data-score]').textContent=boxes.filter(b=>b.checked).length+' / '+boxes.length+' correct'};boxes.forEach(box=>box.addEventListener('change',update));score.querySelector('[data-reset-score]').addEventListener('click',()=>{boxes.forEach(b=>b.checked=false);update()});update();}
})();