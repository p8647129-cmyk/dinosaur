let pages=[];
fetch('attributions/attribution.json').then(r=>r.json()).then(d=>{pages=d.pages||[];render(pages)});
const list=document.getElementById('list');const q=document.getElementById('q');const btn=document.getElementById('btnSearch');
function render(arr){list.innerHTML='';arr.forEach(p=>{const li=document.createElement('li');li.innerHTML=`<a href="${p.path}">${p.title}</a> — ${p.description||''}`;list.appendChild(li);});}
function search(){const s=(q.value||'').toLowerCase();render(!s?pages:pages.filter(p=>(p.title||'').toLowerCase().includes(s)||(p.description||'').toLowerCase().includes(s)||((p.keywords||[]).join(' ').toLowerCase().includes(s))));}
q?.addEventListener('input',search);btn?.addEventListener('click',search);
