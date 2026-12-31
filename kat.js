/* The clothes catalogue, kept away from the page. This file runs in a thread of its own (a Worker): it downloads the parts of the
   catalogue that a question needs, searches, filters, counts and sorts them, and hands the page only the things it is about to show.
   The page itself stays free to scroll and draw. engine/first.mjs runs the same code to prepare the first screen (data/first.json). */
(root=>{
const norm=s=>{s=String(s).toLowerCase();return(/[^\x00-\x7f]/.test(s)?s.normalize('NFKD').replace(/[\u0300-\u036f]/g,''):s).replace(/[’'`´®™]/g,'')};
const BASE=c=>{c=String(c||'').toLowerCase();for(const k of ['white','black','navy','grey','green','blue','cream','indigo'])if(c.includes(k))return k==='indigo'?'blue':k==='cream'?'white':k;return c.split(/[ /]/)[0]};
/* sizes as shops write them -> one spelling: g 0 clothes, 1 shoes, 2 jeans waist, 3 other */
const SZORD=['XXXS','XXS','XS','S','M','L','XL','XXL','3XL','4XL','5XL'];
const szMap=raw=>{let z=String(raw).trim().toUpperCase().replace(',','.').replace(/^2XL$/,'XXL').replace(/^XXXL$/,'3XL').replace(/^4XS$/,'XXXS');
 let m=z.match(/^W\s?(\d{2})(?!\d)/);if(m&&+m[1]>=20&&+m[1]<=60)return{g:2,k:'W'+m[1],o:+m[1]};
 if(SZORD.includes(z))return{g:0,k:z,o:SZORD.indexOf(z)};
 m=z.match(/^(\d{2})([⅓½⅔])$/);if(m)return{g:1,k:z,o:+m[1]+({'⅓':.33,'½':.5,'⅔':.67})[m[2]]};
 m=z.match(/^(\d{2})(?:\.(\d+))?$/);if(m){const n=+m[1],f=m[2]?+('0.'+m[2]):0;const fr=f<.2?'':f<.45?'⅓':f<.6?'½':'⅔';return{g:1,k:m[1]+fr,o:n+(fr==='⅓'?.33:fr==='½'?.5:fr==='⅔'?.67:0)}}
 return{g:3,k:String(raw),o:0}};
const promoOf=(shop,today)=>{const pr=shop&&shop.promo||{};if(!pr.code)return null;if(pr.expires&&pr.expires<today)return null;return pr};
/* the price as the page shows it: a working code taken off, delivery told separately (door() in index.html) */
const cost=(price,s,today)=>{const pr=promoOf(s,today);return pr&&pr.percent>0&&(!pr.minSpend||price>=pr.minSpend)?Math.round((price-Math.round(price*pr.percent)/100)*100)/100:Math.round(price*100)/100};
const lab=h=>{const [r,g,b]=(String(h).match(/\w\w/g)||['88','88','88']).map(x=>{const v=parseInt(x,16)/255;return v>.04045?((v+.055)/1.055)**2.4:v/12.92});
 const f=t=>t>.008856?Math.cbrt(t):7.787*t+16/116,x=f((r*.4124+g*.3576+b*.1805)/.95047),y=f(r*.2126+g*.7152+b*.0722),z=f((r*.0193+g*.1192+b*.9505)/1.08883);return[116*y-16,500*(x-y),200*(y-z)]};

/* ---------- the store ---------- */
let T={shops:{},catn:{},subn:{},clv:{},syn:{},grpof:{},today:''};
const PART=new Map(),BR=[],BRi=new Map(),CO=[],COi=new Map(),ZK=[],ZKi=new Map();
const intern=(a,m,k)=>{let i=m.get(k);if(i===undefined){i=a.length;a.push(k);m.set(k,i)}return i};
const col=c=>String(c||'').split('/').map(x=>T.clv[x.trim().toLowerCase()]||x).join(' / ');
const grpOf=(sub,cat)=>T.grpof[sub]||(cat==='shoes'?'apavi':'apgerbs');
const GEN={women:1,men:2,unisex:3,kids:4};
/* a part: its packed rows (engine/listpack.py) and a column of numbers for everything that filters, sorts or counts */
function add(name,d){const D=d.D,R=d.P,n=R.length,sh=D.shop.map(s=>T.shops[s]),br=D.brand.map(b=>intern(BR,BRi,b)),co=D.color.map(c=>intern(CO,COi,BASE(c)));
 const p={name,D,R,n,nsh:new Uint8Array(n),price:new Float64Array(n),bd:new Float64Array(n),d:new Uint8Array(n),br:new Int16Array(n),co:new Int16Array(n),gen:new Uint8Array(n),img:new Uint8Array(n),hay:null,sz:null};
 for(let j=0;j<n;j++){const r=R[j],w=worth(p,r,sh,0);p.nsh[j]=w.nsh;p.price[j]=w.price;p.bd[j]=w.bd;p.d[j]=w.d;p.br[j]=r[2]<0?-1:br[r[2]];p.co[j]=r[8]<0?-1:co[r[8]];p.gen[j]=r[7]<0?0:GEN[D.gender[r[7]]]||0;p.img[j]=r[11]>=0||r[12]?1:0}
 p.sh=sh;PART.set(name,p);return p}
const W={nsh:0,price:0,bd:0,d:0};
/* the best offer of a row, of all shops or only of the picked ones (only: a set of positions in the part's shop table) */
function worth(p,r,sh,only){let bd=Infinity,price=0,d=0,nsh=0;const seen=[];for(const o of r[15]){if(only&&!only.has(o[0]))continue;const t=cost(o[1],sh[o[0]],T.today);if(t<bd){bd=t;price=o[1]}
  if(o[2]&&o[1]<o[2]){const q=Math.round((1-o[1]/o[2])*100);if(q>d)d=q}if(!seen.includes(o[0])){seen.push(o[0]);nsh++}}W.nsh=nsh;W.price=price;W.bd=bd;W.d=d;return W}
/* sizes of a row as numbers: size*2, +1 when it can be bought now; offers are split by -1 */
function sizes(p){if(p.sz)return p.sz;const key=p.D.size.map(z=>intern(ZK,ZKi,szMap(z).k)),off=new Uint32Array(p.n+1),out=[],memo=new Map();
 for(let j=0;j<p.n;j++){off[j]=out.length;for(const o of p.R[j][15]){out.push(-1-o[0]);if(!o[4])continue;let a=memo.get(o[4]);if(!a){a=o[4].split(',').map(x=>x[0]==='-'?key[parseInt(x.slice(1),36)]*2:key[parseInt(x,36)]*2+1);memo.set(o[4],a)}for(const x of a)out.push(x)}}
 off[p.n]=out.length;return p.sz={off,v:Int16Array.from(out)}}
function hay(p){if(p.hay)return p.hay;const D=p.D,b=D.brand.map(norm),c=D.color.map(x=>norm(x+' '+col(x))),k=D.cat.map(x=>x+' '+norm(T.catn[x]||'')),s=D.sub.map(x=>norm(T.subn[x]||''));
 return p.hay=p.R.map(r=>(r[2]<0?'':b[r[2]])+' '+norm(r[3])+' '+(r[8]<0?'':c[r[8]])+' '+(r[10]?norm(r[10]):'')+' '+(r[4]<0?'':k[r[4]])+' '+(r[5]<0?'':s[r[5]])+' '+(r[13]?norm(r[13]):''))}
function item(p,j){const D=p.D,r=p.R[j],g=(t,i)=>i!=null&&i>=0?D[t][i]:undefined,o={id:r[0]},set=(k,v)=>{if(v!==undefined&&v!==null&&v!=='')o[k]=v};
 set('fam',typeof r[1]==='number'?r[0].slice(0,r[1]):r[1]);set('brand',g('brand',r[2]));set('name',r[3]);set('cat',g('cat',r[4]));set('sub',g('sub',r[5]));set('style',g('style',r[6]));set('gender',g('gender',r[7]));set('color',g('color',r[8]));
 const h=g('hex',r[9]);if(h)o.hex=h.split(',');set('code',r[10]);const b=g('img',r[11]);if(b||r[12])o.image=(b||'')+r[12];
 o.offers=r[15].map(x=>{const q={shop:D.shop[x[0]]};if(x[1]!=null)q.price=x[1];if(x[2]!=null)q.ref=x[2];const t=g('refType',x[3]);if(t)q.refType=t;
  if(x[4]){q.sizes={};x[4].split(',').forEach(z=>{const no=z[0]==='-';q.sizes[D.size[parseInt(no?z.slice(1):z,36)]]=!no})}if(x[5])q.inStock=x[5]===2;return q});return o}

/* ---------- a question ---------- */
const GRP=1,SUB=2,STY=4,GEND=8,MAX=16,BRA=32,COL=64,SAL=128,MUL=256,SIZ=512;
const words=q=>norm(q||'').split(/[^a-z0-9\-]+/).filter(Boolean).map(w=>T.syn[w]||w);
const score=(h,w)=>{let n=0;for(const x of w)if(h.includes(x))n++;return n/w.length};
/* q: the page's filters; names: the parts to look in; k: how many to hand back; c: count for the filter panel */
function ask(q,names,k,c,ph){/* things that have every word; only when there are none, those that have at least half of them */
 const w=words(q.q);if(w.length>1&&!names.some(nm=>PART.has(nm)&&hay(PART.get(nm)).some(h=>score(h,w)===1)))return look(q,names,k,c,ph,w,.5);return look(q,names,k,c,ph,w,1)}
function look(q,names,k,c,ph,w,min){const shopSet=q.shops&&q.shops.length?new Set(q.shops):null,fz=q.sizes&&q.sizes.length?q.sizes:null;
 const brand=q.brands&&q.brands.length?new Set(q.brands.map(b=>BRi.get(b))):null,colour=q.colors&&q.colors.length?new Set(q.colors.map(b=>COi.get(b))):null,gen=q.gender==='women'?1:q.gender==='men'?2:q.gender==='kids'?4:0;
 const C=c?{grp:{},sub:{},style:{},gender:{women:0,men:0,kids:0},brand:new Uint32Array(BR.length+1),color:new Uint32Array(CO.length+1),size:[],shop:{},multi:0}:null;
 let n=0;const H=[],less=(a,b)=>a.key<b.key||(a.key===b.key&&a.tie>b.tie),up=i=>{while(i){const f=(i-1)>>1;if(!less(H[i],H[f]))break;[H[i],H[f]]=[H[f],H[i]];i=f}},down=()=>{let i=0;for(;;){let m=i,l=2*i+1;if(l<H.length&&less(H[l],H[m]))m=l;if(l+1<H.length&&less(H[l+1],H[m]))m=l+1;if(m===i)break;[H[i],H[m]]=[H[m],H[i]];i=m}};
 for(const nm of names){const p=PART.get(nm);if(!p)continue;const D=p.D,only=shopSet?new Set(D.shop.map((s,i)=>shopSet.has(s)?i:-1).filter(i=>i>=0)):0,hs=w.length?hay(p):null,S=(fz||c)?sizes(p):null,want=fz?new Set(fz.map(z=>ZKi.get(z))):null;
  const cSh=c?new Uint32Array(D.shop.length):null,labs=ph?D.hex.map(h=>lab(h.split(',')[0])):null,seen=c?new Set():null;
  for(let j=0;j<p.n;j++){const r=p.R[j];let s=1;if(hs){s=score(hs[j],w);if(s<min)continue}
   let nsh=p.nsh[j],price=p.price[j],bd=p.bd[j],d=p.d[j],f=0,unk=false,none=false;
   const cat=r[4]<0?'':D.cat[r[4]],sub=r[5]<0?'':D.sub[r[5]],g=grpOf(sub,cat),sty=r[6]<0?'':D.style[r[6]];
   if((q.cat&&cat!==q.cat)||(q.grp&&g!==q.grp))f|=GRP;if(q.sub&&sub!==q.sub)f|=SUB;if(q.style&&sty!==q.style)f|=STY;if(gen&&!(p.gen[j]&gen&&(gen===4||p.gen[j]<4)))f|=GEND;
   if(brand&&!brand.has(p.br[j]))f|=BRA;if(colour&&!colour.has(p.co[j]))f|=COL;
   /* with shops picked, the count beside each shop still looks at every offer of the thing */
   if(c&&only){let e=f;if(q.max<400&&price>q.max)e|=MAX;if(q.sale&&!d)e|=SAL;if(q.multi&&nsh<2)e|=MUL;if(!e&&want&&szState(S,j,want,0)==='no')e|=SIZ;if(!e)shopsOf(r,cSh)}
   if(only){worth(p,r,p.sh,only);if(!W.nsh)none=true;nsh=W.nsh;price=W.price;bd=W.bd;d=W.d}if(none)continue;
   if(q.max<400&&price>q.max)f|=MAX;if(q.sale&&!d)f|=SAL;if(q.multi&&nsh<2)f|=MUL;
   if(want){const z=szState(S,j,want,only);if(z==='no')f|=SIZ;else unk=z==='unk'}
   if(C){if(!(f&~(GRP|SUB)))C.grp[g]=(C.grp[g]||0)+1;if(!(f&~SUB))C.sub[sub]=(C.sub[sub]||0)+1;if(!(f&~STY)&&sty)C.style[sty]=(C.style[sty]||0)+1;
    if(!(f&~GEND)){const e=p.gen[j];if(e===3){C.gender.women++;C.gender.men++}else if(e===1)C.gender.women++;else if(e===2)C.gender.men++;else if(e===4)C.gender.kids++}
    if(!(f&~BRA)&&p.br[j]>=0)C.brand[p.br[j]]++;if(!(f&~COL)&&p.co[j]>=0)C.color[p.co[j]]++;if(!(f&~MUL)&&nsh>1)C.multi++;
    if(!(f&~SIZ)){seen.clear();let on=true;for(let i=S.off[j];i<S.off[j+1];i++){const v=S.v[i];if(v<0){on=!only||only.has(-1-v);continue}if(on&&v&1)seen.add(v>>1)}for(const v of seen)C.size[v]=(C.size[v]||0)+1}
    if(!f&&!only)shopsOf(r,cSh)}
   if(f)continue;n++;
   let key;if(q.sort==='door')key=-bd;else if(q.sort==='disc')key=d*1e6-bd;else if(q.sort==='match'&&ph)key=-ph.de(r[0],labs[r[9]<0?0:r[9]]);else key=Math.round(s*1e3)*1e6+nsh*1e3+d;
   if(unk)key-=1e12;const tie=((j*40503)&65535)*32+(PORD.get(nm)||0);
   if(H.length<k){H.push({key,tie,p,j,unk});up(H.length-1)}else if(k&&(key>H[0].key||(key===H[0].key&&tie<H[0].tie))){H[0]={key,tie,p,j,unk};down()}}
  if(c)cSh.forEach((v,i)=>{if(v)C.shop[D.shop[i]]=(C.shop[D.shop[i]]||0)+v})}
 H.sort((a,b)=>b.key-a.key||a.tie-b.tie);
 const out={n,items:H.map(h=>{const o=item(h.p,h.j);if(fz)o.sz=h.unk?'unk':'ok';return o})};
 if(C){const m=(a,t)=>{const o={};a.forEach((v,i)=>{if(v&&t[i]!=null)o[t[i]]=v});return o};out.c={grp:C.grp,sub:C.sub,style:C.style,gender:C.gender,brand:m(C.brand,BR),color:m(C.color,CO),size:m(C.size,ZK),shop:C.shop,multi:C.multi}}
 return out}
const PORD=new Map();
const shopsOf=(r,a)=>{const o=r[15];for(let i=0;i<o.length;i++){let dup=false;for(let k=0;k<i;k++)if(o[k][0]===o[i][0])dup=true;if(!dup)a[o[i][0]]++}};
/* 'ok' the size can be bought, 'no' it cannot, 'unk' the shops say nothing about sizes */
function szState(S,j,want,only){let any=false,on=true;for(let i=S.off[j];i<S.off[j+1];i++){const v=S.v[i];if(v<0){on=!only||only.has(-1-v);continue}if(!on)continue;any=true;if(v&1&&want.has(v>>1))return'ok'}return any?'no':'unk'}

/* things like the ones looked at before: points for brand, kind, colour and family */
function like(q,names,k){const wd=words(q.words),skip=new Set(q.skip),all=[];for(const nm of names){const p=PART.get(nm);if(!p)continue;const D=p.D,b=D.brand.map(x=>q.b[norm(x)]||0),s=D.sub.map(x=>q.s[x]||0),c=D.color.map(x=>q.c[BASE(x)]||0),hs=wd.length?hay(p):null;
  for(let j=0;j<p.n;j++){const r=p.R[j];let v=(r[2]<0?0:b[r[2]])+(r[5]<0?0:s[r[5]])+(r[8]<0?0:c[r[8]]);if(v<3&&!hs)continue;if(hs)for(const w of wd)if(hs[j].includes(w))v+=2.5;if(v<3||skip.has(r[0]))continue;
   v+=Math.min(3,r[15].length-1)*.6+p.d[j]*.03+(p.img[j]?.5:0);all.push([v,p,j])}}
 all.sort((a,b)=>b[0]-a[0]||((a[2]*40503)&65535)-((b[2]*40503)&65535));const out=[],per={};for(const [,p,j] of all){const o=item(p,j),f='f:'+o.fam;if(per[f])continue;per[f]=1;const n=o.brand;if((per[n]=(per[n]||0)+1)>3)continue;out.push(o);if(out.length>=k)break}return out}

const KAT={norm,BASE,szMap,promoOf,cost,lab,words,score,add,ask,like,item,hay,PART,setup:t=>{T=Object.assign(T,t)},order:l=>l.forEach((n,i)=>PORD.set(n,i))};
root.KAT=KAT;

/* ---------- the thread ---------- */
if(typeof WorkerGlobalScope==='undefined'||!(root instanceof WorkerGlobalScope))return;
let MAN={},cur=null,PH=null,FY=null,cache=null,busy=0,said=0,timer=0;const queue=[],going=new Set(),bad=new Map(),CN='kaapa-parts-1';
const store=()=>cache||(cache=caches.open(CN).catch(()=>null));
/* a part is kept by the browser under its fingerprint: on the next visit only the parts that changed are downloaded */
async function fetchPart(nm){const h=MAN[nm][0],u='data/l/'+nm+'.json?h='+h,c=await store();let r=c&&await c.match(u).catch(()=>null);if(!r){r=await fetch(u);if(!r.ok)throw new Error(u+' '+r.status);if(c){const y=r.clone();c.keys().then(ks=>Promise.all(ks.filter(x=>x.url.includes('/data/l/'+nm+'.json')).map(x=>c.delete(x)))).then(()=>c.put(u,y)).catch(()=>{})}}
 return r.json()}
const has=nm=>PART.has(nm)&&PART.get(nm).h===MAN[nm][0];
function pump(){while(busy<4&&queue.length){const nm=queue.shift();if(!MAN[nm]||has(nm)||going.has(nm))continue;going.add(nm);busy++;const h=MAN[nm][0];
  fetchPart(nm).then(d=>{if(MAN[nm]&&MAN[nm][0]===h){add(nm,d).h=h;bad.delete(nm)}}).catch(()=>bad.set(nm,(bad.get(nm)||0)+1)).then(()=>{going.delete(nm);busy--;tell();pump()})}}
const want=(l,first)=>{const q=l.filter(n=>MAN[n]&&!has(n)&&!going.has(n)&&(bad.get(n)||0)<3);for(const n of q){const i=queue.indexOf(n);if(i>=0)queue.splice(i,1)}first?queue.unshift(...q):queue.push(...q);pump()};
function needs(q){const all=Object.keys(MAN);if(q.sub&&MAN[q.sub])return[q.sub];if(q.grp)return all.filter(n=>(T.grpof[n]||'')===q.grp);
 /* a search: the kinds of things its words name come first */const w=words(q.q);if(!w.length)return all;const first=n=>{const h=norm(T.subn[n]||'')+' '+n;return w.some(x=>x.length>3&&h.includes(x.slice(0,Math.max(4,x.length-2))))?0:1};return all.sort((a,b)=>first(a)-first(b)||(MAN[b][1]-MAN[a][1]))}
function tell(){if(FY){const l=needsLike(FY);if(l.every(n=>has(n)||(bad.get(n)||0)>=3)){const q=FY;FY=null;postMessage({t:'fy',id:q.id,items:like(q,l.filter(has),q.k)})}}
 if(!cur)return;const l=needs(cur.q),got=l.filter(has),lost=l.filter(n=>(bad.get(n)||0)>=3),done=got.length+lost.length===l.length,now=performance.now();clearTimeout(timer);
 if(lost.length===l.length&&l.length){postMessage({t:'e',id:cur.id});cur=null;return}
 if(!done&&(!got.length||now-said<450)){if(got.length)timer=setTimeout(tell,450-(now-said));return}
 const all=Object.keys(MAN).every(has);if(done&&cur.sent&&(!cur.bg||!all||cur.full))return;
 const r=ask(cur.q,got,done?cur.k:Math.min(cur.k,48),done&&cur.c||0,PH);said=performance.now();
 postMessage({t:'r',id:cur.id,done,all,have:all?null:Object.keys(MAN).filter(has),...r,re:!!cur.sent});if(done){cur.sent=true;cur.full=all;if(cur.bg&&!all)want(Object.keys(MAN))}}
/* fingerprints of the product photos, for the photo search */
let VP=null;const get=(u,k)=>fetch(u,{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error(u);return r[k]()});
const vecs=()=>VP||(VP=Promise.all([get('data/vec.json','json'),get('data/vec.bin','arrayBuffer')]).then(([m,b])=>{const v=new Int8Array(b);if(!m.ids||!m.ids.length||v.length!==m.ids.length*m.dim)throw new Error('vec');return{ids:m.ids,dim:m.dim,v}}).catch(e=>{VP=null;throw e}));
const needsLike=q=>Object.keys(q.s).sort((a,b)=>q.s[b]-q.s[a]).filter(n=>MAN[n]).slice(0,q.lim||3);
root.onmessage=e=>{const m=e.data;
 if(m.t==='init'){T=Object.assign(T,m.T);MAN=m.man;KAT.order(Object.keys(MAN));if(m.again){PART.clear()}for(const p of PART.keys())if(!MAN[p])PART.delete(p);if(cur){cur.sent=false;queue.length=0;want(needs(cur.q),true);tell()}}
 else if(m.t==='q'){cur=m;said=0;queue.length=0;const l=needs(m.q);l.forEach(n=>bad.delete(n));want(l,true);tell()}
 else if(m.t==='warm')want(m.names||Object.keys(MAN));
 else if(m.t==='fy'){FY=m;want(needsLike(m));tell()}
 else if(m.t==='photo'){PH=null;const L=m.lab;if(!L)return;const by=S=>({de:(id,l)=>{const de=Math.sqrt((L[0]-l[0])**2+(L[1]-l[1])**2+(L[2]-l[2])**2);if(!S)return de;const s=S.get(id);return s===undefined?900+de:(1-s)*100+de*.06}});
  (m.emb?vecs().then(V=>{const e=m.emb;let n=0;for(const x of e)n+=x*x;n=(Math.sqrt(n)||1)*127;const S=new Map();for(let i=0;i<V.ids.length;i++){let s=0;const o=i*V.dim;for(let j=0;j<V.dim;j++)s+=e[j]*V.v[o+j];S.set(V.ids[i],s/n)}return S}).catch(()=>null):Promise.resolve(null)).then(S=>{PH=by(S&&S.size?S:null);postMessage({t:'ph'})})}};
})(typeof self!=='undefined'?self:globalThis);
