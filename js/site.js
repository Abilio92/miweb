(()=>{
const sections=[...document.querySelectorAll('main section[id]')];
const railLinks=document.getElementById('railLinks');
sections.forEach((s,i)=>{const a=document.createElement('a');a.href='#'+s.id;a.className='rail-link';a.textContent=String(i+1).padStart(2,'0')+'  '+(s.dataset.title||s.id);railLinks.appendChild(a)});
const links=[...document.querySelectorAll('.rail-link')], railNum=document.getElementById('railNum'), railFill=document.getElementById('railFill'), mobileIndex=document.getElementById('mobileIndex');
const sectionObserver=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const i=sections.indexOf(e.target);links.forEach((l,j)=>l.classList.toggle('active',i===j));railNum.textContent=String(i+1).padStart(2,'0');railFill.style.height=((i+1)/sections.length*170)+'px';mobileIndex.textContent=String(i+1).padStart(2,'0')+' / '+String(sections.length).padStart(2,'0')+' · '+(e.target.dataset.title||'').toUpperCase()}}),{rootMargin:'-28% 0px -62% 0px',threshold:0});sections.forEach(s=>sectionObserver.observe(s));
const methodSteps=[...document.querySelectorAll('.method-step')], methodOutput=document.getElementById('methodOutput');
const methodObserver=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){methodSteps.forEach(x=>x.classList.remove('active'));e.target.classList.add('active');methodOutput.textContent=e.target.dataset.output}}),{rootMargin:'-38% 0px -45% 0px',threshold:.1});methodSteps.forEach(s=>methodObserver.observe(s));
const slides=[...document.querySelectorAll('.review-slide')], track=document.getElementById('reviewTrack'), idx=document.getElementById('reviewIndex');let ri=0;
function showReview(){slides.forEach((s,i)=>s.classList.toggle('active',i===ri));const gap=18;const w=slides[0]?.getBoundingClientRect().width||0;track.style.transform=`translateX(${-ri*(w+gap)}px)`;idx.textContent=String(ri+1).padStart(2,'0')+' / '+String(slides.length).padStart(2,'0')}
document.getElementById('prevReview')?.addEventListener('click',()=>{ri=(ri-1+slides.length)%slides.length;showReview()});document.getElementById('nextReview')?.addEventListener('click',()=>{ri=(ri+1)%slides.length;showReview()});window.addEventListener('resize',showReview);showReview();
const form=document.getElementById('leadForm'),formSteps=[...document.querySelectorAll('.form-step')],count=document.getElementById('formCount'),prog=document.getElementById('formProgress');let fs=1;const total=8;
function showStep(n){formSteps.forEach(s=>s.classList.toggle('active',s.dataset.step===String(n)));if(typeof n==='number'){fs=n;count.textContent=String(n).padStart(2,'0');prog.style.width=(n/total*100)+'%'}else{count.textContent='✓';prog.style.width='100%'}}
document.querySelectorAll('.form-next').forEach(btn=>btn.addEventListener('click',()=>{const step=btn.closest('.form-step');if(!btn.classList.contains('optional')){const req=[...step.querySelectorAll('[required]')];let valid=true;for(const el of req){if(el.type==='radio'){if(!step.querySelector(`input[name="${el.name}"]:checked`))valid=false}else if(!el.checkValidity()){el.reportValidity();valid=false}}if(!valid)return}showStep(Math.min(fs+1,total))}));
form?.addEventListener('submit',async e=>{
  e.preventDefault();
  const step=form.querySelector('.form-step.active'),err=document.getElementById('formError'),btn=form.querySelector('.form-submit');
  for(const el of step.querySelectorAll('[required]')){if(!el.checkValidity()){el.reportValidity();return}}
  const fd=new FormData(form);
  const txt=n=>[...form.querySelectorAll(`input[name="${n}"]:checked`)].map(i=>i.nextElementSibling?.textContent||i.value).join(', ');
  const labels=(form.dataset.labels||'EMPRESA|TIPO|CAPITAL|APOYO').split('|');
  btn.disabled=true;err.hidden=true;
  try{
    const r=await fetch(form.action,{method:'POST',body:fd,headers:{'Accept':'application/json'}});
    const j=await r.json().catch(()=>({}));
    if(!r.ok||!j.ok)throw new Error(j.error||'No se pudo enviar');
  }catch(x){
    err.textContent=form.dataset.error;
    err.hidden=false;btn.disabled=false;return;
  }
  const summary=document.getElementById('formSummary');summary.replaceChildren();
  [[labels[0],fd.get('company')],[labels[1],txt('goal')],[labels[2],txt('size')],[labels[3],txt('support')]].forEach(([k,v])=>{const d=document.createElement('div'),s=document.createElement('small'),b=document.createElement('b');s.textContent=k;b.textContent=v||'-';d.append(s,b);summary.append(d)});
  showStep('success');
});
const panel=document.getElementById('chatPanel'),back=document.getElementById('backdrop');function open(){panel.classList.add('open');back.classList.add('open')}function close(){panel.classList.remove('open');back.classList.remove('open')}document.querySelectorAll('[data-open-chat]').forEach(x=>x.addEventListener('click',open));document.querySelectorAll('[data-close-chat]').forEach(x=>x.addEventListener('click',close));
})();
