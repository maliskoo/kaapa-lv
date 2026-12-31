/* The page's side of the rail at the top of the clothes page: size, pointer, product. The cloth itself is in cloth.js, in a thread of its own where that works. */
(()=>{const S=document.getElementById("dress");if(!S)return;const cv=S.querySelector("canvas"),hero=S.closest(".hero")||S,here=document.currentScript?document.currentScript.src:"rail.js",CORE=here.replace(/rail\.js.*$/,"cloth.js?v=1");
let A=null,seen=true;const slim=p=>p&&{sub:p.sub,color:p.color,hex:p.hex},box=()=>({w:S.clientWidth,h:S.clientHeight,d:devicePixelRatio||1,cx:+getComputedStyle(S).getPropertyValue("--cx")||.44});
const how=()=>({...box(),small:innerWidth<900,still:matchMedia("(prefers-reduced-motion:reduce)").matches,film:window.DRESS,keep:window.KEEP,first:slim(window.__hp),go:seen});
const say=w=>{if(w==="on")S.classList.add("on");else if(w==="off"||w==="calm")S.classList.add(w)};
const near=()=>{const s=document.createElement("script");s.src=CORE;s.onload=()=>{A=kaapaCloth(cv,how(),say)};s.onerror=()=>say("off");document.head.appendChild(s)};
const far=()=>{let w;try{w=new Worker(CORE)}catch(e){return near()}w.onerror=()=>{if(!A)near()};w.onmessage=e=>{if(e.data==="can"){const o=cv.transferControlToOffscreen();w.postMessage({cv:o,how:how()},[o]);A=new Proxy({},{get:(_,k)=>(...a)=>w.postMessage([k,...a])})}else if(e.data==="cannot"){w.terminate();near()}else say(e.data)}};
if(!window.DRESS&&!window.KEEP&&window.Worker&&cv.transferControlToOffscreen)far();else near();
/* the page calls this with every product it puts on the card */
window.kaapaDress=p=>{if(A)A.show(slim(p))};
if(window.DRESS||window.KEEP)return;
hero.addEventListener("pointermove",e=>{if(!A||!seen)return;const b=cv.getBoundingClientRect(),h=hero.getBoundingClientRect();A.wind(e.clientX-b.left,b.bottom-e.clientY,(e.clientX-h.left)/h.width*2-1)},{passive:true});
hero.addEventListener("pointerleave",()=>A&&A.calm());S.addEventListener("click",()=>A&&A.gust());
new IntersectionObserver(e=>{seen=e[e.length-1].isIntersecting;if(A)A.go(seen)}).observe(S);
let t=0;new ResizeObserver(()=>{clearTimeout(t);t=setTimeout(()=>A&&A.size(box()),60)}).observe(S)})();
