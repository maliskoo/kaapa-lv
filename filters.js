/* One filter bar for tyres, beauty and tech. kaapaFilters(box, groups, onchange) -> {set(items), test(item), render(count), clear()}
   group: {id, label, get(item) -> value | [values] | null, type: "set" | "min" | "max" | "range", fmt(value), html(value), sort(a, b), one: true (single choice)}
   A group shows up only when the list at hand really differs in it. On a phone the bar is one button that opens a full sheet. */
window.kaapaFilters=(box,G,onchange)=>{
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])),nf=n=>Number(n).toLocaleString("lv-LV");
let items=[],W=new WeakMap(),S={},open="",vis=[],R={},total=0,find="";
const vals=(g,x)=>{let c=W.get(x);if(!c)W.set(x,c={});if(!(g.id in c)){const v=g.get(x);c[g.id]=v==null||v===""?[]:Array.isArray(v)?v:[v]}return c[g.id]};
const on=g=>{const s=S[g.id];return s!=null&&(s instanceof Set?s.size>0:true)};
const hit=(g,x)=>{const s=S[g.id],v=vals(g,x);if(g.type==="range")return v.some(a=>a>=s[0]&&a<=s[1]);if(g.type==="min")return v.some(a=>a>=s);if(g.type==="max")return v.some(a=>a<=s);return v.some(a=>s.has(a))};
const test=(x,skip)=>{for(const g of G)if(g.id!==skip&&on(g)&&!hit(g,x))return false;return true};
const fmt=(g,v)=>g.fmt?g.fmt(v):String(v);
const say=g=>{const s=S[g.id];if(g.type==="range"){const [a,b]=R[g.id];return s[0]<=a?`līdz ${fmt(g,s[1])}`:s[1]>=b?`no ${fmt(g,s[0])}`:`${fmt(g,s[0])} līdz ${fmt(g,s[1])}`}return g.type==="min"?`vismaz ${fmt(g,s)}`:g.type==="max"?`līdz ${fmt(g,s)}`:""};
/* price scale: even steps on a log scale when the dearest thing costs many times the cheapest */
const pos=(g,v)=>{const [a,b]=R[g.id];return b/Math.max(a,.01)>12?Math.log(v/a)/Math.log(b/a):(v-a)/(b-a)},at=(g,k)=>{const [a,b]=R[g.id],v=b/Math.max(a,.01)>12?a*Math.pow(b/a,k):a+(b-a)*k;return k<=0?a:k>=1?b:v>500?Math.round(v/10)*10:v>50?Math.round(v):Math.max(a,Math.round(v*2)/2)};
function panel(g){
 if(g.type==="range"){const B=Array(26).fill(0);for(const x of items)if(test(x,g.id))for(const v of vals(g,x).slice(0,1))B[Math.min(25,Math.max(0,Math.floor(pos(g,v)*26)))]++;const m=Math.max(...B,1),[a,b]=S[g.id]||R[g.id],p=pos(g,a),q=pos(g,b);
  return`<div class="rg" style="--p:${p};--q:${q}"><div class="hs" aria-hidden="true">${B.map((n,i)=>`<i style="height:${n?Math.max(4,n/m*100):0}%" class="${(i+.5)/26>=p&&(i+.5)/26<=q?"on":""}"></i>`).join("")}</div><div class="sl"><input type="range" min="0" max="1000" value="${Math.round(p*1000)}" data-r="0" aria-label="${esc(g.label)}, no"><input type="range" min="0" max="1000" value="${Math.round(q*1000)}" data-r="1" aria-label="${esc(g.label)}, līdz"></div><div class="nb"><label>No <input type="number" inputmode="decimal" data-n="0" value="${a}"></label><label>Līdz <input type="number" inputmode="decimal" data-n="1" value="${b}"></label></div></div>`}
 const C=new Map();for(const x of items)if(test(x,g.id)){if(g.type)for(const v of vals(g,x).slice(0,1))C.set(v,(C.get(v)||0)+1);else for(const v of new Set(vals(g,x)))C.set(v,(C.get(v)||0)+1)}
 for(const v of g._all)if(!C.has(v))C.set(v,0);if(g.rare){const ok=new Set(g._all);for(const v of [...C.keys()])if(!ok.has(v))C.delete(v)}
 let K=[...C.keys()].sort(g.sort||((a,b)=>C.get(b)-C.get(a)||String(a).localeCompare(String(b),"lv")));
 if(g.type==="min"||g.type==="max"){K.sort((a,b)=>a-b);const n=v=>K.reduce((s,k)=>s+((g.type==="min"?k>=v:k<=v)?C.get(k):0),0);const st0=typeof g.steps==="function"?g.steps():g.steps;if(st0)K=K.filter(v=>st0.includes(v)||v===S[g.id]);if(K.length>9){const st=Math.ceil(K.length/9);K=K.filter((v,i)=>i%st===0||v===S[g.id])}
  return(g.note?`<p class="fn">${esc(g.note)}</p>`:"")+`<ul>${`<li><label><input type="radio" name="f-${g.id}" value=""${S[g.id]==null?" checked":""}><span>Vienalga</span></label></li>`+K.map(v=>`<li class="${n(v)?"":"no"}"><label><input type="radio" name="f-${g.id}" value="${esc(v)}"${S[g.id]===v?" checked":""}><span>${g.type==="min"?"vismaz ":"līdz "}${esc(fmt(g,v))}</span><small>${nf(n(v))}</small></label></li>`).join("")}</ul>`}
 const long=K.length>14,s=S[g.id]||new Set();if(long)K=[...K.filter(v=>s.has(v)),...K.filter(v=>!s.has(v))];
 return(g.note?`<p class="fn">${esc(g.note)}</p>`:"")+(long?`<input class="fs" type="search" placeholder="${esc(g.find||"Meklēt")}" aria-label="${esc(g.find||"Meklēt")}" value="${esc(find)}" autocomplete="off">`:"")+`<ul class="${K.length>7&&!g.html?"two"+(K.some(v=>String(fmt(g,v)).length>13)?" lg":""):""}">${K.map(v=>`<li class="${C.get(v)?"":"no"}"${long&&find&&!String(fmt(g,v)).toLowerCase().includes(find.toLowerCase())?" hidden":""}><label><input type="checkbox" value="${esc(v)}"${s.has(v)?" checked":""}>${g.html?g.html(v):`<span>${esc(fmt(g,v))}</span>`}<small>${nf(C.get(v))}</small></label></li>`).join("")}</ul>`}
function bar(){
 const act=vis.filter(on),n=act.reduce((s,g)=>s+(S[g.id]instanceof Set?S[g.id].size:1),0);
 box.innerHTML=`<button type="button" class="fo" aria-haspopup="dialog"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 7h9M18 7h3M3 17h3M12 17h9"/><circle cx="15" cy="7" r="3"/><circle cx="9" cy="17" r="3"/></svg>Filtri${n?` <i>${n}</i>`:""}</button>
 <div class="fgs"><div class="ft"><b>Filtri</b><button type="button" class="fx" aria-label="Aizvērt filtrus">×</button></div>${vis.map(g=>`<div class="fg${open===g.id?" op":""}${on(g)?" on":""}" data-g="${g.id}"><button type="button" class="fh" aria-expanded="${open===g.id}">${esc(g.label)}${on(g)?S[g.id]instanceof Set?` <i>${S[g.id].size}</i>`:" <i>1</i>":""}<span aria-hidden="true"></span></button><div class="fp"${open===g.id?"":" hidden"}>${open===g.id?panel(g):""}</div></div>`).join("")}<div class="fe"><button type="button" class="fr"${n?"":" disabled"}>Notīrīt</button><button type="button" class="fd">Rādīt ${nf(total)}</button></div></div>
 ${n?`<div class="fc">${act.map(g=>S[g.id]instanceof Set?[...S[g.id]].map(v=>`<button type="button" data-g="${g.id}" data-v="${esc(v)}" aria-label="Noņemt: ${esc(g.label)} ${esc(fmt(g,v))}">${g.chip?esc(g.chip)+" ":""}${esc(fmt(g,v))}</button>`).join(""):`<button type="button" data-g="${g.id}" aria-label="Noņemt: ${esc(g.label)}">${esc(g.label)} ${esc(say(g))}</button>`).join("")}<button type="button" class="fr">Notīrīt visu</button></div>`:""}`}
const go=()=>{onchange()};
/* the price window as asked: an end left at the edge stays open when the list changes */
const keep=g=>{const [a,b]=R[g.id],c=S[g.id];if(!c||c[0]<=a&&c[1]>=b){delete S[g.id];delete S[g.id+"_"]}else S[g.id+"_"]=[c[0]<=a?-Infinity:c[0],c[1]>=b?Infinity:c[1]]};
const place=()=>{const p=box.querySelector(".fg.op .fp");if(!p||matchMedia("(max-width:860px)").matches)return;p.style.left="0";const r=p.getBoundingClientRect(),o=r.right-innerWidth+14;if(o>0)p.style.left=-o+"px"};
const reopen=()=>{bar();place()};
box.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
 if(b.matches(".fo")){box.classList.add("sheet");document.documentElement.style.overflow="hidden";box.querySelector(".fx").focus();return}
 if(b.matches(".fx,.fd")){shut();return}
 if(b.matches(".fr")){S={};find="";if(b.closest(".fc"))open="";go();return}
 if(b.matches(".fh")){const g=b.parentNode.dataset.g;open=open===g?"":g;find="";reopen();const h=box.querySelector(`[data-g="${g}"] .fh`);h&&h.focus({preventScroll:true});return}
 if(b.closest(".fc")){open="";const g=G.find(x=>x.id===b.dataset.g),s=S[g.id];if(s instanceof Set){const v=[...s].find(x=>String(x)===b.dataset.v);s.delete(v)}else{delete S[g.id];delete S[g.id+"_"]}go()}});
const shut=()=>{box.classList.remove("sheet");document.documentElement.style.overflow="";if(open){open="";bar()}};
box.addEventListener("change",e=>{const f=e.target.closest(".fg");if(!f)return;const g=G.find(x=>x.id===f.dataset.g),t=e.target;
 if(t.dataset.n!=null){const v=+String(t.value).replace(",","."),[a,b]=R[g.id],c=(S[g.id]||[a,b]).slice();if(isFinite(v)&&t.value!=="")c[+t.dataset.n]=Math.min(b,Math.max(a,v));else c[+t.dataset.n]=R[g.id][+t.dataset.n];if(c[0]>c[1])c.reverse();S[g.id]=c;keep(g)}
 else if(t.dataset.r!=null)keep(g);
 else if(t.type==="radio"){if(t.value==="")delete S[g.id];else S[g.id]=+t.value}
 else if(t.type==="checkbox"){const s=S[g.id]||(S[g.id]=new Set()),v=g._all.find(x=>String(x)===t.value);t.checked?s.add(v):s.delete(v);if(!s.size)delete S[g.id]}
 const y=f.querySelector("ul")?.scrollTop,val=t.value,typ=t.type;go();const u=box.querySelector(".fg.op ul");if(u&&y)u.scrollTop=y;if(typ==="checkbox"||typ==="radio"){const i=[...box.querySelectorAll(".fg.op input")].find(q=>q.type===typ&&q.value===val);i&&i.focus({preventScroll:true})}});
box.addEventListener("input",e=>{const t=e.target,f=t.closest(".fg");if(!f)return;const g=G.find(x=>x.id===f.dataset.g);
 if(t.matches(".fs")){find=t.value;const q=find.toLowerCase();f.querySelectorAll("li").forEach(l=>l.hidden=!!q&&!l.querySelector("span").textContent.toLowerCase().includes(q));return}
 if(t.dataset.r!=null){const I=f.querySelectorAll(".sl input");let a=+I[0].value,b=+I[1].value;if(a>b)t.dataset.r==="0"?I[0].value=a=b:I[1].value=b=a;const c=[at(g,a/1000),at(g,b/1000)];S[g.id]=c;const r=f.querySelector(".rg");r.style.setProperty("--p",a/1000);r.style.setProperty("--q",b/1000);f.querySelectorAll(".hs i").forEach((h,i)=>h.classList.toggle("on",(i+.5)/26>=a/1000&&(i+.5)/26<=b/1000));f.querySelectorAll(".nb input").forEach((n,i)=>n.value=c[i])}});
addEventListener("keydown",e=>{if(e.key==="Escape"&&(open||box.classList.contains("sheet"))){const g=open;shut();const h=box.querySelector(g?`[data-g="${g}"] .fh`:".fo");h&&h.focus()}});
document.addEventListener("pointerdown",e=>{if(open&&!box.contains(e.target)&&!box.classList.contains("sheet")){open="";bar()}else if(open&&!e.target.closest(".fg,button")&&!box.classList.contains("sheet")){open="";bar()}});
return{
 set(list){items=list;R={};vis=G.filter(g=>{if(g.when&&!g.when()){delete S[g.id];delete S[g.id+"_"];return false}const C=new Map();let k=0,a=1/0,b=-1/0;for(const x of items){const v=vals(g,x);if(v.length)k++;for(const q of v){if(g.type==="range"){if(q<a)a=q;if(q>b)b=q}else C.set(q,(C.get(q)||0)+1)}}
   if(g.type==="range"){const r=R[g.id]=[Math.floor(a*2)/2||Math.floor(a*20)/20||a,Math.ceil(b)],w=S[g.id+"_"];if(!(b>a*1.05&&items.length>3)){delete S[g.id];return false}if(w){const c=[Math.max(r[0],w[0]),Math.min(r[1],w[1])];if(c[0]>=c[1]||c[0]<=r[0]&&c[1]>=r[1])delete S[g.id];else S[g.id]=c}return true}
   if(g.rare&&C.size>10)for(const [q,n] of [...C])if(n<g.rare*items.length&&!(S[g.id]instanceof Set&&S[g.id].has(q)))C.delete(q);g._all=[...C.keys()];if(S[g.id]instanceof Set){for(const v of S[g.id])if(!C.has(v))S[g.id].delete(v);if(!S[g.id].size)delete S[g.id]}
   const ok=C.size>1&&k>=items.length*(g.share??.08);if(!ok&&S[g.id]!=null&&!(S[g.id]instanceof Set))delete S[g.id];return ok||on(g)});if(open&&!vis.some(g=>g.id===open))open=""},
 test:x=>test(x),render(n){total=n;const sh=box.classList.contains("sheet"),y=sh&&box.querySelector(".fgs").scrollTop;bar();if(sh)box.querySelector(".fgs").scrollTop=y;place()},clear(){S={}},any:()=>G.some(on),forget(){W=new WeakMap()},drop(id){delete S[id];delete S[id+"_"]}}};
