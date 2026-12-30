/* A dress on a rail at the top of the clothes page. The cloth is worked out live (a tube of points and threads hung on two straps),
   answers the pointer, and changes its material with every product shown beside it. */
(()=>{const S=document.getElementById("dress");if(!S)return;const cv=S.querySelector("canvas"),hero=S.closest(".hero")||S,RM=matchMedia("(prefers-reduced-motion:reduce)").matches;let g=null;try{g=cv.getContext("webgl2",{alpha:true,premultipliedAlpha:true,antialias:true,powerPreference:"low-power",preserveDrawingBuffer:!!window.KEEP})}catch(e){}
const off=()=>{S.classList.add("off")};if(!g)return off();
const FILM=window.DRESS,small=!FILM&&innerWidth<900,NX=FILM?FILM.nx:small?52:80,NY=FILM?FILM.ny:small?44:64,LEN=.86,N=NX*NY;
/* ---------- cut of the dress: girth at every height ---------- */
const girth=v=>{const k=[[0,.93],[.10,.96],[.32,.84],[.54,1.08],[.78,1.46],[1,1.92]];for(let i=1;i<k.length;i++)if(v<=k[i][0]){let t=(v-k[i-1][0])/(k[i][0]-k[i-1][0]);t=t*t*(3-2*t);return k[i-1][1]+(k[i][1]-k[i-1][1])*t}return 1.92};
const X=new Float32Array(N*3),Q=new Float32Array(N*3),W=new Float32Array(N).fill(1),id=(i,j)=>j*NX+((i%NX)+NX)%NX;
/* the neckline dips between the straps: the top row starts lower at the middle of the front */
const top=i=>{const a=i/NX,f=Math.cos((a-.25)*2*Math.PI);return .02+.085*Math.pow(Math.max(0,f),2.2)-.0+.05*Math.pow(Math.max(0,-f),2)};
const HANG=[0,.0],ST=[.080,.420,.590,.910],HW=.175;                                       // strap places on the girth: front left, front right, back right, back left
const pinI=ST.map(a=>Math.round((a-.0)*NX));
for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const v=j/(NY-1),a=i/NX*2*Math.PI,c=girth(v),k=id(i,j)*3,y=-(top(i)*(1-v)+v*LEN);X[k]=-Math.cos(a)*c*.262;X[k+1]=y-.115;X[k+2]=Math.sin(a)*c*.045+(Math.sin(a*7+v*3)*.012+Math.sin(a*13+1)*.006)*v;Q[k]=X[k];Q[k+1]=X[k+1];Q[k+2]=X[k+2]}
const E=[],add=(a,b,r,s)=>E.push([a,b,r,s]);
for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const v=j/(NY-1),h=girth(v)/NX,dy=(LEN-top(i))/(NY-1);add(id(i,j),id(i+1,j),h,1);if(j+1<NY){add(id(i,j),id(i,j+1),dy,1);const hm=girth(v+.5/(NY-1))/NX;add(id(i,j),id(i+1,j+1),Math.hypot(hm,dy),.45);add(id(i+1,j),id(i,j+1),Math.hypot(hm,dy),.45)}add(id(i,j),id(i+2,j),h*2,.14);if(j+2<NY)add(id(i,j),id(i,j+2),dy*2,.24)}
/* order the threads so that neighbours are not solved one after another */
E.sort((a,b)=>((a[0]*7919)%1009)-((b[0]*7919)%1009));const M=E.length,EA=new Uint16Array(M),EB=new Uint16Array(M),ER=new Float32Array(M),EK=new Float32Array(M);E.forEach((e,i)=>{EA[i]=e[0];EB[i]=e[1];ER[i]=e[2];EK[i]=e[3]});
let ang=RM?0:.17,av=0,tw=RM?0:-.22,tv=0,tx=0,gust=0,time=0,ptr={x:9,y:9,vx:0,vy:0};const HOOK=.20,SD=Float32Array.from({length:NX},(_,i)=>-Math.cos(i/NX*2*Math.PI));
const hang=(x,y,z)=>{const c=Math.cos(tw),s=Math.sin(tw);const X1=x*c+z*s,Z1=-x*s+z*c,ca=Math.cos(ang),sa=Math.sin(ang),Y=y-HOOK;return[X1*ca-Y*sa,X1*sa+Y*ca+HOOK,Z1]};
const AN=[[-HW,.0,.010],[HW,.0,.010],[HW,.0,-.012],[-HW,.0,-.012]];                         // where the straps sit on the hanger
const SL=[.112,.112,.09,.09];let anchors=AN.map(a=>hang(...a));
function solve(dt){time+=dt;av+=(-14*ang-1.5*av)*dt+gust*.35*Math.sin(time*3)*dt;ang+=av*dt;tv+=(-9*(tw-tx*.38)-2.2*tv)*dt;tw+=tv*dt;gust*=Math.exp(-dt*1.7);anchors=AN.map(a=>hang(...a));
 const d2=dt*dt,dm=.992,ctw=Math.cos(tw),stw=Math.sin(tw),wn=.35+gust*2.6;
 for(let k=0;k<N;k++){const i=k*3,x=X[i],y=X[i+1],z=X[i+2];const f=wn*(Math.sin(time*1.7+x*5+y*3)+.6*Math.sin(time*2.9-y*7+x*3));const sd=SD[k%NX];let ax=.35*f+sd*ctw*1.5,az=.75*f+gust*2.2*Math.sin(time*5+y*6)-sd*stw*1.5,ay=-9.8;
  const dx=x-ptr.x,dy=y-ptr.y,r=dx*dx+dy*dy;if(r<.030){const w=(1-r/.030);ax+=ptr.vx*w*16;ay+=ptr.vy*w*10;az-=w*(z>0?1:.6)*(2+9*Math.hypot(ptr.vx,ptr.vy))}
  X[i]+=(x-Q[i])*dm+ax*d2;X[i+1]+=(y-Q[i+1])*dm+ay*d2;X[i+2]+=(z-Q[i+2])*dm+az*d2;Q[i]=x;Q[i+1]=y;Q[i+2]=z}
 const IT=FILM?FILM.it:small?9:13;for(let it=0;it<IT;it++){for(let e=0;e<M;e++){const a=EA[e]*3,b=EB[e]*3,dx=X[b]-X[a],dy=X[b+1]-X[a+1],dz=X[b+2]-X[a+2],l=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6,k=(l-ER[e])/l*.5*EK[e];X[a]+=dx*k;X[a+1]+=dy*k;X[a+2]+=dz*k;X[b]-=dx*k;X[b+1]-=dy*k;X[b+2]-=dz*k}
  for(let s=0;s<4;s++){const a=anchors[s];const pw=FILM?2:1;for(let w=-pw;w<=pw;w++){const k=id(pinI[s]+w,0)*3,dx=X[k]-a[0],dy=X[k+1]-a[1],dz=X[k+2]-a[2],l=Math.hypot(dx,dy,dz),r=SL[s];if(l>r){const q=(l-r)/l;X[k]-=dx*q;X[k+1]-=dy*q;X[k+2]-=dz*q}}}
  /* front stays in front of the back, by a little air */
  if(it%3===2)for(let j=0;j<NY;j++)for(let i=1;i<NX/2;i++){const a=id(i,j)*3,b=id(NX-i,j)*3,d=X[a+2]-X[b+2],m=.010+.012*j/NY;if(d<m){const q=(m-d)*.5;X[a+2]+=q;X[b+2]-=q}}}
 /* nobody can be further from the hanger than the cloth is long */
 for(let k=0;k<N;k++){const i=k*3,j=(k/NX)|0,mx=.135+LEN*j/(NY-1)*1.02+.045;const h=hang(0,0,0),dx=X[i]-h[0],dy=X[i+1]-h[1],dz=X[i+2]-h[2],l=Math.hypot(dx,dy,dz);if(l>mx){const q=(l-mx)/l;X[i]-=dx*q;X[i+1]-=dy*q;X[i+2]-=dz*q}}
 ptr.vx*=.86;ptr.vy*=.86}
/* ---------- drawing ---------- */
const VS=`#version 300 es
precision highp float;layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec3 t;layout(location=3) in vec2 a;uniform vec4 V;uniform vec2 R;out vec3 P,N,T;out vec2 A;
void main(){float w=1.-p.z/3.2;gl_Position=vec4(((p.xy*V.x/w+V.yz)/R*2.-1.)*w,-(p.z+.055*sin(6.28319*a.x)*step(.0001,a.y))*.3*w,w);P=p;N=n;T=t;A=a;}`;
const FS=`#version 300 es
precision highp float;in vec3 P,N,T;in vec2 A;out vec4 O;uniform float K0,K1,MIX,SOLID,TT;uniform vec3 C0,C1,SC;uniform float LEN;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h2(vec2 p){return vec2(h1(p),h1(p+17.3));}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
const vec3 L=vec3(-.50,.52,.69);
vec3 room(vec3 r){float a=smoothstep(.34,.05,abs(r.x+.52-.18*r.y))*smoothstep(-.35,.4,r.y+.3);float b=smoothstep(.16,.02,abs(r.x-.70+.10*r.y))*smoothstep(-.6,.3,r.y);return vec3(.16,.14,.14)+vec3(.10,.10,.11)*r.y+vec3(1.25,1.18,1.10)*a+vec3(.72,.76,.90)*b;}
vec3 cloth(float k,vec3 col,vec3 n,vec3 t,vec3 v,vec2 m,float back){vec3 b=normalize(cross(n,t));float l;vec3 c;vec3 h=normalize(L+v);
 if(k<.5){ // satin
  float w=(nz(m*vec2(900.,60.))-.5)*.05;vec3 nn=normalize(n+b*w);l=max(dot(nn,L),0.);float th=dot(t,h);float an=pow(max(1.-th*th,0.),46.)*smoothstep(-.1,.6,dot(nn,L));float bh=dot(b,h);float an2=pow(max(1.-bh*bh,0.),9.)*max(dot(nn,h),0.);vec3 r=reflect(-v,nn);
  c=col*(.13+.66*l*l+.20*max(nn.y*.5+.5,0.))+mix(col,vec3(1.),.42)*(an*.30+an2*.42)*1.05+room(r)*mix(col,vec3(1.),.28)*(.16+.55*pow(1.-max(dot(nn,v),0.),3.));}
 else if(k<1.5){ // denim
  float tw=sin((m.x+m.y*.8)*1500.)*.5+.5;float sl=nz(m*vec2(260.,30.))*.6+nz(m*vec2(700.,90.))*.4;l=max(dot(n,L),0.);float wear=smoothstep(.45,.95,dot(n,v))*nz(m*6.);c=mix(col,vec3(.46,.56,.70),.10+.22*wear+.20*(sl-.4)+.06*tw)*(.20+1.05*l+.16*n.y);
  float s1=min(abs(m.x-.0),min(abs(m.x-.5),abs(m.x-.25)));float seam=smoothstep(.0035,.0,abs(s1-.004));float th=smoothstep(.0016,.0006,abs(s1-.0085))*step(.35,fract(m.y*95.));c*=1.-.45*seam;c=mix(c,vec3(.86,.48,.14)*(.35+.95*l),th*.9);
  float hm=LEN-m.y;c=mix(c,vec3(.86,.48,.14)*(.35+.95*l),smoothstep(.0018,.0008,abs(hm-.030))*step(.35,fract(m.x*170.))*.9);c*=1.-.22*smoothstep(.034,.028,hm);}
 else if(k<2.5){ // ribbed knit
  float u=m.x*88.;float r=fract(u)-.5;float bump=cos(r*6.2832);vec2 st=vec2(r*2.,m.y*175.);float V=abs(fract(st.y+abs(st.x)*.8)-.5);vec3 nn=normalize(n+b*(-sin(r*6.2832))*.55+t*(V-.25)*.9);l=max(dot(nn,L)*.85+.15,0.);c=col*(.20+.92*l+.14*nn.y)*(.62+.38*smoothstep(-1.,.4,bump))*(.86+.28*smoothstep(.1,.45,V));c+=col*.18*pow(1.-max(dot(n,v),0.),2.5);c*=.94+.12*nz(m*420.);}
 else if(k<3.5){ // sequins
  vec2 q=m*vec2(118.,118.*1.1547);q.x+=step(1.,mod(floor(q.y),2.))*.5;vec2 i=floor(q),f=fract(q)-.5;vec2 r=h2(i);float d=length(f*vec2(1.,1.05));vec3 nn=normalize(n+b*(r.x-.5)*.75+t*((r.y-.5)*.75-.18)+b*f.x*.25+t*f.y*.2);vec3 rr=reflect(-v,nn);l=max(dot(nn,L),0.);float ed=smoothstep(.54,.40,d);vec3 e=room(rr);float fl=pow(max(dot(nn,h),0.),90.);
  c=col*(.05+.18*l)+col*e*1.05*ed+mix(col,vec3(1.),.6)*fl*2.4*ed;c*=.55+.45*ed;c*=1.-.75*smoothstep(.09,.05,length(f-vec2(0.,.30)));}
 else if(k<4.5){ // wool check
  vec2 q=m*vec2(1.,1.)/.115;vec2 f=fract(q);vec3 base=col;float a=smoothstep(.02,.0,abs(f.x-.25)-.16)+smoothstep(.02,.0,abs(f.y-.25)-.16);float ln=smoothstep(.006,.0,abs(f.x-.70)-.012)+smoothstep(.006,.0,abs(f.y-.70)-.012);float rd=smoothstep(.006,.0,abs(f.x-.86)-.008)+smoothstep(.006,.0,abs(f.y-.86)-.008);base=mix(base,vec3(.045,.05,.075),a*.42);base=mix(base,vec3(.86,.80,.68),clamp(ln,0.,1.)*.62);base=mix(base,vec3(.78,.52,.10),clamp(rd,0.,1.)*.55);
  float tw=sin((m.x+m.y)*1100.);l=max(dot(n,L)*.9+.1,0.);c=base*(.22+.95*l+.12*n.y)*(.92+.08*tw)*(.90+.2*nz(m*600.));c+=base*.25*pow(1.-max(dot(n,v),0.),3.);}
 else{ // corduroy
  float r=fract(m.x*105.)-.5;vec3 nn=normalize(n+b*sin(r*6.2832)*-.60);l=max(dot(nn,L),0.);float g=nz(m*vec2(105.,520.));c=col*(.16+.88*l+.14*nn.y)*(.60+.40*smoothstep(.5,.25,abs(r)))*(.90+.2*g);c+=col*.65*pow(1.-max(dot(nn,v),0.),3.);}
 return c;}
void main(){vec3 v=normalize(vec3(0.,0.,3.2)-P);vec3 n=normalize(N);float back=dot(n,v)<0.?1.:0.;if(back>.5)n=-n;vec3 c;
 if(SOLID>.5){vec3 r=reflect(-v,n);float l=max(dot(n,L),0.);c=SC*(.10+.45*l)+mix(SC,vec3(1.),.25)*room(r)*.72;if(SOLID>1.5){vec3 h=normalize(L+v);c=SC*(.16+.85*l)+vec3(.35)*pow(max(dot(n,h),0.),40.);}}
 else{vec3 t=normalize(T-n*dot(T,n));float y=A.y/LEN;float e=MIX*1.35-.175;float m=smoothstep(e+.05,e-.05,y+.035*sin(A.x*34.)+.02*sin(A.x*91.));vec3 a=vec3(0.),b=vec3(0.);if(m<.999)a=cloth(K0,C0,n,t,v,A,back);if(m>.001)b=cloth(K1,C1,n,t,v,A,back);c=mix(a,b,m);float line=exp(-pow((y-e)*16.,2.))*step(.001,MIX)*step(MIX,.999);c+=vec3(1.,.92,.85)*line*.22;
  float deep=smoothstep(-.050,.045,P.z);c*=mix(.50,1.,deep);c*=mix(1.,.58,back);float hm=LEN-A.y;c*=1.-.25*smoothstep(.004,.0,hm);}
 c=c*(1.+c*.12)/(1.+c*.55);c=pow(max(c,0.),vec3(1./2.2));O=vec4(c,1.);}`;
const pr=g.createProgram();for(const [t,s] of [[g.VERTEX_SHADER,VS],[g.FRAGMENT_SHADER,FS]]){const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));g.attachShader(pr,o)}g.linkProgram(pr);const u={};for(const k of ["V","R","K0","K1","MIX","SOLID","TT","C0","C1","SC","LEN"])u[k]=g.getUniformLocation(pr,k);
/* mesh of the cloth: one more column closes the seam */
const NC=NX+1,vb=new Float32Array(NC*NY*11),ix=[];for(let j=0;j+1<NY;j++)for(let i=0;i<NX;i++){const a=j*NC+i,b=a+1,c=a+NC,d=c+1;ix.push(a,c,b,b,c,d)}
const va=g.createVertexArray();g.bindVertexArray(va);const B0=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,B0);g.bufferData(g.ARRAY_BUFFER,vb.byteLength,g.DYNAMIC_DRAW);const at=()=>[[0,3,0],[1,3,3],[2,3,6],[3,2,9]].forEach(([l,n,o])=>{g.enableVertexAttribArray(l);g.vertexAttribPointer(l,n,g.FLOAT,false,44,o*4)});at();const IB=g.createBuffer();g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,IB);g.bufferData(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(ix),g.STATIC_DRAW);
const vs=g.createVertexArray();g.bindVertexArray(vs);const B1=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,B1);at();
function fill(){for(let j=0;j<NY;j++)for(let i=0;i<=NX;i++){const k=id(i,j)*3,l=id(i-1,j)*3,r=id(i+1,j)*3,t=id(i,Math.max(0,j-1))*3,b=id(i,Math.min(NY-1,j+1))*3,o=(j*NC+i)*11;const ax=X[r]-X[l],ay=X[r+1]-X[l+1],az=X[r+2]-X[l+2],bx=X[b]-X[t],by=X[b+1]-X[t+1],bz=X[b+2]-X[t+2];
  let nx=-(ay*bz-az*by),ny=-(az*bx-ax*bz),nz=-(ax*by-ay*bx),q=Math.sqrt(nx*nx+ny*ny+nz*nz)||1;vb[o]=X[k];vb[o+1]=X[k+1];vb[o+2]=X[k+2];vb[o+3]=nx/q;vb[o+4]=ny/q;vb[o+5]=nz/q;q=Math.sqrt(bx*bx+by*by+bz*bz)||1;vb[o+6]=-bx/q;vb[o+7]=-by/q;vb[o+8]=-bz/q;const v=j/(NY-1);vb[o+9]=i/NX;vb[o+10]=top(i)*(1-v)+v*LEN}}
/* round bars: rail, hook, hanger arms, straps */
function tube(pts,r,n,out,flat){const m=pts.length;let px=null;for(let i=0;i<m;i++){const a=pts[Math.max(0,i-1)],b=pts[Math.min(m-1,i+1)];let d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]];const l=Math.hypot(...d)||1;d=d.map(x=>x/l);let u=Math.abs(d[2])>.9?[1,0,0]:[0,0,1];const s=u[0]*d[0]+u[1]*d[1]+u[2]*d[2];u=u.map((x,k)=>x-d[k]*s);const q=Math.hypot(...u);u=u.map(x=>x/q);const w=[d[1]*u[2]-d[2]*u[1],d[2]*u[0]-d[0]*u[2],d[0]*u[1]-d[1]*u[0]],R=typeof r==="function"?r(i/(m-1)):r,ring=[];for(let k=0;k<=n;k++){const t=k/n*6.28319,c=Math.cos(t),e=Math.sin(t),f=flat||1;const nn=[0,1,2].map(z=>u[z]*c/f+w[z]*e),ln=Math.hypot(...nn);ring.push([pts[i][0]+(u[0]*c*f+w[0]*e)*R,pts[i][1]+(u[1]*c*f+w[1]*e)*R,pts[i][2]+(u[2]*c*f+w[2]*e)*R,...nn.map(x=>x/ln)])}if(px)for(let k=0;k<n;k++)for(const v of [px[k],px[k+1],ring[k],ring[k],px[k+1],ring[k+1]])out.push(...v,0,1,0,0,0);px=ring}return out}
const hook=[...Array.from({length:25},(_,i)=>{const t=(205-i/24*250)*Math.PI/180;return[Math.cos(t)*.025,HOOK+.002+Math.sin(t)*.025,0]}),[.0125,HOOK-.030,0],[.004,HOOK-.044,0],[0,HOOK-.060,0],[0,HOOK-.090,0],[0,.045,0]];
const arm=s=>Array.from({length:15},(_,i)=>{const t=i/14;return[s*t*.225,.047-.062*Math.pow(t,1.5)-.012*Math.sin(t*3.1),.030*Math.sin(t*2.6)*0]});
let W0=0,H0=0,PX=1,cx=0,cy=0,mats=[],mi=0,mx=1,run=false,last=0,hold=0;
const lin=h=>[1,3,5].map(i=>Math.pow(parseInt(h.slice(i,i+2),16)/255,2.2));
const dark=()=>{for(let e=hero;e;e=e.parentElement){const c=getComputedStyle(e),m=(c.backgroundImage+" "+c.backgroundColor).match(/rgba?\([\d., ]+\)/g);const f=(m||[]).map(x=>x.match(/[\d.]+/g).map(Number)).find(x=>x.length<4||x[3]>.5);if(f)return f[0]*.3+f[1]*.59+f[2]*.11<120}return false};
function palette(){const d=dark();mats=d?[[0,"#e9d8c8"],[1,"#2f4a78"],[3,"#c9a25a"],[2,"#efe7da"],[4,"#7d8f7b"],[5,"#c98a3a"]]:[[0,"#a81430"],[1,"#24406e"],[3,"#b8923f"],[2,"#e6d3bd"],[4,"#a2323f"],[5,"#2f5a45"]]}
function size(){const w=S.clientWidth,h=S.clientHeight,d=Math.min(devicePixelRatio||1,2);W0=Math.round(w*d);H0=Math.round(h*d);if(cv.width!==W0||cv.height!==H0){cv.width=W0;cv.height=H0}if(FILM){W0=FILM.w;H0=FILM.h;cv.width=W0;cv.height=H0;[PX,cx,cy]=FILM.cam;return}PX=Math.min(H0/1.36,W0/.98);cx=W0*(+getComputedStyle(S).getPropertyValue("--cx")||.44);cy=H0-PX*.245}
function draw(){fill();g.viewport(0,0,W0,H0);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.enable(g.DEPTH_TEST);g.useProgram(pr);g.uniform4f(u.V,PX,cx,cy,0);g.uniform2f(u.R,W0,H0);g.uniform1f(u.LEN,LEN);g.uniform1f(u.SOLID,0);const a=mats[(mi+mats.length-1)%mats.length],b=mats[mi];g.uniform1f(u.K0,a[0]);g.uniform1f(u.K1,b[0]);g.uniform3fv(u.C0,lin(a[1]));g.uniform3fv(u.C1,lin(b[1]));g.uniform1f(u.MIX,mx);
 g.bindVertexArray(va);g.bindBuffer(g.ARRAY_BUFFER,B0);g.bufferSubData(g.ARRAY_BUFFER,0,vb);g.drawElements(g.TRIANGLES,ix.length,g.UNSIGNED_SHORT,0);
 const bar=(f,c,k)=>{const d=new Float32Array(f);g.bindVertexArray(vs);g.bindBuffer(g.ARRAY_BUFFER,B1);g.bufferData(g.ARRAY_BUFFER,d,g.DYNAMIC_DRAW);g.uniform1f(u.SOLID,k);g.uniform3fv(u.SC,c);g.drawArrays(g.TRIANGLES,0,d.length/11)};
 const o=[];tube(hook.map(p=>hang(...p)),.0042,10,o);const re=(W0-cx)/PX+.3;tube([[-.36,HOOK,0],[-.352,HOOK,0],[re,HOOK,0]],.0125,18,o);tube(Array.from({length:12},(_,i)=>[-.352-.021*Math.cos(i/11*3.1416),HOOK,0]),t=>Math.max(.0008,.021*Math.sin(t*3.1416)),18,o);bar(o,[.62,.60,.58],1);
 const w=[];for(const s of [-1,1])tube(arm(s).map(p=>hang(...p)),t=>.0165-.004*t,14,w,.62);tube([[0,.062,0],[0,.056,0],[0,.030,0],[0,.024,0]].map(p=>hang(...p)),t=>.010+.010*Math.sin(t*3.14),14,w);bar(w,[.36,.185,.085],2);
 const s=[];anchors.forEach((a,i)=>{const k=id(pinI[i],0)*3,b=[X[k],X[k+1],X[k+2]],m=[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2+(i<2?.004:-.004)];tube([[a[0],a[1]+.006,a[2]],m,b],.0030,6,s)});bar(s,lin(mx>.5?b[1]:a[1]).map(v=>v*.9),2)}
function next(){if(RM){mi=(mi+1)%mats.length;mx=1;if(!run)draw();return}mi=(mi+1)%mats.length;mx=0;gust=Math.min(1,gust+.55)}
window.kaapaDress=next;
let acc=0,slow=0;function tick(n){if(!run)return;requestAnimationFrame(tick);let dt=Math.min(.05,(n-last)/1000);if(dt<.012)return;last=n;if(mx<1)mx=Math.min(1,mx+dt/1.15);acc=Math.min(acc+dt,.034);const t0=performance.now();while(acc>=.0165){solve(1/60);acc-=.0165}draw();if(performance.now()-t0>26){if(++slow>40){run=false;S.classList.add("calm")}}else slow=Math.max(0,slow-1)}
const pos=e=>{const b=cv.getBoundingClientRect(),d=W0/b.width;return[((e.clientX-b.left)*d-cx)/PX,((b.bottom-e.clientY)*d-cy)/PX]};
hero.addEventListener("pointermove",e=>{const [x,y]=pos(e);if(ptr.x<5){ptr.vx+=(x-ptr.x)*9;ptr.vy+=(y-ptr.y)*6;ptr.vx=Math.max(-2,Math.min(2,ptr.vx));ptr.vy=Math.max(-2,Math.min(2,ptr.vy))}ptr.x=x;ptr.y=y;const b=hero.getBoundingClientRect();tx=(e.clientX-b.left)/b.width*2-1});
hero.addEventListener("pointerleave",()=>{ptr.x=ptr.y=9;tx=0});S.addEventListener("click",()=>{next();av+=.9});
const PRE=window.KEEP?0:RM?160:44;for(let i=0;i<PRE;i++)solve(1/60);
palette();size();draw();S.classList.add("on");
if(window.KEEP){window.dressRun=(n,m,x)=>{if(m!=null)mi=m;mx=x==null?1:x;for(let i=0;i<n;i++)solve(1/60);size();draw();g.finish()};window.dressGust=(q,a)=>{gust=q;av+=a||0};window.dressStep=(dt,n,m,x,w,p)=>{if(m!=null)mi=m;mx=x;tx=w;if(p)Object.assign(ptr,p);for(let i=0;i<n;i++)solve(dt)};window.dressDraw=()=>{size();draw();g.finish()};window.dressMats=v=>{mats=v};window.dressReady=true;return}
new IntersectionObserver(e=>{const v=e[0].isIntersecting;if(v&&!run&&!RM&&!S.classList.contains("calm")){run=true;last=performance.now();requestAnimationFrame(tick)}else if(!v)run=false}).observe(cv);
new ResizeObserver(()=>{size();if(!run)draw()}).observe(S);new MutationObserver(()=>{palette();if(!run)draw()}).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
cv.addEventListener("webglcontextlost",e=>{e.preventDefault();run=false;off()})})();
