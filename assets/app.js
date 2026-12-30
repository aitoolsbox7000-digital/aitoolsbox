'use strict';
const $=(s,el=document)=>el.querySelector(s);
const $$=(s,el=document)=>Array.from(el.querySelectorAll(s));
let saved=new Set();
try{saved=new Set(JSON.parse(localStorage.getItem('aitoolsbox-saved')||'[]'));}catch{}
const save=()=>{try{localStorage.setItem('aitoolsbox-saved',JSON.stringify([...saved]));}catch{}};
function updateBookmarks(){
  $$('.bookmark').forEach(b=>{
    const active=saved.has(b.dataset.slug);
    b.classList.toggle('saved',active);
    b.setAttribute('aria-pressed',String(active));
    b.setAttribute('aria-label',active?'Remove from saved tools':'Save tool');
    b.textContent=active?'★':'☆';
  });
  $$('.saved-count').forEach(el=>el.textContent=saved.size);
}
$$('.bookmark').forEach(b=>b.addEventListener('click',()=>{
  if(saved.has(b.dataset.slug)) saved.delete(b.dataset.slug);else saved.add(b.dataset.slug);
  save();updateBookmarks();
  if(typeof render==='function' && savedOnly)render();
}));
updateBookmarks();
const grid=$('#tools-grid');
const search=$('#search');
const chips=$$('.pricing-chip');
const sort=$('#sort');
const more=$('#load-more');
const empty=$('#empty');
const counter=$('#result-count');
const cards=grid?$$('.tool-card',grid):[];
let price='all',query='',savedOnly=false,limit=24;
const params=new URLSearchParams(location.search);
if(params.get('saved')==='1')savedOnly=true;
if(params.has('q'))query=params.get('q')||'';
if(search)search.value=query;
const normalize=s=>s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'');
function render(){
  if(!grid)return;
  const terms=normalize(query).trim().split(/\s+/).filter(Boolean);
  let matching=cards.filter(card=>{
    const haystack=normalize(card.dataset.search);
    return terms.every(term=>haystack.includes(term))&&(price==='all'||(price==='free'?['Free','Free / Self-hosted'].includes(card.dataset.price):card.dataset.price===price))&&(!savedOnly||saved.has(card.dataset.slug));
  });
  const order=sort?.value||'featured';
  if(order==='az')matching.sort((a,b)=>a.dataset.name.localeCompare(b.dataset.name));
  if(order==='za')matching.sort((a,b)=>b.dataset.name.localeCompare(a.dataset.name));
  if(order==='price')matching.sort((a,b)=>a.dataset.price.localeCompare(b.dataset.price)||a.dataset.name.localeCompare(b.dataset.name));
  cards.forEach(c=>c.hidden=true);
  matching.forEach((c,i)=>{c.hidden=i>=limit;grid.appendChild(c);});
  if(counter)counter.textContent=matching.length===0?'No tools found':('Showing '+Math.min(limit,matching.length)+' of '+matching.length+' tools');
  if(more)more.hidden=matching.length<=limit;
  if(empty)empty.hidden=matching.length!==0;
  const savedToggle=$('#saved-toggle');
  if(savedToggle){savedToggle.classList.toggle('active',savedOnly);savedToggle.setAttribute('aria-pressed',String(savedOnly));}
  const heading=$('#directory-title');
  if(heading)heading.textContent=savedOnly?'Saved tools':heading.dataset.default;
}
function reset(){price='all';query='';savedOnly=false;limit=24;if(search)search.value='';if(sort)sort.value='featured';chips.forEach(c=>{c.classList.toggle('active',c.dataset.filter==='all');c.setAttribute('aria-pressed',String(c.dataset.filter==='all'));});render();}
if(grid){
  search?.addEventListener('input',e=>{query=e.target.value;limit=24;render();});
  $('#search-form')?.addEventListener('submit',e=>{e.preventDefault();query=search.value;limit=24;render();$('#directory')?.scrollIntoView({behavior:'smooth'});});
  chips.forEach(c=>c.addEventListener('click',()=>{price=c.dataset.filter;limit=24;chips.forEach(p=>{p.classList.toggle('active',p===c);p.setAttribute('aria-pressed',String(p===c));});render();}));
  sort?.addEventListener('change',()=>{limit=24;render();});
  more?.addEventListener('click',()=>{limit+=24;render();});
  $('#clear-filters')?.addEventListener('click',reset);
  $('#saved-toggle')?.addEventListener('click',()=>{savedOnly=!savedOnly;limit=24;render();$('#directory')?.scrollIntoView({behavior:'smooth'});});
  $$('.view-switch button').forEach(b=>b.addEventListener('click',()=>{$$('.view-switch button').forEach(x=>{x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',String(x===b));});grid.classList.toggle('list-view',b.dataset.view==='list');}));
  $('#category-select')?.addEventListener('change',e=>{if(e.target.value)location.href=e.target.value;});
  render();
}
