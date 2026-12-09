(()=>{
const $=(s,c=document)=>c.querySelector(s), $$=(s,c=document)=>[...c.querySelectorAll(s)];

// Menú (tablet y móvil)
const header=$('#header'), menuBtn=$('#menuBtn'), nav=$('#siteNav');
function setMenu(open){header.classList.toggle('nav-open',open);menuBtn.setAttribute('aria-expanded',String(open))}
menuBtn?.addEventListener('click',()=>setMenu(!header.classList.contains('nav-open')));
nav?.addEventListener('click',e=>{if(e.target.closest('a'))setMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){setMenu(false);closeChat()}});
document.addEventListener('click',e=>{if(header.classList.contains('nav-open')&&!header.contains(e.target))setMenu(false)});

// Barra de progreso de lectura
const bar=$('#scrollBar');let ticking=false;
function progress(){const h=document.documentElement;const max=h.scrollHeight-h.clientHeight;bar.style.width=(max>0?h.scrollTop/max*100:0)+'%';ticking=false}
window.addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(progress)}},{passive:true});progress();

// Sección activa en el menú
const navLinks=$$('.header-nav>a[href^="#"]');
const targets=navLinks.map(a=>document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
const navObs=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){navLinks.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id))}}),{rootMargin:'-35% 0px -60% 0px'});
targets.forEach(t=>navObs.observe(t));

// Método: paso activo
const methodSteps=$$('.method-step'), methodOutput=$('#methodOutput');
const methodObs=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){methodSteps.forEach(x=>x.classList.remove('active'));e.target.classList.add('active');if(methodOutput)methodOutput.textContent=e.target.dataset.output}}),{rootMargin:'-38% 0px -45% 0px',threshold:.1});
methodSteps.forEach(s=>methodObs.observe(s));

// Reseñas: flechas, teclado y deslizamiento
const slides=$$('.review-slide'), track=$('#reviewTrack'), idx=$('#reviewIndex');let ri=0;
function showReview(){if(!slides.length)return;slides.forEach((s,i)=>{s.classList.toggle('active',i===ri);s.setAttribute('aria-hidden',String(i!==ri))});const gap=parseFloat(getComputedStyle(slides[0]).marginRight)||0;const w=slides[0].getBoundingClientRect().width;track.style.transform=`translateX(${-ri*(w+gap)}px)`;idx.textContent=String(ri+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0')}
const go=d=>{ri=(ri+d+slides.length)%slides.length;showReview()};
$('#prevReview')?.addEventListener('click',()=>go(-1));$('#nextReview')?.addEventListener('click',()=>go(1));
let sx=null;const vp=$('.review-viewport');
vp?.addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});
vp?.addEventListener('touchend',e=>{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>40)go(dx<0?1:-1);sx=null},{passive:true});
window.addEventListener('resize',showReview);showReview();

// Formulario por pasos
const form=$('#leadForm'),formSteps=$$('.form-step'),count=$('#formCount'),prog=$('#formProgress');let fs=1;const total=8;
function showStep(n,focus=true){formSteps.forEach(s=>s.classList.toggle('active',s.dataset.step===String(n)));if(typeof n==='number'){fs=n;count.textContent=String(n).padStart(2,'0');prog.style.width=(n/total*100)+'%'}else{count.textContent='✓';prog.style.width='100%'}
  const act=$('.form-step.active');if(focus&&act){const f=act.querySelector('input:not([type=hidden]):not(.hp),textarea');(f||act.querySelector('h3'))?.focus?.({preventScroll:true})}}
$$('.form-next').forEach(btn=>btn.addEventListener('click',()=>{const step=btn.closest('.form-step');if(!btn.classList.contains('optional')){for(const el of step.querySelectorAll('[required]')){if(el.type==='radio'){if(!step.querySelector(`input[name="${el.name}"]:checked`)){el.closest('label')?.querySelector('span')?.scrollIntoView({block:'nearest'});el.reportValidity();return}}else if(!el.checkValidity()){el.reportValidity();return}}}showStep(Math.min(fs+1,total))}));
$$('.form-back').forEach(btn=>btn.addEventListener('click',()=>showStep(Math.max(fs-1,1))));
form?.addEventListener('submit',async e=>{
  e.preventDefault();
  const step=$('.form-step.active',form),err=$('#formError'),btn=$('.form-submit',form);
  for(const el of step.querySelectorAll('[required]')){if(!el.checkValidity()){el.reportValidity();return}}
  const fd=new FormData(form);
  const txt=n=>$$(`input[name="${n}"]:checked`,form).map(i=>i.nextElementSibling?.textContent||i.value).join(', ');
  const labels=(form.dataset.labels||'EMPRESA|TIPO|CAPITAL|APOYO').split('|');
  btn.disabled=true;err.hidden=true;
  try{
    const r=await fetch(form.action,{method:'POST',body:fd,headers:{'Accept':'application/json'}});
    const j=await r.json().catch(()=>({}));
    if(!r.ok||!j.ok)throw new Error(j.error||'error');
  }catch(x){err.textContent=form.dataset.error;err.hidden=false;btn.disabled=false;return}
  const summary=$('#formSummary');summary.replaceChildren();
  [[labels[0],fd.get('company')],[labels[1],txt('goal')],[labels[2],txt('size')],[labels[3],txt('support[]')]].forEach(([k,v])=>{const d=document.createElement('div'),s=document.createElement('small'),b=document.createElement('b');s.textContent=k;b.textContent=v||'-';d.append(s,b);summary.append(d)});
  showStep('success');
});

// Panel de contacto directo
const panel=$('#chatPanel'),back=$('#backdrop');
function openChat(){panel.classList.add('open');back.classList.add('open')}
function closeChat(){panel?.classList.remove('open');back?.classList.remove('open')}
$$('[data-open-chat]').forEach(x=>x.addEventListener('click',openChat));
$$('[data-close-chat]').forEach(x=>x.addEventListener('click',closeChat));
})();

// Selector de idiomas: se cierra al pulsar fuera o con Escape.
document.addEventListener('click', e => {
  document.querySelectorAll('details.lang-menu[open]').forEach(d => { if (!d.contains(e.target)) d.removeAttribute('open'); });
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') document.querySelectorAll('details.lang-menu[open]').forEach(d => d.removeAttribute('open'));
});
