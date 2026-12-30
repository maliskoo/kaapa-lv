(()=>{
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const eur=n=>Number(n).toFixed(2).replace('.',',')+' €';
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const root=location.pathname.startsWith('/')&&!location.pathname.match(/\/[^/]*\.html$/)?'':'';
// 1. text cards: every h2 with what follows becomes a numbered card; blocks marked data-x stay outside
const m=$('main');
if(m){let sec=null,n=0;[...m.children].forEach(el=>{if(el.dataset.x){sec=null;return}if(el.tagName==='H2'){sec=document.createElement('section');sec.className='card';n++;el.dataset.n=String(n).padStart(2,'0');el.before(sec)}if(sec&&el!==sec)sec.appendChild(el)})}
// 2. headline rises word by word, watermark drifts, floating price chips in the hero
const h=$('.ph h1');
if(h&&!RM&&!h.children.length)h.innerHTML=h.textContent.split(' ').map((w,i)=>`<span class="w" style="animation-delay:${120+i*90}ms">${w}</span>`).join(' ');
const ph=$('.ph');
if(ph&&!document.body.dataset.nochips){[['<s>89,90 €</s>','',18,'-4deg',0],['<s>74,50 €</s>','',42,'3deg',1.2],['59,99 € <i>LĒTĀKĀ</i>','w',66,'-2deg',.6]].forEach(([t,c,top,r,d])=>{const e=document.createElement('div');e.className='chipf '+c;e.innerHTML=t;e.style.top=top+'%';e.style.setProperty('--r',r);e.style.animationDelay=d+'s';if(c)e.style.right='clamp(16px,4vw,60px)';ph.appendChild(e)})}
const wm=$('.ph .hwm');
const onScroll=f=>{let q=0;addEventListener('scroll',()=>{if(!q){q=1;requestAnimationFrame(()=>{q=0;f()})}},{passive:true})};
if(wm&&!RM)onScroll(()=>{const y=scrollY;if(y<innerHeight*1.2)wm.style.transform=`translate3d(0,${y*-.18}px,0) rotate(${y*.015}deg)`});
// 3. reveal on scroll
const io='IntersectionObserver' in window&&!RM?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');e.target.dispatchEvent(new Event('show'));io.unobserve(e.target)}}),{rootMargin:'0px 0px -12% 0px'}):null;
const watch=(el,fn)=>{if(fn)el.addEventListener('show',fn,{once:true});if(io){el.classList.add('rv');io.observe(el)}else{el.classList.add('in');fn&&fn()}};
// 4. live blocks, filled from data/stats.json (a small file the daily run writes)
const base=(document.querySelector('link[href*="pages.css"]')?.getAttribute('href')||document.querySelector('script[src*="pages.js"]').getAttribute('src')).replace(/pages\.(css|js).*$/,'');
const blocks=$$('[data-x]');
const count=(el,to,ms=1600)=>{if(RM){el.textContent=to.toLocaleString('lv-LV');return}const t0=performance.now();const f=t=>{const q=Math.min(1,(t-t0)/ms),e=1-Math.pow(1-q,4);el.textContent=Math.round(to*e).toLocaleString('lv-LV');if(q<1)requestAnimationFrame(f)};requestAnimationFrame(f)};
const icon={search:'<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"><circle cx="27" cy="27" r="16"/><path d="M39 39l14 14"/></svg>',
 bars:'<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"><path d="M10 50h44"/><path d="M16 50V30"/><path d="M30 50V16"/><path d="M44 50V36"/></svg>',
 bag:'<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M14 22h36l-3 32H17z"/><path d="M24 22v-4a8 8 0 0 1 16 0v4"/><path d="M25 38l5 5 10-10"/></svg>'};
const make={
 stats(el,d){el.classList.add('bleed');el.innerHTML=`<div class="stats"><div class="g">${[[d.products,'preces katalogā'],[d.offers,'cenas, pārbaudītas katru dienu'],[d.shops,'veikali'],[d.comparable,'preces vairākos veikalos','r']].map(([n,l,c])=>`<div><div class="n ${c||''}" data-to="${n}">0</div><div class="l">${l}</div></div>`).join('')}</div></div>`;
  watch(el,()=>$$('.n',el).forEach((n,i)=>setTimeout(()=>count(n,+n.dataset.to),i*120)))},
 race(el,d){const ex=(d.examples||[]).filter(x=>x.offers.length>1);if(!ex.length){el.remove();return}
  el.innerHTML=`<div class="race"><div class="ph2"><img alt="" referrerpolicy="no-referrer"></div><div><div class="k">Viena prece, dažādas cenas</div><h3></h3><div class="rows"></div><div class="sv"></div><div class="dots">${ex.map(()=>'<b></b>').join('')}</div></div></div>`;
  let k=0,timer;const show=()=>{const x=ex[k],max=Math.max(...x.offers.map(o=>o.price));const img=$('img',el);img.style.opacity=0;setTimeout(()=>{img.src=x.img;img.alt=x.name;img.style.opacity=1},250);
   $('h3',el).textContent=`${x.name}, ${x.color}`;$('.rows',el).innerHTML=x.offers.slice(0,5).map((o,i)=>`<div class="row ${i?'':'w'}"><i></i><span>${esc(o.shop)}</span><b>${eur(o.price)}</b></div>`).join('');
   requestAnimationFrame(()=>requestAnimationFrame(()=>$$('.row i',el).forEach((b,i)=>b.style.width=(x.offers[i].price/max*100).toFixed(1)+'%')));
   const sp=max-x.offers[0].price;$('.sv',el).textContent=sp>=1?`Ietaupījums, izvēloties lētāko: ${eur(sp)}`:'';$$('.dots b',el).forEach((b,i)=>b.classList.toggle('on',i===k));
   $('.ph2',el).onclick=()=>location.href=base+'#p-'+x.id};
  let vis=true;new IntersectionObserver(es=>{vis=es[0].isIntersecting},{threshold:.2}).observe(el);
  watch(el,()=>{show();if(!RM&&ex.length>1)timer=setInterval(()=>{if(!vis||document.hidden)return;const rows=$('.rows',el);rows.style.opacity=0;setTimeout(()=>{k=(k+1)%ex.length;show();rows.style.opacity=1},280)},5600)})},
 mani(el,d){const n=(d.examples&&d.examples[0]?d.examples[0].offers.length:3);const txt=`Viena un tā pati prece. ${n} veikali. ${n} dažādas cenas. Mēs parādām, *kur tā maksā vismazāk.*`;
  let red=false;el.className='mani';el.innerHTML=txt.split(' ').map(w=>{if(w.startsWith('*'))red=true;const s=`<span class="${red?'r':''}">${w.replace(/\*/g,'')}</span>`;if(w.endsWith('*'))red=false;return s}).join(' ');
  const sp=$$('span',el);if(RM){sp.forEach(s=>s.classList.add('on'));return}
  const upd=()=>{const r=el.getBoundingClientRect(),vh=innerHeight;const p=Math.min(1,Math.max(0,(vh*.85-r.top)/(r.height+vh*.35)));const k=Math.round(p*sp.length);sp.forEach((s,i)=>s.classList.toggle('on',i<k))};onScroll(upd);upd()},
 photos(el,d){const ph=(d.photos||[]).filter(p=>p.img);if(ph.length<8){el.remove();return}const half=Math.ceil(ph.length/2);
  const row=(list,rev)=>`<div class="marq ${rev?'rev':''}"><div class="tr">${[...list,...list].map(p=>`<a href="${base}#p-${esc(p.id)}" title="${esc(p.name)}"><img src="${esc(p.img)}" alt="${esc(p.name)}" loading="lazy" referrerpolicy="no-referrer"></a>`).join('')}</div></div>`;
  el.classList.add('bleed');el.innerHTML=row(ph.slice(0,half))+row(ph.slice(half),1);new IntersectionObserver(es=>el.classList.toggle('off',!es[0].isIntersecting)).observe(el);watch(el)},
 steps(el){el.innerHTML=`<div class="steps">${[['search','Meklē','Nosaukums, artikula numurs vai foto.'],['bars','Salīdzini','Tā pati prece visos veikalos, lētākā vispirms.'],['bag','Pērc lētāk','Ar atlaižu kodiem un piegādes nosacījumiem blakus cenai.']].map(([i,b,p],k)=>`<div style="transition-delay:${k*120}ms"><em>0${k+1}</em>${icon[i]}<b>${b}</b><p>${p}</p></div>`).join('')}</div>`;$$('.steps>div',el).forEach(x=>watch(x))},
 vault(el){el.innerHTML=`<div class="vault"><h3>Kur paliek tavi dati?</h3><div class="br"><div class="tb"><i></i><i></i><i></i></div><div class="c">${['♥ Saglabātās preces','🔔 Cenu brīdinājumi','Meklējumu vēsture','Sīkdatņu izvēle'].map((t,i)=>`<span style="transition-delay:${.2+i*.25}s">${t}</span>`).join('')}</div></div><div class="ln"></div><div class="sv2"><b>0</b><small>personas datu kaapa serverī</small></div></div>`;watch($('.vault',el))},
 pace(el){const N=8,prices=['89,90','64,99','119,95','74,50','35,00','99,20','52,00','140,00'];
  el.innerHTML=`<div class="pace"><div class="pt"><div><h3>Lēni un pieklājīgi</h3><p>Viena lapa vienlaikus, ne biežāk kā ik pēc 2 sekundēm, tikai tās lapas, ko robots.txt atļauj. Te tas parādīts paātrināti.</p></div><div class="tm"><svg viewBox="0 0 44 44"><circle cx="22" cy="22" r="19"/><circle class="ar" cx="22" cy="22" r="19"/></svg><b>2 s</b></div></div>
  <div class="rb"><span class="rob">robots.txt</span><span class="rok">atļauts</span></div><div class="cards">${Array.from({length:N},(_,i)=>`<div class="pc"><i></i><i></i><i></i><span class="sc"></span><em>${prices[i]} €</em></div>`).join('')}</div>
  <div class="lg"><span><b class="dot"></b>tiek lasīta</span><span><b class="ok">✓</b>cena nolasīta</span><span>${N} lapas ≈ ${N*3} sekundes</span></div></div>`;
  const box=$('.pace',el),cards=$$('.pc',el),rob=$('.rb',el),tm=$('.tm',el);let i=-1,t=null,live=false;
  const tick=()=>{if(!live)return;if(i===-1){cards.forEach(c=>c.className='pc');rob.classList.remove('on');setTimeout(()=>rob.classList.add('on'),350);i=0;t=setTimeout(tick,1100);return}
   cards.forEach((c,k)=>c.classList.toggle('now',k===i));const c=cards[i];c.classList.add('read');tm.classList.remove('run');void tm.offsetWidth;tm.classList.add('run');
   setTimeout(()=>{c.classList.remove('now');c.classList.add('done')},850);i++;if(i>=N){i=-1;t=setTimeout(tick,2600)}else t=setTimeout(tick,1000)};
  if(RM){cards.forEach(c=>c.classList.add('done'));rob.classList.add('on');return}
  new IntersectionObserver(es=>{live=es[0].isIntersecting&&!document.hidden;clearTimeout(t);if(live)tick()},{threshold:.3}).observe(box);watch(el)},
 bars(el,d){const l=d.perShop||[];if(!l.length){el.remove();return}const max=l[0][1];el.innerHTML=`<div class="card"><h2 data-n="DATI">Preces, ko nolasām no katra veikala</h2><div class="bars">${l.map(([s,n])=>`<div><span>${esc(s)}</span><i data-w="${(n/max*100).toFixed(1)}"></i><b>${n.toLocaleString('lv-LV')}</b></div>`).join('')}</div><p class="mute" style="font-size:13px;margin-top:12px">Atjaunots ${esc(String(d.updated||'').split('-').reverse().join('.'))}.</p></div>`;
  watch(el,()=>$$('.bars i',el).forEach((b,k)=>setTimeout(()=>b.style.width=b.dataset.w+'%',k*90)))}
};
const run=d=>blocks.forEach(el=>{const f=make[el.dataset.x];if(f)f(el,d||{})});
if(blocks.length)fetch(base+'data/stats.json',{cache:'no-cache'}).then(r=>r.json()).then(run).catch(()=>run({}));
if(io)$$('main>p,main>.card,.pf .big,.pf .links').forEach(el=>watch(el));
})();
/* pull to refresh in the home-screen app (iOS and Android web apps have none of their own) */
(()=>{const sa=matchMedia("(display-mode: standalone)").matches||navigator.standalone;if(!sa||!("ontouchstart" in window))return;
const st=document.createElement("style");st.textContent=".ptr{position:fixed;left:50%;top:env(safe-area-inset-top,0px);width:42px;height:42px;margin-left:-21px;border-radius:50%;background:#fff;box-shadow:0 8px 22px rgba(0,0,0,.22);z-index:9999;display:grid;place-items:center;pointer-events:none;transform:translateY(-70px);opacity:0;transition:transform .3s cubic-bezier(.32,.72,0,1),opacity .2s}.ptr.drag{transition:none}.ptr i{width:18px;height:18px;border:2.6px solid var(--car,#9e1b32);border-top-color:transparent;border-radius:50%;transform:rotate(var(--r,0deg))}.ptr.ready i{border-color:var(--car,#9e1b32);border-top-color:transparent;border-width:3px}.ptr.go i{animation:ptrs .7s linear infinite}@keyframes ptrs{to{transform:rotate(360deg)}}";
document.head.appendChild(st);const el=document.createElement("div");el.className="ptr";el.setAttribute("aria-hidden","true");el.innerHTML="<i></i>";document.body.appendChild(el);
let y0=null,ready=false;const hide=()=>{el.classList.remove("drag","ready");el.style.transform="translateY(-70px)";el.style.opacity="0"};
addEventListener("touchstart",e=>{y0=(scrollY<=0&&e.touches.length===1&&!document.querySelector("dialog[open]")&&!e.target.closest("input,select,textarea,.rail,.row,[data-noptr]"))?e.touches[0].clientY:null;ready=false},{passive:true});
addEventListener("touchmove",e=>{if(y0==null)return;const d=e.touches[0].clientY-y0;if(d<=0||scrollY>0){if(d<0)y0=null;hide();return}
 e.preventDefault();const p=Math.min(d*.5,120);el.classList.add("drag");el.style.transform=`translateY(${p-30}px)`;el.style.opacity=String(Math.min(1,p/50));el.style.setProperty("--r",p*4+"deg");
 const r=p>=72;if(r&&!ready&&navigator.vibrate)navigator.vibrate(8);ready=r;el.classList.toggle("ready",r)},{passive:false});
addEventListener("touchend",()=>{if(y0==null)return;y0=null;el.classList.remove("drag");
 if(ready){el.classList.add("go");el.style.transform="translateY(24px)";setTimeout(()=>location.reload(),380)}else hide()},{passive:true});
})();

/* copyright line on every page */
(()=>{const f=document.querySelector('footer');if(f&&!f.textContent.includes('©')){const p=document.createElement('small');p.style.cssText='display:block;margin-top:10px';p.textContent='© 2027 kaapa. Visas tiesības aizsargātas. Zīmolu nosaukumi un preču foto pieder to īpašniekiem.';(f.querySelector('.in,.wrap,.w')||f).append(p)}})();
