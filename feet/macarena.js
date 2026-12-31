// Univers « Macarena » : ville au néon sous la pluie, baskets vivantes, bande de panthères qui dansent, arrivée au club
import {THREE,V,P,J,mv,box,sph,cyl,cone,tor,cap,lathe,tube,star,loft,hash,TAU,toon,U,clamp,mix,col,ss,text} from './kit.js';
const FOOT=[[-1.8,.12,.25,.06],[-1.68,.55,.62,.02],[-1.25,.8,.86,0],[-.7,.84,.98,0],[-.1,.78,1.02,0],[.5,.7,1.04,0],[1.1,.66,1.08,0],[1.6,.54,1.04,0],[1.78,.2,.8,.1]];
const outl=(k,h,y)=>loft([[-2,.2*k,h,y],[-1.8,.68*k,h,y],[-1.2,.95*k,h,y],[-.5,.97*k,h,y],[.4,.84*k,h,y],[1.3,.82*k,h,y],[1.85,.58*k,h,y],[2,.2*k,h,y]],{n:44,k:44});
const wrap=(t,z,g=1.03)=>{const s=FOOT;let i=0;while(i<s.length-2&&z>s[i+1][0])i++;const f=clamp((z-s[i][0])/(s[i+1][0]-s[i][0])),w=mix(s[i][1],s[i+1][1],f),h=mix(s[i][2],s[i+1][2],f);return[Math.sin(t)*w*g,h*(.28+.72*Math.pow(Math.max(0,Math.cos(t)),.8))*g,z]};
export function shoe(acc,side,fog=.0){const root=new THREE.Group(),g=[];
 g.push(P(outl(1,.34,-.14),'#ffffff',{e:.12}),P(outl(1.035,.13,-.06),acc,{e:1}));
 const dk=col(acc).lerp(col('#1a0f3a'),.62),lt=col(acc).lerp(col('#ffffff'),.25);
 g.push(P(loft(FOOT,{n:44,k:60}),'#fff',{f:v=>{const t=dk.clone().lerp(lt,clamp((v.y-.1)/1.2)*.8+(v.z<-.55?.3:0));return['#'+t.getHexString(),.06]}}));
 // couture lumineuse, éclair latéral, languette, col, chaîne
 const arc=z=>{const p=[];for(let k=0;k<=12;k++)p.push(wrap(-1.35+k*2.7/12,z+.1*Math.cos((k-6)*.35),1.02));return p};
 g.push(P(tube(arc(-.3),.045,28,8),'#ffffff',{e:.9}));
 for(const s of[-1,1])g.push(P(tube([wrap(s*1.25,1.3),wrap(s*1.0,.75),wrap(s*1.3,.45),wrap(s*1.05,-.1)],.07,20,8),'#ffffff',{e:.95}));
 for(let i=0;i<4;i++){const z=-.1+i*.24;g.push(P(tube([wrap(-.55,z),wrap(0,z-.04),wrap(.55,z)],.062,12,8),'#ffffff',{e:.35}))}
 g.push(P(tor(.5,.13,14,40),'#ffffff',{p:[0,1.04,1.06],r:[1.5,0,0],s:[1,1.1,1],e:.1}),P(sph(1,24,12),'#2a1058',{p:[0,1.02,1.06],s:[.42,.1,.48]}),P(box(.62,.5,.16,.08),acc,{p:[0,1.24,.42],r:[-.45,0,0],e:.2}),P(star(5,.14,.06,.04),'#ffffff',{p:[0,1.27,.52],r:[-.45,0,0],e:1}));
 for(let i=0;i<16;i++){const a=i/16*TAU;g.push(P(tor(.1,.038,8,14),'#ffd23e',{p:[Math.cos(a)*.74,.82+Math.sin(a)*.04,1.02+Math.sin(a)*.82],r:[i%2?1.5:.3,-a,0],e:.25}))}
 g.push(P(star(5,.16,.07,.05),'#ffd23e',{p:[0,.78,1.9],e:.6}));
 const mat=toon({spec:.55,gloss:45,rim:.5,fog,emi:1}),M=q=>new THREE.Mesh(q,mat);root.add(M(J(g)));
 // visage sur le bout de la basket
 const F=new THREE.Group();F.position.set(0,.97,-.95);F.rotation.x=-.98;F.scale.setScalar(1.3);root.add(F);
 const eye=x=>J(P(sph(.235,20,14),'#ffffff',{p:[x,.1,.02],s:[1,1.2,.45],e:.45}),P(sph(.15,16,12),'#150a2a',{p:[x*.93,.08,.1],s:[1,1.25,.4]}),P(sph(.055,10,8),'#ffffff',{p:[x*.93-.05,.17,.165],e:1}),P(sph(.03,8,6),'#ffffff',{p:[x*.93+.05,.02,.165],e:1}));
 const open=M(J(eye(-.33),eye(.33),P(tube([[-.11,-.2,.09],[0,-.27,.1],[.11,-.2,.09]],.035,12,8),'#150a2a')));
 const sh=x=>P(tube([[x-.17,.02,.07],[x,.2,.12],[x+.17,.02,.07]],.05,14,8),'#150a2a');
 const shut=M(J(sh(-.33),sh(.33),P(sph(.17,18,12),'#5a0f2a',{p:[0,-.24,.05],s:[1,1.05,.4]}),P(sph(.1,14,10),'#ff7d94',{p:[0,-.31,.1],s:[1,.6,.3],e:.2})));
 const ch=M(J(...[-1,1].map(s=>P(sph(.12,12,8),'#ff8fc0',{p:[s*.57,-.14,-.05],s:[1,.6,.35],e:.45}))));F.add(open,shut,ch);
 return{root,open,shut}}
// panthère danseuse
export function panther(c,acc,o={}){const root=new THREE.Group(),hip=new THREE.Group();root.add(hip);const mat=toon({spec:.35,gloss:30,rim:.85,fog:o.fog??.35});const M=(...a)=>new THREE.Mesh(J(...a),mat);
 const lt='#'+col(c).lerp(col('#ffffff'),.18).getHexString();
 const body=M(P(lathe([[0,-.95],[.42,-.92],[.58,-.55],[.5,-.05],[.42,.25],[0,.38]],26),c,{c2:lt}),P(lathe([[0,-.35],[.53,-.4],[.56,-.12],[.46,.24],[.3,.33],[0,.33]],26),acc,{e:.1}),P(tor(.3,.05,8,26),'#ffd23e',{p:[0,.24,.08],r:[1.2,0,0],e:.35}),P(star(5,.13,.06,.04),'#ffd23e',{p:[0,.0,.52],e:.7}));hip.add(body);
 const head=new THREE.Group();head.position.y=.95;hip.add(head);
 head.add(M(P(sph(.78,30,20),c,{s:[1.08,.92,.92],c2:lt}),...[-1,1].flatMap(s=>[P(cone(.27,.5,14),c,{p:[s*.52,.72,0],r:[0,0,-s*.32]}),P(cone(.15,.32,12),'#ff8fc0',{p:[s*.52,.7,.1],r:[0,0,-s*.32],e:.3})]),P(sph(.3,18,12),lt,{p:[0,-.24,.6],s:[1.25,.8,.7]}),P(sph(.09,12,8),'#ff8fc0',{p:[0,-.1,.83],s:[1.4,.9,1],e:.4}),P(tube([[-.16,-.32,.8],[0,-.38,.84],[.16,-.32,.8]],.028,10,6),'#1a0a20'),
  ...[-1,1].flatMap(s=>[0,1].map(k=>P(cap(.014,.42,5),'#ffffff',{p:[s*.62,-.2-k*.12,.55],r:[0,s*.5,1.57+s*(k*.2-.1)],e:.3})))));
 const eyes=M(...[-1,1].flatMap(s=>[P(sph(.2,18,12),'#ffffff',{p:[s*.32,.12,.62],s:[1,1.15,.5],e:.5}),P(sph(.12,14,10),'#1a0a2a',{p:[s*.3,.11,.71],s:[.8,1.25,.5]}),P(sph(.045,8,6),'#ffffff',{p:[s*.3-.04,.2,.76],e:1})]));
 const gl=M(P(box(1.3,.09,.08,.04),'#ffffff',{p:[0,.22,.72],e:.6}),...[-1,1].map(s=>P(cyl(.27,.27,.09,24),'#1a0a30',{p:[s*.33,.12,.73],r:[1.57,0,0]})),...[-1,1].map(s=>P(tor(.27,.04,8,28),acc,{p:[s*.33,.12,.77],e:1})),...[-1,1].map(s=>P(box(.2,.045,.03,.01),'#ffffff',{p:[s*.33-.03,.18,.8],r:[0,0,.6],e:1})));gl.visible=!!o.glasses;eyes.visible=!o.glasses;head.add(eyes,gl);
 const arm=s=>{const a=new THREE.Group(),f=new THREE.Group();a.add(M(P(sph(.2,14,10),acc,{e:.1}),P(cap(.115,.34,12),c,{p:[0,-.24,0]})));f.position.y=-.5;f.add(M(P(cap(.105,.32,12),c,{p:[0,-.2,0]}),P(sph(.19,16,12),'#ffffff',{p:[0,-.5,0],e:.18}),P(tor(.12,.03,8,16),'#ffd23e',{p:[0,-.33,0],r:[1.57,0,0],e:.3})));a.add(f);a.position.set(s*.52,.12,0);hip.add(a);return{a,f,s}};
 const leg=s=>{const a=new THREE.Group();a.add(M(P(cap(.15,.38,12),c,{p:[0,-.3,0]}),P(box(.36,.26,.62,.12),'#ffffff',{p:[0,-.66,.12],e:.1}),P(box(.38,.08,.66,.03),acc,{p:[0,-.79,.12],e:1})));a.position.set(s*.25,-.78,0);root.add(a);return{a,s}};
 const tail=[];let par=hip,py=-.7,pz=-.45;for(let i=0;i<5;i++){const t=new THREE.Group();t.position.set(0,i?.3:py,i?0:pz);t.add(M(P(cap(.1-.008*i,.28,10),i==4?acc:c,{p:[0,.15,0],e:i==4?.6:0})));par.add(t);par=t;tail.push(t)}
 return{root,hip,head,eyes,A:[arm(-1),arm(1)],L:[leg(-1),leg(1)],tail}}
const RA=new THREE.Quaternion(),RB=new THREE.Quaternion(),EE=new THREE.Euler();
// la choré : 2 temps par bras → tendu, retourné, épaule, tête, hanche, puis saut-quart de tour
const POSE=s=>[[[-.12,0,s*.12],[-.25,0,0]],[[-1.57,0,s*.1],[0,0,0]],[[-1.57,s*1.2,s*.1],[-.15,0,0]],[[-1.25,0,-s*.55],[-2.15,0,-s*.5]],[[-2.5,0,s*.55],[-1.75,0,-s*.5]],[[.25,0,s*.75],[-.9,0,-s*1.35]]];
export function macarena(C,b,en=1,ph=0){b=Math.max(0,b+ph);const q=b%16,bounce=Math.abs(Math.sin(b*Math.PI)),c=Math.cos(b*TAU),hb=Math.sin(b*Math.PI);
 C.A.forEach((A,i)=>{const P_=POSE(A.s);let k=0,f=1;if(q<10){const st=(q-i)/2;k=clamp(Math.floor(st)+1,0,5);if(st<0)k=0;f=ss(0,.42,(st-Math.floor(st))*2);if(k==0)f=1}else if(q<14){k=5}else k=5;
  const a=P_[k],p=P_[Math.max(0,k-1)];for(const[j,o]of[[0,A.a],[1,A.f]]){RA.setFromEuler(EE.set(...p[j]));RB.setFromEuler(EE.set(...a[j]));o.quaternion.slerpQuaternions(RA,RB,k?f:1)}});
 let y=bounce*.1*en,ry=0,rz=hb*.07,hx=0;
 if(q>=10&&q<14){hx=Math.sin(b*TAU)*.24;rz=-Math.sin(b*TAU)*.2}         // coups de hanche
 if(q>=14){const u=clamp((q-14)/1.4);y=Math.sin(u*Math.PI)*1.0;ry=ss(0,1,u)*TAU;C.A.forEach(A=>{A.a.rotation.set(0,0,A.s*mix(.6,2.6,Math.sin(u*Math.PI)));A.f.rotation.set(-.3,0,0)})}
 const sq=.06*c*en;C.hip.scale.set(1+sq,1-sq*1.2,1+sq);C.hip.position.set(hx,y,0);C.hip.rotation.set(0,ry,rz);C.head.rotation.set(.1*c,0,-rz*1.3+.07*hb);
 C.L.forEach((l,i)=>{l.a.position.set(l.s*.25+hx*.45,-.78+y,0);l.a.rotation.set(q>=14?.5*Math.sin(clamp((q-14)/1.4)*Math.PI):Math.max(0,l.s*hb)*-.28,ry,l.s*.06+hx*.4)});
 C.tail.forEach((t,i)=>t.rotation.set(i?.18:-.9,0,.3*Math.sin(b*Math.PI-i*.7)));C.eyes.scale.y=((b+ph*3)%6)<.16?.12:1}
// ---------- décor
const NEON=['#ff3fa4','#33e1ff','#ffd23e','#a65bff','#4dff9a'];
export const SIGNS=['BAR','HOTEL','TACOS','CAFE','DISCO','PIZZA','24/7','LOVE'];
const win=(w,h,d,y0,n,seed)=>{const g=[];const rows=Math.floor(h/1.15),cs=Math.floor(w/.85);for(let r=0;r<rows;r++)for(let k=0;k<cs;k++){const s=seed+r*13+k*5;if(hash(s)<.42)continue;const cc=hash(s+1)<.7?'#ffcf7a':hash(s+2)<.5?'#ff7ac8':'#7fd8ff';for(const f of[0,1])g.push(P(new THREE.BoxGeometry(f?.05:.5,.68,f?.5:.05),cc,{p:f?[(seed%2?1:-1)*w/2,y0+.9+r*1.15,(k+.5)/cs*d-d/2]:[(k+.5)/cs*w-w/2,y0+.9+r*1.15,d/2],e:.95}))}return g};
export const building=i=>{const w=4,d=4,h=[7,10,13,8.5][i];return J(P(new THREE.BoxGeometry(w,h,d),['#33206a','#2a1c60','#3d1f62','#251d5c'][i],{c2:['#6a3fb0','#4a38a8','#8a3f9a','#4a50b8'][i],p:[0,h/2,0]}),win(w,h-2.6,d,2.4,0,i*17+(i%2)),P(new THREE.BoxGeometry(w+.3,.25,d+.3),NEON[i],{p:[0,h,0],e:1}),P(new THREE.BoxGeometry(w+.5,.2,1.3),NEON[(i+1)%5],{p:[0,2.35,d/2+.5],e:.9}),P(new THREE.BoxGeometry(3.2,1.6,.08),'#ffd9a0',{p:[0,1.15,d/2+.02],e:.75}),...[-1,0,1].map(k=>P(new THREE.BoxGeometry(.09,1.7,.12),'#2a1650',{p:[k*.8,1.15,d/2+.05]})),
  i%2?P(cyl(.7,.8,1.2,12),'#7a4a8a',{p:[1,h+.7,0]}):P(cyl(.05,.05,2.4,6),'#8a80c0',{p:[-1,h+1.2,0]}),i%2?null:P(sph(.16,8,6),'#ff4f5a',{p:[-1,h+2.4,0],e:1}))};
export const palm=()=>{const g=[P(tube([[0,-.2,0],[.12,2,0],[.42,4,0],[.95,6,0]],.17,16,8),'#5a3a7a',{c2:'#b06aa8'})];
 for(let r=0;r<6;r++){const y=.8+r*.8,x=.95*Math.pow(y/6,1.7)+.02;g.push(P(tor(.2,.045,6,18),r%2?'#33e1ff':'#ff3fa4',{p:[x,y,0],r:[1.57,0,0],e:1}))}
 for(let i=0;i<9;i++){const a=i/9*TAU,L=2.7,ge=new THREE.PlaneGeometry(1,1,10,2),p=ge.attributes.position;for(let k=0;k<p.count;k++){const u=p.getX(k)+.5,v=p.getY(k)*2;const w=.42*Math.sin(Math.PI*Math.pow(u,.7))+.03;const rr=u*L;p.setXYZ(k,Math.cos(a)*rr-Math.sin(a)*v*w,6.05+.75*Math.sin(u*2.3)-1.75*u*u-.2*Math.abs(v)*w*2,Math.sin(a)*rr+Math.cos(a)*v*w)}ge.computeVertexNormals();g.push(mv(P(ge,'#1f8a78',{c2:'#5affb8',e:.12}),{p:[.95,0,0]}))}
 g.push(...[0,1,2].map(i=>P(sph(.2,10,8),'#8a4a2a',{p:[.95+.24*Math.cos(i*2.1),5.85,.24*Math.sin(i*2.1)]})));return J(g)};
export const lamp=()=>J(P(cyl(.07,.11,5,10),'#4a3a80',{p:[0,2.5,0]}),P(tube([[0,5,0],[.2,5.6,0],[.9,5.75,0],[1.4,5.5,0]],.06,16,8),'#4a3a80'),P(lathe([[0,.28],[.18,.24],[.42,-.1],[0,-.1]],16),'#4a3a80',{p:[1.4,5.35,0]}),P(sph(.27,14,10),'#fff2c0',{p:[1.4,5.2,0],e:1}));
export const car=()=>{const b=[[-2.2,.3,.45,.4],[-2.0,.85,.62,.3],[-1.1,.95,.72,.28],[.2,.96,.74,.28],[1.5,.94,.7,.28],[2.05,.85,.6,.32],[2.2,.4,.4,.4]];return J(P(loft(b,{n:32,k:30}),'#ffffff',{e:.06}),P(box(1.35,.12,1.9,.05),'#2a1038',{p:[0,1.0,.35]}),P(box(1.4,.42,.1,.05),'#9fe8ff',{p:[0,1.22,-.6],r:[-.5,0,0],e:.35}),...[0,1].map(k=>P(box(1.25,.38,.24,.1),'#ff5fa8',{p:[0,1.12,.15+k*.75],e:.1})),...[-1,1].flatMap(s=>[P(sph(.17,12,8),'#fff6c0',{p:[s*.58,.6,-2.05],e:1}),P(box(.34,.13,.1,.04),'#ff2f4f',{p:[s*.58,.66,2.08],e:1}),P(new THREE.BoxGeometry(.06,.07,3.3),'#33e1ff',{p:[s*.95,.32,0],e:1}),...[-1.3,1.35].map(z=>P(cyl(.4,.4,.28,20),'#1a1028',{p:[s*.86,.38,z],r:[0,0,1.57]})),...[-1.3,1.35].map(z=>P(cyl(.24,.24,.3,16),'#ffd23e',{p:[s*.87,.38,z],r:[0,0,1.57],e:.25}))]))};
export const skyline=()=>J(...Array.from({length:44},(_,i)=>{const x=(i-21.5)*3.1,h=5+hash(i)*13*(.6+.4*Math.cos(x*.03)),w=2.6+hash(i*3);return[P(new THREE.BoxGeometry(w,h,2),'#2f1c74',{c2:'#7a3fc0',p:[x,h/2-3,0],e:.1}),...Array.from({length:Math.floor(h*1.5)},(_,k)=>hash(i*31+k)<.5?null:P(new THREE.BoxGeometry(.32,.32,.05),['#ffcf7a','#ff8ad8','#8fe0ff'][k%3],{p:[x+(hash(k*7+i)-.5)*w*.75,hash(k*3+i*5)*h*.9-2.4,1.03],e:1})).filter(Boolean)]}).flat());
export const club=()=>{const g=[P(box(15,8.5,5,.3),'#3a1f8a',{c2:'#7a35b8',p:[0,4.2,0]}),P(box(16,.6,6,.2),'#ff3fa4',{p:[0,8.6,0],e:1}),P(box(15.6,.35,5.8,.1),'#33e1ff',{p:[0,7.7,0],e:1}),P(box(4.4,5.6,.4,.2),'#ffd23e',{p:[0,2.7,2.45],e:.95}),P(box(3.8,5.1,.5,.2),'#2a0f4a',{p:[0,2.5,2.5]}),...[-1,1].flatMap(s=>[P(box(1.75,4.7,.2,.1),'#ff5fb0',{p:[s*.93,2.4,2.75],e:.45}),P(sph(.13),'#ffd23e',{p:[s*.2,2.4,2.95],e:1}),P(tor(1.25,.13,10,40),'#33e1ff',{p:[s*4.9,4,2.6],e:1}),P(cyl(1.15,1.15,.2,36),'#ffb0e8',{p:[s*4.9,4,2.52],r:[1.57,0,0],e:.55}),P(cyl(.14,.2,1.2,12),'#ffd23e',{p:[s*3,.6,4.4],e:.3}),P(sph(.24),'#ffd23e',{p:[s*3,1.3,4.4],e:.5})])];
 for(let i=0;i<26;i++)g.push(P(sph(.17,10,8),i%2?'#fff6c0':'#ffd23e',{p:[(i-12.5)*.58,8.6,3.1],e:1}));const heart=[];for(let i=0;i<=40;i++){const t=i/40*TAU;heart.push([1.0*Math.pow(Math.sin(t),3)*1.5,(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t))/16*1.5,0])}g.push(P(tube(heart,.16,80,10),'#ff3f6a',{p:[0,12.6,2.4],e:1}));
 g.push(P(new THREE.BoxGeometry(5,.06,7),'#d81f5a',{p:[0,.04,6],e:.15}));return J(g)};
export const PAL={off:{a:'#070a20',b:'#101a44',c:'#22306a',g:'#0b1028',sun:'#8fa0d8',sky:'#2a3a78',gnd:'#141a40',k:.16},on:{a:'#140634',b:'#5a1a9a',c:'#ff5fb0',g:'#1a0a36',sun:'#ffc0e8',sky:'#7a50d8',gnd:'#4a1470',k:1},ice:{a:'#062040',b:'#1a5a9a',c:'#9fe8ff',g:'#0a2244',sun:'#d8f4ff',sky:'#6ab0f0',gnd:'#1a4a80',k:.55}};
export {NEON};
