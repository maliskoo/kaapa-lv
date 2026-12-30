/* The dune on the About page: kāpa turns into kaapa. A height field of sand and five solid letters, drawn by a shader; the sun follows the pointer. */
(()=>{const S=document.getElementById("kapa");if(!S)return;const cv=S.querySelector("canvas"),RM=matchMedia("(prefers-reduced-motion:reduce)").matches,still=()=>S.classList.add("still");
const VS=`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS=`#version 300 es
precision highp float;precision highp sampler2D;out vec4 O;
uniform vec2 R;uniform float T,ASP,NIGHT,WIND,Q;uniform vec3 SUN,RO,TA;uniform vec4 TU[12];uniform vec4 G[6];uniform sampler2D FNT,NOI;
/* G[i]: x of the letter, how high it stands, tilt, depth. FNT: signed distance of the five letters, one in each fifth of the picture */
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return textureLod(NOI,(i+f+.5)/256.,0.).r;}
float fb(vec2 p){return nz(p)*.55+nz(p*2.03+17.)*.28+nz(p*4.1+5.)*.17;}
float sm(float a,float b,float k){float h=clamp(.5+.5*(a-b)/k,0.,1.);return mix(b,a,h)+k*h*(1.-h);}
/* the dune: a long soft windward side and a crest with a sharp edge */
float ridge(float z){return 3.05+.62*sin(z*.62+2.75)-.10*z*step(0.,z);}
float dune(vec2 p){float d=p.x-ridge(p.y),t=.50+1.12*exp(-pow((p.y-1.9)/2.5,2.));float l=t*(.40+.60*exp(-abs(d)*.42)),r=t-d*.66;
 return (d<0.?l:min(l,r))+.035*sin(p.x*1.1+p.y*.8+1.)*smoothstep(0.,-1.4,d)+.022*sin(p.x*2.3-p.y*1.7);}
float glyph(int i,vec2 q){vec2 u=vec2((float(i)+clamp(q.x/2.+.5,.004,.996))/6.,clamp(.5-q.y/2.,.004,.996));float d=textureLod(FNT,u,0.).r-.5;vec2 o=max(abs(q)-.99,0.);return d*.8+length(o);}
float letters(vec3 p,out float id){float m=1e3;id=0.;for(int i=0;i<6;i++){vec4 g=G[i];if(g.y<-1.4)continue;vec3 q=p-vec3(g.x,g.y,g.w);float c=cos(g.z),s=sin(g.z);q.xy=mat2(c,s,-s,c)*q.xy;float b=max(abs(q.x)-.98,max(abs(q.y)-.98,abs(q.z)-.2));if(b>.5){if(b<m)m=b;continue;}
  float d=glyph(i,q.xy);vec2 w=vec2(d+.022,abs(q.z)-.17+.022);float e=min(max(w.x,w.y),0.)+length(max(w,0.))-.022;if(e<m){m=e;id=float(i)+1.;}}return m;}
/* sand lies against the letters and leaves a small hollow on the windy side */
float sand(vec2 p){float h=dune(p);for(int i=0;i<5;i++){vec4 g=G[i];float up=smoothstep(-1.1,-.1,g.y-h*.0);if(up<=0.)continue;vec2 q=(p-vec2(g.x,g.w));float a=exp(-dot(q*vec2(1.7,3.4),q*vec2(1.7,3.4)));float b=exp(-dot((q-vec2(.12,.42))*vec2(1.6,2.2),(q-vec2(.12,.42))*vec2(1.6,2.2)));h+=up*(.075*b-.05*a*smoothstep(.05,-.4,q.y));}return h;}
float ripple(vec2 p){vec2 w=p+vec2(.10*nz(p*1.7),.34*nz(p*1.05+9.));float a=w.y*30.+w.x*9.+2.2*nz(p*2.6+2.)+.9*nz(p*7.);float s=sin(a-T*WIND*.25);return smoothstep(-1.,1.,s+.35*s*s);}
vec3 nrm(vec2 p,float t){float e=max(.0035,t*.0011);float d=p.x-ridge(p.y);float k=.0100*(smoothstep(-.02,-.40,d)+.18*step(0.,d))*(.30+.9*nz(p*1.3+7.))*smoothstep(10.5,5.,t);
 float h=sand(p),hx=sand(p+vec2(e,0.)),hy=sand(p+vec2(0.,e));float r=ripple(p),rx=ripple(p+vec2(e,0.)),ry=ripple(p+vec2(0.,e));vec3 n=vec3(-(hx-h)-k*(rx-r),e,-(hy-h)-k*(ry-r));return normalize(n);}
float shade(vec3 p,vec3 l){float r=1.,t=.02+.03*(nz(gl_FragCoord.xy*7.3));for(int i=0;i<34;i++){vec3 q=p+l*t;float id,a=(q.y-sand(q.xz))*.8,b=letters(q,id);float d=min(a,b);r=min(r,d*(9./t)*.9+.0);if(r<.01||t>3.2)break;t+=clamp(d*.85,.022,.24);}return smoothstep(0.,1.,clamp(r,0.,1.));}
void main(){vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;
 vec3 ro=RO;const float F=1.95;vec3 f=normalize(TA-ro),r=normalize(cross(vec3(0.,1.,0.),f)),u=cross(f,r);vec3 rd=normalize(f*F+uv.x*r+uv.y*u);
 float t=length(RO)*.38,hit=0.,id=0.;vec3 p,pn=vec3(0.);float px=1./(R.y*F),near=1e3,tn=0.,cov=1.;for(int i=0;i<110;i++){p=ro+rd*t;float a=(p.y-sand(p.xz))*.62,b=letters(p,id);float d=min(a,b);if(d<px*t*.6){hit=b<a?2.:1.;break;}if(d/(t*px)<near){near=d/(t*px);pn=p;tn=t;}t+=max(d,px*t*.5);if(t>length(RO)+7.||p.y>3.6||p.y<-1.5)break;}
 vec3 sun=mix(vec3(2.72,2.42,2.00),vec3(.50,.62,.92)*1.15,NIGHT),sky=mix(vec3(.48,.55,.68),vec3(.075,.095,.17),NIGHT);
 if(hit<.5&&near<1.3){p=pn;t=tn;cov=1.-near/1.3;float q;hit=letters(p,q)<(p.y-sand(p.xz))?2.:1.;}
 float A=0.;vec3 c=vec3(0.);
 if(hit>0.){A=1.;letters(p,id);vec3 n,al;float gl=0.;if(hit<1.5){n=nrm(p.xz,t);float g=nz(p.xz*190.),g2=nz(p.xz*83.+40.);al=vec3(.795,.700,.555);al*=.90+.20*g+.10*(g2-.5);al=mix(al,vec3(.45,.36,.27),.10*smoothstep(.62,.8,fb(p.xz*2.2)));
   float sp=step(.988,nz(floor(p.xz*230.)*3.7+11.));vec3 m=normalize(n+vec3(nz(p.xz*311.)-.5,.0,nz(p.xz*277.+9.)-.5)*1.5);gl=sp*pow(max(dot(m,normalize(SUN-rd)),0.),24.)*1.6*smoothstep(8.,4.,t);}
  else{float e=.010,z;float d=letters(p,z);n=normalize(vec3(letters(p+vec3(e,0,0),z)-d,letters(p+vec3(0,e,0),z)-d,letters(p+vec3(0,0,e),z)-d));al=mix(vec3(.46,.020,.045),vec3(.80,.06,.11),NIGHT);float h=p.y-sand(p.xz);al=mix(vec3(.795,.700,.555)*.9,al,smoothstep(.0,.05,h+.03*(nz(p.xy*60.)-.5)));}
  float nl=max(dot(n,SUN),0.),sh=nl>0.?shade(p+n*.012,SUN):0.;float ao=1.;{float q;for(int i=1;i<4;i++){float s=float(i)*.11;vec3 o=p+n*s;ao-=(.52/float(i))*max(0.,s-min((o.y-sand(o.xz)),letters(o,q)))/s;}ao=clamp(ao,.12,1.);}
  vec3 bounce=vec3(.36,.30,.22)*mix(1.,.10,NIGHT);
  if(hit<1.5){float ro_=pow(max(1.-max(dot(n,-rd),0.),0.),3.);{for(int i=0;i<12;i++){vec2 q=p.xz-TU[i].xy;if(TU[i].z<.01||dot(q,q)>7.)continue;vec2 w=-normalize(SUN.xz);float a=dot(q,w),b=dot(q,vec2(-w.y,w.x));float L=TU[i].z*.95/max(SUN.y,.2);float m=smoothstep(-.10,.05,a)*smoothstep(L,.1*L,a);float st=smoothstep(.35,.75,nz(vec2(b/(.03+a*.05)*1.,float(i)*7.+a*.7)));sh*=1.-.72*m*exp(-b*b/(.012+a*a*.10))*mix(1.,st,smoothstep(0.,.3,a));ao*=1.-.45*exp(-dot(q,q)*60.);}}
   c=al*(sun*nl*sh*(1.-.25*ro_)+sky*(.55+.45*n.y)*ao+bounce*.35*max(0.,-n.z)*ao)+sun*sh*gl+sun*sh*ro_*.05;}
  else{vec3 h=normalize(SUN-rd);float sp=pow(max(dot(n,h),0.),70.);float fr=.04+.96*pow(1.-max(dot(n,-rd),0.),5.);vec3 rf=reflect(rd,n);vec3 env=mix(bounce*1.6,sky*1.5+vec3(.35)*smoothstep(.1,.9,rf.y)*(1.-NIGHT*.85),smoothstep(-.12,.10,rf.y));c=al*(sun*nl*sh+sky*(.6+.4*n.y)*ao*1.15+bounce*max(0.,-n.y*.5+.5)*ao)+env*fr*ao*.6+sun*sp*sh*.55;}
  // far end of the dune melts into the page
  float D=length(RO),k=smoothstep(D+2.6,D+6.5,t);A*=(1.-k)*cov;}
 else A=0.;
 // sand carried by the wind over the crest
 {float w=0.;for(int i=0;i<3;i++){float z=.7+float(i)*.55,tt=(z-ro.z)/rd.z;vec3 q=ro+rd*tt;if(hit>0.&&tt>t)continue;float h=q.y-dune(q.xz);float s=nz(vec2(q.x*34.-T*WIND*60.,q.y*150.+float(i)*31.));float m=smoothstep(.74,.95,s)*exp(-max(h,0.)*13.)*step(0.,h)*smoothstep(.35,.7,nz(vec2(q.x*4.-T*WIND*11.,float(i)*9.)));w+=m*.5;}
  w=clamp(w*WIND,0.,.75);vec3 g=vec3(.795,.700,.555)*(sun*.55+sky*.4);c=mix(c*A,g,w*(1.-A*.35));A=max(A,w*.8);if(A>0.)c=mix(c,c/max(A,.001),step(A,.999));}
 c=c*(1.+c*.12)/(1.+c*.62);c=pow(max(c,0.),vec3(1./2.2));
 float ey=smoothstep(.0,.20,gl_FragCoord.y/R.y);A*=mix(1.,ey,Q);O=vec4(c*A,A);}`;
let g;try{g=cv.getContext("webgl2",{premultipliedAlpha:true,antialias:false,alpha:true,powerPreference:"low-power",preserveDrawingBuffer:!!window.KEEP})}catch(e){}if(!g)return still();
const sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);return o},pr=g.createProgram(),a=sh(g.VERTEX_SHADER,VS),b=sh(g.FRAGMENT_SHADER,FS);g.attachShader(pr,a);g.attachShader(pr,b);g.bindAttribLocation(pr,0,"p");g.linkProgram(pr);
const px=g.getExtension("KHR_parallel_shader_compile"),wait=f=>{if(px&&!g.getProgramParameter(pr,px.COMPLETION_STATUS_KHR))return setTimeout(()=>wait(f),60);f()};wait(()=>{
if(!g.getProgramParameter(pr,g.LINK_STATUS)){console.error(g.getShaderInfoLog(b));return still()}g.useProgram(pr);
const U=k=>g.getUniformLocation(pr,k),u={R:U("R"),T:U("T"),ASP:U("ASP"),NIGHT:U("NIGHT"),WIND:U("WIND"),Q:U("Q"),RO:U("RO"),TA:U("TA"),TU:U("TU"),SUN:U("SUN"),G:U("G")};
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const tex=(n,w,h,d,rep,fl)=>{const t=g.createTexture();g.activeTexture(g.TEXTURE0+n);g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.texImage2D(g.TEXTURE_2D,0,fl?g.R16F:g.R8,w,h,0,g.RED,fl?g.FLOAT:g.UNSIGNED_BYTE,d);for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,rep?g.REPEAT:g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,rep?g.REPEAT:g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v)};
{let s=7;const r=()=>(s=(s*16807)%2147483647)/2147483647,d=new Uint8Array(65536);for(let i=0;i<65536;i++)d[i]=r()*256;tex(1,256,256,d,true);g.uniform1i(U("NOI"),1)}
/* letters -> signed distance (exact, Felzenszwalb) */
const N=256,LT=["k","a","a","p","a","\u00af"],adv=[];
function edt(f,w,h){const I=1e9,m=Math.max(w,h),v=new Int32Array(m),z=new Float64Array(m+1),q=new Float64Array(m),one=(o,st,n)=>{let k=0;v[0]=0;z[0]=-I;z[1]=I;for(let i=0;i<n;i++)q[i]=f[o+i*st];for(let i=1;i<n;i++){let s;do{const r=v[k];s=(q[i]-q[r]+i*i-r*r)/(2*(i-r))}while(s<=z[k]&&--k>-1);k++;v[k]=i;z[k]=s;z[k+1]=I}for(let i=0,j=0;i<n;i++){while(z[j+1]<i)j++;const r=v[j];f[o+i*st]=q[r]+(i-r)*(i-r)}};
 for(let x=0;x<w;x++)one(x,w,h);for(let y=0;y<h;y++)one(y*w,1,w)}
function font(){const px=N/2*1.0/.56,c=document.createElement("canvas");c.width=N;c.height=N;const x=c.getContext("2d",{willReadFrequently:true}),o=new Float32Array(N*N*6);x.font=`800 ${px}px Unbounded, "Arial Black", sans-serif`;const xh=x.measureText("x").actualBoundingBoxAscent,sc=(N/2)/xh;x.font=`800 ${px*sc}px Unbounded, "Arial Black", sans-serif`;x.textAlign="center";
 LT.forEach((ch,i)=>{x.fillStyle="#000";x.fillRect(0,0,N,N);x.fillStyle="#fff";if(i<5){adv[i]=x.measureText(ch).width/(N/2);x.fillText(ch,N/2,N/2+xh*sc/2-0)}else{const w=N*.30,h=N*.078;x.beginPath();x.roundRect((N-w)/2,(N-h)/2,w,h,h*.25);x.fill()}
  const d=x.getImageData(0,0,N,N).data,A=new Float64Array(N*N),B=new Float64Array(N*N);for(let k=0;k<N*N;k++){const v=d[k*4]/255;A[k]=v===1?0:v===0?1e9:Math.max(0,.5-v)**2;B[k]=v===1?1e9:v===0?0:Math.max(0,v-.5)**2}edt(A,N,N);edt(B,N,N);
  for(let yy=0;yy<N;yy++)for(let xx=0;xx<N;xx++){const k=yy*N+xx,q=(Math.sqrt(A[k])-Math.sqrt(B[k]))*(2/N);o[yy*N*6+i*N+xx]=q/.8+.5}});
 tex(0,N*6,N,o,false,true);g.uniform1i(U("FNT"),0)}
const ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},back=x=>{x=Math.max(0,Math.min(1,x));const c=1.35;return 1+(c+1)*(x-1)**3+c*(x-1)**2};
const ridge=z=>3.05+.62*Math.sin(z*.62+2.75)-(z>0?.10*z:0),dune=(x,z)=>{const d=x-ridge(z),t=.5+1.12*Math.exp(-(((z-1.9)/2.5)**2));const l=t*(.4+.6*Math.exp(-Math.abs(d)*.42));const r=t-d*.66;return(d<0?l:Math.min(l,r))+.035*Math.sin(x*1.1+z*.8+1)*ss(0,-1.4,d)+.022*Math.sin(x*2.3-z*1.7)};
/* story: kāpa stands there; the bar slips off, falls into the sand, and a second a grows where it fell */
function scene(t){const K=.90,A=adv.map(v=>v*K),gap=-.03,w1=A[0]+A[1]+A[3]+A[4],w2=w1+A[2],m=ss(1.55,2.35,t),W=w1+(w2-w1)*m,G=new Float32Array(24);let x=-W/2-.30;const at=i=>{const c=x+A[i]/2;x+=A[i]+gap;return c};
 const k=at(0),a1=at(1);let a2=x+A[2]/2;x+=(A[2]+gap)*m;const p=at(3),a3=at(4),up=back((t-1.95)/.95),fall=Math.max(0,t-1.15),fx=a1+.75*A[2]*ss(1.15,1.75,t),Y=(x,b)=>dune(x,0)+.5+b,fy=Y(a1,0)+.76-Math.min(2.6,3.4*fall*fall);
 G.set([k,Y(k,-.09),.045,0, a1,Y(a1,-.07),-.015,.02, a2,t<1.9?-3:Y(a2,-.06)-1.5*(1-up),.05*(2-up)-.035,-.02, p,Y(p,.05),.05,.03, a3,Y(a3,-.05),.075,0, fx,t>1.95?-3:fy,.02-fall*2.2,.02]);return G}
/* marram grass: blades as thin curved strips */
const TW=[[-4.30,-.55,1.22],[4.30,.10,1.30],[3.60,-.95,1.05],[-2.45,-2.05,.70],[1.35,-2.35,.60],[3.05,-2.05,.92],[-3.75,-1.65,.95],[-5.3,-1.3,1.1],[.10,-1.62,.44],[5.2,-1.2,1.15],[-1.05,-2.75,.52],[2.25,-1.45,.50]],
 TN=[[-3.42,-.95,1.05],[2.98,-.80,1.12],[-2.55,-1.75,.80],[1.95,-1.70,.72],[.55,-2.45,.62],[-1.05,-2.30,.66],[3.05,-2.35,.88],[-3.25,-2.55,.78],[-.25,-1.40,.40],[1.30,-3.0,.55]],
 TB=[[-5.6,1.3,1.1],[-4.7,1.0,1.2],[-3.9,1.7,1.25],[-3.1,1.2,1.05],[-2.2,1.9,1.35],[-1.2,1.5,1.2],[-.3,2.1,1.4],[.6,1.7,1.2],[1.4,2.4,1.1],[2.1,1.9,1.0],[2.75,1.5,1.15],[3.2,2.3,.9],[3.35,1.1,1.1],[3.7,.75,1.0]];
const beds=[TB,TW,TN].map((L,m)=>{let s=99+m*17;const rn=()=>(s=(s*16807)%2147483647)/2147483647,BL=[];L.forEach(t=>{const nb=Math.round(38+t[2]*32);for(let k=0;k<nb;k++){const ear=k%11===5,a=rn()*6.283,q=Math.sqrt(rn())*(m?.07+.12*t[2]:.30),l=t[2]*(ear?1.02+.16*rn():.50+.52*rn()),x=t[0]+Math.cos(a)*q,z=t[1]+Math.sin(a)*q;BL.push([x,dune(x,z)-.02,z,Math.cos(a)*(ear?.12:.22+.46*rn())+(ear?.14:.26),Math.sin(a)*(ear?.1:.4)*rn(),l,rn(),(ear?-1:1)*(.0075+.0065*rn())*(.8+.35*t[2])])}});return BL.sort((a,b)=>b[2]-a[2])}),BL=beds.flat();
const EU=[0,.36,.70,.75,.80,.85,.90,.94,.975,1],SEG=9,gv=[];for(const b of BL)for(let i=0;i<SEG;i++)for(const [u,w] of [[i,-1],[i,1],[i+1,-1],[i+1,-1],[i,1],[i+1,1]])gv.push(...b,b[7]<0?EU[u]:u/SEG,w);
const gp=g.createProgram();for(const [t,c] of [[g.VERTEX_SHADER,`#version 300 es
precision highp float;in vec3 r;in vec4 q;in float w;in vec2 u;uniform vec3 RO,TA;uniform float ASP,T,WIND;out vec3 v;out float s;
void main(){float a=u.x,g=sin(T*1.9+r.x*2.3+w*30.*.12+q.w*4.)*.5+sin(T*3.7+q.w*20.)*.25;vec3 l=vec3(q.x+g*.16*WIND+.18*WIND,0.,q.y)*q.z;vec3 p=r+vec3(0.,q.z*a*(1.-.32*a*length(q.xy)),0.)+l*a*a;vec3 f=normalize(TA-RO),R=normalize(cross(vec3(0.,1.,0.),f)),U=cross(f,R),d=p-RO;float z=dot(d,f);vec2 e=vec2(dot(d,R),dot(d,U))*1.95*2./z;float pw=w>0.?1.-a*a*.92:a<.74?.34:.34+2.1*sin(clamp((a-.74)/.26,0.,1.)*3.1416);e.x+=u.y*abs(w)*pw*2.4*1.95*2./z*.5;gl_Position=vec4(e.x/ASP,e.y,0.,1.);v=vec3(a,u.y,w>0.?q.w:q.w+2.);s=z;}`],[g.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec3 v;in float s;out vec4 O;uniform float NIGHT;uniform vec3 SUN;
void main(){float ear=step(1.5,v.z),q=v.z-2.*ear;vec3 c=mix(vec3(.205,.265,.125),vec3(.60,.53,.29),smoothstep(.20,1.05,v.x+.55*q-.2));c=mix(c,vec3(.70,.57,.34)*(.92+.08*sin(v.x*120.)),ear*smoothstep(.55,.75,v.x));c*=.55+.75*v.x;c*=1.-.35*smoothstep(-.2,.9,v.y*sign(-SUN.x)*-1.);vec3 sun=mix(vec3(1.9,1.65,1.25),vec3(.42,.52,.80),NIGHT);c*=sun;c=c/(1.+c*.62);c=pow(c,vec3(1./2.2));float w=fwidth(v.y);float a=1.-smoothstep(1.-w,1.,abs(v.y));a*=smoothstep(0.,.10,v.x);O=vec4(c*a,a);}`]]){const o=sh(t,c);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));g.attachShader(gp,o)}
["p_","r","q","w","u"].forEach((n,i)=>g.bindAttribLocation(gp,i,n));g.linkProgram(gp);const gb=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,gb);g.bufferData(g.ARRAY_BUFFER,new Float32Array(gv),g.STATIC_DRAW);[[1,3,0],[2,4,3],[3,1,7],[4,2,8]].forEach(([l,n,o])=>{g.enableVertexAttribArray(l);g.vertexAttribPointer(l,n,g.FLOAT,false,40,o*4)});
const gu={};for(const k of ["RO","TA","ASP","T","WIND","NIGHT","SUN"])gu[k]=g.getUniformLocation(gp,k);
let SZ=null,W=0,H=0,q=1,run=false,t0=0,last=0,acc=0,sx=-.55,sy=.42,tx=-.55,ty=.42,ready=false,done=RM,slow=0,fast=0;
const dark=()=>{const c=getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g).map(Number);return c[0]+c[1]+c[2]<380?1:0};let night=dark();
function size(){const w=cv.clientWidth,h=cv.clientHeight,d=window.KEEP?1:Math.min(devicePixelRatio||1,1.5)*q*(w*h>700000?.8:1);W=Math.round(w*d);H=Math.round(h*d);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}}
function draw(s,wind=.55){g.viewport(0,0,W,H);g.useProgram(pr);const asp=W/H,D=Math.max(7.7,13.3/asp),cx=asp>1.75?.12:-.27,RO=[cx,.75+D*.097,-D],TA=[cx,1,0];g.uniform3fv(u.RO,RO);g.uniform3fv(u.TA,TA);const nar=asp<1.75,TU=nar?TN:TW;g.uniform4fv(u.TU,Array.from({length:12},(_,i)=>TU[i]?[...TU[i],0]:[0,0,0,0]).flat());const l=Math.hypot(1,sx,sy);const v=[sx,sy,SZ==null?-.30:SZ],n=Math.hypot(...v);g.uniform2f(u.R,W,H);g.uniform1f(u.T,s);g.uniform1f(u.ASP,W/H);g.uniform1f(u.NIGHT,night);g.uniform1f(u.WIND,wind);g.uniform1f(u.Q,1);g.uniform3f(u.SUN,v[0]/n,v[1]/n,v[2]/n);g.uniform4fv(u.G,scene(done?9:s));g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);const PB=SEG*6,grass=(f,n)=>{g.useProgram(gp);g.uniform3fv(gu.RO,RO);g.uniform3fv(gu.TA,TA);g.uniform1f(gu.ASP,asp);g.uniform1f(gu.T,s);g.uniform1f(gu.WIND,wind);g.uniform1f(gu.NIGHT,night);g.uniform3f(gu.SUN,v[0]/n0,v[1]/n0,v[2]/n0);g.drawArrays(g.TRIANGLES,f*PB,n*PB)},n0=Math.hypot(...v);
 grass(0,beds[0].length);g.useProgram(pr);g.drawArrays(g.TRIANGLES,0,3);nar?grass(beds[0].length+beds[1].length,beds[2].length):grass(beds[0].length,beds[1].length)}
window.kapaDraw=(s,x,y,n,z)=>{if(z!=null)SZ=z;if(x!=null){sx=x;sy=y}if(n!=null)night=n;size();draw(s);g.finish()};
function tick(n){if(!run)return;requestAnimationFrame(tick);if(n-last<30)return;const dt=n-last;last=n;if(acc++>4){if(dt>75&&++slow>6){if(q<.6){run=false;ready=false;return still()}q*=.8;slow=0;size()}else if(dt<50)slow=0;if(dt<37&&q<1.35&&++fast>40){q=Math.min(1.35,q*1.18);fast=0;size()}else if(dt>=45)fast=0}sx+=(tx-sx)*.06;sy+=(ty-sy)*.06;draw((n-t0)/1e3)}
const go=()=>{if(run||!ready)return;run=true;if(!t0)t0=performance.now()+250;last=performance.now();acc=0;requestAnimationFrame(tick)};
(document.fonts?document.fonts.load('800 100px Unbounded',"kaapā").catch(()=>0):Promise.resolve()).then(()=>{font();size();ready=true;size();draw(done?9:0,done?0:.55);S.classList.add("on");if(window.KEEP){window.kapaReady=true;return}
 if(RM){draw(9,0);return}
 new IntersectionObserver(e=>{if(e[0].isIntersecting)go();else run=false},{threshold:.15}).observe(cv)});
addEventListener("resize",()=>{if(!ready||!cv.clientWidth)return;size();if(!run)draw(9,0)});
S.addEventListener("pointermove",e=>{const b=S.getBoundingClientRect();tx=((e.clientX-b.left)/b.width-.5)*2.4;ty=.85-.62*Math.max(0,Math.min(1,(e.clientY-b.top)/b.height))});
S.addEventListener("click",()=>{t0=performance.now()});
new MutationObserver(()=>{night=dark();if(!run&&ready)draw(9,0)}).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
cv.addEventListener("webglcontextlost",e=>{e.preventDefault();run=false;ready=false;still()})})})();
