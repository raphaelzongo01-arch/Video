// Danseurs : 2 espèces par univers, 5 évolutions (mignon → cool → monstre → démon → roi)
import {THREE,V,P,J,mv,box,sph,cyl,cone,tor,cap,ico,lathe,tube,star,crystal,loft,fur,hash,TAU,toon,glow,U,clamp,mix,col,ss} from './kit.js';
const B={ // corps ≈ 2 de haut, centré en y=0 ; f = position du visage, sh = épaules
 mushroom:c=>({g:[P(lathe([[0,-1],[.5,-1],[.66,-.6],[.6,0],[.5,.45],[0,.5]]),'#ffe9cf',{c2:'#fff7ea'}),P(lathe([[0,1.35],[.55,1.22],[1.0,.86],[1.22,.4],[1.12,.24],[.5,.3],[0,.32]],36),c,{e:.12}),...[[0,1.3,.35,.22],[.7,.86,.62,.2],[-.72,.9,.55,.23],[-.2,.72,1.05,.17],[.3,1.0,-.8,.22]].map(q=>P(sph(q[3],14,10),'#fff6c9',{p:q.slice(0,3),s:[1,.8,1],e:.55}))],f:[0,-.2,.6],w:.62,sh:-.2,top:1.35}),
 golem:c=>({g:[P(ico(1,1).toNonIndexed(),c,{s:[.95,1.02,.8],c2:'#ffffff',e:.05}),P(crystal(.24,.95),'#9ffcff',{p:[-.42,.65,-.1],r:[0,0,.35],e:.8}),P(crystal(.3,1.25),'#9ffcff',{p:[.05,.75,-.15],e:.8}),P(crystal(.2,.8),'#9ffcff',{p:[.5,.62,-.05],r:[0,0,-.45],e:.8})],f:[0,.1,.76],w:.7,sh:.1,top:1.6}),
 octo:c=>({g:[P(sph(1,32,20),c,{s:[.98,1.05,.92],p:[0,.25,0],c2:'#ffffff',f:null}),...[0,1,2,3,4,5,6].map(i=>{const a=i/7*TAU;return P(tube([[Math.cos(a)*.5,-.4,Math.sin(a)*.45],[Math.cos(a)*.85,-.85,Math.sin(a)*.75],[Math.cos(a)*1.15,-.8,Math.sin(a)*1.0],[Math.cos(a)*1.2,-.5,Math.sin(a)*1.05]],.17,14,10),c)}),...[[.5,.95,.4],[-.62,.8,.35],[.1,1.2,.3]].map(p=>P(sph(.13,12,8),'#ffffff',{p,s:[1,.6,1],e:.4}))],f:[0,.2,.88],w:.8,sh:-.1,top:1.3}),
 puffer:c=>({g:[P(sph(1,32,20),c,{f:v=>[v.y<-.15?'#fff7dc':c,.03]}),...Array.from({length:46},(_,i)=>{const y=1-2*(i+.5)/46,r=Math.sqrt(1-y*y),a=i*2.4;const p=V(Math.cos(a)*r,y,Math.sin(a)*r);if(p.z>.72)return null;const e=new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0,1,0),p));return P(cone(.1,.34,8),'#ffd84d',{p:p.clone().multiplyScalar(1.1).toArray(),r:[e.x,e.y,e.z],e:.2})}),P(star(3,.5,.25,.08),'#ff7ac8',{p:[0,.1,-1.15],r:[0,1.57,0]})],f:[0,.12,.93],w:.8,sh:.0,top:1.05}),
 donut:c=>({g:[P(tor(.68,.42,20,48),'#e3a052'),P(tor(.68,.43,20,48),c,{s:[1,1,.92],p:[0,0,.09],e:.08}),...Array.from({length:44},(_,i)=>{const a=hash(i)*TAU,r=.68+(hash(i*3)-.5)*.5;return P(cap(.035,.13,6),['#fff','#ffe14d','#53e0ff','#7dff8a','#b07bff'][i%5],{p:[Math.cos(a)*r,Math.sin(a)*r,.5-Math.pow(Math.abs(r-.68),2)*1.4],r:[0,0,hash(i*7)*6],e:.25})})],f:[0,.02,.5],w:.68,sh:0,top:1.1,big:1}),
 bear:c=>({g:[P(sph(.8),c,{p:[0,-.4,0],s:[1,1.05,.85],e:.16}),P(sph(.72),c,{p:[0,.65,0],e:.16}),...[-1,1].map(s=>P(sph(.27),c,{p:[s*.5,1.2,0],e:.2})),P(sph(.3),'#ffffff',{p:[0,.48,.55],s:[1.1,.8,.7],e:.12}),P(sph(.45),'#ffffff',{p:[0,-.42,.5],s:[1,1.1,.45],e:.1})],f:[0,.72,.62],w:.5,sh:-.05,top:1.4,inner:1.2}),
 alien:c=>({g:[P(lathe([[0,-1],[.55,-.95],[.78,-.4],[.7,.1],[.95,.55],[.85,1.05],[.4,1.32],[0,1.36]],32),c,{c2:'#eaffc0',e:.06}),...[-1,1].map(s=>P(tube([[s*.35,1.2,0],[s*.5,1.6,0],[s*.75,1.85,.05]],.05,10,6),c)),...[-1,1].map(s=>P(sph(.16),'#fff27a',{p:[s*.77,1.88,.05],e:1})),P(tor(.75,.07,8,36),'#ffffff',{p:[0,-.5,0],r:[1.57,0,0],e:.6})],f:[0,.62,.82],w:.8,sh:-.25,top:1.4,one:1}),
 robot:c=>({g:[P(box(1.25,1.0,1.0,.18),'#e9eeff',{p:[0,-.5,0]}),P(box(1.5,1.1,1.1,.26),c,{p:[0,.58,0]}),P(box(1.24,.78,.2,.16),'#0a1030',{p:[0,.58,.5]}),P(cyl(.05,.05,.4),'#99a',{p:[0,1.3,0]}),P(sph(.15),'#ff4f7a',{p:[0,1.55,0],e:1}),P(star(5,.26,.12,.08),'#ffe14d',{p:[0,-.45,.53],e:.8}),...[-1,1].map(s=>P(cyl(.2,.2,.2),'#ffffff',{p:[s*.84,.58,0],r:[0,0,1.57],e:.3}))],f:[0,.6,.6],w:.6,sh:-.25,top:1.2,led:1}),
 pumpkin:c=>({g:[...Array.from({length:9},(_,i)=>{const a=i/9*TAU;return P(sph(.62,20,14),c,{p:[Math.cos(a)*.48,0,Math.sin(a)*.42],s:[.75,1.25,.75],e:.06})}),P(tube([[0,.7,0],[.05,1.05,0],[.28,1.3,.05]],.13,10,8),'#5fae3a'),P(sph(.24),'#6fc33f',{p:[-.32,.95,.1],s:[1.6,.25,.9],r:[0,0,.3]})],f:[0,.05,.84],w:.72,sh:-.05,top:1.0,jack:1}),
 ghost:c=>({g:[P(lathe([[0,1.25],[.45,1.15],[.8,.75],[.88,.1],[.92,-.6],[1.05,-1.1],[.8,-1.0],[.6,-1.15],[0,-.8]],36),c,{c2:'#ffffff',e:.3})],f:[0,.35,.82],w:.62,sh:-.05,top:1.25,noleg:1}),
 penguin:c=>({g:[P(lathe([[0,-1.05],[.6,-1.0],[.92,-.5],[.9,.05],[.68,.6],[.6,.95],[.35,1.25],[0,1.33]],32),c,{}),P(sph(.8),'#ffffff',{p:[0,-.35,.22],s:[.9,.95,.95]}),P(sph(.5),'#ffffff',{p:[0,.66,.2],s:[1.0,.8,.95]}),P(cone(.17,.42,12),'#ffab2e',{p:[0,.5,.82],r:[1.6,0,0],e:.1}),P(tor(.66,.17,12,32),'#ff3f5f',{p:[0,.18,0],r:[1.57,0,0],e:.08}),P(box(.28,.8,.14,.06),'#ff3f5f',{p:[.38,-.15,.8],r:[.1,0,.15],e:.08})],f:[0,.74,.66],w:.42,sh:-.05,top:1.35,nomouth:1}),
 snowman:c=>({g:[P(sph(.92),'#f4fbff',{p:[0,-.35,0],e:.08}),P(sph(.68),'#ffffff',{p:[0,.7,0],e:.08}),P(cone(.11,.6,12),'#ff8a2b',{p:[0,.62,.85],r:[1.6,0,0],e:.15}),...[0,1,2].map(i=>P(sph(.09,10,8),'#23304d',{p:[0,-.1-i*.32,.88-Math.abs(i-1)*.04]})),P(tor(.6,.15,12,32),c,{p:[0,.2,0],r:[1.57,0,0],e:.1}),P(cyl(.42,.46,.6,24),c,{p:[0,1.5,0]}),P(cyl(.72,.72,.08,28),c,{p:[0,1.2,0]}),P(cyl(.47,.47,.13,24),'#ffffff',{p:[0,1.28,0]})],f:[0,.84,.6],w:.42,sh:-.05,top:1.75}),
};
const LIMB={mushroom:'#ffe9cf',golem:'#8b7bd8',octo:null,puffer:'#ffd84d',donut:'#e3a052',bear:null,alien:null,robot:'#8f9ad0',pumpkin:'#5fae3a',ghost:'#ffffff',penguin:null,snowman:'#7a4a2a'};
// évolution : 0 mignon, 1 lunettes+casque, 2 monstre, 3 démon, 4 roi
export function creature(kind,c,evo,o={}){const root=new THREE.Group(),hip=new THREE.Group(),b=B[kind](c);root.add(hip);
 const lc=LIMB[kind]??c,W=['#ffffff','#ffffff','#ffffff','#2b0d18','#ffd84d'][evo];
 const mat=toon({spec:.4,gloss:28,rim:.55,inner:b.inner??0,fog:o.fog??.55,emi:o.emi??1});const M=g=>new THREE.Mesh(g,mat);
 const [fx,fy,fz]=b.f,w=b.w,g=[...b.g],ey=[];
 // yeux
 const es=b.one?.44:w*.4, ex=b.one?[0]:[-w*.48,w*.48];
 const face=new THREE.Group();face.position.set(fx,fy+(b.nomouth?.1:.14),fz);
 if(evo==1){g.push(...(b.one?[0]:[-1,1]).map(s=>P(box(b.one?1.3:w*.92,w*.6,.14,.12),'#0b0d18',{p:[s*w*.52,fy+.16,fz+.08]})),P(box(w*.6,.07,.1,.02),'#0b0d18',{p:[0,fy+.2,fz+.08]}));
  g.push(...[-1,1].map(s=>P(box(w*.36,.05,.03,.01),'#7df3ff',{p:[s*w*.5,fy+.26,fz+.17],r:[0,0,.5],e:1})));
  // casque audio
  const hy=b.top*.45,hw=(kind=='donut'?1.12:kind=='snowman'?.7:kind=='bear'?.74:1.0);g.push(P(tor(hw,.08,8,30,Math.PI),'#ffffff',{p:[0,hy,0],s:[1,(b.top-hy)/hw*1.03,1]}),...[-1,1].map(s=>P(cyl(.3,.3,.24,20),'#ff3f8f',{p:[s*hw,hy,0],r:[0,0,1.57],e:.5})))}
 else{const ang=evo>=2,sc=ang?(['','','#ffe9ee','#ffe14d','#ff3355'][evo]):'#ffffff';
  for(const x of ex){const e=[P(sph(es,20,14),sc,{s:[1,1.1,.55],e:ang?.5:.1}),P(sph(es*.52,16,12),evo>=3?'#1a0008':'#141225',{p:[-x*.18,-.02,es*.42],s:[ang?.55:1,1,.5]})];if(!ang)e.push(P(sph(es*.17,10,8),'#ffffff',{p:[-x*.18-es*.16,es*.24,es*.68],e:1}));
   const m=M(J(e));m.position.x=x;face.add(m);ey.push(m);
   if(ang)g.push(P(box(es*2.1,es*.42,.2,.06),evo==4?'#2a0a4a':'#1a0a18',{p:[x,fy+.14+es*.92,fz+.16],r:[0,0,x?Math.sign(x)*.42:0]}))}}
 hip.add(face);
 // bouche
 if(!b.nomouth){const my=fy-w*.45,mz=fz+(kind=='ghost'?.03:.0);if(evo<2){g.push(P(sph(w*.3,18,12),'#5a0f2a',{p:[0,my,mz],s:[1,evo==1?.35:.75,.35]}),P(sph(w*.2,14,10),'#ff7d94',{p:[0,my-w*.09,mz+.05],s:[1,evo==1?.2:.5,.35]}))}
  else{g.push(P(box(w*1.15,w*.5,.16,.08),evo==4?'#ff4fd8':'#3a0510',{p:[0,my-.02,mz+.02],e:evo==4?.7:.1}));for(let i=0;i<6;i++)g.push(P(cone(w*.1,w*.26,4),'#ffffff',{p:[(i-2.5)*w*.18,my+(i%2?-.14:.13)*w/.6,mz+.12],r:[i%2?0:Math.PI,0,0],e:.2}))}
  if(evo==0)g.push(...[-1,1].map(s=>P(sph(w*.16,12,8),'#ff8fb0',{p:[s*w*.98,my+w*.22,mz-.1],s:[1,.6,.4],e:.2})))}
 if(evo==3)g.push(...[-1,1].map(s=>P(tube([[s*.42,b.top-.35,0],[s*.75,b.top,0],[s*.7,b.top+.5,.05]],.13,12,10),'#ff4a1f',{c2:'#ffe14d',e:.7})),P(crystal(.01,.01),'#000'));
 if(evo==4){const cg=[P(cyl(.56,.5,.3,24),'#ffd23e',{e:.35})];for(let i=0;i<7;i++){const a=i/7*TAU;cg.push(P(cone(.15,.5,8),'#ffd23e',{p:[Math.cos(a)*.52,.35,Math.sin(a)*.52],e:.4}),P(sph(.09,10,8),['#ff4f7a','#53e0ff'][i%2],{p:[Math.cos(a)*.53,.63,Math.sin(a)*.53],e:1}))}g.push(mv(J(cg),{p:[0,b.top+.1,0],r:[.08,0,-.1]}));
  // cape
  const cape=new THREE.PlaneGeometry(2,2,10,8),cp=cape.attributes.position;for(let i=0;i<cp.count;i++){const u=cp.getX(i),v=(1-cp.getY(i))/2;cp.setXYZ(i,u*(.55+.65*v),.45-v*1.75,-.75-.35*v-.25*Math.cos(u*1.4)+.08*Math.sin(u*9))}cape.computeVertexNormals();g.push(P(cape,'#e0264f',{e:.12}))}
 mat.side=evo==4?THREE.DoubleSide:THREE.FrontSide;
 const body=M(J(g));hip.add(body);
 // bras en deux segments + mains gantées ; jambes + pieds
 const arm=s=>{const a=new THREE.Group(),f=new THREE.Group();const t=.12;a.add(M(J(P(cap(t,.5),lc,{p:[0,-.32,0],e:.04}))));f.position.y=-.66;f.add(M(J(P(cap(t*.95,.4),lc,{p:[0,-.26,0],e:.04}),P(sph(.24,16,12),W,{p:[0,-.62,0],e:.15}),P(sph(.1,10,8),W,{p:[-s*.2,-.52,.06],e:.15}))));a.add(f);a.position.set(s*(w+.2+(kind=='donut'?.3:.08)),b.sh,0);hip.add(a);return{a,f,s}};
 const leg=s=>{const a=new THREE.Group();a.add(M(J(P(cap(.13,.5),lc,{p:[0,-.35,0]}),P(sph(.27,16,12),['#3d7dff','#ffffff','#ff3355','#1a0a12','#8b3dff'][evo],{p:[0,-.74,.12],s:[.9,.6,1.35],e:.08}))));a.position.set(s*.36,-.85,0);root.add(a);return{a,s}};
 const A=[arm(-1),arm(1)],L=b.noleg?[]:[leg(-1),leg(1)];
 return{root,hip,body,face,ey,A,L,b,evo}}
// ---------- chorégraphies : fonctions pures du temps en temps musicaux
const lerpA=(a,b,k)=>a+(b-a)*k;
export function dance(C,bt,en,ph=0,o={}){const {root,hip,A,L}=C;const mvN=((Math.floor(bt/8)+Math.floor(ph*7))%6+6)%6;const f=bt-Math.floor(bt),s=Math.sin(bt*Math.PI),c=Math.cos(bt*TAU),bounce=Math.abs(Math.sin(bt*Math.PI));
 const sq=.09*en*c;hip.scale.set(1+sq,1-sq*1.25,1+sq);let y=0,rz=0,ry=0,x=0,lx=[0,0],lz=[0,0];const S=(i,rz0,rx0,el)=>{const a=A[i],s=a.s;a.a.rotation.set(rx0,0,s*rz0);a.f.rotation.set(el[1]??0,0,s*el[0])};
 const half=Math.sin(bt*Math.PI/2);
 switch(mvN){
  case 0:/*bras en l'air*/y=bounce*.28*en;rz=s*.12;S(0,2.3+.45*s,0,[.6-.4*s]);S(1,2.3-.45*s,0,[.6+.4*s]);lx=[s*.35,-s*.35];break;
  case 1:/*vague*/x=half*.35;rz=-half*.2;S(0,1.55+.7*Math.sin(bt*Math.PI),0,[.8*Math.sin(bt*Math.PI-1)]);S(1,1.55+.7*Math.sin(bt*Math.PI-2.2),0,[.8*Math.sin(bt*Math.PI-3.2)]);lz=[half*.3,half*.3];break;
  case 2:{/*clap*/const k=Math.pow(Math.abs(Math.cos(bt*Math.PI)),3);y=k*.12;S(0,lerpA(1.3,2.75,k),-.35,[lerpA(.2,.75,k)]);S(1,lerpA(1.3,2.75,k),-.35,[lerpA(.2,.75,k)]);rz=half*.14;ry=half*.3;lx=[s*.25,s*.25];break}
  case 3:{/*saut + vrille*/const q=((bt%4)+4)%4;const j=q<2?Math.sin(q/2*Math.PI):0;y=j*1.15*en+(q>=2?bounce*.15:0);ry=q<2?ss(0,1,q/2)*TAU:0;const u=q<2?1:.4;S(0,lerpA(.9,2.6,u*j+.3*(1-u)),0,[.4]);S(1,lerpA(.9,2.6,u*j+.3*(1-u)),0,[.4]);lz=[-j*.5,j*.5];break}
  case 4:/*floss*/x=s*.16;rz=-s*.16;S(0,.5+s*.9,.35*c,[.1]);S(1,.5-s*.9,-.35*c,[.1]);ry=s*.25;lz=[s*.18,s*.18];break;
  case 5:/*headbang + pompes*/y=bounce*.14;S(0,.7,-1.7-.5*c,[0,-.7*bounce]);S(1,.7,-1.7+.5*c,[0,-.7*bounce]);hip.rotation.x=.28*c*en;lx=[s*.5,-s*.5];break}
 if(mvN!=5)hip.rotation.x=0;
 hip.position.set(x*en,y,0);hip.rotation.z=rz*en;hip.rotation.y=ry;
 L.forEach((l,i)=>{l.a.position.x=l.s*.36+x*en*.7;l.a.position.y=-.85+y;l.a.rotation.set(lx[i]*en,ry,lz[i]*en)});
 // clignement
 const bk=(bt+ph*5)%7;const k=bk<.18?.1:1;C.ey.forEach(e=>e.scale.y=k);
 if(C.L.length==0)hip.position.y+=.25+.2*Math.sin(bt*Math.PI/2)}
