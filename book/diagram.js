  const ink='#294d43', gray='#61766e', green='#126651', rust='#ab4214';
  const paper='#fffefa', mint='#ddf2e5', peach='#ffdfc2';
  const text=(x,y,v,c=ink,cls='')=>`<text x="${x}" y="${y}" dominant-baseline="central" fill="${c}" class="${cls}">${v}</text>`;

  function canvas(slot){
    const small=narrow.matches,w=small?460:960;
    let svg='',id=slot*20;
    function box(x,y,bw,label,c=ink,note='',step=0,h=note?76:50){
      const lit=c===green||c===rust;
      svg+=`<g class="wave" style="--delay:${step*145}ms">`+
        sketchBox(++id,x,y,bw,h,c,c===green?mint:c===rust?peach:paper,lit,lit)+
        text(x,note?y-14:y,label,c)+(note?text(x,y+14,note,c,'label'):'')+'</g>';
    }
    function arrow(x,y,end,to=y,c=gray,step=0){
      const mid=(x+end)/2;
      svg+=`<g fill="none" stroke="${c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <path pathLength="1" class="dispatch" style="--delay:${step*145}ms" d="M${x} ${y} C${mid} ${y-2} ${mid} ${to+1} ${end} ${to}"/>
        <path d="M${end-8} ${to-5}l8 5-8 5"/></g>`;
    }
    function draw(el,description){
      el.innerHTML=`<svg role="img" aria-label="${description}" viewBox="0 0 ${w} 180">${svg}</svg>`;
    }
    return {small,w,box,arrow,draw,add:s=>svg+=s};
  }

  function comparison(render){
    const buttons=$$('#options button');
    let selected=0;
    function update(){
      buttons.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===selected)));
      $$('.comparison').forEach((panel,row)=>{
        const graph=canvas(row);
        const [result,description,warn]=render(graph,row===1,selected);
        const outcome=panel.querySelector('strong');
        outcome.textContent=result;
        outcome.classList.toggle('edit',!!warn);
        graph.draw(panel.querySelector('.drawing'),description);
      });
    }
    buttons.forEach((button,i)=>button.onclick=()=>{selected=i;update()});
    narrow.addEventListener('change',update);
    document.addEventListener('localechange',update);
    update();
  }
