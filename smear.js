/* Beauty page, second line of the headline: the word sits on a swatch of the thing itself. Lipstick for lips, wet varnish for nails, crushed powder
   for eyelids, cream for cheeks. Each new swatch is drawn over the last one; the light follows the pointer, and a shade picked in the palette is used for the swatch. */
(()=>{const cv=document.getElementById("smr");if(!cv)return;const h1=cv.closest("h1"),w1=document.getElementById("sw1"),w2=document.getElementById("sw2"),RM=matchMedia("(prefers-reduced-motion:reduce)").matches;let g=null;try{g=cv.getContext("webgl2",{alpha:true,premultipliedAlpha:true,antialias:false,powerPreference:"low-power",preserveDrawingBuffer:!!window.KEEP})}catch(e){}if(!g||!w1)return;
/* kind: 0 lipstick, 1 varnish, 2 powder, 3 glitter varnish, 4 cream, 5 mascara */
const WORDS=[["lūpām",0,"#a80f2b"],["nagiem",1,"#7a0f3e"],["acīm",2,"#8a4322"],["vaigiem",4,"#b2405a"],["skropstām",5,"#1d1216"],["nagiem",3,"#7d1a52"]];
/* Small programs, one for each kind, made in the background: one big program froze Windows browsers for seconds.
   First the depth of the stuff goes into a picture (HS), then it is lit (SS), so the depth is worked out once for a pixel */
const HEAD=k=>`#version 300 es
#define K ${k}
precision highp float;precision highp int;precision highp sampler2D;out vec4 O;uniform vec2 R;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return nz(p)*.52+nz(p*2.03+7.)*.27+nz(p*4.1+3.)*.14+nz(p*8.3+1.)*.07;}
`,HS=`uniform float L,S,E;
/* x along the stroke (heights of the line), y across; L length; E: where the applicator is now */
float hgt(vec2 q,float L,float s,float e){float y=q.y-.5+.030*sin(q.x*1.5+s*5.)+.018*sin(q.x*3.7+s*9.);float hw=.395+.018*sin(q.x*2.3+s*3.);float ay=hw-abs(y);
#if K==0
float br=nz(vec2(y*34.+s*9.,q.x*.5)),br2=nz(vec2(y*90.+s*3.,q.x*1.1));float x0=q.x-.05-.10*br-.03*br2-.25*y*y,x1=min(L,e)-.02-(.26*br+.16*br2)*step(L-.01,e)-.10*abs(y)-q.x;float ed=min(min(ay+(fb(vec2(q.x*5.,s*7.+sign(y)*3.))-.5)*.035,x0),x1);float b=smoothstep(0.,.045,ed);
  float gr=fb(vec2(q.x*1.1+s,y*30.))*.60+fb(vec2(q.x*2.6+s,y*85.))*.40;float rim=exp(-pow((ed-.045)/.030,2.));float skip=smoothstep(.30,.62,gr+.55*smoothstep(1.3,.2,x1)*-.6+.22);return b*(.040+.060*gr+.032*rim+.03*exp(-x0*9.))*mix(.25,1.,skip);
#elif K==1||K==3
float X=clamp(q.x,.42,min(L,e)-.40);float cy=.5-(.030*sin(X*1.5+s*5.)+.018*sin(X*3.7+s*9.));float d=hw+.012*sin(q.x*7.+s)-length(vec2(q.x-X,(q.y-cy)));float u=clamp(d/.17,0.,1.);float m=sqrt(1.-(1.-u)*(1.-u));return m*(.105+.018*sin(q.x*2.1+s*4.)*u+.012*nz(q*vec2(2.2,3.)+s*5.)*u+.030*exp(-pow((q.x-min(L,e)+.45)/.30,2.))*u);
#elif K==2
float x0=q.x-.06-.16*nz(vec2(y*22.,s*3.)),x1=min(L,e)-.05-.34*nz(vec2(y*26.+4.,s*5.))-q.x;float ed=min(min(ay-.02,x0),x1)+(fb(q*9.+s*9.)-.5)*.10+(nz(q*42.)-.5)*.045;float b=smoothstep(0.,.05,ed);float cl=fb(q*14.+s*3.);float gg=nz(q*70.)*.5+nz(q*150.)*.5;float h=b*(.030+.050*cl*cl*1.6+.018*gg);
  vec2 c=q*15.+s*7.;vec2 i=floor(c);vec2 r=vec2(h1(i),h1(i+19.));vec2 f=fract(c)-.5-(r-.5)*.6;float sz=.10+.24*h1(i+7.);float near=smoothstep(-.16,-.01,min(min(ay,q.x-.02),min(L,e)+.04-q.x));h=max(h,step(.66,h1(i+3.))*near*max(0.,sz*sz-dot(f,f))*.9*(1.-b*.6));return h;
#elif K==4
float x0=q.x-.05-.16*(1.-cos(y*3.4)),x1=min(L,e)-.04-.22*(1.-cos(y*3.8))-q.x;float ed=min(min(ay,x0),x1)+(fb(vec2(q.x*2.6,q.y*4.)+s)-.5)*.05;float b=smoothstep(0.,.085,ed);float sw=fb(vec2(q.x*.9+.35*sin(y*7.),y*9.+.5*sin(q.x*2.2))+s*3.);return b*(.050+.075*sw+.022*exp(-pow((ed-.07)/.05,2.)));
#else
/* mascara: the comb of the brush */ float x0=q.x-.05-.07*nz(vec2(y*60.,s)),x1=min(L,e)-.02-.50*nz(vec2(y*58.,s+3.))*nz(vec2(y*23.,s+8.))-q.x;float ed=min(min(ay+(nz(vec2(q.x*8.,sign(y)))-.5)*.03,x0),x1);float b=smoothstep(0.,.022,ed);float c=.5+.5*sin((y+.010*sin(q.x*5.))*150.);float cl=fb(vec2(q.x*5.,y*40.));return b*(.030+.040*c*smoothstep(.2,.6,cl)+.030*cl);
#endif
}
void main(){float h=L<.2?0.:clamp(hgt(gl_FragCoord.xy/R.y-vec2(.055,0.),L,S,E)*4.,0.,1.);float v=floor(h*65535.+.5);O=vec4(floor(v/256.)/255.,mod(v,256.)/255.,0.,1.);}`,
SS=`uniform sampler2D T;uniform vec3 col;uniform vec2 LP;uniform float X,A;
float hh(vec2 q){ivec2 i=clamp(ivec2((q+vec2(.055,0.))*R.y),ivec2(0),ivec2(R)-1);vec2 v=texelFetch(T,i,0).rg;return (v.x*65280.+v.y*255.)/65535.*.25;}
vec3 room(vec3 r,vec2 l){vec2 p=vec2(r.x-l.x*.30+.16,r.y-.34-l.y*.16);float a=smoothstep(.21,.15,abs(p.x+p.y*.12))*smoothstep(.17,.11,abs(p.y));a*=1.-.55*smoothstep(.022,.010,abs(p.x+p.y*.12));float b=smoothstep(.16,.02,abs(r.x-.62))*smoothstep(-.6,.2,r.y);float c=smoothstep(.30,.75,-r.y);return vec3(.30,.17,.21)*(.55+.5*r.y)+vec3(1.9,1.82,1.80)*a+vec3(.60,.50,.56)*b+vec3(.55,.30,.38)*c*.5;}
/* A: 1 the new stroke, 0 the old one, wiped off and pushed ahead of the applicator at X */
void main(){vec2 p=gl_FragCoord.xy/R.y-vec2(.055,0.),q=p;float x=p.x-X,k=1.;if(A<.5){if(x>0.)q.x-=exp(-x*7.)*.20;else{float gone=smoothstep(-.55,-.05,x);k=gone*step(.5*(1.-gone),nz(vec2(p.x*2.5,p.y*70.)));}}
 float h=hh(q);
#if K==2
 const float t=.006,bump=.60;
#elif K==0
 const float t=.007,bump=.95;
#elif K==4
 const float t=.010,bump=1.05;
#elif K==5
 const float t=.010,bump=.90;
#else
 const float t=.010,bump=1.10;
#endif
 float al=smoothstep(t*.25,t*1.3,h);if(al*k<.003){O=vec4(0.);return;}
 vec2 a=vec2(1./R.y,0.);vec2 gr=(vec2(hh(q+a)-hh(q-a),hh(q+a.yx)-hh(q-a.yx))*.4/2.+vec2(hh(q+2.*a)-hh(q-2.*a),hh(q+2.*a.yx)-hh(q-2.*a.yx))*.6/4.)*R.y;
 vec3 n=normalize(vec3(-gr*bump,1.)),Lt=normalize(vec3(LP.x*.8-.40,LP.y*.5+.62,.68)),v=vec3(0.,0.,1.),hv=normalize(Lt+v);float l=max(dot(n,Lt),0.),nh=max(dot(n,hv),0.);vec3 r=reflect(-v,n);float fr=pow(1.-max(n.z,0.),3.);vec3 c;
#if K==0
 c=col*(.24+.98*l)+mix(col,vec3(1.),.35)*pow(nh,34.)*.26+room(r,LP)*(.030+.20*fr);
#elif K==1
 c=col*(.42+.72*l)*(.85+2.4*h)+room(r,LP)*(.13+.70*fr);
#elif K==2
 {float g=nz(q*190.);c=col*(.30+1.02*l)*(.78+.44*g);for(int j=0;j<2;j++){float m=90.+60.*float(j);vec2 i=floor(q*m),f=fract(q*m)-.5;vec2 z=vec2(h1(i+float(j)*5.),h1(i+31.));float tw=pow(max(0.,sin(z.x*28.+LP.x*5.+LP.y*4.)),20.);c+=mix(col,vec3(1.,.84,.62),.75)*step(.70,z.y)*tw*smoothstep(.42,.08,length(f))*1.7;}c+=col*pow(nh,8.)*.25;}
#elif K==3
 {vec3 b=col*(.30+.5*l);for(int j=0;j<3;j++){float m=24.+15.*float(j);vec2 q2=q*m+float(j)*13.7+n.xy*(1.+float(j));vec2 i=floor(q2),f=fract(q2)-.5;vec2 z=vec2(h1(i+3.),h1(i+77.));vec3 fn=normalize(vec3((z-.5)*1.0,1.));float gl=pow(max(dot(normalize(fn+n*.5),hv),0.),60.);float a=step(.50,h1(i+5.))*smoothstep(.45,.36,max(abs(f.x*.87+f.y*.5),abs(f.y)));vec3 hc=mix(col*1.5+.06,.5+.45*cos(6.283*(z.x+vec3(0.,.33,.67))),.22);b=mix(b,hc*(.25+.85*l),a*.55);b+=mix(vec3(1.),hc,.35)*gl*a*1.5;}c=b+room(r,LP)*(.10+.65*fr);}
#elif K==4
 c=col*(.36+.88*l)+mix(col,vec3(1.),.6)*pow(nh,16.)*.16+room(r,LP)*(.022+.16*fr);
#else
 c=col*(.40+1.0*l)+room(r,LP)*(.055+.25*fr)+vec3(.9,.8,.85)*pow(nh,60.)*.22;
#endif
 c=c*(1.+c*.10)/(1.+c*.42);O=vec4(pow(max(c,0.),vec3(1./2.2))*al,al)*k;}`,
SH=`uniform sampler2D T,T2;uniform float X;
float hh(sampler2D s,vec2 q){ivec2 i=clamp(ivec2((q+vec2(.055,0.))*R.y),ivec2(0),ivec2(R)-1);vec2 v=texelFetch(s,i,0).rg;return (v.x*65280.+v.y*255.)/65535.*.25;}
void main(){vec2 p=gl_FragCoord.xy/R.y-vec2(.055,0.)+vec2(-.020,.030);float h=p.x>X?hh(T2,p):hh(T,p);float s=smoothstep(.002,.05,h)*.26;O=vec4(vec3(.24,.03,.10)*s,s);}`;
const px=g.getExtension("KHR_parallel_shader_compile"),PR={},comp=(t,c)=>{const o=g.createShader(t);g.shaderSource(o,c);g.compileShader(o);return o},VX=comp(g.VERTEX_SHADER,"#version 300 es\nin vec2 p;void main(){gl_Position=vec4(p,0.,1.);}");
/* ask for a program; it is usable once ok() says so, and nothing waits for it */
const want=(n,k,c)=>PR[n]||(()=>{const p=g.createProgram();g.attachShader(p,VX);g.attachShader(p,comp(g.FRAGMENT_SHADER,HEAD(k)+c));g.bindAttribLocation(p,0,"p");g.linkProgram(p);return PR[n]={p,u:null,bad:false}})(),
ok=q=>{if(q.u)return true;if(q.bad||px&&!g.getProgramParameter(q.p,px.COMPLETION_STATUS_KHR))return false;if(!g.getProgramParameter(q.p,g.LINK_STATUS)){q.bad=true;return false}q.u={};for(let i=0,n=g.getProgramParameter(q.p,g.ACTIVE_UNIFORMS);i<n;i++){const m=g.getActiveUniform(q.p,i).name;q.u[m]=g.getUniformLocation(q.p,m)}return true},
ask=k=>[want("h"+(k===3?1:k),k===3?1:k,HS),want("s"+k,k,SS),want("sh",0,SH)],ready=k=>ask(k).every(ok);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const TX=[0,1].map(()=>({t:g.createTexture(),f:g.createFramebuffer(),key:""}));
let W=0,H=0,hh=90,a=WORDS[0],b=WORDS[0],ph=1,t0=0,vis=true,raf=0,timer=0,wi=0,mine=null,lx=-.1,ly=.2,tx=-.1,ty=.2,la=0,lb=0,sa=.3,sb=.7;
const lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
/* white words must stay readable: pale shades get deeper */
const deep=h=>{let c=lin(h);for(let i=0;i<40;i++){const l=c[0]*.2126+c[1]*.7152+c[2]*.0722;if(l<.125)break;c=c.map(v=>v*.93)}return"#"+c.map(v=>Math.round(Math.pow(v,1/2.2)*255).toString(16).padStart(2,"0")).join("")};
const len=e=>(e.offsetLeft+e.offsetWidth+hh*.34)/hh;
function size(){const d=Math.min(devicePixelRatio||1,2),w=cv.clientWidth;hh=cv.clientHeight;W=Math.round(w*d);H=Math.round(hh*d);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H;for(const o of TX){o.key="";g.bindTexture(g.TEXTURE_2D,o.t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA8,W,H,0,g.RGBA,g.UNSIGNED_BYTE,null);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);g.bindFramebuffer(g.FRAMEBUFFER,o.f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,o.t,0)}}lb=len(w2);if(ph>=1)la=lb}
const depth=(o,k,L,S,E)=>{const key=[k===3?1:k,L.toFixed(3),S,E].join();if(o.key===key)return;o.key=key;const q=PR["h"+(k===3?1:k)];g.bindFramebuffer(g.FRAMEBUFFER,o.f);g.useProgram(q.p);g.uniform2f(q.u.R,W,H);g.uniform1f(q.u.L,L);g.uniform1f(q.u.S,S);g.uniform1f(q.u.E,E);g.drawArrays(g.TRIANGLES,0,3)},
lit=(o,k,c,A,X)=>{const q=PR["s"+k];g.useProgram(q.p);g.bindTexture(g.TEXTURE_2D,o.t);g.uniform2f(q.u.R,W,H);g.uniform3fv(q.u.col,lin(c));g.uniform2f(q.u.LP,lx,ly);g.uniform1f(q.u.X,X);g.uniform1f(q.u.A,A);g.drawArrays(g.TRIANGLES,0,3)};
function draw(){if(!ready(b[1])||ph<1&&!ready(a[1]))return;const X=ph>=1?1e3:ph*(lb+.55);g.viewport(0,0,W,H);g.disable(g.BLEND);g.activeTexture(g.TEXTURE0);depth(TX[1],b[1],lb,sb,X);if(ph<1)depth(TX[0],a[1],la,sa,1e3);
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
 const q=PR.sh;g.useProgram(q.p);g.uniform2f(q.u.R,W,H);g.uniform1f(q.u.X,X);g.uniform1i(q.u.T,0);g.uniform1i(q.u.T2,1);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,TX[0].t);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,TX[1].t);g.drawArrays(g.TRIANGLES,0,3);
 if(ph<1)lit(TX[0],a[1],a[2],0,X);lit(TX[1],b[1],b[2],1,X);
 const e=ph*(lb+.55)*hh;if(ph>=1){w2.style.clipPath="none";w1.style.visibility="hidden"}else{w1.style.visibility="visible";w2.style.clipPath=`inset(-20% calc(100% - ${Math.max(0,e-w2.offsetLeft-hh*.22)}px) -20% -5%)`;w1.style.clipPath=`inset(-20% -5% -20% ${Math.max(0,e-w1.offsetLeft)}px)`}}
function loop(){raf=0;if(!vis)return;lx+=(tx-lx)*.10;ly+=(ty-ly)*.10;if(ph<1){const k=Math.min(1,(performance.now()-t0)/980);ph=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;if(k>=1)ph=1}draw();if(ph<1||Math.abs(tx-lx)+Math.abs(ty-ly)>.004)raf=requestAnimationFrame(loop)}
const kick=()=>{if(!raf)raf=requestAnimationFrame(loop)};
function go(n){a=b;b=n;la=lb;sa=sb;sb=Math.random();w1.textContent=a[0];w2.textContent=b[0];lb=len(w2);if(RM){ph=1;draw();return}ph=0;t0=performance.now();draw();kick()}
function plan(ms){clearTimeout(timer);timer=setTimeout(()=>{if(document.hidden||!vis)return plan(900);const w=WORDS[(wi+1)%WORDS.length];if(!ready(w[1]))return plan(400);wi=(wi+1)%WORDS.length;setTimeout(()=>ask(WORDS[(wi+1)%WORDS.length][1]),1400);go([w[0],w[1],mine||w[2]]);plan(4200)},ms)}
window.kaapaShade=h=>{if(!/^#[0-9a-f]{6}$/i.test(h||""))return;mine=deep(h);go([b[0],b[1],mine]);plan(5200)};
let tries=0;const start=()=>{if(!ready(0)){if(PR.s0.bad||PR.h0.bad||++tries>600)return;return setTimeout(start,window.KEEP?20:60)}if(window.KEEP){if(![1,2,3,4,5].map(ready).every(Boolean))return setTimeout(start,20)}else setTimeout(()=>ask(WORDS[1][1]),900);h1.classList.add("on");w2.textContent=WORDS[0][0];size();if(window.KEEP){window.smearDraw=(o,n,p,x,y)=>{a=o;b=n;w1.textContent=o[0];w2.textContent=n[0];size();la=len(w1);lb=len(w2);ph=p;lx=x;ly=y;draw();g.finish()};window.smearReady=true;return}draw();if(!RM)plan(3400);
 if(matchMedia("(hover:hover)").matches)document.querySelector(".top").addEventListener("pointermove",e=>{const q=cv.getBoundingClientRect();tx=Math.max(-1.2,Math.min(1.2,(e.clientX-q.left)/q.width*2-1));ty=Math.max(-1,Math.min(1,1-(e.clientY-q.top)/q.height*.4));kick()});
 new ResizeObserver(()=>{const w=W,h=H;size();if(w!==W||h!==H)draw()}).observe(h1);new IntersectionObserver(e=>{vis=e[0].isIntersecting;if(vis)kick()}).observe(cv)};
(document.fonts?document.fonts.load('800 60px Unbounded',"āēīū").catch(()=>0):Promise.resolve()).then(start);cv.addEventListener("webglcontextlost",e=>{e.preventDefault();vis=false;clearTimeout(timer);h1.classList.remove("on")})})();
