/* ka-tas-strada.html: a film opens large over the page; #valve in the address opens it at once. Without this script the picture links to the film itself. */
(()=>{const L=[...document.querySelectorAll('a[data-f]')],K=L.map(a=>a.dataset.f);if(!L.length||!window.HTMLDialogElement)return;
const d=document.createElement('dialog');d.className='kin-k';d.tabIndex=-1;d.setAttribute('aria-labelledby','fkh');
d.innerHTML='<div class="kin-b"><video controls playsinline preload="metadata"></video><div class="kin-t"><h2 id="fkh"></h2><p></p><nav><button type="button" data-d="-1">Iepriekšējā</button><button type="button" data-d="1">Nākamā</button></nav></div></div><button type="button" class="kin-x">Aizvērt</button>';
document.body.append(d);const v=d.querySelector('video'),h=d.querySelector('h2'),p=d.querySelector('p');let n=-1;
const show=i=>{n=(i+K.length)%K.length;const k=K[n],a=document.getElementById(k);h.textContent=a.querySelector('h3').textContent;p.textContent=a.querySelector('p').textContent;v.poster='f/'+k+'.webp';v.src='f/'+k+'.mp4';if(!d.open){d.showModal();d.focus();document.documentElement.style.overflow='hidden'}history.replaceState(null,'','#'+k);const r=v.play();r&&r.catch(()=>{})};
L.forEach((a,i)=>a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();show(i)}));
d.addEventListener('click',e=>{const b=e.target.closest('button');if(b){b.dataset.d?show(n+ +b.dataset.d):d.close()}else if(e.target.classList.contains('kin-b'))d.close()});
d.addEventListener('keydown',e=>{if(e.target===v)return;if(e.key==='ArrowRight')show(n+1);if(e.key==='ArrowLeft')show(n-1)});
d.addEventListener('close',()=>{v.pause();v.removeAttribute('src');v.load();document.documentElement.style.overflow='';const k=K[n];history.replaceState(null,'',location.pathname);const a=document.getElementById(k);a&&a.scrollIntoView({block:'nearest'});L[n]&&L[n].focus({preventScroll:true})});
const go=()=>{const i=K.indexOf(location.hash.slice(1));if(i>=0)show(i)};addEventListener('hashchange',go);go()})();
