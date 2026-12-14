(()=>{
const m=document.querySelector('main');
if(m){let sec=null,n=0;[...m.children].forEach(el=>{if(el.tagName==='H2'){sec=document.createElement('section');sec.className='card';n++;el.dataset.n=String(n).padStart(2,'0');el.before(sec)}if(sec&&el!==sec)sec.appendChild(el)})}
const h=document.querySelector('.ph h1');
if(h&&!matchMedia('(prefers-reduced-motion: reduce)').matches){h.innerHTML=h.textContent.split(' ').map((w,i)=>`<span class="w" style="animation-delay:${120+i*90}ms">${w}</span>`).join(' ')}
const wm=document.querySelector('.ph .hwm');
if(wm&&!matchMedia('(prefers-reduced-motion: reduce)').matches)addEventListener('scroll',()=>{const y=scrollY;wm.style.transform=`translateY(${y*-.18}px) rotate(${y*.015}deg)`},{passive:true});
if(!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{rootMargin:'0px 0px -10% 0px'});
document.querySelectorAll('main>*,main .card,.pf .big,.pf .links').forEach((el,i)=>{el.classList.add('rv');io.observe(el)});
})();
