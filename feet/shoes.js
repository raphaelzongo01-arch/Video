// Les « pieds » : une paire originale par univers. Orteils vers -z, talon vers +z, longueur ≈ 3.6
import {THREE,V,P,J,mv,box,sph,cyl,cone,tor,cap,ico,lathe,tube,star,crystal,loft,fur,hash,TAU,toon,glow,U,clamp,mix,col} from './kit.js';
const FOOT=[[-1.8,.12,.2,.06],[-1.68,.5,.52,.02],[-1.25,.74,.72,0],[-.7,.8,.88,0],[-.1,.74,1.08,0],[.5,.67,1.34,0],[1.1,.67,1.5,0],[1.6,.55,1.42,0],[1.78,.2,1.0,.1]];
const sole=(c,o={})=>P(loft([[-1.95,.2,.3,-.12],[-1.75,.62,.34,-.14],[-1.2,.86,.36,-.14],[-.5,.9,.36,-.14],[.4,.78,.36,-.14],[1.3,.76,.38,-.14],[1.8,.55,.38,-.14],[1.92,.2,.34,-.12]],{n:40}),c,o);
const hole=(c='#07060d')=>P(sph(1,24,12),c,{p:[0,1.36,1.02],s:[.46,.2,.6]});
const wrap=(t,z,w=1)=>{ // point sur le dessus du pied
 const H=[[-1.25,.72,.74],[-.7,.88,.8],[-.1,1.08,.74],[.5,1.34,.67]];let i=0;while(i<2&&z>H[i+1][0])i++;const f=clamp((z-H[i][0])/(H[i+1][0]-H[i][0]));const h=mix(H[i][1],H[i+1][1],f),wd=mix(H[i][2],H[i+1][2],f);
 return [Math.sin(t)*wd*.98*w,h*(.28+.72*Math.pow(Math.max(0,Math.cos(t)),.8))+.03,z]};
const laces=(c,o={},r=.055)=>{const g=[];for(let i=0;i<5;i++){const z=-.85+i*.27;g.push(P(tube([wrap(-.62,z),wrap(-.2,z-.05),wrap(.62,z+.24)],r,14,8),c,o),P(tube([wrap(.62,z),wrap(.2,z-.05),wrap(-.62,z+.24)],r,14,8),c,o))}
 return g};
export const SHOES={
 // pattes de monstre poilues, griffes en cristal
 cave(acc,side){const body=loft([[-1.55,.35,.5,.05],[-1.25,.78,.8,0],[-.6,.95,1.02,0],[.2,.85,1.3,0],[.9,.78,1.5,0],[1.45,.62,1.45,0],[1.75,.2,1.0,.1]]);
  const c1=col('#5b2bd6'),c2=col(acc),t=new THREE.Color();const cf=(a,h)=>{t.copy(c1).lerp(c2,clamp((-a.z+.4)/2.2+h*.35-.1)).multiplyScalar(.62+h*.62);return ['#'+t.getHexString(),0]};
  const g=[P(body,'#2c1470'),fur(body,900,{r:.075,l:.42,col:cf,dir:[0,.35,.9],skip:a=>a.y>1.2&&a.z>.55&&a.z<1.5&&Math.abs(a.x)<.45})];
  [[-.62,-1.55,.4],[0,-1.82,.46],[.62,-1.55,.4]].forEach(([x,z,r],i)=>{const s=mv(sph(r,20,14),{p:[x,.38,z]});g.push(P(s,'#3a1a96'),fur(s,130,{r:.06,l:.26,col:cf,dir:[x*.3,.3,.35],skip:a=>a.z<z-r*.55}));
   g.push(P(crystal(.17,.78,6),'#bff6ff',{c2:'#ffffff',p:[x*1.06,.36,z-r*.62],r:[-1.75,0,0],e:.85}))});
  // coussinets-cristaux sur le dessus + bracelet
  g.push(P(tor(.72,.13,10,36),'#ffc94a',{p:[0,1.28,1.0],r:[1.35,0,0],e:.12}));for(let i=0;i<7;i++){const a=i/7*TAU;g.push(P(ico(.13),'#ff4fd0',{p:[Math.cos(a)*.76,1.33+Math.sin(a)*.12,1.0+Math.sin(a)*.72],e:.8}))}
  [[-.2,-.5,.35],[.22,-.2,.42],[0,-.85,.28]].forEach(([x,z,h])=>g.push(P(crystal(.11,h*1.5),'#7dfcff',{p:[x,.85+(z+.85)*.3,z],r:[-.25,0,x*-1.2],e:.9})));
  g.push(hole());return J(g)},
 // palmes-grenouille fluo avec des yeux
 reef(acc,side){const g=[],a=acc;const fan=new THREE.Shape();fan.moveTo(-.55,.4);fan.bezierCurveTo(-.75,-.3,-1.05,-.9,-1.12,-1.5);fan.quadraticCurveTo(-.85,-1.95,-.56,-1.62);fan.quadraticCurveTo(-.28,-2.15,0,-1.78);fan.quadraticCurveTo(.28,-2.15,.56,-1.62);fan.quadraticCurveTo(.85,-1.95,1.12,-1.5);fan.bezierCurveTo(1.05,-.9,.75,-.3,.55,.4);
  const eg=new THREE.ExtrudeGeometry(fan,{depth:.12,bevelEnabled:true,bevelSize:.07,bevelThickness:.06,bevelSegments:3,curveSegments:14});eg.rotateX(Math.PI/2);eg.translate(0,.3,0);
  // l'Extrude pointe vers y=-2 → z=-2 après rotation
  g.push(P(eg,a,{f:v=>{const k=clamp((-v.z-.2)/1.8);const t=col(a).lerp(col('#fff27a'),k*k);return['#'+t.getHexString(),k>.9?.6:.06]}}));
  [-.85,-.42,0,.42,.85].forEach((x,i)=>g.push(P(tube([[x*.45,.42,.2],[x*.75,.45,-.7],[x*1.05,.4,-1.45-(i%2?.28:0)]],.075,14,8),'#ffffff',{e:.55})));
  g.push(P(loft([[-.55,.3,.35,.15],[-.35,.62,.75,.05],[.2,.68,1.08,0],[.8,.68,1.42,0],[1.4,.6,1.5,0],[1.75,.2,1.1,.1]]),'#14323f',{c2:'#1f6a78'}));
  g.push(P(tor(.58,.13,12,36),'#fff27a',{p:[0,1.42,1.0],r:[1.42,0,0],s:[1,1.15,1],e:.35}),hole());
  for(const s of[-1,1]){g.push(P(sph(.3),a,{p:[s*.36,1.02,-.12]}),P(sph(.24),'#ffffff',{p:[s*.36,1.16,-.2],e:.15}),P(sph(.13),'#0b1020',{p:[s*.34,1.3,-.3]}),P(sph(.05),'#ffffff',{p:[s*.34-.05,1.42,-.3],e:1}))}
  for(let i=0;i<9;i++){const x=(hash(i+side*9)-.5)*1.3,z=-.5-hash(i*3+1)*.85;g.push(P(sph(.05+hash(i*7)*.06,12,8),'#8ffcff',{p:[x,.42,z],s:[1,.5,1],e:1}))}
  g.push(P(box(.5,.12,.3,.05),'#fff27a',{p:[0,1.12,.36],r:[.5,0,0]}));return J(g)},
 // baskets-donuts : glaçage qui coule, vermicelles, lacets en sucre d'orge
 candy(acc,side){const g=[],C=['#ffffff','#ffe14d','#53e0ff','#7dff8a','#ff5fa8','#b07bff'];
  const wf=v=>{const q=Math.sin(v.z*9)*Math.sin(v.x*9+v.y*9);return[q>.0?'#d98b3f':'#b96a28',0]};
  g.push(P(sole('#d98b3f').clone(),'#d98b3f',{f:wf,s:[1.06,1.25,1.02]}));
  g.push(P(loft(FOOT),'#fff3e0',{c2:'#ffffff'}));
  // glaçage : même coque légèrement gonflée, bord en coulures
  const ic=loft(FOOT.map(s=>[s[0]*1.012,s[1]*1.06,s[2]*1.06,s[3]+.03]),{n:72,k:72});const keep=[],q=ic.toNonIndexed(),pp=q.attributes.position,nn=q.attributes.normal,no=[];
  for(let i=0;i<pp.count;i+=3){const y=(pp.getY(i)+pp.getY(i+1)+pp.getY(i+2))/3,z=(pp.getZ(i)+pp.getZ(i+1)+pp.getZ(i+2))/3,x=pp.getX(i);const lim=.34+.13*Math.sin(z*7+x)+.07*Math.sin(z*15);if(z<.35+.1*Math.sin(x*9)&&y>lim)for(let j=0;j<3;j++){keep.push(pp.getX(i+j),pp.getY(i+j),pp.getZ(i+j));no.push(nn.getX(i+j),nn.getY(i+j),nn.getZ(i+j))}}
  const kg=new THREE.BufferGeometry();kg.setAttribute('position',new THREE.Float32BufferAttribute(keep,3));kg.setAttribute('normal',new THREE.Float32BufferAttribute(no,3));g.push(P(kg,acc,{e:.1}));
  for(let i=0;i<80;i++){const z=-1.55+hash(i)*1.7,t=(hash(i*3.3)-.5)*2.1;const p=wrap(t,Math.max(z,-1.25),1.02);if(z<-1.25){p[2]=z;p[1]*=.5+.5*Math.sqrt(clamp((z+1.85)/.6));p[0]*=.72}g.push(P(cap(.032,.13,6),C[i%6],{p:[p[0],p[1]+.05,p[2]],r:[1.3+hash(i)*.5,hash(i*9)*6,hash(i*5)*3],e:.25}))}
  const cc=v=>[Math.sin((v.x+v.z*.6)*26)>0?'#ff2f55':'#ffffff',.1];
  g.push(...laces('#fff',{f:cc},.07));
  g.push(P(tor(.6,.25,16,44),'#e09a4a',{p:[0,1.42,1.0],r:[1.45,0,0],s:[1,1.12,1]}),P(tor(.6,.255,16,44),acc,{p:[0,1.49,.99],r:[1.45,0,0],s:[1,1.12,.86],e:.12}));
  for(let i=0;i<26;i++){const a=i/26*TAU,r=.6+(hash(i)-.5)*.2;g.push(P(cap(.032,.12,6),C[i%6],{p:[Math.cos(a)*r,1.7+Math.sin(a)*.09-Math.abs(r-.6)*.5,1.0+Math.sin(a)*r*1.12],r:[1.5,hash(i*4)*6,hash(i)*6],e:.3}))}
  g.push(hole('#3a1420'));
  g.push(P(sph(.24),'#ff1f3f',{p:[0,.98,-1.0],e:.12}),P(tube([[0,1.15,-1.0],[.06,1.38,-.98],[.2,1.5,-.92]],.025,8,6),'#5fae3a'));
  for(let i=0;i<8;i++){const a=i/8*TAU;g.push(P(sph(.13,12,8),'#ffffff',{p:[Math.cos(a)*.26,.8,-1.0+Math.sin(a)*.26]}))}
  return J(g)},
 // bottes-fusées
 space(acc,side){const g=[];g.push(sole('#1a1c33',{f:v=>[null,Math.abs(v.y-.02)<.05?0:0]}));
  g.push(P(loft([[-1.98,.2,.1,-.02],[-1.77,.66,.1,-.02],[-1.2,.92,.1,-.02],[-.5,.96,.1,-.02],[.4,.84,.1,-.02],[1.3,.82,.1,-.02],[1.82,.6,.1,-.02],[1.95,.2,.1,-.02]],{n:40}),acc,{e:1}));
  g.push(P(loft(FOOT),'#dfe6ff',{c2:'#ffffff'}));
  g.push(P(loft([[-1.86,.12,.2,.06],[-1.72,.54,.56,.02],[-1.25,.79,.78,0],[-.95,.83,.86,0],[-.85,.6,.7,0]]),acc,{c2:'#ffffff',e:.08}));
  for(let i=0;i<4;i++){const z=-.62+i*.3,p=[];for(let k=0;k<=8;k++)p.push(wrap(-1.25+k*2.5/8,z,1.04));g.push(P(tube(p,.075,20,8),i%2?'#2a2f55':acc,{e:i%2?0:.9}))}
  g.push(P(tor(.62,.15,12,36),'#2a2f55',{p:[0,1.42,1.0],r:[1.42,0,0],s:[1,1.12,1]}),P(tor(.62,.05,8,36),acc,{p:[0,1.57,.98],r:[1.42,0,0],s:[1,1.12,1],e:1}),hole());
  for(const s of[-1,1]){g.push(P(lathe([[0,.62],[.1,.55],[.2,.3],[.22,0],[.2,-.45],[.12,-.5],[.24,-.72],[.2,-.72],[0,-.55]],20),'#ffffff',{p:[s*.88,.62,.95],r:[-1.57,0,0],f:v=>[v.y>.32?acc:v.y<-.45?'#3a3f66':'#eef2ff',0]}));
   g.push(P(box(.06,.5,.6,.02),acc,{p:[s*1.12,.62,1.1],r:[0,0,s*1.2],e:.2}))}
  g.push(P(star(5,.2,.09,.05),'#ffe14d',{p:[0,1.18,-.02],r:[-1.05,0,0],e:.8}));return J(g)},
 // pieds de squelette, flammes fantômes entre les os
 haunt(acc,side){const g=[],b='#f2ecd8',b2='#ffffff';const bone=(a,c,r)=>{const A=V(...a),B=V(...c),L=A.distanceTo(B),q=new THREE.Quaternion().setFromUnitVectors(V(0,1,0),B.clone().sub(A).normalize()),e=new THREE.Euler().setFromQuaternion(q),m=A.clone().add(B).multiplyScalar(.5);
   const h=L/2;return[P(lathe([[0,-h],[r*1.35,-h+.02],[r*1.45,-h+r],[r*.8,-h*.45],[r*.72,0],[r*.8,h*.45],[r*1.45,h-r],[r*1.35,h-.02],[0,h]],14),b,{c2:b2,p:m.toArray(),r:[e.x,e.y,e.z],e:.12})]};
  const T=[[-.66,.34],[-.32,.12],[0,0],[.32,.1],[.64,.3]];T.forEach(([x,o],i)=>{const k=(side<0?i:4-i),w=k==4?1.45:1,z0=-.05+o*.3,xx=x*.72;
   g.push(...bone([xx*.75,.78,z0+.3],[x,.5,-.82+o],.105*w),...bone([x,.52,-.86+o],[x*1.1,.42,-1.24+o],.1*w),...bone([x*1.1,.42,-1.28+o],[x*1.14,.3,-1.56+o],.088*w));
   g.push(P(cone(.085*w,.3,10),acc,{p:[x*1.16,.24,-1.76+o],r:[-1.7,0,0],e:.8}))});
  [[-.36,.86,.5,.27],[0,.98,.42,.28],[.36,.86,.5,.26],[-.2,1.02,.82,.3],[.22,1.02,.82,.3]].forEach(q=>g.push(P(sph(q[3],16,12),b,{c2:b2,p:q.slice(0,3),s:[1,.8,1],e:.12})));
  g.push(P(loft([[.9,.3,.7,.1],[1.25,.42,.95,0],[1.6,.4,.8,0],[1.82,.16,.5,.1]]),b,{c2:b2,e:.1}));
  g.push(P(cyl(.24,.3,.9,18),b,{c2:b2,p:[-.14,1.62,1.05],r:[.25,0,0],e:.1}),P(cyl(.13,.17,.85,14),b,{p:[.27,1.6,1.02],r:[.25,0,0],e:.1}),P(sph(.27),b2,{p:[-.14,2.02,1.16],s:[1.1,.6,1],e:.15}),P(sph(.16),b2,{p:[.27,1.98,1.14],e:.15}));
  g.push(P(loft([[-.9,.3,.3,.15],[-.3,.5,.45,.12],[.5,.46,.6,.12],[1.3,.3,.5,.15],[1.5,.1,.3,.2]]),acc,{e:1}));
  // chaîne à la cheville
  for(let i=0;i<14;i++){const a=i/14*TAU;g.push(P(tor(.11,.035,8,14),'#ffcc55',{p:[Math.cos(a)*.52+.03,1.34+Math.sin(a)*.1,1.03+Math.sin(a)*.48],r:[i%2?1.5:.3,-a,0],e:.15}))}
  return J(g)},
 // patins de lutin en glace, fourrure et lame recourbée
 ice(acc,side){const g=[];g.push(P(loft([[-1.72,.12,.24,.3],[-1.55,.44,.55,.12],[-1.2,.66,.72,.04],[-.7,.74,.9,0],[-.1,.7,1.1,0],[.5,.65,1.36,0],[1.1,.65,1.5,0],[1.6,.52,1.42,0],[1.76,.2,1.0,.1]]),acc,{c2:'#ffffff',f:v=>{const t=col(acc).lerp(col('#ffffff'),clamp(.5+.5*Math.sin(v.z*3+v.x*2))*.25);return['#'+t.getHexString(),.05]}}));
  g.push(P(sole('#e8fbff'),'#d5f4ff',{p:[0,-.02,0],s:[.9,.8,.94],e:.1}));
  // lame dorée recourbée
  g.push(P(tube([[0,-.2,1.9],[0,-.24,.5],[0,-.24,-1.3],[0,-.1,-2.0],[0,.35,-2.42],[0,.86,-2.36],[0,1.02,-2.02],[0,.84,-1.82]],.085,60,10),'#ffd45e',{e:.2}));
  g.push(P(sph(.17),'#ff3355',{p:[0,.86,-1.86],e:.25}));
  g.push(...laces('#ffffff',{e:.15},.06));
  const cuff=mv(tor(.62,.2,12,36),{p:[0,1.46,1.0],r:[1.42,0,0],s:[1,1.12,1]});g.push(P(cuff,'#ffffff',{e:.05}),fur(cuff,420,{r:.06,l:.26,dir:[0,.6,0],col:(a,h)=>[h>.7?'#dff3ff':'#ffffff',.08]}),hole('#1a2a4a'));
  const fl=[];for(let i=0;i<6;i++){const a=i/6*TAU;fl.push(P(cap(.03,.3,6),'#ffffff',{p:[Math.cos(a)*.16,0,Math.sin(a)*.16],r:[Math.PI/2,0,-a+Math.PI/2],e:.9}))}
  const S=J(fl);g.push(mv(S,{p:[0,.74,-1.22],r:[-.28,0,0],s:1.15}));
  for(const s of[-1,1]){g.push(P(tube([[0,1.2,.42],[s*.2,1.22,.2],[s*.36,1.12,.02]],.035,8,6),'#ffffff'),P(sph(.17,14,10),'#ffffff',{p:[s*.4,1.1,-.06],e:.1}),fur(mv(sph(.15,10,8),{p:[s*.4,1.1,-.06]}),60,{r:.035,l:.14,dir:[0,.1,0],col:()=>['#ffffff',.1]}))}
  return J(g)}};
