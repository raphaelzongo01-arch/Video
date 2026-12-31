// Moteur : tout est une fonction pure du temps t → on peut rendre n'importe quelle image dans n'importe quel ordre
import {THREE,V,P,J,mv,box,sph,cyl,cap,tor,star,hash,TAU,toon,glow,U,clamp,mix,col,ss,text,BEND} from './kit.js';
import * as W from './macarena.js';import {NOI} from './worlds.js';
const Wd=1080,Hd=1920;await Promise.all([document.fonts.load('900 80px Mont'),document.fonts.load('80px Lil')]);
const SG=await(await fetch('/build/macarena.json')).json();
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setSize(Wd,Hd,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.autoClear=false;document.body.append(R.domElement);
const gl=R.getContext();
// ---------- temps
const {lead,spb,notes,endb}=SG,FZ=SG.freeze[0],fz0=lead+FZ.b*spb,fz1=fz0+FZ.n*spb,LC=['#ff3fa4','#22c8ff'];
const beat=t=>{let b=(t-lead)/spb;if(t>fz0)b=t<fz1?FZ.b:b-FZ.n;return b};
const D=7.2,ENDS=endb*D+5; // le défilement ralentit pour s'arrêter devant le club
const scroll=t=>{const b=beat(t);const e=endb;if(b<=e)return b*D;const u=clamp((b-e)/3.2);return e*D+D*(b<e+3.2?(b-e)-(b-e)**2/6.4:1.6)};
const wt=t=>t<fz0?t:t<fz1?fz0+.04*(t-fz0):t-.96*(fz1-fz0);     // horloge du monde (la pluie se fige pendant le FREEZE)
const drop=lead+SG.drop*spb;
// ---------- scène
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(62,Wd/Hd,.3,260);const LW=5.1,lane=l=>l<0?0:(l-.5)*LW/2;
const skyM=new THREE.ShaderMaterial({uniforms:{t:{value:0},P:{value:0},uA:{value:col('#000')},uB:{value:col('#000')},uC:{value:col('#000')},K:{value:0}},vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,1.,1.);}',
 fragmentShader:`varying vec2 p;uniform float t,P,K;uniform vec3 uA,uB,uC;${NOI}void main(){float y=(p.y-.6)/.4;vec3 c=mix(uC,uB,smoothstep(-.02,.42,y));c=mix(c,uA,smoothstep(.3,1.05,y));float b=0.;
 vec2 q=vec2(p.x*.5625,p.y);vec2 g=q*90.;vec2 id=floor(g);float s=step(.965,h2(id))*smoothstep(.32,.0,length(fract(g)-.5));c+=s*(.4+.6*sin(t*3.+h2(id+3.)*30.))*smoothstep(.1,.7,y)*.9;
 vec2 d=q-vec2(.455,.815);float r=length(d);vec3 mc=mix(vec3(.75,.85,1.),vec3(1.,.9,.95),K);c+=mc*.42*exp(-r*11.)*(1.+.35*P);float ds=smoothstep(.062,.060,r);c=mix(c,mc*(.8+.3*fb(d*40.)),ds);b=ds*.5;
 float f=fb(vec2(q.x*4.+t*.05,q.y*11.));float cl=smoothstep(.45,.75,f);c=mix(c,mix(uB,uC,.45),cl*.6*smoothstep(1.15,.3,y));b*=1.-cl*.5;
 for(int i=0;i<4;i++){float k=float(i);float a=(.55*sin(t*.55+k*1.7));vec2 o=vec2(.06+.15*k,.585);vec2 e=q-o;float an=atan(e.x,e.y)-a;float bm=smoothstep(.045,.0,abs(an))*smoothstep(.45,.0,length(e))*K;vec3 bc=mod(k,2.)<.5?vec3(1.,.3,.75):vec3(.25,.85,1.);c+=bc*bm*(.35+.45*P);}
 gl_FragColor=vec4(c,b);}`,depthTest:false,depthWrite:false});
const skyRT=new THREE.WebGLRenderTarget(540,960),skyS=new THREE.Scene(),oc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);const FSQ=m=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);q.frustumCulled=false;return q};skyS.add(FSQ(skyM));
const bg=FSQ(new THREE.ShaderMaterial({uniforms:{m:{value:skyRT.texture}},vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,.99999,1.);}',fragmentShader:'varying vec2 p;uniform sampler2D m;void main(){gl_FragColor=texture2D(m,p);}',depthWrite:false}));bg.renderOrder=-10;S.add(bg);
const mir=new THREE.Group();mir.scale.y=-1;mir.position.y=-.5;S.add(mir);const POW={value:1}; // POW : allumage des néons
const mats=[];const tm=o=>{const m=toon(o);m.uniforms.uEmi=POW;mats.push(m);return m};
const add=(geo,m,o={})=>{const a=new THREE.Mesh(geo,m);a.frustumCulled=false;(o.p||S).add(a);if(o.mir){const b=new THREE.Mesh(geo,m);b.frustumCulled=false;mir.add(b);a.userData.m=b}return a};
const inst=(geo,m,n,mr)=>{const a=new THREE.InstancedMesh(geo,m,n);a.frustumCulled=false;S.add(a);if(mr){const b=new THREE.InstancedMesh(geo,m,n);b.instanceMatrix=a.instanceMatrix;b.frustumCulled=false;mir.add(b);a.userData.m=b}return a};
const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),E=new THREE.Euler();const put=(I,i,x,y,z,ry=0,s=1,rz=0,rx=0)=>{const v=Array.isArray(s)?V(...s):V(s,s,s);I.setMatrixAt(i,M4.compose(V(x,y,z),Q.setFromEuler(E.set(rx,ry,rz)),v))};
// sol mouillé : transparent, laisse voir le monde en miroir
const gnd=add(new THREE.PlaneGeometry(90,130,30,90).rotateX(-Math.PI/2).translate(0,-.25,-52),new THREE.ShaderMaterial({uniforms:{...U,uG:{value:col('#000')},uCc:{value:col('#000')},K:POW},vertexShader:`${BEND}varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*bend(q);}`,
 fragmentShader:`varying vec3 w;uniform float uScroll,uTime,uPulse,K,uFogD;uniform vec3 uG,uCc,uFog;${NOI}void main(){vec2 q=vec2(w.x,w.z-uScroll);float f=fb(q*.45);vec3 c=mix(uG,uG*1.8,f);vec2 pv=abs(fract(q*vec2(.55,.28))-.5);c*=1.-.35*smoothstep(.47,.49,max(pv.x,pv.y));
 float pud=smoothstep(.36,.56,fb(q*.23+4.));float rp=0.;for(int i=0;i<2;i++){vec2 g=q*(1.1+.5*float(i))+float(i)*5.;vec2 id=floor(g);float h=h2(id);float a=fract(uTime*1.3+h*7.);float r=length(fract(g)-.5-.25*(vec2(h,h2(id+2.))-.5));rp+=smoothstep(.035,.0,abs(r-a*.42))*(1.-a);}
 c+=uCc*rp*.4*(.25+K*.6);float a=mix(.88,.5,pud);float d=length(w-cameraPosition);float fo=1.-exp(-pow(d*uFogD,2.2));c=mix(c,uFog,fo);a=mix(a,1.,fo);gl_FragColor=vec4(c,a);}`,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor}));gnd.renderOrder=1;
// piste
const LU={uL:{value:[0,0]},uH:{value:[0,0]},c0:{value:col(LC[0])},c1:{value:col(LC[1])},K:POW,uFz:{value:0}};
const laneM=add(new THREE.PlaneGeometry(LW+.3,104,2,100).rotateX(-Math.PI/2).translate(0,0,-46),new THREE.ShaderMaterial({uniforms:{...U,...LU},vertexShader:`${BEND}varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*bend(q);}`,
 fragmentShader:`varying vec3 w;uniform float uScroll,uTime,uPulse,K,uFogD,uFz;uniform float uL[2],uH[2];uniform vec3 c0,c1,uFog,uSkyC;${NOI}void main(){float x=w.x;float z=w.z-uScroll;float hw=${(LW/2).toFixed(3)};float sd=step(0.,x);vec3 lc=mix(c0,c1,sd);float l=mix(uL[0],uL[1],sd),h=mix(uH[0],uH[1],sd);
 vec3 c=mix(vec3(.045,.035,.10),vec3(.10,.07,.2),.5+.5*sin(z*.4));c+=uSkyC*.10;float e=0.;float bz=abs(fract(z/${D.toFixed(2)}+.5)-.5)*${D.toFixed(2)};float bl=smoothstep(.07,.03,bz);c+=bl*.28;float ch=abs(fract((z+abs(abs(x)-hw*.5)*1.2)/${(D/2).toFixed(2)})-.5);c+=lc*.10*K*smoothstep(.12,.0,ch);
 float dd=exp(-max(-w.z,0.)*.06);dd*=1.-.75*smoothstep(1.8,5.,w.z);c+=lc*(l*.62*dd+h*.25*dd);float ce=smoothstep(.05,.02,abs(x));c+=ce*(.35+.5*uPulse*K)*vec3(1.);
 float ed=smoothstep(.22,.10,abs(abs(x)-hw));c=mix(c,mix(lc,vec3(1.),.25)*(.35+.9*K),ed);e+=ed*K*(.5+.5*uPulse);c=mix(c,vec3(.62,.88,1.)*(.55+.3*fb(vec2(x,z)*2.)),uFz*.6);
 float d=length(w-cameraPosition);float f=1.-exp(-pow(d*uFogD*.85,2.4));c=mix(c,uFog,f);float al=.93*smoothstep(6.4,4.2,w.z);gl_FragColor=vec4(c,al*1.);gl_FragColor.a=al;}`,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor}));laneM.renderOrder=2;
// zones de frappe
const padG=(()=>{const s=new THREE.Shape(),w=LW/4-.12,h=1.35,r=.22;const rr=(p,w,h,r)=>{p.moveTo(-w+r,-h);p.lineTo(w-r,-h);p.quadraticCurveTo(w,-h,w,-h+r);p.lineTo(w,h-r);p.quadraticCurveTo(w,h,w-r,h);p.lineTo(-w+r,h);p.quadraticCurveTo(-w,h,-w,h-r);p.lineTo(-w,-h+r);p.quadraticCurveTo(-w,-h,-w+r,-h)};rr(s,w,h,r);const o=new THREE.Path();rr(o,w-.08,h-.08,r-.05);s.holes.push(o);return new THREE.ShapeGeometry(s,8).rotateX(-Math.PI/2)})();
const pads=[0,1].map(l=>{const m=glow('',{c:LC[l],b:.6});const a=add(padG,m);a.position.set(lane(l),.04,.25);a.renderOrder=3;const f=glow('vec2 q=abs(vU-.5)*2.;a=smoothstep(1.,.2,max(q.x,q.y))*.8+.2',{c:LC[l],k:0,b:.25});const b=add(new THREE.PlaneGeometry(LW/2-.3,2.6).rotateX(-Math.PI/2),f);b.position.set(lane(l),.03,.25);b.renderOrder=3;return{m,f,a}});
// tuiles
const TL=1.7,tG=(w,c)=>P(box(w,.46,TL,.14,4),c,{f:v=>{const t=col(c);if(v.y<.05)t.multiplyScalar(.45);else t.lerp(col('#ffffff'),clamp(-v.z/TL+.2)*.3);const ed=Math.max(Math.abs(v.x)/(w/2),Math.abs(v.z)/(TL/2));return['#'+t.getHexString(),v.y>.1?(ed>.86?.95:.3):.05]}});
const tMat=toon({spec:.7,gloss:55,rim:.35,fog:.75,emi:.55}),hMat=toon({spec:.25,rim:.15,fog:.6,emi:.35});const tGeo=[tG(LW/2-.32,LC[0]),tG(LW/2-.32,LC[1]),tG(LW-.32,'#fff3d0')];
const lab=(s,f,w=512)=>{const m=new THREE.MeshBasicMaterial({map:text(s,{px:104,fill:f,w,h:150}),transparent:true,depthWrite:false,fog:false});m.onBeforeCompile=sh=>{sh.uniforms.uBend=U.uBend;sh.uniforms.uCurl=U.uCurl;sh.vertexShader=sh.vertexShader.replace('#include <common>',`#include <common>\n${BEND}`).replace('#include <project_vertex>','vec4 mvPosition=viewMatrix*bend(modelMatrix*vec4(transformed,1.));gl_Position=projectionMatrix*mvPosition;')};m.blending=THREE.CustomBlending;m.blendSrc=THREE.SrcAlphaFactor;m.blendDst=THREE.OneMinusSrcAlphaFactor;m.blendSrcAlpha=THREE.ZeroFactor;m.blendDstAlpha=THREE.OneFactor;return m};
const lM=[lab('LEFT','#fff'),lab('RIGHT','#fff'),lab('BOTH','#2a1650'),lab('HOLD','#fff')],lG=new THREE.PlaneGeometry(2.0,.86).rotateX(-Math.PI/2);
const tiles=notes.map((n,i)=>{const k=n.l<0?2:n.l,g=new THREE.Group();S.add(g);const len=n.d?n.d/spb*D:0;const m=add(n.d?J(P(new THREE.BoxGeometry(LW/2-.34,.4,1),LC[n.l],{e:.3}),...[-1,1].map(s=>P(new THREE.BoxGeometry(.13,.44,1.001),'#ffffff',{p:[s*(LW/4-.2),0,0],e:.9}))):tGeo[k],n.d?hMat:tMat,{p:g});const L=add(lG,lM[n.d?3:k],{p:g});L.renderOrder=5;return{g,m,L,n,len,s:n.b*D}});
// chaussures
const shoes=[0,1].map(l=>{const s=W.shoe(LC[l],l?1:-1);S.add(s.root);return s});
const shT=glow('float d=length(vU-.5)*2.;a=0.;gl_FragColor=vec4(0.,0.,0.,smoothstep(1.,.1,d)*.75*uK);return',{});shT.blending=THREE.CustomBlending;shT.blendSrc=THREE.ZeroFactor;shT.blendDst=THREE.OneMinusSrcAlphaFactor;shT.blendSrcAlpha=THREE.ZeroFactor;shT.blendDstAlpha=THREE.OneMinusSrcAlphaFactor;
const blob=(w,h)=>{const m=add(new THREE.PlaneGeometry(w,h).rotateX(-Math.PI/2),shT.clone());m.material.uniforms.uBend=U.uBend;m.material.uniforms.uCurl=U.uCurl;m.renderOrder=4;return m};const sSh=[blob(2.5,4.9),blob(2.5,4.9)];
// panthères : mascotte + 4 danseuses
const crew=[[0,-16.5,'#3a2a6a','#ffd23e',1,1.3,0],[-4.75,-7.8,'#3a2a8a','#ff3fa4',0,1.3,0],[4.75,-7.8,'#6a2a7a','#22c8ff',0,1.3,0],[-5.9,-17,'#27459a','#4dff9a',0,1.45,0],[5.9,-17,'#8a2a5a','#ffd23e',0,1.45,0]].map(([x,z,c,a,g,s,ph],i)=>{const C=W.panther(c,a,{glasses:g,fog:.2});C.root.scale.setScalar(s);S.add(C.root);const pl=i?add(J(P(cyl(1.15,1.3,.5,36),'#2a1a5a'),P(tor(1.2,.07,8,44),a,{p:[0,.22,0],r:[1.57,0,0],e:1}),P(cyl(1.0,1.0,.06,36),a,{p:[0,.26,0],e:.35})),tm({beat:.05,fog:.3}),{mir:1}):null;return{C,x,z,s,ph,pl,sh:blob(2.2,1.7)}});
// ville
const bM=tm({spec:.15,rim:.2,fog:.8}),NB=13;const blds=[0,1,2,3].map(i=>inst(W.building(i),bM,8,1));const pal=inst(W.palm(),tm({sway:.0035,fog:.75,side:THREE.DoubleSide}),16,1),lmp=inst(W.lamp(),tm({fog:.7}),16,1),cars=inst(W.car(),tm({spec:.6,fog:.7}),8,1),mov=inst(W.car(),tm({spec:.6,fog:.7}),4,1);
for(let i=0;i<8;i++){cars.setColorAt(i,col(['#ff3f7d','#33c8ff','#ffd23e','#8b5bff'][i%4]));if(i<4)mov.setColorAt(i,col(['#ffffff','#ff5f5f','#4dffb0','#ffb03e'][i]))}for(const a of[cars,mov])a.userData.m.instanceColor=a.instanceColor;
const signs=W.SIGNS.map((s,i)=>{const g=new THREE.Group();S.add(g);const c=W.NEON[i%5];add(P(box(3.3,1.3,.25,.14),'#12082a'),toon({fog:.7,rim:.2}),{p:g});const m=glow('vec4 q=texture2D(uMap,vU);a=q.a;c=mix(uC,vec3(1.),q.r*.55)',{c,b:.55,map:text(s,{px:116,w:512,h:200,font:'116px Lil'})});const q=add(new THREE.PlaneGeometry(3.1,1.21),m,{p:g});q.position.z=.16;return{g,m,i}});
const sky2=add(W.skyline(),tm({fog:.55,spec:0,rim:0}));sky2.position.set(0,-6,-92);
const clubG=new THREE.Group();S.add(clubG);add(W.club(),tm({fog:.25,rim:.25}),{p:clubG});const cs=add(new THREE.PlaneGeometry(9.4,2),glow('vec4 q=texture2D(uMap,vU);a=q.a;c=mix(uC,vec3(1.),q.r*.35)',{c:'#ff4fb0',b:.6,map:text('MACARENA',{w:1024,h:220,font:'190px Lil'})}),{p:clubG});cs.position.set(0,10.1,2.8);cs.scale.setScalar(.92);
// égaliseur le long de la piste
const eq=inst(P(box(.2,1,.2,.05),'#ffffff',{e:.9}).translate(0,.5,0),tm({fog:.7}),88);for(let i=0;i<88;i++)eq.setColorAt(i,col(W.NEON[(i>>1)%5]));
// guirlandes lumineuses au-dessus de la rue
const gar=inst(P(sph(.17,10,8),'#ffffff',{e:1}),tm({fog:.6}),4*19);for(let i=0;i<76;i++)gar.setColorAt(i,col(W.NEON[i%5]));
// pluie
const NR=900,rain=inst(new THREE.BoxGeometry(.022,1,.022),glow('a=.42',{c:'#cfe0ff',b:.0}),NR);rain.renderOrder=8;
// éclats
const NBu=16,BM=inst(P(star(4,.2,.075,.05),'#ffffff',{e:1}),toon({fog:0,spec:0,emi:1}),NBu*22),bc=new THREE.Color();BM.setColorAt(0,bc);
const ring=i=>{const m=add(new THREE.PlaneGeometry(1,1).rotateX(-Math.PI/2),glow('float d=length(vU-.5)*2.;a=smoothstep(.12,.0,abs(d-.86))',{c:'#fff',b:.6}));m.renderOrder=6;return m};const rings=Array.from({length:8},ring);
const beam=i=>{const m=add(new THREE.PlaneGeometry(1,1).translate(0,.5,0),glow('a=pow(1.-vU.y,1.8)*smoothstep(.5,.15,abs(vU.x-.5))',{c:'#fff',b:.25}));m.renderOrder=6;return m};const beams=Array.from({length:8},beam);
// confettis d'arrivée
const cf=inst(P(new THREE.BoxGeometry(.2,.02,.12),'#ffffff',{e:.35}),toon({fog:0}),260);for(let i=0;i<260;i++)cf.setColorAt(i,col(W.NEON[i%5]));
// ---------- HUD
const H=new THREE.Scene(),hc=new THREE.OrthographicCamera(0,Wd,Hd,0,-1,1);const hq=(w,h,x,y,map,o={})=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map,transparent:true,depthTest:false,color:o.c??'#fff',opacity:o.o??1}));m.position.set(x,Hd-y,0);m.renderOrder=o.r??0;H.add(m);return m};
const grad=(t,o)=>{const c=document.createElement('canvas');c.width=o.w;c.height=o.h;const x=c.getContext('2d');x.font=o.font;x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';const g=x.createLinearGradient(0,o.h*.2,0,o.h*.8);o.g.forEach((k,i)=>g.addColorStop(i/(o.g.length-1),k));x.shadowColor=o.gl;x.shadowBlur=o.gb??34;x.lineWidth=o.lw??22;x.strokeStyle=o.st??'#1c0838';x.strokeText(t,o.w/2,o.h/2);x.shadowBlur=0;x.strokeText(t,o.w/2,o.h/2);x.fillStyle=g;x.fillText(t,o.w/2,o.h/2);const T=new THREE.CanvasTexture(c);T.minFilter=THREE.LinearFilter;T.generateMipmaps=false;return T};
const hT=hq(1080,230,540,168,grad(SG.title,{w:1080,h:230,font:'150px Lil',g:['#ffffff','#ffc0ea','#ff5fb8'],gl:'#ff3fa4'})),hA=hq(700,60,540,258,text(SG.artist,{w:700,h:60,px:38,stroke:'#1c0838',sw:10}));
hq(620,14,540,304,null,{c:'#ffffff',o:.22});const hB=hq(1,14,0,304,null,{c:'#ff5fb8',r:1});const hI=hq(66,66,0,304,text('👟',{w:96,h:96,font:'74px Noto Color Emoji'}),{r:2});hq(56,56,884,304,text('🏆',{w:96,h:96,font:'74px Noto Color Emoji'}),{r:1});
const cache={};const tex=(k,f)=>cache[k]??=f();const hS=hq(760,120,540,374,null,{r:2}),hP=hq(560,80,540,440,null,{r:2}),hM=hq(1080,300,540,760,null,{r:5}),hV=hq(1080,1920,540,960,null,{r:4});
const frost=(()=>{const c=document.createElement('canvas');c.width=540;c.height=960;const x=c.getContext('2d');for(let s=0;s<2;s++)for(let i=0;i<34;i++){const y=i/34*960+hash(i+s*50)*18,l=30+hash(i*3+s)*75,h=17;const g=x.createLinearGradient(s?540:0,0,s?540-l:l,0);g.addColorStop(0,'rgba(235,250,255,.95)');g.addColorStop(1,'rgba(120,210,255,.35)');x.fillStyle=g;x.beginPath();x.moveTo(s?540:0,y-h);x.lineTo(s?540-l:l,y+hash(i)*10);x.lineTo(s?540:0,y+h);x.fill()}for(let i=0;i<22;i++){const X=i/22*540,l=20+hash(i*7)*50;x.fillStyle='rgba(215,244,255,.8)';x.beginPath();x.moveTo(X-14,0);x.lineTo(X,l);x.lineTo(X+14,0);x.fill()}return new THREE.CanvasTexture(c)})();hV.material.map=frost;
// ---------- post-traitement
const RT=new THREE.WebGLRenderTarget(Wd,Hd,{samples:4}),b1=new THREE.WebGLRenderTarget(270,480),b2=b1.clone(),b3=new THREE.WebGLRenderTarget(90,160),b4=b3.clone();
const pm=(u,f)=>new THREE.ShaderMaterial({uniforms:u,vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 p;'+f,depthTest:false,depthWrite:false});
const mBr=pm({m:{value:null},s:{value:new THREE.Vector2(1/Wd,1/Hd)}},'uniform sampler2D m;uniform vec2 s;void main(){vec3 c=vec3(0.);for(int i=0;i<2;i++)for(int j=0;j<2;j++){vec4 a=texture2D(m,p+(vec2(i,j)*2.-1.)*s);float l=max(a.r,max(a.g,a.b));c+=a.rgb*(a.a+.5*smoothstep(.93,1.,l)*step(.9,min(a.r,a.g)));}gl_FragColor=vec4(c*.25,1.);}');
const mBl=pm({m:{value:null},s:{value:new THREE.Vector2()}},'uniform sampler2D m;uniform vec2 s;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-5;i<=5;i++){float k=exp(-float(i*i)/9.);c+=texture2D(m,p+s*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}');
const mF=pm({m:{value:RT.texture},a:{value:b1.texture},b:{value:b3.texture},ab:{value:0},fl:{value:0},t:{value:0}},'uniform sampler2D m,a,b;uniform float ab,fl,t;void main(){vec2 d=p-.5;vec3 c;c.r=texture2D(m,p+d*ab).r;c.g=texture2D(m,p).g;c.b=texture2D(m,p-d*ab).b;vec3 g=texture2D(a,p).rgb*.75+texture2D(b,p).rgb*1.0;c=1.-(1.-clamp(c,0.,1.))*exp(-g);float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.12);c*=1.-.42*pow(length(d*vec2(.9,1.)),2.2)*1.6;c+=fl;c+=(fract(sin(dot(p*917.,vec2(12.9898,78.233))+t)*43758.5)-.5)*.012;gl_FragColor=vec4(c,1.);}');
const pS=new THREE.Scene(),pQ=FSQ(mBr);pS.add(pQ);const pass=(m,rt)=>{pQ.material=m;R.setRenderTarget(rt);R.render(pS,oc)};
// ---------- rendu d'une image
const pc=(a,b,k)=>col(a).lerp(col(b),k),FL=V();
function frame(t){
 const b=beat(t),S0=scroll(t),w=wt(t),fz=t>=fz0&&t<fz1?1:0,fzS=fz?ss(0,.12,t-fz0):t>=fz1?1-ss(0,.18,t-fz1):0,on=t<drop?(t>drop-.5*spb&&hash(Math.floor(t*22))>.55?.5:0):1-.0*ss(0,.1,t-drop);
 const pulse=fz?0:Math.pow(1-(((b%1)+1)%1),2.2),K=mix(on,1,0);U.uTime.value=w;U.uPulse.value=pulse;U.uScroll.value=S0;POW.value=mix(.2,1.15,K);U.uBend.value=.0011;U.uCurl.value=.0011*Math.sin(b*.16)*ss(0,6,b)*(1-ss(endb-10,endb-3,b));
 const A=W.PAL.off,B=W.PAL.on,I=W.PAL.ice,pk=k=>pc(A[k],B[k],K).lerp(col(I[k]),fzS*.85);skyM.uniforms.uA.value=pk('a');skyM.uniforms.uB.value=pk('b');skyM.uniforms.uC.value=pk('c');skyM.uniforms.t.value=w;skyM.uniforms.P.value=pulse;skyM.uniforms.K.value=K*(1-fzS);
 U.uFog.value.copy(pk('b').lerp(pk('c'),.35));U.uFogD.value=.0135;U.uSunC.value=pk('sun').multiplyScalar(.62);U.uSkyC.value=pk('sky').multiplyScalar(.62);U.uGndC.value=pk('gnd').multiplyScalar(.8);U.uRimC.value=pk('c').lerp(col('#fff'),.25);U.uSun.value.set(.35,.75,.55).normalize();gnd.material.uniforms.uG.value=pk('g');gnd.material.uniforms.uCc.value=pk('c');LU.uFz.value=fzS;
 // frappes
 const L=[0,0],Hd_=[0,0];let kick=0,combo=0,lastN=null,flash=[0,0,0];const hits=[];for(const n of notes){if(n.t>t)break;combo++;lastN=n;const a=t-n.t;for(const l of n.l<0?[0,1]:[n.l]){L[l]=Math.max(L[l],Math.exp(-a*7));if(n.d&&a<n.d)Hd_[l]=1;if(a<.75)hits.push({n,l,a});const c=col(LC[l]),q=Math.exp(-a*9)*.55;flash[0]+=c.r*q;flash[1]+=c.g*q;flash[2]+=c.b*q}kick=Math.max(kick,Math.exp(-a*10)*(n.l<0?1:.55))}
 LU.uL.value=L;LU.uH.value=Hd_;U.uFlash.value.setRGB(...flash.map(x=>Math.min(1.3,x)));U.uFlashP.value.set(0,1,0);
 // caméra
 const dz=t>drop?Math.exp(-(t-drop)*2.6):0,en=ss(endb+.1,endb+2.6,b);cam.fov=62+7*dz-1.2*pulse*K-1*kick;cam.updateProjectionMatrix();cam.position.set(.28*Math.sin(b*.39)*(1-fzS),6.7+.12*Math.sin(b*Math.PI)-.12*kick,10.9-.5*fzS);cam.rotation.set(-.36+.004*kick+.02*en,0,.012*Math.sin(b*Math.PI/2)*K*(1-fzS));
 pads.forEach((p,l)=>{p.m.uniforms.uK.value=.75+.6*L[l]+.3*Hd_[l];p.f.uniforms.uK.value=.12+1.0*L[l]+.55*Hd_[l]*(.8+.2*Math.sin(t*40));p.a.scale.setScalar(1+.07*L[l])});
 // tuiles
 for(const q of tiles){const n=q.n;let z=-(q.s-S0);const past=t>=n.t,on=n.d?t<n.t+n.d:!past;q.g.visible=on&&z>-92;if(!q.g.visible)continue;const x=lane(n.l);if(n.d){const L0=past?(n.d-(t-n.t))/spb*D:q.len;const zf=past?1.1:z+TL/2;q.g.position.set(x,.22,0);const len=Math.max(.2,past?L0:q.len);q.m.scale.set(1,1,len);q.m.position.z=zf-len/2;q.L.position.set(0,.24,past?zf-Math.min(len*.5,6):zf-1.0);q.L.visible=len>1.4;q.L.scale.set(1.4,1,2.0)}else{q.g.position.set(x,.26,z);q.L.position.set(0,.262,.12);q.L.scale.set(n.l<0?1.75:1.35,1,1.75)}}
 // baskets : pointe levée, claque au temps juste
 shoes.forEach((s,l)=>{let nx=1e9,pv=-1e9,hold=0,pg=1e9;for(const n of notes){if(n.l>=0&&n.l!=l)continue;const e=n.t+n.d;if(n.t<=t){pv=Math.max(pv,n.t);if(t<e)hold=1;else if(n.d&&t-e<9)pg=Math.min(pg,t-e)}else{nx=Math.min(nx,n.t)}}
  const since=t-pv,win=Math.min(.34,(nx-pv)*.72),u=clamp(1-(nx-t)/win);let up=.68,y=0;const dn=hold?1:Math.exp(-Math.max(0,since-.05)*8);up*=1-dn;if(!hold&&nx-t<win){const k=Math.sin(Math.PI*Math.pow(u,1.9)*.98);up=mix(up,.85,ss(0,.6,u))*(1-ss(.82,1,u));y=1.05*k}
  up+=.05*Math.sin(b*TAU)*(1-fz)*(1-dn);let zz=1.15,yy=.42,ry=(l?-1:1)*.05,rz=0;if(b>endb){const j=Math.abs(Math.sin((b-endb)*Math.PI))*1.3;y=Math.max(y,b>endb+.4?j:0);rz=(l?-1:1)*.18*Math.sin((b-endb)*Math.PI)}if(fz){rz=.03*Math.sin(t*60);up=.5}
  const sq=Math.exp(-since*14)*.16;s.root.position.set(lane(l)*(1+.5*ss(endb+.3,endb+1.6,b)),yy+y,zz);s.root.rotation.set(0,0,0);s.root.rotateY(ry);s.root.rotateX(up+.2);s.root.rotateZ(rz);s.root.translateZ(-.0);s.root.position.y+=0;s.root.scale.set(1.12*(1+sq),1.12*(1-sq*1.4),1.12*(1+sq*.6));const bl=((b*1+l*.13)%5.3)<.13;const sh=since<.2||hold||b>endb+.2;s.open.visible=!sh;s.shut.visible=sh;s.open.scale.y=bl?.15:1;
  sSh[l].position.set(lane(l),.05,1.15);sSh[l].material.uniforms.uK.value=.95-.45*clamp(y);sSh[l].scale.setScalar(1-.12*clamp(y))});
 // danseuses
 crew.forEach((c,i)=>{const mm=i==0;let z=c.z;const eb=fz?FZ.b:b;W.macarena(c.C,eb+8,mix(.6,1,K),0);let x=c.x;if(mm){x=.0+lane(Math.floor(b/2)%2)*.0;const u=ss(endb,endb+1.8,b);z=mix(-16.5,-9.5,u);c.C.root.scale.setScalar(mix(1.3,1.55,u))}else z=c.z;c.C.root.position.set(x,(mm?.2:.28)+1.62*c.s,z);if(mm){const hop=Math.abs(Math.sin(b*Math.PI))*.35*(1-fz);c.C.root.position.y+=hop}c.sh.position.set(x,mm?.06:.32,z);if(c.pl){for(const o of[c.pl,c.pl.userData.m])o.position.set(x,0,z)}});
 // ville qui défile
 const lp=(z0,span,near=9)=>{const z=((z0+S0)%span+span)%span;return z-span+near},far=z=>1; const endZ=-(endb*D+14-S0)-6;const vis=z=>z>endZ-1?1:0;
 const sp=9.2,N=16;let ct=[0,0,0,0];for(let i=0;i<32;i++){const sd=i%2?1:-1,j=i>>1,k=(j*7+(i%2)*3)%4;const z=lp(j*6.9,N*6.9,10);const idx=ct[k]++;put(blds[k],idx%8,sd*(12.6+hash(i)*2.4),-.25,z,sd>0?-1.0:1.0,1)}
 for(let i=0;i<16;i++){const sd=i%2?1:-1;let z=lp((i>>1)*13.5,108,9);put(pal,i,sd*(7.3+hash(i)*.6),-.25,z,sd>0?Math.PI+.4:-.4,.9+hash(i*3)*.35);z=lp((i>>1)*13.5+6.7,108,9);put(lmp,i,sd*6.9,-.25,z,sd>0?Math.PI:0,.95)}
 for(let i=0;i<8;i++){const sd=i%2?1:-1;const z=lp((i>>1)*27+9+(i%2)*11,108,9);put(cars,i,sd*8.9,-.25+.09*pulse*K*Math.abs(Math.sin(i+b)),z,sd>0?.12:-.12,1.0,0,.05*pulse*K);}
 for(let i=0;i<4;i++){const sd=i%2?1:-1;const z=((i*31+w*(sd>0?-17:26))%120+120)%120-108;put(mov,i,sd*10.9,-.25,z,sd>0?0:Math.PI,1)}
 [...blds,pal,lmp,cars,mov].forEach(o=>o.instanceMatrix.needsUpdate=true);
 signs.forEach((s,i)=>{const sd=i%2?1:-1,z=lp((i>>1)*27+3+(i%2)*13,108,9);s.g.position.set(sd*9.1,5.0+(i%3)*1.1,z);s.g.rotation.y=sd>0?-.5:.5;s.g.scale.setScalar(1.05+.06*pulse*K);const fk=hash(Math.floor(t*14)+i*9)>.93?.35:1;s.m.uniforms.uK.value=mix(.12,1.05*fk,K)});
 // arrivée
 const cz=-(endb*D+21-S0)-6;clubG.position.set(0,-.25,cz);clubG.visible=cz>-150;clubG.scale.setScalar(1+.012*pulse);cs.material.uniforms.uK.value=(.8+.4*pulse);
 // égaliseur, guirlandes
 const fi=Math.min(SG.spec.length-1,Math.floor((fz?fz0:t)*60)),sc=SG.spec[Math.max(0,fi)];for(let i=0;i<88;i++){const sd=i%2?1:-1,j=i>>1,v=sc[(j%16)];put(eq,i,sd*(LW/2+.42),0,3.5-j*1.35,0,[1,.12+1.7*v*mix(.25,1,K),1])}eq.instanceMatrix.needsUpdate=true;
 for(let k=0;k<4;k++){const z=lp(k*27+5,108,9);for(let i=0;i<19;i++){const u=i/18*2-1;put(gar,k*19+i,u*8.6,7.6+2.2*u*u+.08*Math.sin(w*2+i),z,0,.9+.45*(((i+Math.floor(b))%2+2)%2)*K)}}gar.instanceMatrix.needsUpdate=true;
 // pluie : tombe, puis reste suspendue pendant le FREEZE
 for(let i=0;i<NR;i++){const v=21+hash(i*3)*9,y=((hash(i)*17-w*v)%17+17)%17-.2,z=((hash(i*7)*62+S0*.55)%62+62)%62-61;const len=fz?mix(.85,.16,fzS):.95;put(rain,i,(hash(i*5)-.5)*30,y,z,0,[fz?3.2*fzS+1:1,len,fz?3.2*fzS+1:1],.05)}rain.instanceMatrix.needsUpdate=true;rain.material.uniforms.uK.value=mix(.55,.85,K)+fzS*1.2;
 // effets de frappe
 rings.forEach((r,i)=>{const h=hits[hits.length-1-i];r.visible=!!h&&h.a<.5;beams[i].visible=!!h&&h.a<.32;if(!h)return;const q=h.a/.5;r.position.set(lane(h.l),.07,.1);r.scale.setScalar(1.6+4.2*Math.sqrt(q));r.material.uniforms.uK.value=(1-q)*1.3;r.material.uniforms.uC.value.set(LC[h.l]).lerp(col('#fff'),.35);const B_=beams[i];B_.position.set(lane(h.l),.05,-1.0);B_.scale.set(2.2,5.5*(1-.4*h.a/.32),1);B_.material.uniforms.uK.value=.5*(1-h.a/.32);B_.material.uniforms.uC.value.set(LC[h.l])});
 let m=0;const cc=['#ffffff','#ffd23e'];for(const h of hits.slice(-NBu)){for(let i=0;i<22;i++){const s=h.n.b*77+h.l*13+i*3.7,an=hash(s)*TAU,v=2.2+hash(s+1)*4.8,vy=4.5+hash(s+2)*6.5,a=h.a;put(BM,m,lane(h.l)+Math.cos(an)*(.8+v*a),.35+vy*a-10.5*a*a,.0+Math.sin(an)*(.9+v*a)*.8,a*9+s,(1-a/.75)*(.7+hash(s+4)*.9),a*7,a*5);BM.setColorAt(m,bc.set(i%3==0?LC[h.l]:cc[i%2]));m++}}
 for(const l of[0,1])if(Hd_[l])for(let i=0;i<10&&m<BM.count;i++){const ph=(t*2.6+i/10)%1,s=Math.floor(t*2.6+i/10)*3+i*7;put(BM,m,lane(l)+(hash(s)-.5)*2.2,.3+ph*4.2,-1+(hash(s+2)-.5)*1.4,ph*6,(1-ph)*1.0,ph*4);BM.setColorAt(m,bc.set(i%2?LC[l]:'#ffffff'));m++}
 for(;m<BM.count;m++)put(BM,m,0,-99,0,0,.001);BM.instanceMatrix.needsUpdate=true;BM.instanceColor.needsUpdate=true;
 cf.visible=b>endb;if(cf.visible){const a=t-SG.end;for(let i=0;i<260;i++){const sd=i%2?1:-1,v=5+hash(i)*7;const x=sd*5.5-sd*v*(1-Math.exp(-a*1.5))*.75*(hash(i*2)+.2),y=1+(9+hash(i*5)*9)*(1-Math.exp(-a*2.2))-3.1*a*(.6+hash(i*4));put(cf,i,x+.3*Math.sin(a*4+i),Math.max(.05,y),-1-hash(i*9)*9,a*5+i,1.5,a*(3+hash(i)*6),a*4)}cf.instanceMatrix.needsUpdate=true}
 // HUD
 const eo=1-ss(endb,endb+.5,b);for(const x of[hT,hA,hB,hI])x.material.opacity=eo;H.children.forEach(x=>{if(x.geometry.parameters.width==620)x.material.opacity=.22*eo;if(x.position.x==884)x.material.opacity=eo});const pr=clamp((t-lead)/(SG.end-lead));hB.scale.x=Math.max(1,620*pr);hB.position.x=230+310*pr;hI.position.x=230+620*pr;hI.position.y=Hd-304+6*pulse;hI.rotation.z=.2*Math.sin(b*Math.PI);hT.scale.setScalar(1+.025*pulse*K);
 const done=b>=endb;hS.visible=combo>0&&!done;if(hS.visible){const a=t-lastN.t;hS.material.map=tex('s'+combo,()=>grad('STREAK x'+combo,{w:760,h:120,font:'78px Lil',g:['#fffbd0','#ffd23e','#ff9a2e'],gl:'#ff9a2e',gb:16,lw:14}));hS.scale.setScalar(1+.22*Math.exp(-a*12));
  const wd=lastN.l<0?'BOTH!':lastN.d&&t<lastN.t+lastN.d?'HOLD...':'PERFECT!';hP.visible=a<.45||Hd_[lastN.l];hP.material.map=tex('p'+wd,()=>text(wd,{w:560,h:80,px:44,stroke:'#1c0838',sw:12}));hP.material.opacity=1-ss(.3,.45,Hd_[lastN.l]?0:a)}else hP.visible=false;
 const msg=(t<lead-.9)?['READY?',t,.9]:t<lead-.1?['GO!',t-(lead-.9),.8]:fz?(t<fz1-spb?['FREEZE!',t-fz0,9]:['GO!',t-(fz1-spb),9]):done?['YOU MADE IT!',t-SG.end-.12,9]:(t>drop&&t<drop+1)?['DANCE!',t-drop,1]:null;hM.visible=!!msg&&msg[1]>0;if(hM.visible){const ic=fz&&msg[0]!='GO!';hM.material.map=tex('m'+msg[0]+ic,()=>grad(msg[0],{w:1080,h:300,font:(msg[0].length>8?150:190)+'px Lil',g:ic?['#ffffff','#bff0ff','#5fc8ff']:['#ffffff','#ffe98a','#ffb02e'],gl:ic?'#5fc8ff':'#ff3fa4',gb:44,lw:30}));const a=msg[1];hM.scale.setScalar((1+.9*Math.exp(-a*11)*Math.cos(a*20))*(fz?1:1+.03*pulse));hM.material.opacity=msg[2]<9?1-ss(msg[2]*.7,msg[2],a):1;hM.position.y=Hd-(done?345:760)}
 hV.visible=fzS>.01;hV.material.opacity=fzS*.95;hV.scale.setScalar(1+.25*(1-fzS));
 // passes
 R.setRenderTarget(skyRT);R.render(skyS,oc);R.setRenderTarget(RT);R.setClearColor(0,0);R.clear();R.render(S,cam);
 mBr.uniforms.m.value=RT.texture;pass(mBr,b1);const bl=(src,dst,x,y)=>{mBl.uniforms.m.value=src.texture;mBl.uniforms.s.value.set(x,y);pass(mBl,dst)};bl(b1,b2,1/270,0);bl(b2,b1,0,1/480);bl(b1,b4,2/270,0);bl(b4,b3,0,1/160);bl(b3,b4,1.3/90,0);bl(b4,b3,0,1.3/160);
 mF.uniforms.ab.value=.004*dz+.0018*kick;mF.uniforms.fl.value=.75*(t>drop?Math.exp(-(t-drop)*9):0)+(t>=fz0?.45*Math.exp(-(t-fz0)*12):0)+(t>=fz1?.5*Math.exp(-(t-fz1)*9):0);mF.uniforms.t.value=t%7;pass(mF,null);R.render(H,hc)}
window.dur=SG.dur;window.frame=frame;
window.send=async(t,url)=>{frame(t);const b=new Uint8Array(Wd*Hd*4);gl.readPixels(0,0,Wd,Hd,gl.RGBA,gl.UNSIGNED_BYTE,b);await fetch(url,{method:'POST',body:b})};
window.ready=true;
