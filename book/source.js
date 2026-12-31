;(()=>{
 const esc=t=>t.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 const languages=$$('#langs button');
 const view=$('#sourceView'),copy=$('#copyAll'),save=$('#saveAll');
 const links=$$('.algorithm [data-check]');
 let active,feedback,unit=0;
 const units=$$('#units button');
 const part=(i,n=unit)=>files[i].parts?.[n]??files[i];
 const keywords={
   cpp:'namespace struct class public protected private using template explicit const return if void auto typename for enum else throw static static_assert bool this virtual override',
   python:'from import class def return if not or for in pass None self with raise range else nonlocal True False try except continue',
   typescript:'type class private constructor get return this if const export new readonly for let throw true false else undefined abstract override extends protected get'
 };
 const types=new Set('A T U F N Node Input Derived Visited Value Output Versions Equal Inputs Task Start Loop ReadyQueues Queue Deque Claim Map Set Callable Any tuple Full BoundedQueue Result deque bool int number string boolean void optional Generic TypeVar Lock Empty'.split(' '));
 const tokens=/"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\/\/.*|#.*|\b(?:[A-Za-z_]\w*|\d+)\b/g;
 function highlight(line,words){
   let i=0,out='';
   for(const m of line.matchAll(tokens)){
     const word=m[0];
     const kind=/^["']/.test(word)?'str':/^(#|\/\/)/.test(word)?'com':
       words.has(word)?'kw':types.has(word)?'typ':/^\d/.test(word)?'num':
       line[m.index+word.length]==='('?'fn':'';
     out+=esc(line.slice(i,m.index))+(kind?'<span class="'+kind+'">'+esc(word)+'</span>':esc(word));
     i=m.index+word.length;
   }
   return out+esc(line.slice(i));
 }
 function drawSource(index){
   active=part(index);
   units.forEach((button,i)=>{
     button.textContent=part(index,i).name;
     button.setAttribute('aria-pressed',String(i===unit));
   });
   if(files[index].zip){
     $('#bundle').href='data:application/zip;base64,'+files[index].zip;
     $('#bundle').download=files[index].name+'-'+languages[index].id+'.zip';
   }
   const language=languages[index].id;
   $$('[data-for]').forEach(note=>note.hidden=note.dataset.for!==language);
   const words=new Set(keywords[language].split(' '));
   languages.forEach((button,i)=>button.setAttribute('aria-pressed',String(index===i)));
   links.forEach(link=>link.hash=language+'-'+link.dataset.check);
   const lines=active.code.split('\n');
   view.innerHTML=lines.map((line,i)=>{
     if(!line&&i===lines.length-1)return '';
     const indent=line.length-line.trimStart().length;
     const check=active.checks[i];
     const attr=check?' data-check="'+check+'"':'';
     const newline=i<lines.length-1?'\n':'';
     return '<span class="line" data-number="'+(i+1)+'"'+attr+' style="--indent:'+indent+'ch">'+highlight(line,words)+newline+'</span>';
   }).join('');
   save.download=active.name;
   save.href='data:text/plain;charset=utf-8,'+encodeURIComponent(active.code);
   clearTimeout(feedback);copy.textContent=translate('Copy');
 }
 function locate(check){
   const target=view.querySelector('[data-check="'+check+'"]');
   view.querySelector('.selected')?.classList.remove('selected');
   target.classList.add('selected');
   const visible=Math.min(view.clientHeight,innerHeight-view.getBoundingClientRect().top);
   const offset=target.getBoundingClientRect().top-view.getBoundingClientRect().top;
   const row=parseFloat(getComputedStyle(view).lineHeight);
   view.scrollTop+=offset-row*Math.max(1,Math.floor(visible*.36/row));
   view.scrollLeft=0;
   // A short file may not have room to scroll inside the code pane.
   const bottom=target.getBoundingClientRect().bottom;
   if(bottom>innerHeight-12)window.scrollBy(0,bottom-innerHeight+12);
 }
 function jump(index,check){
   if(check&&files[index].parts)
     unit=files[index].parts.findIndex(p=>Object.values(p.checks).includes(check));
   if(active!==part(index))drawSource(index);
   const anchor=check&&units.length&&innerHeight<870?$('#units'):$('#full-code');
   anchor.scrollIntoView({block:'start'});
   view.querySelector('.selected')?.classList.remove('selected');
   if(check){
     locate(check);
     view.focus({preventScroll:true});
   }else view.scrollTop=view.scrollLeft=0;
 }
 function route(){
   const [language,check]=location.hash.slice(1).split('-');
   const index=languages.findIndex(button=>button.id===language);
   if(index!==-1)jump(index,links.some(link=>link.dataset.check===check)?check:null);
   else if(!active)drawSource(0);
 }
 links.forEach(link=>link.addEventListener('click',e=>{
   if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
   e.preventDefault();
   if(location.hash!==link.hash)history.pushState(null,'',link.hash);
   route();
 }));
 units.forEach((button,i)=>button.onclick=()=>{
   const index=languages.findIndex(b=>b.getAttribute('aria-pressed')==='true');
   unit=i;
   drawSource(index);
   view.scrollTop=view.scrollLeft=0;
   history.replaceState(null,'','#'+languages[index].id);
 });
 languages.forEach((button,index)=>button.onclick=()=>{
   if(active===part(index))return;
   const ratio=view.scrollTop/Math.max(1,view.scrollHeight-view.clientHeight);
   // Keep the selected operation in view when switching languages.
   const bounds=view.getBoundingClientRect();
   const visible=[...view.querySelectorAll('[data-check]')].filter(line=>{
     const rect=line.getBoundingClientRect();
     return rect.top>=bounds.top&&rect.bottom<=bounds.bottom;
   });
   const linked=visible.find(line=>location.hash.endsWith('-'+line.dataset.check));
   const current=linked||(ratio>.02&&ratio<.98?visible[0]:null);
   const check=current?.dataset.check;
   drawSource(index);
   if(check)locate(check);
   else view.scrollTop=ratio*(view.scrollHeight-view.clientHeight);
   history.replaceState(null,'','#'+button.id+(check?'-'+check:''));
 });
 copy.onclick=async()=>{
   const source=active;
   let ok=false;
   try{await navigator.clipboard.writeText(source.code);ok=true}
   catch{
     const temp=document.createElement('textarea');
     temp.value=source.code;temp.style.cssText='position:fixed;left:-9999px';
     document.body.append(temp);temp.select();
     ok=document.execCommand('copy');temp.remove();copy.focus({preventScroll:true});
   }
   if(source!==active)return;
   copy.textContent=translate(ok?'Copied':'Use download');
   feedback=setTimeout(()=>copy.textContent=translate('Copy'),1800);
 };
 const sections=$$('nav a').map(link=>({link,section:$(link.hash)}));
 function markSection(){
   let current=sections[0];
   for(const entry of sections){
     if(entry.section.getBoundingClientRect().top<=110)current=entry;
   }
   if(innerHeight+scrollY>=document.documentElement.scrollHeight-2)current=sections.at(-1);
   for(const entry of sections){
     if(entry===current)entry.link.setAttribute('aria-current','location');
     else entry.link.removeAttribute('aria-current');
   }
 }
 addEventListener('hashchange',route);
 addEventListener('scroll',markSection,{passive:true});
 addEventListener('resize',markSection);
 document.addEventListener('localechange',()=>{
   clearTimeout(feedback);
   copy.textContent=translate('Copy');
   markSection();
 });
 route();markSection();
})();
