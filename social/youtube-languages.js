// Titles and descriptions of a YouTube film in the biggest languages. Paste into YouTube Studio (javascript_tool) on
// studio.youtube.com/channel/UCfLxcs9tqs8Mj5IyVDbKSyA/translations after opening the film there, then: run('KEY');1  and look at LOG until 'done'.
// Texts: translations.json (push it first to the branch "texts", `git push -f origin HEAD:texts`, which does not start a site build; the page reads it from GitHub). Studio is in Latvian; the names below are Studio's own.
// About 4 seconds a language. When LOG ends with ERR, press "Atcelt" and start run() again: finished languages are skipped.
window.zz=ms=>new Promise(r=>setTimeout(r,ms));window.vis=e=>e&&e.getClientRects().length>0;
window.till=async(f,n=40)=>{for(let i=0;i<n;i++){const v=f();if(v)return v;await zz(200)}throw new Error('timeout')};
window.fil=(e,v)=>{e.focus();Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set.call(e,v);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));e.blur()};
window.btn=t=>[...document.querySelectorAll('ytcp-button')].filter(vis).find(b=>b.innerText.trim()===t);
window.LN={en:'angļu','zh-Hans':'ķīniešu (vienkāršotā)',hi:'hindi',es:'spāņu',ar:'arābu',fr:'franču',bn:'bengāļu',pt:'portugāļu',ru:'krievu',id:'indonēziešu',de:'vācu',ja:'japāņu'};
window.rowOf=l=>[...document.querySelectorAll('ytgn-video-translation-row')].filter(vis).find(r=>r.innerText.trim().split('\n')[0].trim()===l);
window.item=async t=>{const i=await till(()=>[...document.querySelectorAll('tp-yt-paper-item')].filter(vis).find(e=>e.innerText.trim()===t));i.click();await zz(700)};
window.hov=r=>{for(const e of [r,...r.querySelectorAll('td,#cell-container,[class*=cell]')])for(const t of ['pointerenter','mouseenter','pointerover','mouseover','mousemove'])e.dispatchEvent(new MouseEvent(t,{bubbles:/over|move/.test(t),composed:true}))};
window.pub=async(t,d)=>{const A=await till(()=>{const a=[...document.querySelectorAll('textarea')].filter(vis);return a.length===4&&a}),T=A.filter(x=>!x.disabled&&!x.readOnly);fil(T[0],t);await zz(150);fil(T[1],d);await zz(300);
 (await till(()=>{const b=btn('Publicēt');return b&&!b.disabled&&!b.hasAttribute('disabled')&&b})).click();await till(()=>![...document.querySelectorAll('textarea')].filter(vis).length,60)};
window.run1=async key=>{try{window.TR=await(await fetch('https://raw.githubusercontent.com/maliskoo/kaapa-lv/texts/social/translations.json',{cache:'no-store'})).json();
 if(!btn('Pievienot valodu')){const dd=await till(()=>[...document.querySelectorAll('ytcp-dropdown-trigger')].filter(vis).find(e=>/Iestatīt valodu/.test(e.innerText)));dd.click();await item('latviešu');(await till(()=>btn('Apstiprināt'))).click();await till(()=>btn('Pievienot valodu'),60);LOG.push('lv set')}
 for(const [k,[t,d]] of Object.entries(TR[key])){const l=LN[k];let r=rowOf(l);if(r&&/Publicēts/.test(r.innerText)){LOG.push(k+' has');continue}
  if(!r){(await till(()=>btn('Pievienot valodu'))).click();await zz(600);await item(l);await till(()=>rowOf(l),60);await zz(500)}
  (await till(()=>{const w=rowOf(l);if(!w)return;hov(w);return [...w.querySelectorAll('#metadata-add,#metadata-edit')].filter(vis)[0]})).click();await pub(t,d);LOG.push(k);await zz(1500)}
 LOG.push('done');return true}catch(e){LOG.push('ERR '+k0(e));return false}};
window.run=async key=>{window.LOG=[key];for(let n=0;n<6;n++){if(await run1(key))return;const c=btn('Atcelt');c&&c.click();await zz(2500)}};window.k0=e=>String(e.message).slice(0,80);
