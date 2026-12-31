// Les 6 univers. pal[i] = ambiance du niveau i : a,b,c = ciel haut/milieu/horizon ; g1,g2 = sol ; sun/sky/gnd = lumières ; glow = accent
import {THREE,V,P,J,mv,box,sph,cyl,cone,tor,cap,ico,lathe,tube,star,crystal,loft,fur,hash,TAU,U,clamp,mix,col} from './kit.js';
const pal=(a,b,c,g1,g2,sun,sky,gnd,glow)=>({a,b,c,g1,g2,sun,sky,gnd,glow});
const swirl=(c1,c2,n=3)=>v=>[Math.sin(Math.atan2(v.y,v.x)*n+Math.hypot(v.x,v.y)*5)>0?c1:c2,.12];
const R=(i,a,b)=>a+(b-a)*hash(i);
// --- éléments réutilisés
const pine=(snow,lights)=>{const g=[P(cyl(.22,.3,1,8),'#5a3a28',{p:[0,.4,0]})];for(let i=0;i<4;i++){const r=1.7-i*.37,y=1.2+i*.95;g.push(P(cone(r,1.5,10),'#1f6b5c',{c2:'#2f9a7a',p:[0,y,0]}),P(cone(r*.8,1.05,10),'#ffffff',{p:[0,y+.27,0],e:.05}));if(lights)for(let k=0;k<7;k++){const a=k/7*TAU+i;g.push(P(sph(.11,8,6),['#ff4f6a','#ffe14d','#53e0ff','#ff8af0'][(k+i)%4],{p:[Math.cos(a)*r*.93,y-.62,Math.sin(a)*r*.93],e:1}))}}g.push(P(star(5,.42,.19,.12),'#ffe14d',{p:[0,5.0,0],e:1}));return J(g)};
const house=(w,r,win,o={})=>J(P(box(2.6,2.2,2.4,.08),w,{p:[0,1.1,0]}),P(cone(2.35,1.8,4),r,{p:[0,3.0,0],r:[0,Math.PI/4,0]}),o.snow?P(cone(2.1,1.5,4),'#ffffff',{p:[0,3.28,0],r:[0,Math.PI/4,0],e:.05}):null,P(box(.5,1.1,.5,.05),r,{p:[.8,3.3,.2]}),...[-1,1].flatMap(s=>[P(box(.6,.7,.12,.05),win,{p:[s*.7,1.3,1.2],e:1}),P(box(.12,.7,.6,.05),win,{p:[s*1.3,1.3,.1],e:1})]),P(box(.6,1.1,.12,.1),'#4a2a20',{p:[0,.55,1.22]}));
const mushroom=(c)=>J(P(lathe([[0,0],[.34,0],[.22,.6],[.2,1.5],[0,1.6]],14),'#e8dcff',{c2:'#ffffff',e:.25}),P(lathe([[0,2.35],[.5,2.25],[1.05,1.9],[1.3,1.42],[1.1,1.36],[.2,1.5],[0,1.5]],26),c,{c2:'#ffffff',e:.55}),...[[.5,2.12,.45,.17],[-.6,2.02,.3,.15],[.05,2.25,-.5,.16],[-.2,1.95,.85,.13],[.85,1.85,-.1,.12]].map(q=>P(sph(q[3],10,8),'#ffffff',{p:q.slice(0,3),s:[1,.6,1],e:1})));
const cluster=(c,n=6)=>J(Array.from({length:n},(_,i)=>{const a=i/n*TAU,h=R(i+3,1.6,3.6);return P(crystal(R(i,.28,.5),i?h:4.4),c,{c2:'#ffffff',p:i?[Math.cos(a)*.6,-.2,Math.sin(a)*.6]:[0,-.2,0],r:i?[Math.sin(a)*.42,0,-Math.cos(a)*.42]:[0,0,0],e:.45})}));
const rock=(c1,c2,h=2)=>{const g=ico(1,1);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=1+.28*Math.sin(x*5+y*3)*Math.cos(z*4+x);p.setXYZ(i,x*k,Math.max(-.2,y*k)*h,z*k)}g.computeVertexNormals();return P(g,c1,{c2})};
const jelly=c=>J(P(lathe([[0,1],[.45,.92],[.85,.6],[1,.1],[.8,.0],[.4,.2],[0,.3]],24),c,{c2:'#ffffff',e:.75}),...[0,1,2,3,4,5,6].map(i=>{const a=i/7*TAU,r=.55;return P(tube([[Math.cos(a)*r,.1,Math.sin(a)*r],[Math.cos(a)*r*1.25,-.7,Math.sin(a)*r],[Math.cos(a)*r*.8,-1.4,Math.sin(a)*r*1.2],[Math.cos(a)*r*1.2,-2.2,Math.sin(a)*r]],.055,12,5),c,{e:.8})}));
const fish=(c,c2)=>J(P(sph(.5,16,12),c,{s:[1.5,1,.5],f:v=>[Math.sin(v.x*11)>.25?c2:c,.15]}),P(cone(.42,.7,4),c2,{p:[-.95,0,0],r:[0,0,-1.57],s:[1,1,.25],e:.2}),P(cone(.25,.5,4),c2,{p:[.05,.55,0],s:[1,1,.25]}),...[-1,1].map(s=>P(sph(.1,8,6),'#ffffff',{p:[.45,.13,s*.21],e:.3})),...[-1,1].map(s=>P(sph(.055,8,6),'#111122',{p:[.49,.13,s*.28]})));
const bat=(c,e)=>J(P(sph(.28,12,8),c,{}),...[-1,1].map(s=>{const w=new THREE.BufferGeometry();const q=[[0,.1,0],[s*.8,.35,.1],[s*.5,-.2,0],[s*.8,.35,.1],[s*1.5,.05,0],[s*.95,-.25,0],[s*.8,.35,.1],[s*.95,-.25,0],[s*.5,-.2,0]];w.setAttribute('position',new THREE.Float32BufferAttribute(q.flat(),3));w.computeVertexNormals();return P(w,c)}),...[-1,1].map(s=>P(cone(.09,.22,5),c,{p:[s*.13,.28,0]})),...[-1,1].map(s=>P(sph(.06,8,6),e,{p:[s*.1,.05,.25],e:1})));
const ghostM=()=>J(P(lathe([[0,1],[.4,.9],[.62,.45],[.66,-.3],[.8,-.95],[.5,-.75],[.25,-.95],[0,-.6]],22),'#dfeaff',{c2:'#ffffff',e:.55}),...[-1,1].map(s=>P(sph(.12,10,8),'#1a1033',{p:[s*.22,.42,.52],s:[1,1.5,.6]})),P(sph(.13,10,8),'#1a1033',{p:[0,.08,.6],s:[1,1.3,.5]}));
const ship=c=>J(P(lathe([[0,1.6],[.25,1.2],[.5,.4],[.52,-.5],[.35,-1],[0,-1]],18),'#ffffff',{r:[0,0,-1.57]}),P(sph(.3,14,10),'#53e0ff',{p:[.45,.32,0],e:.8}),...[-1,1].map(s=>P(box(1,.1,.9,.04),c,{p:[-.55,0,s*.6],r:[0,s*.4,0]})),P(cone(.3,1.6,12),'#ffb13d',{p:[-1.8,0,0],r:[0,0,1.57],e:1}));
const NOI=`float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*ns(p);p=p*2.03+7.1;a*=.5;}return s;}`;
export {NOI};
export const WORLDS={
// ============================================================ 1. la grotte des cristaux
cave:{emoji:'👹',duo:['mushroom','golem'],boss:'golem',lanes:['#2f8cff','#ff3f7d'],D:7.2,
 evo:[['#ff5f7a','#8f7bff'],['#ffb02e','#31c7b5'],['#7ddb4a','#c04dff'],['#ff3b1f','#ff5a1f'],['#c03bff','#7a2bff']],
 pal:[pal('#0a0626','#2a1466','#7a3fd0','#1c1044','#37207a','#c9b0ff','#5a4ad0','#2a1050','#4fe0ff'),
  pal('#04152e','#0b3f66','#1fb0b8','#0a2440','#125a6a','#b0fff0','#3a8ad0','#0c2a4a','#5affc0'),
  pal('#1e0636','#5a1470','#ff5fb8','#2c0c48','#6a1f7a','#ffc0f0','#9a4ad0','#3a0a4a','#ff7af0'),
  pal('#1a0408','#5a0f14','#ff6a1f','#200808','#5a1610','#ffb080','#a03a30','#4a0c08','#ffb03a'),
  pal('#12021e','#4a0a52','#ff3f5f','#1a0418','#6a0f3a','#ff9ac0','#a030a0','#5a0c18','#ffd84d')],
 sky:`c=mix(uC,uB,smoothstep(.0,.42,p.y));c=mix(c,uA,smoothstep(.3,.95,p.y));float f=fb(vec2(p.x*3.+t*.05,p.y*4.-t*.08));c+=uC*.35*f*smoothstep(.8,.0,p.y);
  for(int i=0;i<5;i++){float k=float(i);float x=.1+.2*k+.06*sin(t*.3+k*2.);float d=abs(p.x-x-(p.y-1.)*(.25*sin(k*1.7+t*.2)));float s=smoothstep(.09,.0,d)*smoothstep(-.1,1.,p.y);c+=mix(uC,uG,.6)*s*(.16+.22*P);}
  float st=0.;for(int i=0;i<2;i++){float k=float(i);float q=p.x*(9.+k*5.)+k*3.;float hh=.10+.13*h2(vec2(floor(q),k))+.05*k;float e=abs(fract(q)-.5)*2.;float y=1.-hh*(1.-e)*1.35;c=mix(c,uA*(.55+.5*k),smoothstep(-.004,.004,p.y-y));}`,
 ground:`float f=fb(q*.55);c=mix(uG1,uG2,f);float v=abs(ns(q*.42+3.)-.5);float l=smoothstep(.055,.0,v);c=mix(c,uGl,l);e=l*(.6+.8*P);`,gh:1.5,
 props:[{g:()=>cluster('#ffffff'),n:26,x:[5.2,17],s:[.5,1.35],tint:['#4fe0ff','#ff5fd8','#8f7bff','#5affc0'],beat:.07},{g:()=>mushroom('#ffffff'),n:26,x:[4.4,13],s:[.5,1.5],tint:['#53e0ff','#ff7ad0','#a4ff6a','#ffb03a'],sway:.018,beat:.09},
  {g:()=>rock('#2a1a5c','#7a5fd0',2.6),n:22,x:[8,24],s:[1.2,3.2]},{g:()=>cluster('#ffffff',5),n:16,x:[3,16],s:[.8,1.8],y:19,flip:1,tint:['#8f7bff','#ff5fd8','#4fe0ff'],beat:.05}],
 horizon:()=>mv(cluster('#ffffff',5),{s:[1,1,1]}),hTint:['#4fe0ff','#ff5fd8','#8f7bff'],
 landmark:()=>J(Array.from({length:11},(_,i)=>{const a=(i-5)*.17;return P(crystal(1.7-Math.abs(i-5)*.12,17-Math.abs(i-5)*2.2,6),i%2?'#a48bff':'#5fd8ff',{c2:'#ffffff',p:[(i-5)*1.25,-2,Math.abs(i-5)*.5],r:[0,0,-a],e:.55})})),
 fly:[{g:()=>bat('#3a1a6a','#5affc0'),n:16,flap:.9,s:[.6,1.1],y:[5,12],v:5}],
 amb:{n:260,c:['#7dfcff','#ff8af0','#ffd84d'],size:[5,16],vy:.5,shape:0},burst:()=>crystal(.13,.5,5),bcol:['#7dfcff','#ff7af0','#ffffff','#ffd84d']},
// ============================================================ 2. le récif fluo
reef:{emoji:'🐙',duo:['octo','puffer'],boss:'octo',lanes:['#12b5ff','#ff5a4f'],D:7.4,
 evo:[['#ff7ab8','#4fc8ff'],['#b06bff','#ff9f3d'],['#5fe08a','#a04dff'],['#ff3b2f','#ff2f5f'],['#ff4fb0','#8b3dff']],
 pal:[pal('#0579b8','#0fb6d8','#8ff5e0','#e8c98a','#fff0bf','#fff7d8','#7fdcff','#1a7a9a','#fff27a'),
  pal('#063a8a','#1478d0','#5fe0ff','#6fa8c8','#bfe8e8','#d8fbff','#5fb0ff','#1a4a9a','#7dffea'),
  pal('#2a0a6a','#7a2fc0','#ff8ad8','#7a4ab0','#d08ae0','#ffe0ff','#b080ff','#5a1a8a','#ffb0f0'),
  pal('#03102e','#0a2f6a','#12c8a8','#0c2a4a','#146a7a','#a8ffe8','#2f78c0','#0a2a50','#4fffb0'),
  pal('#0a0428','#4a0f7a','#ff4f9a','#240a4a','#7a1f7a','#ffc0e8','#8a40d0','#3a0c58','#ffe14d')],
 sky:`c=mix(uC,uB,smoothstep(.0,.5,p.y));c=mix(c,uA,smoothstep(.35,1.,p.y));vec2 o=vec2(.62,1.25);float a=atan(p.x-o.x,o.y-p.y);float ry=ns(vec2(a*13.+t*.25,t*.2))*ns(vec2(a*29.-t*.3,4.));c+=uC*ry*1.25*smoothstep(.1,1.05,p.y)*(.8+.5*P);
  float w=ns(vec2(p.x*7./(1.35-p.y)+t*.4,3./(1.25-p.y)+t*.6));c+=vec3(.9,1.,1.)*smoothstep(.62,.9,w)*smoothstep(.72,1.,p.y)*.8;`,
 ground:`float f=fb(q*.35);c=mix(uG1,uG2,.5+.5*sin(q.y*1.3+f*7.+q.x*.6));float a=ns(q*.9+vec2(t*.5,t*.35)),b=ns(q*.9-vec2(t*.4,-t*.3)+9.);float k=pow(1.-abs(a-b),14.);c+=uC*k*.55;e=k*.12;`,gh:1.0,
 props:[{g:()=>{const br=(p,d,l,r,k,o)=>{const e=p.clone().addScaledVector(d,l);o.push(P(tube([p.toArray(),p.clone().lerp(e,.5).add(V(.06,0,.05)).toArray(),e.toArray()],r,6,6),'#ffffff',{e:.08}),P(sph(r*1.25,8,6),'#fff6c9',{p:e.toArray(),e:.45}));if(k)for(let i=0;i<3;i++){const a=i/3*TAU+k;br(e,V(d.x*.6+Math.cos(a)*.62,.8,d.z*.6+Math.sin(a)*.62).normalize(),l*.72,r*.72,k-1,o)}return o};return J(br(V(),V(0,1,0),1,.22,3,[]))},n:24,x:[4.6,15],s:[.7,1.6],tint:['#ff5f7a','#ff9f3d','#ff6ad8','#a86bff','#ffe14d'],beat:.05},
  {g:()=>J(P(cyl(.6,.75,.5,16),'#ffffff',{p:[0,.25,0]}),...Array.from({length:22},(_,i)=>{const r=Math.sqrt(i/22)*.55,a=i*2.4;return P(tube([[Math.cos(a)*r,.4,Math.sin(a)*r],[Math.cos(a)*r*1.4,.9,Math.sin(a)*r*1.4],[Math.cos(a)*r*1.9,1.5,Math.sin(a)*r*1.9]],.09,8,6),'#ffffff',{c2:'#fff27a',e:.3})})),n:24,x:[4.3,12],s:[.7,1.4],sway:.09,tint:['#53ffd0','#ff7ad0','#c08aff','#ffb03a']},
  {g:()=>J(...[0,1,2,3].map(i=>{const g=new THREE.PlaneGeometry(.55,7,1,14);const p=g.attributes.position;for(let k=0;k<p.count;k++){const y=p.getY(k)+3.5;p.setXYZ(k,p.getX(k)*(1.1-y/8)+Math.sin(y*1.3+i)*.25+(i-1.5)*.5,y,Math.cos(y+i)*.2+(i%2)*.4)}g.computeVertexNormals();return P(g,'#0f8a5a',{c2:'#7dff9a',e:.1})})),n:26,x:[7,20],s:[.8,1.7],sway:.022,ds:1},
  {g:()=>jelly('#ffffff'),n:16,x:[4.5,17],s:[.6,1.5],y:6.5,vy:3,sway:.05,beat:.16,tint:['#ff8af0','#7dfcff','#c08aff','#fff27a']},
  {g:()=>J(P(star(5,.9,.42,.2),'#ff8f3d',{r:[-1.35,0,0],p:[0,.2,0],e:.1}),rockAt('#5a78a8','#9fc0d8')),n:12,x:[4.2,10],s:[.6,1.1]}],
 horizon:()=>J(P(lathe([[0,0],[.9,0],[.7,1.5],[.95,3.2],[.8,3.5],[.45,3.3],[0,3.0]],14),'#ffffff',{e:.2})),hTint:['#ff7ab8','#ffb03a','#8f7bff','#53ffd0'],
 landmark:()=>J(P(box(20,1,6,.2),'#bfe8e0',{p:[0,-.5,0]}),...Array.from({length:7},(_,i)=>P(cyl(.75,.85,9,14),'#e8fff5',{p:[(i-3)*2.7,4.4,1.6],f:v=>[Math.sin(Math.atan2(v.z,v.x)*9)>.2?'#ffffff':'#a8d8d0',.12]})),P(box(20,1.2,5,.2),'#e8fff5',{p:[0,9.4,0],e:.1}),P(new THREE.CylinderGeometry(6.6,6.6,3,3),'#d0f5ea',{p:[0,11.6,.3],r:[Math.PI/2,0,0],s:[1.7,1,.62],e:.1}),P(sph(1.3),'#fff27a',{p:[0,11.6,2.2],e:1})),
 fly:[{g:()=>fish('#ff9f3d','#ffffff'),n:18,s:[.7,1.3],y:[2.5,9],v:4,side:1},{g:()=>fish('#53d0ff','#ffe14d'),n:18,s:[.5,1.1],y:[3,11],v:-5,side:1}],
 amb:{n:200,c:['#ffffff','#bff6ff'],size:[8,30],vy:2.4,shape:1},burst:()=>sph(.13,10,8),bcol:['#ffffff','#8ffcff','#fff27a','#ff8af0']},
// ============================================================ 3. le royaume sucré
candy:{emoji:'🍩',duo:['donut','bear'],boss:'bear',lanes:['#2fa8ff','#ff4f9a'],D:7.2,
 evo:[['#ff8ac0','#7de05a'],['#7a4a2a','#ffb02e'],['#8ae04a','#b06bff'],['#ff3b3b','#ff3b1f'],['#b04dff','#ff4fb0']],
 pal:[pal('#58c0ff','#a8e4ff','#fff0f8','#ff9ccc','#ffd0e8','#fff4e0','#e0c8ff','#d070a8','#ffffff'),
  pal('#ff9a6a','#ffc48a','#fff2c0','#ffb0a0','#ffe0b8','#fff0d0','#ffc0d0','#c06a70','#ffffff'),
  pal('#7a5af0','#c08aff','#ffc8f0','#b08aff','#e8c0ff','#ffe8ff','#c8a8ff','#7a4ac0','#fff27a'),
  pal('#3a0f5a','#a02a7a','#ff8a5a','#6a2a1a','#a0522a','#ffd0a0','#d070c0','#5a1a3a','#ffe14d'),
  pal('#1a0a4a','#6a1fa0','#ff5fb8','#4a1a7a','#a03ac0','#ffd0f8','#b070ff','#4a1070','#7dffea')],
 sky:`c=mix(uC,uB,smoothstep(.05,.5,p.y));c=mix(c,uA,smoothstep(.4,1.,p.y));vec2 d=p-vec2(.5,.36);d.x*=.5625;float a=atan(d.y,d.x);float r=smoothstep(-.12,.12,sin(a*12.+t*.35));c=mix(c,mix(c,uC,.6),r*smoothstep(1.,.05,length(d))*(.5+.35*P));
  float f=fb(vec2(p.x*3.2+t*.09,p.y*6.));float m=smoothstep(.46,.6,f+.12*sin(p.y*9.))*smoothstep(.98,.6,p.y);c=mix(c,vec3(1.,.97,1.)*mix(uC,vec3(1.),.6),m*.75);`,
 ground:`float w=sin(q.x*.9+sin(q.y*.35)*2.+q.y*.25);c=mix(uG1,uG2,smoothstep(-.15,.15,w));vec2 g=floor(q*1.7),f=fract(q*1.7)-.5;float a=h2(g)*6.28;f=mat2(cos(a),-sin(a),sin(a),cos(a))*f;float s=step(.62,h2(g+4.))*smoothstep(.09,.05,abs(f.y))*smoothstep(.32,.26,abs(f.x));vec3 k=.55+.45*cos(6.28*(h2(g+9.)+vec3(0.,.33,.67)));c=mix(c,k*1.15,s);e=s*.15;`,gh:1.3,
 props:[{g:()=>J(P(cyl(.09,.09,3.4,10),'#ffffff',{p:[0,1.7,0]}),P(lathe([[0,-.22],[.95,-.2],[1.12,0],[.95,.2],[0,.22]],36),'#fff',{r:[1.57,0,0],p:[0,4.2,0]}).clone(),P(new THREE.CircleGeometry(1.08,48),'#fff',{p:[0,4.2,.23],f:swirl('#ff4f8f','#ffffff')}),P(box(.9,.35,.12,.1),'#ffe14d',{p:[0,3.0,.1],r:[0,0,.25]})),n:24,x:[4.8,15],s:[.7,1.5],sway:.012,beat:.05,tint:['#ffffff','#a8f0ff','#fff0a0','#d8ffb0']},
  {g:()=>{const t=tube([[0,0,0],[0,1.6,0],[0,3.2,0],[.3,4,0],[1,4.3,0],[1.6,3.9,0],[1.75,3.2,0]],.26,60,12);return P(t,'#fff',{f:v=>[Math.sin((v.y+v.x*.8)*5.2+v.z*4)>0?'#ff2f55':'#ffffff',.08]})},n:20,x:[4.8,16],s:[.7,1.5],beat:.04,ry:1},
  {g:()=>J(P(lathe([[0,0],[.75,0],[1.05,1.1],[0,1.1]],24),'#ffb03a',{f:v=>[Math.sin(Math.atan2(v.z,v.x)*14)>0?'#ff9f5a':'#ffd08a',0]}),P(sph(.98,22,14),'#ffffff',{p:[0,1.35,0],s:[1.1,.7,1.1],e:.08}),P(sph(.72,20,12),'#ffffff',{p:[0,1.95,0],s:[1,.75,1],e:.08}),P(sph(.42),'#ffffff',{p:[0,2.45,0],e:.08}),P(sph(.27),'#ff1f3f',{p:[0,2.85,0],e:.3})),n:20,x:[4.5,13],s:[.7,1.5],beat:.09,tint:['#ffc8e8','#fff0b0','#c8f0ff','#d8ffc0']},
  {g:()=>P(lathe([[0,1.3],[.5,1.2],[.85,.7],[1,0],[0,0]],22),'#ffffff',{e:.18}),n:28,x:[4.2,18],s:[.4,1.4],tint:['#ff5f7a','#7de05a','#ffb02e','#b06bff','#53d0ff'],beat:.13},
  {g:()=>J(P(lathe([[0,0],[.12,0],[1.15,3.1],[0,3.1]],18),'#e0a050',{f:v=>[Math.sin(v.y*8+Math.atan2(v.z,v.x)*6)*Math.sin(v.y*8-Math.atan2(v.z,v.x)*6)>.0?'#f0b866':'#c88438',0]}),P(sph(1.3),'#ff9ccc',{p:[0,3.6,0]}),P(sph(1.1),'#bff0d0',{p:[0,4.9,0]}),P(sph(.85),'#fff3c0',{p:[0,6.0,0]}),P(sph(.28),'#ff1f3f',{p:[0,6.9,0],e:.3})),n:12,x:[10,22],s:[.9,1.6],beat:.04}],
 horizon:()=>P(tube([[0,0,0],[0,2,0],[0,3.8,0]],.6,30,12),'#fff',{f:v=>[Math.sin(v.y*4+Math.atan2(v.z,v.x))>0?'#ffffff':'#ff7ab0',.15]}),hTint:['#ffffff','#a8f0ff','#fff0a0','#ffc0e8'],
 landmark:()=>J(P(box(10,7,5,.4),'#fff0f8',{p:[0,2.5,0]}),...[-6,-3,3,6].map((x,i)=>[P(cyl(1.5,1.7,10+(i%3?4:0),20),'#ffd0e8',{p:[x,4+(i%3?2:0),0],f:v=>[Math.sin(v.y*2.4)>0?'#ffd0e8':'#ffffff',.05]}),P(cone(2.1,4.6,20),'#ff6aa8',{c2:'#ffffff',p:[x,11.2+(i%3?4:0),0],e:.15}),P(sph(.55),'#ff2f4f',{p:[x,13.7+(i%3?4:0),0],e:.4}),P(box(.9,1.7,.3,.4),'#ffe14d',{p:[x,6+(i%3?3:0),1.6],e:1})]),P(cone(2.7,6,24),'#8ad0ff',{c2:'#ffffff',p:[0,13,0],e:.15}),P(cyl(2,2.2,8,24),'#fff6c9',{p:[0,7,0]}),P(tor(1.2,.45,14,30),'#ff8ac0',{p:[0,8,2.2],e:.4}),P(box(2.6,4,.4,1.2),'#7a3a2a',{p:[0,1.2,2.6]})),
 fly:[{g:()=>J(P(sph(1,20,14),'#ffffff',{s:[1,1.15,1],e:.2}),P(cone(.18,.25,8),'#ffffff',{p:[0,-1.2,0]}),P(tube([[0,-1.3,0],[.15,-2,0],[-.1,-2.8,0]],.03,10,5),'#ffffff')),n:16,s:[.5,1.1],y:[6,16],v:1.6,tint:['#ff5f8a','#53d0ff','#ffe14d','#a86bff','#7de05a']}],
 amb:{n:170,c:['#ff5f8a','#53d0ff','#ffe14d','#ffffff','#7dff8a'],size:[8,20],vy:-1.6,shape:2},burst:()=>cap(.06,.26,6),bcol:['#ff5fa8','#53e0ff','#ffe14d','#7dff8a','#ffffff']},
// ============================================================ 4. l'autoroute des étoiles (3 pieds)
space:{emoji:'👽',title:'Tap with your 3 FEET',duo:['alien','robot'],boss:'alien',lanes:['#1fa0ff','#ffc21f','#ff3f7d'],D:7.6,
 evo:[['#8ae04a','#5f8aff'],['#53e0c0','#ff9f3d'],['#ff8ad8','#a04dff'],['#ff4a2f','#ff2f3f'],['#c04dff','#8b3dff']],
 pal:[pal('#05031a','#1a1466','#5f4fff','#0a0826','#141040','#d0d8ff','#6a70ff','#1a1050','#4fe0ff'),
  pal('#08021e','#4a0f7a','#ff4fc0','#120628','#240c48','#ffd0f8','#a060ff','#3a0c60','#ff6af0'),
  pal('#01141e','#045a6a','#2fffd0','#04141e','#08303a','#c0fff0','#30a8c0','#043a44','#7dffb0'),
  pal('#160408','#6a1420','#ff8a2f','#180608','#38100c','#ffd0a0','#c05040','#4a0c10','#ffd84d'),
  pal('#08001a','#5a0a8a','#ff2f8a','#10021e','#380a50','#ffc0e8','#a040ff','#4a0860','#7dfcff')],
 sky:`c=mix(uC,uB,smoothstep(.0,.4,p.y));c=mix(c,uA,smoothstep(.25,.9,p.y));vec2 q=vec2(p.x*.5625,p.y);float f=fb(q*4.+vec2(t*.03,fb(q*5.-t*.04)*1.6));c+=mix(uC,uG,f)*smoothstep(.42,.85,f)*.85;
  vec2 d=q-vec2(.43,.80);float r=length(d)/.085;float s=smoothstep(1.02,.98,r);float bnd=.5+.5*sin(d.y*150.+fb(d*30.)*3.);vec3 pc=mix(uG,uC,bnd)*(.35+.9*smoothstep(-1.,.8,dot(d/.085,vec2(-.6,.7))));
  vec2 g=vec2(d.x*.97+d.y*.25,(d.y*.97-d.x*.25)*4.2);float R=length(g)/.085;float ring=smoothstep(1.35,1.42,R)*smoothstep(2.15,2.05,R)*(.6+.4*sin(R*40.));c=mix(c,pc,s);c+=uG*smoothstep(1.5,1.,r)*.12;if(!(s>.5&&g.y>0.))c=mix(c,mix(uG,vec3(1.),.5),ring*.8);`,
 ground:`c=uG1;vec2 g=abs(fract(q*.36)-.5);float l=smoothstep(.455,.495,max(g.x,g.y));c=mix(c,uGl,l);e=l*(.5+.9*P);c+=uGl*.10*fb(q*.3);`,gh:2.4,stars:1,
 props:[{g:()=>{const g=[];for(let k=0;k<3;k++){const w=1.7-k*.4,h=4-k*.6,y=k*3.3+h/2;g.push(P(box(w,h,w,.06),'#1c1c4a',{c2:'#3a3a8a',p:[0,y,0]}));for(let i=0;i<26;i++)if(hash(i+k*31)>.35){const s=i%2?1:-1,f=i%4<2;g.push(P(box(f?.16:.04,.2,f?.04:.16,.01),['#ffffff','#ffe9a0'][i%2],{p:f?[R(i,-.38,.38)*w,y+R(i*3,-.42,.42)*h,s*w/2]:[s*w/2,y+R(i*3,-.42,.42)*h,R(i,-.38,.38)*w],e:1}))}}g.push(P(cyl(.04,.08,2),'#ffffff',{p:[0,10.6,0]}),P(sph(.2),'#ffffff',{p:[0,11.6,0],e:1}));return J(g)},n:34,x:[7.5,24],s:[.55,1.4],y:-1.5,tint:['#ffffff','#9ff0ff','#ffb0f0'],ry:1},
  {g:()=>J(P(tor(1.3,.12,10,40),'#ffffff',{p:[0,2.6,0],e:1}),P(tor(.9,.06,8,36),'#ffffff',{p:[0,2.6,0],r:[0,.6,0],e:1}),P(ico(.42),'#ffffff',{p:[0,2.6,0],e:.7}),P(cyl(.5,.8,.4,8),'#5a5fa8',{p:[0,.2,0]}),P(cone(.35,1.2,12),'#ffffff',{p:[0,.9,0],e:.5})),n:20,x:[4.7,10],s:[.7,1.2],tint:['#4fe0ff','#ff6af0','#ffe14d','#7dffb0'],beat:.1,spin:1},
  {g:()=>rock('#4a4478','#9a8fd0',1.05),n:20,x:[7,22],s:[.4,1.5],y:9,vy:5,spin:1},
  {g:()=>J(P(cyl(.07,.1,3),'#c0c8ff',{p:[0,1.5,0]}),P(box(1.6,1,.12,.1),'#ffffff',{p:[0,3.3,0],e:.9}),P(star(4,.36,.13,.08),'#12122e',{p:[0,3.3,.08]})),n:16,x:[4.5,7],s:[.7,1],tint:['#ff5fb8','#4fe0ff','#ffd84d'],beat:.05}],
 horizon:()=>J(P(box(1.7,4,1.7,.05),'#2a2a6a',{p:[0,2,0]}),...Array.from({length:6},(_,i)=>P(box(1.3,.22,.05,.01),'#ffffff',{p:[0,.5+i*.6,.88],e:1}))),hTint:['#4fe0ff','#ff6af0','#ffd84d','#8f7bff'],
 landmark:()=>J(P(sph(7,40,24),'#2a2470',{p:[0,2,0],s:[1,1,.6],f:v=>[Math.abs(v.y%1.6)<.12?'#4fe0ff':'#2a2470',Math.abs(v.y%1.6)<.12?1:0]}),P(tor(10,.45,10,60),'#ffffff',{p:[0,3,0],r:[1.35,.15,0],e:.9}),P(tor(12,.2,8,60),'#ff6af0',{p:[0,3,0],r:[1.35,.15,0],e:1}),P(cyl(.4,1.4,8,12),'#dfe6ff',{p:[0,11,0]}),P(sph(1),'#ffe14d',{p:[0,15.3,0],e:1})),
 fly:[{g:()=>ship('#ff3f7d'),n:9,s:[.6,1.1],y:[4,14],v:16,side:1},{g:()=>J(P(sph(1,20,10),'#dfe6ff',{s:[1.5,.3,1.5]}),P(sph(.62),'#8affc0',{p:[0,.25,0],e:.8}),...Array.from({length:8},(_,i)=>P(sph(.13,8,6),'#ffe14d',{p:[Math.cos(i/8*TAU)*1.25,-.08,Math.sin(i/8*TAU)*1.25],e:1}))),n:9,s:[.7,1.3],y:[5,13],v:-7}],
 amb:{n:300,c:['#ffffff','#bfe0ff','#ffc0f0'],size:[3,10],vy:0,shape:3},burst:()=>star(4,.26,.09,.06),bcol:['#ffffff','#4fe0ff','#ffe14d','#ff6af0']},
// ============================================================ 5. la forêt hantée
haunt:{emoji:'💀',duo:['pumpkin','ghost'],boss:'pumpkin',lanes:['#7a4dff','#ff6a1f'],D:7.4,
 evo:[['#ff8a1f','#bfe0ff'],['#ffb02e','#c8b0ff'],['#8ae04a','#7dffb0'],['#ff3b1f','#ff7a7a'],['#b03bff','#d08aff']],
 pal:[pal('#0c0a30','#2a2a7a','#8a7aff','#1c1a48','#38307a','#d0d0ff','#5a58c0','#1a1448','#ffb03a'),
  pal('#04201e','#0f5a4a','#7dffa0','#0c2c28','#1f5a40','#d8ffe0','#3a9a80','#0a3428','#b0ff4f'),
  pal('#1e0a36','#6a1f8a','#ff8ad0','#28103e','#5a2470','#ffd0f0','#9050d0','#3a1058','#ff9f2f'),
  pal('#1c0606','#7a1a10','#ffa03a','#240c0a','#5a2010','#ffd8a0','#b05030','#4a1008','#ffe14d'),
  pal('#0a0218','#4a0a6a','#ff3f4f','#160620','#4a1050','#ffb0c8','#8a30c0','#40082a','#7dff6a')],
 sky:`c=mix(uC,uB,smoothstep(.0,.42,p.y));c=mix(c,uA,smoothstep(.25,.95,p.y));vec2 q=vec2(p.x*.5625,p.y);vec2 d=q-vec2(.42,.79);float r=length(d);float cr=fb(d*24.+3.);vec3 m=mix(vec3(1.,.97,.85),uC,.18)*(.78+.3*cr);c+=uC*.55*exp(-r*7.)*(1.+.5*P);float disc=smoothstep(.104,.101,r);c=mix(c,m,disc);b=disc*.55;
  float f=fb(vec2(q.x*5.+t*.13,q.y*9.));float cl=smoothstep(.48,.72,f)*smoothstep(1.,.6,p.y);c=mix(c,mix(uB,uC,.35)*1.05,cl*.7);b*=1.-cl*.6;
  float lg=step(2.5,uLv)*step(.86,h2(vec2(floor(t*2.2),3.)))*exp(-fract(t*2.2)*5.);float lx=.18+.6*h2(vec2(floor(t*2.2),7.));float bolt=abs(p.x-lx-.09*(ns(vec2(p.y*14.,floor(t*2.2)))-.5)-.03*(ns(vec2(p.y*50.,floor(t*2.2)))-.5));c+=lg*(vec3(.35,.3,.5)+vec3(1.)*smoothstep(.012,.0,bolt)*step(.3,p.y));b+=lg*smoothstep(.012,.0,bolt)*step(.3,p.y);`,
 ground:`float f=fb(q*.5);c=mix(uG1,uG2,f);float bl=ns(vec2(q.x*9.,q.y*2.2));c*=.8+.4*bl;float m=fb(q*.22+vec2(t*.25,t*.1));c=mix(c,uC*.8,smoothstep(.4,.85,m)*.55);`,gh:1.6,
 props:[{g:()=>{const br=(p,d,l,r,k,o,s)=>{const e=p.clone().addScaledVector(d,l);o.push(P(tube([p.toArray(),p.clone().lerp(e,.5).add(V(.18*Math.sin(s*3),.05,.1)).toArray(),e.toArray()],r,6,6),'#2a1a40',{c2:'#4a3070'}));if(k)for(let i=0;i<2+(k>2?1:0);i++){const a=i*2.4+s*1.7;br(e,V(d.x*.5+Math.cos(a)*.85,.55+hash(s+i)*.4,d.z*.5+Math.sin(a)*.6).normalize(),l*.72,r*.62,k-1,o,s+i+1)}return o};return J(br(V(0,-.3,0),V(.12,1,0),2.3,.38,4,[],1))},n:24,x:[6,18],s:[.9,1.7],sway:.0035,ry:1},
  {g:()=>J(P(box(1.2,1.7,.3,.14),'#8a90b8',{c2:'#c0c8e8',p:[0,.8,0]}),P(sph(.6,18,10),'#c0c8e8',{p:[0,1.62,0],s:[1,.8,.25]}),P(box(.12,.7,.06,.02),'#4a4a7a',{p:[0,1.2,.17]}),P(box(.45,.12,.06,.02),'#4a4a7a',{p:[0,1.3,.17]})),n:24,x:[4.5,13],s:[.7,1.2],rz:.18},
  {g:()=>J(...Array.from({length:8},(_,i)=>{const a=i/8*TAU;return P(sph(.55,14,10),'#ff7a1a',{p:[Math.cos(a)*.45,.65,Math.sin(a)*.4],s:[.75,1.15,.75],e:.12})}),P(cyl(.1,.14,.5,8),'#5fae3a',{p:[0,1.45,0]}),...[-1,1].map(s=>P(cone(.2,.32,3),'#fff27a',{p:[s*.3,.85,.72],r:[-.15,0,0],s:[1,1,.4],e:1})),P(box(.75,.2,.14,.06),'#fff27a',{p:[0,.42,.78],e:1})),n:26,x:[4.2,11],s:[.6,1.4],beat:.11},
  {g:()=>J(P(cyl(.2,.22,.8,12),'#fff6e0',{e:.2}),P(sph(.16,10,8),'#ffb03a',{p:[0,.62,0],s:[.8,1.6,.8],e:1})),n:26,x:[3.8,12],s:[.8,1.3],y:5,vy:3},
  {g:()=>house('#3a2a5a','#1f1438','#ffcf4f'),n:10,x:[11,20],s:[1.1,1.8],rz:.08}],
 horizon:()=>J(P(cone(1.1,5,7),'#241a44',{c2:'#5a4a9a',p:[0,2.5,0]}),P(sph(.16,8,6),'#ffcf4f',{p:[.2,1.4,.85],e:1})),hTint:['#ffffff','#d0b0ff'],
 landmark:()=>J(P(box(11,8,4,.1),'#2a1c4a',{p:[0,3,0]}),...[-6.5,-3.6,0,3.6,6.5].map((x,i)=>{const h=[9,13,17,12,10][i];return[P(cyl(1.2,1.4,h,10),'#33225a',{p:[x,h/2-1,.4]}),P(cone(1.9,4.8,10),'#1a1030',{p:[x,h+1.3,.4]}),...[0,1,2].map(k=>P(box(.5,1.05,.2,.2),'#ffcf4f',{p:[x+(k%2?.3:-.3),h-2-k*2.4,1.65],e:1}))]}),...[-1,0,1].map(k=>P(box(.9,1.8,.2,.4),'#ffcf4f',{p:[k*1.8,2.6,2.1],e:1}))),
 fly:[{g:()=>bat('#1a1030','#ff4f3a'),n:22,flap:.9,s:[.6,1.3],y:[5,15],v:7},{g:ghostM,n:10,s:[.8,1.5],y:[3.5,10],v:-3}],
 amb:{n:200,c:['#b0ff7a','#ffd84d','#ffb0ff'],size:[6,18],vy:.35,shape:0},burst:()=>bat('#ffb03a','#ffffff').scale(.32,.32,.32),bcol:['#ff8a1f','#b06bff','#8aff6a','#ffffff']},
// ============================================================ 6. le village sous l'aurore
ice:{emoji:'❄️',duo:['penguin','snowman'],boss:'snowman',lanes:['#1f9fff','#ff3f5a'],D:6.4,
 evo:[['#2a4a8a','#ff4f5f'],['#1f2a4a','#3aa86a'],['#4a2a7a','#6a4dff'],['#7a0f1f','#c01f1f'],['#5a1fa0','#8b3dff']],
 pal:[pal('#0a1a4a','#2a5aa8','#a8e4ff','#c8e4ff','#ffffff','#fff4e0','#8ab8ff','#4a6ab0','#5affd0'),
  pal('#14104a','#5a3aa8','#ffb0d8','#d8c8ff','#ffffff','#ffe8f0','#b0a0ff','#6a50a8','#ff9ae8'),
  pal('#02202a','#0a6a78','#7dffe0','#a8e0e8','#f0ffff','#e0fff8','#60c0d8','#2a6a80','#4fffb0'),
  pal('#1a0a30','#7a2468','#ff9a6a','#c8a0c8','#ffe0e0','#ffd8b0','#c070b8','#5a2a60','#ffd84d'),
  pal('#04041e','#2a1080','#c04dff','#8a80d8','#e0d8ff','#e8d8ff','#7a60ff','#2a1a78','#5affc0')],
 sky:`c=mix(uC,uB,smoothstep(.0,.4,p.y));c=mix(c,uA,smoothstep(.25,.95,p.y));for(int i=0;i<3;i++){float k=float(i);float x=p.x*2.2+k*1.3;float w=.50+.13*k+.07*sin(x*1.5+t*.35+k)+.05*ns(vec2(x*2.+t*.3,k));float d=p.y-w;float s=smoothstep(-.012,.03,d)*exp(-max(d,0.)*(5.5-k));float r=.55+.6*ns(vec2(x*13.+t*.7,k*7.+t*.4));vec3 ac=mix(uG,mix(uC,vec3(.75,.3,1.),.5),clamp(d*3.6+k*.2,0.,1.));c+=ac*s*r*(.55+.5*P);b+=s*r*.18;}`,
 ground:`float f=fb(q*.4);c=mix(uG1,uG2,smoothstep(.25,.7,f));float s=step(.985,h2(floor(q*9.)));float tw=.5+.5*sin(t*5.+h2(floor(q*9.)+3.)*40.);c+=s*tw*.6;e=s*tw*.6;c+=uGl*.12*P*f;`,gh:1.5,stars:1,
 props:[{g:()=>pine(1,1),n:34,x:[5.2,19],s:[.6,1.4],sway:.004,beat:.025},{g:()=>cluster('#ffffff',5),n:16,x:[4.6,12],s:[.35,.8],tint:['#9fe8ff','#c0d8ff'],beat:.05},{g:()=>house('#b0683a','#8a3a2a','#ffd84d',{snow:1}),n:12,x:[8.5,17],s:[1,1.5]},
  {g:()=>J(P(box(1.3,1.1,1.3,.08),'#ffffff',{p:[0,.55,0]}),P(box(1.45,.3,1.45,.06),'#ffffff',{p:[0,1.15,0]}),P(box(.3,1.34,1.48,.03),'#ffe14d',{p:[0,.66,0],e:.25}),P(box(1.48,1.34,.3,.03),'#ffe14d',{p:[0,.66,0],e:.25}),...[-1,1].map(s=>P(tor(.26,.09,8,18),'#ffe14d',{p:[s*.26,1.5,0],r:[0,.4,s*.5],e:.25}))),n:24,x:[4.3,10],s:[.6,1.2],tint:['#ff4f6a','#3fb0ff','#5fd86a','#b06bff'],beat:.12},
  {g:()=>J(P(cyl(.08,.13,3.4,10),'#23304d',{p:[0,1.7,0]}),P(sph(.42,16,12),'#ffe6a0',{p:[0,3.7,0],e:1}),P(cone(.5,.4,10),'#ffffff',{p:[0,4.15,0]}),P(tor(.4,.11,8,20),'#2f9a5a',{p:[0,2.6,.1]}),P(sph(.14),'#ff3f5a',{p:[0,2.25,.18],e:.4})),n:18,x:[4.1,4.9],s:[.8,1]},
  {g:()=>J(P(sph(.8,22,16),'#ffffff',{e:.15}),P(cyl(.18,.18,.25),'#ffd45e',{p:[0,.88,0]}),P(tor(.82,.06,8,36),'#ffffff',{r:[1.57,0,0],e:.9})),n:16,x:[5,16],s:[.6,1.3],y:9,vy:3,tint:['#ff4f6a','#ffd84d','#5fc8ff','#c06bff'],beat:.1}],
 horizon:()=>J(P(crystal(1.1,4.2,6),'#bfe8ff',{c2:'#ffffff',e:.25}),P(crystal(.7,2.8,6),'#9fd8ff',{c2:'#ffffff',p:[1.1,0,0],r:[0,0,-.2],e:.25})),hTint:['#ffffff','#a8d8ff','#d8c8ff'],
 landmark:()=>mv(pineBig(),{s:1}),
 fly:[{g:()=>J(P(sph(.45,14,10),'#ffffff',{s:[1,.9,1.2]}),P(sph(.34,14,10),'#ffffff',{p:[0,.35,.3]}),...[-1,1].map(s=>P(sph(.09,8,6),'#ffd84d',{p:[s*.13,.4,.6],e:1})),...[-1,1].map(s=>P(box(1.3,.08,.6,.03),'#eef6ff',{p:[s*.9,.1,0]}))),n:10,flap:.7,s:[.6,1.1],y:[6,14],v:4}],
 amb:{n:420,c:['#ffffff','#e0f4ff'],size:[6,22],vy:-2.6,shape:0},burst:()=>star(6,.26,.09,.05),bcol:['#ffffff','#9fe8ff','#ffd84d','#ff7a8a']}
};
function rockAt(a,b){return mv(rock(a,b,.8),{p:[0,-.2,-.4],s:.7})}
function pineBig(){const g=[P(cyl(1,1.3,3,12),'#5a3a28',{p:[0,0,0]})];for(let i=0;i<6;i++){const r=6.6-i*1.0,y=2.4+i*2.4;g.push(P(cone(r,4.2,24),'#0f5a4a',{c2:'#2fae7a',p:[0,y,0]}),P(cone(r*.72,2.8,24),'#ffffff',{p:[0,y+.75,0],e:.05}));for(let k=0;k<16;k++){const a=k/16*TAU+i*.4;g.push(P(sph(.34,10,8),['#ff4f6a','#ffe14d','#53e0ff','#ff8af0','#8aff6a'][(k+i)%5],{p:[Math.cos(a)*r*.95,y-1.8,Math.sin(a)*r*.95],e:1}))}}g.push(P(star(5,1.9,.85,.5),'#ffe14d',{p:[0,18,0],e:1}));return J(g)}
