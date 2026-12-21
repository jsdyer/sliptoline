import {search, rowsOf, keyOf, noteFor, reference, flip} from './model.mjs';
const id=k=>document.getElementById(k);
const root=document.body.dataset.root;
const node=(target,tag,txt,cls)=>{
  const e=document.createElement(tag);
  if(txt)e.textContent=txt;
  if(cls)e.className=cls;
  target.append(e);return e;
};
const action=(target,text,fn,cls)=>{
  const b=node(target,'button',text,cls);
  b.type='button';
  b.addEventListener('click',fn);
  return b;
};
const link=(target,text,href)=>{const a=node(target,'a',text);a.href=href;return a};
const announce=text=>{id('status').textContent=text};
const label=x=>x.form.name+' box '+x.box.box;
const focus=k=>{id(k).focus({preventScroll:true});id(k).scrollIntoView({block:'start'})};
async function start(){
  const response=await fetch(root+'guide.json');
  if(!response.ok)throw Error('Guide unavailable');
  const data=await response.json();
  const all=rowsOf(data);
  const entries=new Map(all.map(x=>[x.key,x]));
  let saved=[],picked,lastSearch='';
  for(const form of data.forms)id('form').add(new Option(form.name,form.id));
  const narrow=matchMedia('(max-width:475px)');
  const prompt=id('q').placeholder;
  function fitControls(){
    for(const [i,form] of data.forms.entries()){
      const choice=id('form').options[i];
      choice.textContent=narrow.matches?form.name:form.name+' · '+form.title;
      choice.title=form.title;
    }
    id('q').placeholder=narrow.matches?'Try T4 22 or 43700':prompt;
  }
  fitControls();narrow.addEventListener('change',fitControls);
  for(const y of [data.year, data.year+1,data.year-1])id('year').add(new Option(String(y),y));
  function readYear(){
    const supported=Number(id('year').value)===data.year;
    id('unsupported').hidden=supported;
    for(const note of document.querySelectorAll('.guide-note'))note.hidden=!supported;
    for(const name of ['q','form'])id(name).disabled=!supported;
    id('examples').hidden=!supported;
    id('list').hidden=!supported||!saved.length;
    id('desk').hidden=!supported;
    id('handoff').hidden=!supported;
    id('matches').hidden=true;
    id('q').value='';lastSearch='';id('back').hidden=true;
    id('year-note').textContent='This lookup covers '+data.year+' only. No box directions are shown for '+id('year').value+'.';
    if(!supported)announce(id('year-note').textContent);
  }
  id('year').onchange=readYear;
  function handoff(form,box){
    const area=id('handoff');area.replaceChildren();
    const pension={t4ap:'CPP',t4aoas:'OAS'}[form.id];
    if(pension){
      link(area,pension+' payment calendar (.ics)','/benefitcalendar/calendars/'+pension.toLowerCase()+'.ics');
      node(area,'span','Current published dates from');
      link(area,'Benefit Calendar →','/benefitcalendar/');
    }else if([ 't5','t3'].includes(form.id)){
      link(area,'Look up annual exchange rates →','/fxreceipt/annual-rates/');
      node(area,'span','For currency context. Check the CRA conversion rules before using a rate.');
    }else if(form.id==='t4'){
      link(area,'Compare 2027 paycheques in BC and Nova Scotia →','/movebench/#takehome');
      node(area,'span','A separate planning tool. No pay details are sent.');
    }else if(form.id==='t4fhsa'){
      link(area,'Explore housing costs →','/housing-pulse/');
      node(area,'span','Compare public housing data without sharing your own numbers.');
    }else{
      link(area,'Try a sample paycheque →','/moneyplayground/');
      node(area,'span','Practise with fictional income and expenses.');
    }
    if(box.lines.includes('43700'))link(area,'See the line 43700 guide →',root+'line-43700/');
  }
  function renderList(){
    const list=id('items');
    list.replaceChildren();
    id('list').hidden=!saved.length;
    for(const key of saved){
      const x=entries.get(key);
      const li=node(list,'li');
      node(li,'h3',label(x)+' · '+x.box.title);
      node(li,'strong',noteFor(x));
      node(li,'p',x.box.step);
      const a=link(li,'CRA · '+data.sources[x.form.id].label,data.sources[x.form.id].url);
      a.className='source';
      const b=action(li,'Remove',()=>{saved=flip(saved,key);renderList();id('notice').textContent='';announce(label(x)+' removed.')});
      b.setAttribute('aria-label','Remove '+label(x));
    }
    id('save').textContent=saved.includes(picked.key)?'Remove from checklist':'Add to checklist';
    id('save').setAttribute('aria-pressed',String(saved.includes(picked.key)));
  }
  function loadForm(form){
    id('form').value=form.id;
    id('name').textContent=form.name;
    id('subject').textContent=form.title;
    id('permalink').href=root+'slips/'+form.id+'/';
    id('permalink').textContent='Read '+form.name+' guide →';
    const boxArea=id('boxes');boxArea.replaceChildren();
    for(const box of form.boxes){
      const k=keyOf(form,box);
      const b=action(boxArea,'',()=>show(entries.get(k),'sheet'),'slipbox');
      b.dataset.key=k;
      b.setAttribute('aria-label',form.name+' box '+box.box+' · '+box.title);
      node(b,'span',box.box,'n');node(b,'span',box.title,'cap');node(b,'span','','stub');
    }
  }
  function show(item,source){
    const {form,box,key}=item;
    if(source!=='sheet'||picked?.form!==form)loadForm(form);
    if(!['result','sheet'].includes(source))lastSearch='';
    picked=item;
    id('q').value='';
    id('desk').hidden=false;
    id('matches').hidden=true;
    id('handoff').hidden=false;
    id('back').hidden=!lastSearch;
    id('notice').textContent='';
    for(const b of id('boxes').children)b.setAttribute('aria-pressed',String(b.dataset.key===key));
    id('key').textContent=label(item);
    id('box-title').textContent=box.title;
    id('kind').textContent=box.kind;
    id('step').textContent=box.step;
    const d=id('destinations');d.replaceChildren();
    for(const n of box.lines){
      const b=action(d,'',()=>lookup(n,true),'dest');
      node(b,'strong',n);node(b,'span',data.lines[n].label);
      node(b,'small','Related boxes →');
      b.setAttribute('aria-label','Find boxes for line '+n+' · '+data.lines[n].label);
    }
    if(!box.lines.length)node(d,'strong',noteFor(item),'no-line');
    const refs=id('refs');refs.replaceChildren();
    node(refs,'h4','Canada Revenue Agency · '+data.year);
    for(const s of box.sources){
      const {label:title,url}=data.sources[s];
      link(refs,title+' ↗',url);
    }
    for(const page of new Set(box.lines.map(n=>data.lines[n].page))){
      link(refs,'T1 page '+page+' (PDF)',data.t1+'#page='+page);
    }
    node(refs,'small','Checked '+data.reviewed);
    handoff(form,box);renderList();
    announce(label(item)+' · '+noteFor(item)+' · '+box.step);
    if(source==='result'||source==='sheet'&&matchMedia('(max-width:775px)').matches)focus('answer-title');
  }
  function lookup(text,jump=false){
    id('q').value=text;
    if(!text.trim())return show(picked);
    const {type,rows,line}=search(data,text);
    lastSearch=text;
    id('matches').hidden=false;id('desk').hidden=true;id('handoff').hidden=true;
    id('match-title').textContent=type==='invalid'?'Use a box or line number':line&&data.lines[line]?
      'Line '+line+' · '+data.lines[line].label :rows.length?rows.length+' matching '+(rows.length===1?'box':'boxes'):'No match in this guide';
    id('match-note').textContent=type==='invalid'?'Never enter personal details or tax amounts.':
      !rows.length?'Try a different term or browse the slip directory. This guide covers selected boxes only.':
        line==='43700'?'Check the eligible withholding on each slip. Quebec residence and pension splitting can change the result.':
        'Choose a result for instructions. A shared number can mean different things on different slips.';
    const list=id('hits');list.replaceChildren();
    for(const x of rows){
      const b=action(list,'',()=>show(x,'result'));
      node(b,'b',label(x));node(b,'span',x.box.title);node(b,'strong',noteFor(x)+' →');
    }
    if(line==='43700')link(list,'Open the withholding checklist →',root+'line-43700/');
    announce(id('match-title').textContent);
    if(jump)focus('match-title');
  }
  id('q').oninput=e=>lookup(e.target.value);
  id('q').onkeydown=e=>{
    if(e.key==='Escape'){e.preventDefault();show(picked)}
    if(e.key==='Enter'&&id('hits').firstElementChild&&!id('matches').hidden){
      e.preventDefault();
      id('hits').firstElementChild.focus();
    }
  };
  id('pick').onclick=()=>focus('sheet-label');
  id('back').onclick=()=>lookup(lastSearch,true);
  id('dismiss').onclick=()=>{show(picked);id('q').focus()};
  id('form').onchange=e=>{
    const f=data.forms.find(item=>item.id===e.target.value);
    show(entries.get(f.id+'-'+f.first.toLowerCase()));
  };
  id('save').onclick=()=>{
    saved=flip(saved,picked.key);renderList();
    id('notice').replaceChildren();
    if(!saved.length){id('notice').textContent='Checklist cleared.';return}
    link(id('notice'),'View checklist ('+saved.length+') ↓','#list');
  };
  id('print').onclick=()=>{document.body.classList.add('printing');window.print();document.body.classList.remove('printing')};
  id('clear').onclick=()=>{saved=[];renderList();id('notice').textContent='Checklist cleared.';id('save').focus()};
  id('copy').onclick=async()=>{
    const url=new URL(root+'#'+picked.key,document.baseURI).href;
    try{await navigator.clipboard.writeText(url);id('notice').textContent='Copied a link to this box only.'}
    catch{id('notice').textContent=url}
  };
  node(id('examples'),'span','Try');
  for(const [t,k] of [['Box 22','22'],['Line 43700','43700'],['FHSA','T4FHSA'],['CPP','CPP']])
    action(id('examples'),t,()=>lookup(k,true));
  id('offline').hidden=true;id('app').hidden=false;
  const first=data.forms[0];
  show(entries.get(first.id+'-'+first.first.toLowerCase()));
  function follow(){
    const ref=reference(data,location.hash);
    if(!ref&&!document.body.hasAttribute('data-withholding'))return;
    if(location.hash&&!ref)return;
    id('year').value=data.year;readYear();
    if(ref?.key)show(ref,'direct');
    else lookup(ref?.line||ref?.boxNumber||'43700');
  }
  follow();
  window.addEventListener('hashchange',follow);
}
start().catch(()=>{
  id('app').hidden=true;id('offline').hidden=false;
  node(id('offline'),'p','Search unavailable. Open the slip guides below to look up a box.');
});
