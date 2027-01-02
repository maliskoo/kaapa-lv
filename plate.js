/* The top of the electronics page: a circuit board under the headline and a chip on which a laser writes the maker's code of a real product.
   When the code is written, light runs along the tracks to the headline, which turns the code into the thing it stands for. */
(()=>{const top=document.querySelector(".ph"),cv=document.getElementById("plate"),box=document.getElementById("ebar"),word=document.getElementById("kw"),cap=document.getElementById("ecap");if(!top||!cv||!box)return;
const RM=matchMedia("(prefers-reduced-motion:reduce)").matches,$=s=>document.querySelector(s);
const NOUN={klepjdatori:"klēpjdators",datori:"dators",telefoni:"telefons",plansetes:"planšetdators",televizori:"televizors",viedpulksteni:"pulkstenis",printeri:"printeris",skalruni:"skaļrunis",ssd:"SSD disks",hdd:"cietais disks",cpu:"procesors",monitori:"monitors",dzesetaji:"dzesētājs",korpusi:"korpuss",ladetaji:"lādētājs",kabeli:"kabelis",tikls:"rūteris"};
const SH={m79:"M79",euronics:"Euronics",dateks:"Dateks.lv","1a":"1a.lv",rdveikals:"RD Electronics",aio:"AIO.lv",ksenukai:"Ksenukai",smartech:"Smartech",electrobase:"Electro Base",masterfoto:"Master Foto",itworkshop:"ITworkshop",balticdata:"Baltic Data",multicore:"Multicore",proline:"Proline",bite:"Bite"};
const eur=v=>v.toLocaleString("lv-LV",{minimumFractionDigits:2,maximumFractionDigits:2})+" €",esc=x=>String(x).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])),wait=ms=>new Promise(r=>setTimeout(r,ms));
let list=[],cur=0,P0=null;
/* ---------- the board ---------- */
let g=null;try{g=cv.getContext("webgl2",{alpha:true,premultipliedAlpha:true,antialias:true,powerPreference:"low-power",preserveDrawingBuffer:!!window.KEEP})}catch(e){}
const B=1.62,HB=.40,LIFT=.10,GL={};
function mesh(){const M=[],V=(p,n,a,m)=>M.push(p[0],p[1],p[2],n[0],n[1],n[2],a[0],a[1],a[2],m);const Z=[0,0,0];
 const quad=(a,b,c,d,n,m,A)=>{A=A||[Z,Z,Z,Z];V(a,n,A[0],m);V(b,n,A[1],m);V(c,n,A[2],m);V(a,n,A[0],m);V(c,n,A[2],m);V(d,n,A[3],m)};
 const unit=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)};
 /* 0: board */ quad([-34,-22,0],[34,-22,0],[34,22,0],[-34,22,0],[0,0,1],0);
 /* 1: tracks, as flat ribbons with their length and number in the attributes */
 let id=0,sd=11;const rn=()=>(sd=(sd*16807)%2147483647)/2147483647;
 const track=(pts,w,via)=>{id++;let len=0;const L=[],R=[],S=[];for(let i=0;i<pts.length;i++){const p=pts[i],a=pts[i-1],b=pts[i+1];const d1=a?unit([p[0]-a[0],p[1]-a[1]]):null,d2=b?unit([b[0]-p[0],b[1]-p[1]]):null;if(a)len+=Math.hypot(p[0]-a[0],p[1]-a[1]);const t=unit([(d1?d1[0]:0)+(d2?d2[0]:0),(d1?d1[1]:0)+(d2?d2[1]:0)]),n=[-t[1],t[0]],k=d1&&d2?1/Math.max(.5,(n[0]*-d1[1]+n[1]*d1[0])):1;L.push([p[0]+n[0]*w*k,p[1]+n[1]*w*k,.004]);R.push([p[0]-n[0]*w*k,p[1]-n[1]*w*k,.004]);S.push(len)}
  for(let i=0;i+1<pts.length;i++){const t=unit([pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]]);quad(R[i],R[i+1],L[i+1],L[i],[-t[1],t[0],0],1,[[S[i],-1,id],[S[i+1],-1,id],[S[i+1],1,id],[S[i],1,id]])}
  if(via){const p=pts[pts.length-1],r=.17;quad([p[0]-r,p[1]-r,.006],[p[0]+r,p[1]-r,.006],[p[0]+r,p[1]+r,.006],[p[0]-r,p[1]+r,.006],[0,0,1],2,[[-1,-1,len+id*1000],[1,-1,len+id*1000],[1,1,len+id*1000],[-1,1,len+id*1000]])}};
 const n=14,pit=.215,out=B+.44;
 for(let s=0;s<2;s++)for(let i=0;i<n;i++){const k=i-(n-1)/2,y=k*pit,sg=s?1:-1,yt=k*.50,x1=out+.22+(6.5-Math.abs(k))*.30,x2=x1+Math.abs(yt-y),pts=[[sg*out,y],[sg*x1,y],[sg*x2,yt]];let x=x2;
   if(i%7<5||s){const b=5.4+rn()*1.2+Math.abs(k)*.42;if(!s&&k>1.5){pts.push([-b-2,yt],[-b-3.4,yt+1.4]);x=b+3.4;const e=x+3+rn()*13;pts.push([-e,yt+1.4]);track(pts,.052,1);continue}
    if(!s&&k<-1.5){pts.push([-b-3,yt],[-b-3.9,yt-.9]);x=b+3.9;pts.push([-(x+2+rn()*14),yt-.9]);track(pts,.052,1);continue}}
   pts.push([sg*(x+1.2+rn()*(s?6:15)),yt]);track(pts,.052,1)}
 for(let s=0;s<2;s++)for(let i=0;i<n;i++){const x=(i-(n-1)/2)*pit,sg=s?-1:1,left=i<9,j=left?i:n-1-i,y1=out+.30+j*.44,c=.34,d=left?-1:1,yy=y1+c;const pts=[[x,sg*out],[x,sg*y1],[x+d*c,sg*yy]];const e=left?x-c-5-rn()*17:x+c+1.5+rn()*6;pts.push([e,sg*yy]);track(pts,.052,1)}
 for(let k=0;k<12;k++){const y=(k<6?1:-1)*(7.1+(k%6)*.5),a=-20+rn()*8,b=6+rn()*5,m=a+3+rn()*9;track([[b,y],[m+1,y],[m,y+(k<6?.9:-.9)],[a,y+(k<6?.9:-.9)]],.045,1)}
 /* boxes with bevelled edges */
 const cbox=(x,y,z,w,h,d,b,m,a=Z)=>{const A=[a,a,a,a],X=w/2,Y=h/2,F=(sx,sy,sz)=>null;const p=(i,j,k,ax)=>[x+i*(X-(ax===0?0:b)),y+j*(Y-(ax===1?0:b)),z+(k>0?d-(ax===2?0:b):(ax===2?0:b))];
  const f=(q,nn,uv)=>quad(...q,nn,m,uv||A);
  f([p(-1,-1,1,2),p(1,-1,1,2),p(1,1,1,2),p(-1,1,1,2)],[0,0,1]);
  for(const s of [-1,1]){f([p(s,-1,-1,0),p(s,1,-1,0),p(s,1,1,0),p(s,-1,1,0)],[s,0,0]);f([p(-1,s,-1,1),p(1,s,-1,1),p(1,s,1,1),p(-1,s,1,1)],[0,s,0]);
   f([p(s,-1,1,0),p(s,1,1,0),p(s,1,1,2),p(s,-1,1,2)],[s*.7,0,.7]);f([p(-1,s,1,1),p(1,s,1,1),p(1,s,1,2),p(-1,s,1,2)],[0,s*.7,.7]);
   for(const t of [-1,1]){f([p(s,t,-1,0),p(s,t,1,0),p(s,t,1,1),p(s,t,-1,1)],[s*.7,t*.7,0]);const a1=p(s,t,1,0),b1=p(s,t,1,1),c1=p(s,t,1,2);quad(a1,b1,c1,c1,[s*.58,t*.58,.58],m,A)}}};
 cbox(0,0,LIFT,2*B,2*B,HB,.07,3);
 /* legs */
 for(let s=0;s<4;s++)for(let i=0;i<n;i++){const o=(i-(n-1)/2)*pit,w=.056,pr=[[B-.02,.33],[B+.10,.33],[B+.15,.29],[B+.20,.09],[B+.25,.045],[out,.045]],R=(u,v,z)=>s===0?[-u,v,z]:s===1?[u,v,z]:s===2?[v,u,z]:[v,-u,z],N=(u,z)=>s===0?[-u,0,z]:s===1?[u,0,z]:s===2?[0,u,z]:[0,-u,z];
  const nr=pr.slice(1).map((q,k)=>unit([-(q[1]-pr[k][1]),q[0]-pr[k][0]]));for(let k=0;k+1<pr.length;k++){const a=pr[k],b=pr[k+1],na=unit([nr[k][0]+(nr[k-1]||nr[k])[0],nr[k][1]+(nr[k-1]||nr[k])[1]]),nb=unit([nr[k][0]+(nr[k+1]||nr[k])[0],nr[k][1]+(nr[k+1]||nr[k])[1]]);
   const q=[R(a[0],o-w,a[1]),R(b[0],o-w,b[1]),R(b[0],o+w,b[1]),R(a[0],o+w,a[1])],m=4;V(q[0],N(...na),Z,m);V(q[1],N(...nb),Z,m);V(q[2],N(...nb),Z,m);V(q[0],N(...na),Z,m);V(q[2],N(...nb),Z,m);V(q[3],N(...na),Z,m);
   for(const t of [-1,1])quad(R(a[0],o+t*w,a[1]),R(b[0],o+t*w,b[1]),R(b[0],o+t*w,b[1]-.04),R(a[0],o+t*w,a[1]-.04),s<2?[0,t,0]:[t,0,0],m)}
  const e=pr[5];quad(R(e[0],o-w,e[1]),R(e[0],o+w,e[1]),R(e[0],o+w,0),R(e[0],o-w,0),N(1,0),4);
  quad(...[[out-.27,-.075],[out+.07,-.075],[out+.07,.075],[out-.27,.075]].map(q=>R(q[0],o+q[1],.005)),[0,0,1],5)}
 /* small parts around the chip */
 GL.parts=[];const part=(x,y,rot,t)=>{const w=t?.62:.46,h=t?.34:.26,d=t?.20:.24,W=rot?h:w,H=rot?w:h;GL.parts.push([x,y,W/2,H/2]);cbox(x,y,.012,W,H,d,.03,t?7:6);for(const s of [-1,1])rot?cbox(x,y+s*(w/2-.03),.008,W+.02,.13,d+.012,.03,4):cbox(x+s*(w/2-.03),y,.008,.13,H+.02,d+.012,.03,4)};
 [[-2.55,-2.75,0,0],[-2.55,-3.18,0,0],[2.72,-2.72,1,1],[3.22,-2.72,1,1],[3.72,-2.72,1,0],[-3.1,2.7,1,0],[4.9,-3.6,0,1],[5.0,3.9,0,0]].forEach(p=>part(...p));
 /* 9: face of the chip */ const f=B-.075;quad([-f,-f,LIFT+HB+.002],[f,-f,LIFT+HB+.002],[f,f,LIFT+HB+.002],[-f,f,LIFT+HB+.002],[0,0,1],9,[[0,0,0],[1,0,0],[1,1,0],[0,1,0]]);
 return new Float32Array(M)}
const VS=`#version 300 es
precision highp float;layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec3 a;layout(location=3) in float m;
uniform vec2 R,C;uniform float S,D;uniform mat3 M;out vec3 P,N,A;flat out float I;out vec2 Q;
void main(){vec3 c=M*p;float w=1.-c.z/D;vec2 s=C+c.xy*S/w;Q=s/R;gl_Position=vec4((s/R*2.-1.)*w,-c.z*.02*w,w);P=p;N=n;A=a;I=m;}`;
const FS=`#version 300 es
precision highp float;in vec3 P,N,A;flat in float I;in vec2 Q;out vec4 O;
uniform mat3 M;uniform float T,WAVE,ETCH,HOT,CALM,NAR;uniform vec2 PT;uniform sampler2D TA,TB;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
const vec3 L=vec3(-.46,.52,.72);const float B=1.62;
float sq(float x,float b,float s){return smoothstep(-s,s,x+b)*smoothstep(s,-s,x-b);}
/* soft room: a wide lamp above, a cool one from the right */
vec3 room(vec3 r){r=M*r;float a=smoothstep(.30,.02,abs(r.x*.92+r.y*.38+.20+PT.x*.35))*smoothstep(-.10,.55,r.y);float b=smoothstep(.55,1.,dot(r,normalize(vec3(.75,.05,.42))));return vec3(.030,.050,.10)+vec3(1.,1.04,1.12)*a*1.15+vec3(.16,.42,1.)*b*.9+vec3(.05,.09,.18)*smoothstep(-.3,.9,r.y);}
float chipShade(vec2 p){float s=0.;for(int i=0;i<4;i++){float h=.10+.40*float(i)/3.;vec2 q=p+L.xy/L.z*h;s=max(s,sq(q.x,B,.03+h*.22)*sq(q.y,B,.03+h*.22));}return s;}
void main(){vec3 V=normalize(vec3(0.,0.,17.)*M-P);vec3 c=vec3(0.);float al=1.;vec3 n=normalize(N);vec3 r=reflect(-V,n);
 float near=exp(-dot(P.xy,P.xy)*.010);float quiet=mix(1.,mix(.34,1.,smoothstep(.30,.64,Q.x)),CALM);
 float sh=I<2.5||I==5.?chipShade(P.xy):0.;float ao=1.-.55*sq(P.x,B+.05,.30)*sq(P.y,B+.05,.30);
 vec3 mask=vec3(.0078,.0165,.040);
 if(I<.5){float w=nz(P.xy*31.)*.5+nz(P.xy*vec2(7.,90.))*.25+nz(P.xy*vec2(90.,7.))*.25;c=mask*(.80+.40*w)*(1.+2.6*exp(-dot(P.xy-vec2(-1.5,2.),P.xy-vec2(-1.5,2.))*.05));c+=room(r)*.020*near*(.7+.6*w);
  c+=vec3(.010,.045,.14)*exp(-dot(P.xy,P.xy)*.07)*(.5+.9*HOT);}
 else if(I<1.5){float u=abs(A.y),fw=fwidth(A.y);al=smoothstep(1.,1.-fw*1.6,u);float edge=smoothstep(.45,1.,u)*sign(A.y);vec3 nn=normalize(vec3(n.xy*edge*.9,1.));float l=max(dot(nn,L),0.);c=vec3(.017,.040,.092)*(.45+1.1*l)*(.55+.9*near)+room(reflect(-V,nn))*.045*near;c*=quiet;
  float id=h1(vec2(floor(A.z+.5),3.)),x=A.x;float q=x-(T*(3.2+2.*id)-id*60.);float per=26.+18.*id;q=mod(q,per)-per*.5;float pu=exp(-max(q,0.)*16.)*exp(min(q,0.)*1.7)*.55;
  float q2=x-WAVE*15.*(.85+.3*id)+.6;float wv=exp(-max(q2,0.)*10.)*exp(min(q2,0.)*.75)*step(.0,WAVE)*1.5;
  float e=(pu+wv)*mix(.62,1.,quiet);c+=vec3(.045,.27,1.)*e*1.25+vec3(.55,.80,1.)*pow(e,3.)*.9;c+=vec3(.02,.10,.34)*HOT*exp(-x*.8)*.7;}
 else if(I<2.5){float d=length(A.xy),fw=fwidth(d);al=smoothstep(1.,1.-fw*1.5,d);float hole=smoothstep(.46,.46-fw*1.5,d);c=mix(vec3(.50,.35,.15)*(.18+.5*max(dot(normalize(vec3(A.xy*smoothstep(.6,1.,d)*.7,1.)),L),0.))*(.35+near),vec3(.002,.004,.010),hole);c+=room(r)*.10*near*(1.-hole);c*=mix(.7,1.,quiet);
  float id=floor(A.z/1000.),ln=A.z-id*1000.,k=h1(vec2(id,3.));float q2=ln-WAVE*15.*(.85+.3*k)+.6;c+=vec3(.10,.42,1.)*exp(-abs(q2)*.8)*step(0.,WAVE)*(1.-hole)*1.6;}
 else if(I<3.5){float l=max(dot(n,L),0.);float g=nz(P.xy*46.)+nz(P.yz*46.);vec3 nn=normalize(n+vec3(nz(P.xy*60.)-.5,nz(P.yx*60.+9.)-.5,0.)*.06);c=vec3(.0125,.0135,.0165)*(.7+.35*g)*(.35+1.2*l)+room(reflect(-V,nn))*(.05+.5*pow(1.-max(dot(n,V),0.),4.));}
 else if(I<4.5){float l=max(dot(n,L),0.);c=vec3(.52,.55,.60)*(.10+.40*l)+room(r)*.85;c*=.35+.65*smoothstep(-.02,.20,P.z);c+=vec3(.03,.16,.55)*HOT*.5;}
 else if(I<5.5){c=vec3(.42,.40,.36)*(.16+.5*max(dot(n,L),0.))+room(r)*.35;}
 else if(I<6.5){float l=max(dot(n,L),0.);c=vec3(.21,.135,.075)*(.25+.95*l)+room(r)*.05;}
 else if(I<7.5){float l=max(dot(n,L),0.);c=vec3(.010,.011,.014)*(.4+1.4*l)+room(r)*.07;}
 else if(I<8.5){float l=max(dot(n,L),0.);c=vec3(.46,.48,.52)*(.12+.45*l)+room(r)*.75;}
 else{vec2 u=A.xy;float g=nz(P.xy*52.)*.6+nz(P.xy*130.)*.4;vec3 nn=normalize(vec3((nz(P.xy*64.)-.5)*.10,(nz(P.yx*64.+7.)-.5)*.10,1.));float l=max(dot(nn,L),0.);
  float dm=length(u-vec2(.105,.895));float dim=smoothstep(.040,.034,dm);nn=normalize(nn+vec3((u-vec2(.105,.895))*dim*9.,0.));
  vec4 a=texture(TA,u),b=texture(TB,u);float x=(ETCH*1.10-.05);float on=smoothstep(x+.004,x-.004,u.x);float t=mix(a.r,b.r,on),st=max(a.g*(1.-on),b.g*on);st=max(st,b.b);
  c=vec3(.0118,.0126,.0152)*(.72+.5*g)*(.45+1.25*l)+room(reflect(-V,nn))*(.075+.45*pow(1.-max(dot(nn,V),0.),4.));
  float ink=max(t,st*.75)*(.80+.35*g);c=mix(c,vec3(.50,.53,.58)*(.42+.75*l)+room(r)*.05,ink*.92);
  float act=step(.001,ETCH)*step(ETCH,.999);float beh=exp(-(x-u.x)*9.)*on*act*b.r;c+=vec3(1.,.30,.05)*beh*1.6+vec3(1.,.75,.4)*exp(-(x-u.x)*60.)*on*act*b.r*2.2;
  float hd=length((u-vec2(x,.5))*vec2(1.,.30));c+=vec3(.20,.45,1.)*exp(-hd*11.)*act*.10;c+=vec3(.02,.10,.34)*HOT*t*1.8;}
 if(I<2.5||I==5.)c*=(1.-.80*sh)*ao;
 c=c*(1.+c*.10)/(1.+c*.72);c=pow(max(c,0.),vec3(1./2.2));
 // the board melts into the page's own midnight at the rim
 float m=I<2.5?smoothstep(0.,.16,Q.y)*smoothstep(1.02,.86,Q.y+ .0):1.;if(I<.5)al*=mix(.0,1.,m);else al*=m;O=vec4(c*al,al);}`;
const VG=`#version 300 es
precision highp float;layout(location=0) in vec4 p;layout(location=1) in vec4 k;uniform vec2 R,C;uniform float S,D;uniform mat3 M;out vec2 U;out vec3 K;
void main(){vec3 c=M*p.xyz;float w=1.-c.z/D;vec2 s=C+c.xy*S/w;vec2 o=vec2(gl_VertexID%2==0?-1.:1.,gl_VertexID%4<2?-1.:1.);U=o;K=k.rgb;s+=o*p.w*S/w;gl_Position=vec4(s/R*2.-1.,-.9,1.);}`;
const FG=`#version 300 es
precision highp float;in vec2 U;in vec3 K;out vec4 O;void main(){float d=dot(U,U);float a=exp(-d*4.5)*smoothstep(1.,.6,d)+exp(-d*60.)*1.2;O=vec4(K*a,0.);}`;
let W=0,H=0,dpr=1,C=[0,0],S=80,etch=1,wave=-1,hot=0,mx=0,my=0,tx=0,ty=0,run=false,last=0,vis=true,t0=performance.now(),low=0,sparks=[],frame=0;
const prog=(v,f)=>{const p=g.createProgram();for(const [t,s] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);g.attachShader(p,o)}g.linkProgram(p);return p},uni=p=>{const u={};for(const k of ["R","C","S","D","M","T","WAVE","ETCH","HOT","CALM","NAR","PT","TA","TB"])u[k]=g.getUniformLocation(p,k);return{p,u}};
const SMALL=innerWidth<900,TX=SMALL&&!window.KEEP?512:1024;   // a phone shows the chip small: a quarter of the picture is enough
function face(code,brand){const c=document.createElement("canvas");c.width=c.height=TX;const x=c.getContext("2d");x.scale(TX/1024,TX/1024);x.fillStyle="#000";x.fillRect(0,0,1024,1024);x.globalCompositeOperation="lighter";x.textBaseline="alphabetic";
 let f=190;const fit=t=>{x.font=`800 ${f}px Unbounded, "Arial Black", sans-serif`;return x.measureText(t).width};while(fit(code)>860&&f>60)f-=4;x.fillStyle="#f00";x.fillText(code,82,540+f*.36);
 x.fillStyle="#00f";x.font='800 74px Unbounded, "Arial Black", sans-serif';x.letterSpacing="-3px";x.fillText("kaapa",82,900);x.letterSpacing="0px";x.font='600 52px "Inter Tight", Arial, sans-serif';const d=new Date(),wk=Math.ceil(((d-new Date(d.getFullYear(),0,1))/864e5+1)/7);x.textAlign="right";x.fillText(`LV ${String(d.getFullYear()).slice(2)}${String(Math.min(52,wk)).padStart(2,"0")}`,944,900);return c}
const put=(t,c)=>{g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,c);g.generateMipmap(g.TEXTURE_2D);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);const e=g.getExtension("EXT_texture_filter_anisotropic");e&&g.texParameterf(g.TEXTURE_2D,e.TEXTURE_MAX_ANISOTROPY_EXT,8)};
const PG=g?[prog(VS,FS),prog(VG,FG)]:null,par=g&&g.getExtension("KHR_parallel_shader_compile"),built=()=>!g||!par||PG.every(p=>g.getProgramParameter(p,par.COMPLETION_STATUS_KHR));
function init(){if(!g||!PG.every(p=>g.getProgramParameter(p,g.LINK_STATUS)))return false;[GL.a,GL.b]=PG.map(uni);const m=mesh();GL.n=m.length/10;GL.va=g.createVertexArray();g.bindVertexArray(GL.va);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,m,g.STATIC_DRAW);[[0,3,0],[1,3,3],[2,3,6],[3,1,9]].forEach(([l,n,o])=>{g.enableVertexAttribArray(l);g.vertexAttribPointer(l,n,g.FLOAT,false,40,o*4)});
 GL.vb=g.createVertexArray();g.bindVertexArray(GL.vb);GL.pb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,GL.pb);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,4,g.FLOAT,false,32,0);g.enableVertexAttribArray(1);g.vertexAttribPointer(1,4,g.FLOAT,false,32,16);GL.tA=g.createTexture();GL.tB=g.createTexture();const e=face("","");put(GL.tA,e);put(GL.tB,e);return true}
function size(){const w=top.clientWidth,h=top.clientHeight;dpr=Math.min(devicePixelRatio||1,SMALL?1.6:2)*[1,.75,.55][low];W=Math.round(w*dpr);H=Math.round(h*dpr);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
 const a=top.getBoundingClientRect(),b=box.getBoundingClientRect();C=[(b.left-a.left+b.width/2)*dpr,(a.bottom-b.top-b.height/2)*dpr];S=Math.min(b.width/5.0,b.height/3.7)*dpr}
function draw(t){const th=-.80+my*.10,yw=.30+mx*.12,cx=Math.cos(th),sx=Math.sin(th),cz=Math.cos(yw),sz=Math.sin(yw);const m=[cz,cx*sz,sx*sz,-sz,cx*cz,sx*cz,0,-sx,cx];
 g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
 const set=o=>{g.useProgram(o.p);const u=o.u;g.uniform2f(u.R,W,H);g.uniform2f(u.C,...C);g.uniform1f(u.S,S);g.uniform1f(u.D,17);g.uniformMatrix3fv(u.M,false,m)};
 set(GL.a);const u=GL.a.u;g.uniform1f(u.T,t);g.uniform1f(u.WAVE,wave);g.uniform1f(u.ETCH,etch);g.uniform1f(u.HOT,hot);g.uniform1f(u.CALM,innerWidth>860?1:0);g.uniform2f(u.PT,mx,my);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,GL.tA);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,GL.tB);g.uniform1i(u.TA,0);g.uniform1i(u.TB,1);g.bindVertexArray(GL.va);g.drawArrays(g.TRIANGLES,0,GL.n);
 if(sparks.length||(etch>0&&etch<1)){const v=[];const q=(x,y,z,r,c)=>{for(const i of [0,1,2,2,1,3])v.push([x,y,z,r,...c,0,i])};if(etch>0&&etch<1){const x=(etch*1.1-.05-.5)*2*(B-.075),y=GL.hy||0,z=LIFT+HB+.01;q(x,y,z,.62,[.12,.30,.85]);q(x,y,z,.20,[1.,.80,.55]);for(let i=1;i<70;i++)q(x+i*.003,y+i*.005,z+i*.055,.06,[.016*(1-i/70),.045*(1-i/70),.15*(1-i/70)])}
  for(const s of sparks)q(s.x,s.y,s.z,.028+.03*s.l,[1.6*s.l,.75*s.l*s.l,.25*s.l*s.l]);
  /* two triangles need corner numbers 0 1 2 2 1 3: send them as separate runs of four */ const f=new Float32Array(v.length*8);v.forEach((a,i)=>f.set(a.slice(0,8),i*8));set(GL.b);g.bindVertexArray(GL.vb);g.bindBuffer(g.ARRAY_BUFFER,GL.pb);const r=[];for(let i=0;i<v.length;i+=6)r.push(f.subarray(i*8,i*8+8),f.subarray(i*8,i*8+8),f.subarray(i*8,i*8+8),f.subarray(i*8,i*8+8));const o=new Float32Array(r.length*8);r.forEach((a,i)=>o.set(a,i*8));g.bufferData(g.ARRAY_BUFFER,o,g.DYNAMIC_DRAW);g.disable(g.DEPTH_TEST);g.blendFunc(g.ONE,g.ONE);if(!GL.ix||GL.ixn<r.length){const n=Math.max(r.length,512),ix=new Uint16Array(n/4*6);for(let i=0;i<n/4;i++)ix.set([i*4,i*4+1,i*4+2,i*4+2,i*4+1,i*4+3],i*6);GL.ix=GL.ix||g.createBuffer();GL.ixn=n;g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,GL.ix);g.bufferData(g.ELEMENT_ARRAY_BUFFER,ix,g.STATIC_DRAW)}g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,GL.ix);g.drawElements(g.TRIANGLES,r.length/4*6,g.UNSIGNED_SHORT,0)}}
let es=0,ws=0;const DUR=1.7;
function step(dt){mx+=(tx-mx)*Math.min(1,dt*4);my+=(ty-my)*Math.min(1,dt*4);if(es){es+=dt;const e=Math.min(1,(es-1e-3)/DUR);etch=e;GL.hy=Math.sin(es*61)*.17;if(e<1){const x=(e*1.1-.05-.5)*2*(B-.075);for(let i=0;i<2;i++)sparks.push({x,y:GL.hy,z:LIFT+HB+.02,vx:(Math.random()-.2)*2.4,vy:(Math.random()-.5)*2.6,vz:1+Math.random()*2.6,l:1})}else{es=0;ws=1e-3;hot=1}}
 if(ws){ws+=dt;wave=ws;if(ws>3){ws=0;wave=-1}}hot*=Math.exp(-dt*1.1);sparks=sparks.filter(s=>{s.l-=dt*2.1;s.vz-=9*dt;s.x+=s.vx*dt;s.y+=s.vy*dt;s.z+=s.vz*dt;if(s.z<.03&&s.vz<0){s.z=.03;s.vz*=-.35}return s.l>0})}
/* when frames keep coming late the picture gets coarser; on a phone the quiet board is drawn every second frame, the laser and the light every one */
let odd=false,late=0,cnt=0;
function tick(n){if(!run)return;requestAnimationFrame(tick);const gap=n-last;if(gap<12)return;const quiet=SMALL&&!es&&!ws&&!sparks.length&&hot<.02;if(quiet&&(odd=!odd)&&gap<30)return;last=n;if(!quiet){cnt++;if(gap>30&&gap<400)late++;if(cnt>=60){if(late>24&&low<2){low++;size()}cnt=late=0}}step(Math.min(.06,gap/1000));draw((n-t0)/1000)}
/* ---------- headline ---------- */
const AZ="ABCDEFGHJKLMNPQRSTUVWXYZ0123456789-";
const fitW=()=>{word.style.fontSize="";const m=word.parentElement.parentElement.clientWidth,h=parseFloat(getComputedStyle(word.parentElement).maxWidth)||m,w=word.scrollWidth,lim=Math.min(m,h);if(w>lim)word.style.fontSize=(lim/w*.985).toFixed(3)+"em"};
async function morph(from,to,ms){const n=Math.max(from.length,to.length),t=performance.now();for(;;){const k=Math.min(1,(performance.now()-t)/ms);let s="";for(let i=0;i<n;i++){const a=i/n*.62,b=a+.38;if(k<a)s+=from[i]||"";else if(k<b){if((to[i]||from[i]||"")!==" ")s+=AZ[Math.random()*AZ.length|0];else s+=" "}else s+=to[i]||""}word.textContent=k<1?s:to;fitW();if(k>=1)return;await wait(42)}}
function caption(p){const o=p.offers,lo=o[0],hi=o[o.length-1],n=new Set(o.map(x=>x.shop)).size,sv=hi.price-lo.price;cap.classList.remove("in");setTimeout(()=>{cap.dataset.open=p.id;cap.innerHTML=`<span class="im"><img src="${esc(p.image)}" alt="" referrerpolicy="no-referrer"></span><span class="tx"><b>${esc(p.name)}</b><span>${esc(SH[lo.shop]||lo.shop)}, ${n} veikalos</span></span><span class="pp"><b>${eur(lo.price)}</b>${sv>=.5?`<s>${eur(hi.price)}</s>`:""}</span>`;cap.classList.add("in")},cap.innerHTML?260:0)}
let busy=false,timer=0,hold=false;
async function show(p,first){busy=true;clearTimeout(timer);const noun=NOUN[p.sub],code=p.mpn.toUpperCase();
 if(GL.a){const t=GL.tA;GL.tA=GL.tB;GL.tB=t;put(GL.tB,face(code,p.brand))}
 if(RM||!GL.a){etch=1;word.textContent=noun;fitW();caption(p);if(GL.a)draw(3);busy=false;return}
 etch=0;es=1e-3;await wait(DUR*1000);caption(p);await wait(520);const old=word.textContent;await morph(old,code,420);await wait(620);await morph(code,noun,760);busy=false;timer=setTimeout(next,5200)}
function next(){if(!list.length)return;if(document.hidden||!vis||hold){timer=setTimeout(next,900);return}cur=(cur+1)%list.length;show(list[cur])}
window.__ebar=P=>{if(list.length)return;const by={};for(const p of P){if(!NOUN[p.sub]||!p.image||!p.mpn||new Set(p.offers.map(o=>o.shop)).size<2)continue;const c=p.mpn;if(c.length<6||c.length>12||!/^[A-Za-z0-9-]+$/.test(c)||!/\d/.test(c)||!/[A-Za-z]/.test(c)||p.offers[p.offers.length-1].price>p.offers[0].price*1.8)continue;(by[p.sub]=by[p.sub]||[]).push(p)}
 const mix=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};Object.values(by).forEach(mix);const ks=mix(Object.keys(by));for(let r=0;r<4;r++)for(const k of ks)if(by[k][r])list.push(by[k][r]);if(!list.length)return;P0=list[0];setTimeout(()=>show(list[0],true),RM?0:500)};
if(window.__P)window.__ebar(window.__P);
box.addEventListener("click",e=>{if(e.target.closest("#ecap")||busy)return;next()});cap.addEventListener("pointerenter",()=>hold=true);cap.addEventListener("pointerleave",()=>hold=false);
if(matchMedia("(hover:hover)").matches)top.addEventListener("pointermove",e=>{const b=top.getBoundingClientRect();tx=(e.clientX-b.left)/b.width*2-1;ty=(e.clientY-b.top)/b.height*2-1});
const start=()=>{if(!built())return setTimeout(start,50);if(!init()){cv.remove();GL.a=null;return}size();cv.classList.add("on");if(window.KEEP){window.plateDraw=(t,e,w,h,x,y)=>{etch=e;wave=w;hot=h;mx=x||0;my=y||0;size();draw(t);g.finish()};window.plateFace=(c,b)=>put(GL.tB,face(c,b));window.plateReady=true;return}
 if(RM){draw(3);return}new IntersectionObserver(e=>{vis=e[0].isIntersecting;if(vis&&!run){run=true;last=performance.now();requestAnimationFrame(tick)}else if(!vis)run=false}).observe(top)};
(document.fonts?Promise.all([document.fonts.load('800 100px Unbounded',"kaapā0"),document.fonts.load('600 60px "Inter Tight"',"LV")]).catch(()=>0):Promise.resolve()).then(start);
new ResizeObserver(()=>{if(GL.a){size();if(!run)draw(3)}fitW()}).observe(top);
cv.addEventListener("webglcontextlost",e=>{e.preventDefault();run=false;cv.remove();GL.a=null})})();
