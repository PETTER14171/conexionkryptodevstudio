'use strict';
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const save = (k,v) => {try{localStorage.setItem(k,v)}catch{}};
const load = k => {try{return localStorage.getItem(k)}catch{return null}};
const theme = $('#theme');
function setTheme(value){document.documentElement.dataset.theme=value;theme.textContent=value==='dark'?'Tema claro':'Tema oscuro';save('kds-theme',value)}
setTheme(load('kds-theme') || (matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
theme.addEventListener('click',()=>setTheme(document.documentElement.dataset.theme==='dark'?'light':'dark'));
const menu=$('#menu'), side=$('#sidebar');
function closeMenu(){side.classList.remove('open');menu.setAttribute('aria-expanded','false')}
menu.addEventListener('click',()=>{const open=side.classList.toggle('open');menu.setAttribute('aria-expanded',String(open))});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
const nav=$$('#nav a'), chapters=$$('.chapter');
nav.forEach(a=>a.addEventListener('click',()=>{closeMenu()}));
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
$('#search').addEventListener('input',e=>{const q=norm(e.target.value.trim());let count=0;chapters.forEach((section,i)=>{const visible=!q||norm(section.textContent).includes(q);section.hidden=!visible;nav[i].hidden=!visible;if(visible)count++});$('#no-results').hidden=count!==0;$('#search-status').textContent=q?`${count} de ${chapters.length} capítulos`:'';});
if('IntersectionObserver' in window){const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting){nav.forEach(a=>{const active=a.getAttribute('href')==='#'+entry.target.id;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')})}}},{rootMargin:'-90px 0px -65% 0px'});chapters.forEach(s=>observer.observe(s));}
$$('table').forEach(t=>{const wrap=document.createElement('div');wrap.className='table-wrap';wrap.tabIndex=0;wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Tabla de referencia');t.before(wrap);wrap.append(t)});
let toastTimer;function toast(message){const t=$('#toast');t.textContent=message;t.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.remove('show'),1800)}
async function copyText(text){if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(text);return}const ta=document.createElement('textarea');ta.value=text;ta.style.position='fixed';ta.style.opacity='0';document.body.append(ta);ta.select();const ok=document.execCommand('copy');ta.remove();if(!ok)throw new Error('copy failed')}
$$('pre').forEach(pre=>{const code=pre.querySelector('code');if(!code)return;const wrap=document.createElement('div');wrap.className='code-wrap';const head=document.createElement('div');head.className='code-head';const label=document.createElement('span');label.textContent=code.className.replace('language-','')||'texto';const button=document.createElement('button');button.type='button';button.textContent='Copiar';button.addEventListener('click',async()=>{try{await copyText(code.textContent);toast('Comando copiado')}catch{toast('No se pudo copiar; selecciona el texto manualmente')}});head.append(label,button);pre.before(wrap);wrap.append(head,pre)});
const checks=$$('[data-check]');let checked=[];try{checked=JSON.parse(load('kds-checklist')||'[]')}catch{}if(!Array.isArray(checked))checked=[];checks.forEach((c,i)=>c.checked=Boolean(checked[i]));function update(){const state=checks.map(c=>c.checked);const n=state.filter(Boolean).length;$('#progress').value=n;$('#progress-count').textContent=`${n} / ${checks.length}`;save('kds-checklist',JSON.stringify(state))}checks.forEach(c=>c.addEventListener('change',update));$('#reset-checks').addEventListener('click',()=>{checks.forEach(c=>c.checked=false);update()});update();

$$('.chapter img').forEach(img=>{const a=document.createElement('a');a.href=img.getAttribute('src');a.className='diagram-link';a.target='_blank';a.rel='noopener';a.setAttribute('aria-label','Abrir diagrama en tamaño completo');a.textContent='Ver diagrama en tamaño completo ↗';img.after(a)});
