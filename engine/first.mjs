/* Prepares data/start.json, the first screen of the clothes page, with the page's own search code (kat.js):
   what the filter panel counts with nothing chosen, the first 144 things, price drops, pictures for the categories.
   webdata.py runs it and gives the head of the file on standard input. */
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';import {createRequire} from 'node:module';import {execFileSync} from 'node:child_process';
const ROOT=path.dirname(path.dirname(fileURLToPath(import.meta.url))),J=f=>JSON.parse(fs.readFileSync(path.join(ROOT,f),'utf8')),head=JSON.parse(fs.readFileSync(0,'utf8'));
createRequire(import.meta.url)(path.join(ROOT,'kat.js'));const K=globalThis.KAT;
/* the page's own word lists */
const page=f=>{const s=fs.readFileSync(path.join(ROOT,f),'utf8'),get=n=>{const m=s.match(new RegExp('(?:const |,)'+n+'=(\\{[\\s\\S]*?\\}|\\[\\[[\\s\\S]*?\\]\\]\\])[;,]'));if(!m)throw new Error(f+': '+n);return(0,eval)('('+m[1]+')')};
 const pool=s.match(/const POOL=LANG==='lv'\?(\[[\s\S]*?\])\s*:(\[[\s\S]*?\]);/);const clv0=()=>/const CLV=/.test(s)?get('CLV'):{};return{catn:get('CATN'),subn:get('SUBN'),clv:clv0(),syn:get('SYN'),subg:get('SUBG'),pool:[(0,eval)(pool[1]),(0,eval)(pool[2])]}};
const lv=page('index.html'),shops=Object.fromEntries(J('data/shops.json').shops.map(s=>[s.id,s])),grpof={};lv.subg.forEach(([g,,l])=>l.forEach(k=>grpof[k]=g));
const setup=t=>K.setup({shops,catn:t.catn,subn:t.subn,clv:t.clv,syn:t.syn,grpof,today:head.updated});
setup(lv);const names=Object.keys(head.parts).sort((a,b)=>head.parts[b][1]-head.parts[a][1]);K.order(names);for(const n of names)K.add(n,J('data/l/'+n+'.json'));
const q=(o,l=names,k=144,c=false)=>K.ask({max:400,sort:'pop',...o},l,k,c),keep=new Map(),put=l=>l.map(p=>{keep.set(p.id,p);return p.id}),nsh=p=>new Set(p.offers.map(o=>o.shop)).size;
/* a mixed first page: the most compared things, every second one for women */
const all=q({},names,400,true),wom=q({gender:'women'},names,400).items.filter(p=>p.image&&p.cat!=='shoes'),pic=all.items.filter(p=>p.image),grid=[],used=new Set();
for(let i=0,a=0,b=0;grid.length<144&&(a<pic.length||b<wom.length);i++){const l=i%3===2?wom:pic;let p;while((p=l[l===wom?b++:a++])&&used.has(p.id));if(!p)continue;used.add(p.id);grid.push(p)}
const out={k:3,updated:head.updated,built:head.built,n:head.n,parts:Object.fromEntries(names.map(n=>[n,head.parts[n]])),base:{n:all.n,ids:put(grid),c:all.c}};
/* pictures for the category tiles: well compared things whose name says what they are */
const NAME={kleitas:/kleit|dress/i,jakas:/jaka|jacket|puffer|parka|mētel|coat/i,dzemperi:/džemper|hood|hūdij|sweat|crew/i,dzinsi:/džins|jean|denim|50[0-9]|51[0-9]/i,zabaki:/zābak|boot/i,somas:/soma|bag|pack|mugur/i,tkrekli:/krekl|tee|shirt/i};
out.cats={};for(const k of ['kleitas','jakas','dzemperi','dzinsi','kedas','zabaki','somas','tkrekli'])if(head.parts[k]){const l=q({sub:k},[k],600).items.filter(p=>p.image),y=l.filter(p=>!NAME[k]||NAME[k].test(p.name));out.cats[k]=put([...y,...l.filter(p=>!y.includes(p))].slice(0,8))}
{const fam=new Set(),l=[];for(const p of q({sort:'disc',sale:true},names,400).items){if(!p.image||fam.has(p.fam))continue;fam.add(p.fam);l.push(p);if(l.length===7)break}out.deals=put(l)}
/* what may hang on the rail at the top, by kind */
const HK=[['kedas',/./],['kleitas',/kleit|dress/i],['dzinsi',/^(?!.*(svārk|šort|jaka|skirt|short)).*$/i],['cepures',/beanie/i],['sorti',/^(?!.*(boks|box|peld|swim|veļa)).*$/i],['dzemperi',/./],['tkrekli',/^(?!.*(veļa|topiņ|krūštur|bra\b)).*$/i],['skriesana',/./]];
out.hero=HK.map(([k,re])=>{if(!head.parts[k])return[];const l=q({sub:k,multi:true},[k],300).items.filter(p=>p.image&&re.test(p.name));return put(l.filter(p=>nsh(p)===nsh(l[0])).slice(0,12))});
/* examples under the photo search */
for(const id of ['af1w','l501cym','nupn','chaseb'])for(const p of K.PART.values()){const j=p.R.findIndex(r=>r[0]===id);if(j>=0)put([K.item(p,j)])}
/* search suggestions that really find something */
const finds=t=>{const w=K.words(t);for(const p of K.PART.values())if(K.hay(p).some(h=>K.score(h,w)>=.75))return true;return false};
out.ok={lv:lv.pool[0].filter(finds)};
try{const en=page('en.html');for(const p of K.PART.values())p.hay=null;setup(en);out.ok.en=en.pool[1].filter(finds)}catch(e){console.error('en.html: '+e.message)}
/* packed like the parts */
const tmp=path.join(ROOT,'data','start.json');fs.writeFileSync(tmp,JSON.stringify([...keep.values()]));
const packed=JSON.parse(execFileSync('python3',['-c','import json,sys;sys.path.insert(0,sys.argv[1]);import listpack;print(json.dumps(listpack.pack(json.load(open(sys.argv[2],encoding="utf-8"))),ensure_ascii=False,separators=(",",":")))',path.join(ROOT,'engine'),tmp],{encoding:'utf8',maxBuffer:1<<28}));
Object.assign(out,{D:packed.D,P:packed.P});fs.writeFileSync(tmp,JSON.stringify(out));
console.log(`start.json: ${keep.size} things, ${(fs.statSync(tmp).size/1e3).toFixed(0)} KB, ${names.length} parts, suggestions ${out.ok.lv.length}/${(out.ok.en||[]).length}`);
