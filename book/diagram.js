  const ink='#294d43', gray='#61766e', green='#126651', rust='#ab4214';
  const paper='#fffefa', mint='#ddf2e5', peach='#ffdfc2';
  const text=(x,y,v,c=ink,cls='')=>`<text x="${x}" y="${y}" dominant-baseline="central" fill="${c}" class="${cls}">${v}</text>`;

  // Each diagram has its own clip paths and reveal order.
  function canvas(slot){
    const small=narrow.matches,w=small?460:960;
    let svg='',id=slot*20;
    function box(x,y,bw,label,c=ink,note='',step=0){
      const lit=c===green||c===rust;
      svg+=`<g class="wave" style="--delay:${step*145}ms">`+
        sketchBox(++id,x,y,bw,note?73:49,c,c===green?mint:c===rust?peach:paper,lit,lit)+
        text(x,note?y-14:y,label,c)+(note?text(x,y+14,note,c,'label'):'')+'</g>';
    }
    function arrow(x,y,end,to=y,c=gray,step=0){
      const mid=(x+end)/2;
      svg+=`<g fill="none" stroke="${c}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
        <path pathLength="1" class="dispatch" style="--delay:${step*145}ms" d="M${x} ${y} C${mid} ${y-2} ${mid} ${to+1} ${end} ${to}"/>
        <path d="M${end-8} ${to-5}l8 5-8 5"/></g>`;
    }
    function draw(el,desc,h=168){
      el.innerHTML=`<svg role="img" aria-label="${desc}" viewBox="0 0 ${w} ${h}">${svg}</svg>`;
    }
    return {small,w,box,arrow,draw,add:s=>svg+=s};
  }

  function compare(row,i,render){
    const graph=canvas(i),[result,description]=render(graph,!!i);
    row.querySelector('strong').textContent=result;
    graph.draw(row.querySelector('.drawing'),description+' '+result);
  }

  function sequence(items,step,caption){
    const {box,arrow,draw,w,small}=canvas(2);
    const bw=small?128:222;
    items.forEach(([name,value,accent],i)=>{
      const x=w*(i*2+1)/6;
      if(i)arrow(x-w/3+bw/2+6,67,x-bw/2-6,67,i<=step?green:gray,i-1);
      box(x,67,bw,name,i===step?accent||green:ink,value,i);
    });
    draw($('#viewGraph'),caption,134);
    $('#viewText').textContent=caption;
  }

  function controls(selector,render){
    const buttons=$$(selector+' button');
    let index=0;
    function select(i){
      index=i;
      buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
      render(i);
    }
    buttons.forEach((b,i)=>b.onclick=()=>select(i));
    narrow.addEventListener('change',()=>select(index));
    document.addEventListener('localechange',()=>select(index));
    select(0);
  }
  function metrics(items,reason){
    $('#timing').innerHTML=items.map(([title,value,warn])=>
      `<div class="${warn?'delay':''}">${title}<strong>${value}</strong></div>`).join('');
    $('#scopeText').textContent=reason;
  }
