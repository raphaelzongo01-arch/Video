// Boîte à outils : shader commun (monde courbé, lumière cartoon, reflets, brouillard), modelage procédural
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
THREE.ColorManagement.enabled=false;
export {THREE};
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const col=h=>new THREE.Color(h);
export const mix=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const TAU=Math.PI*2;
// uniformes partagés par tout le décor
export const U={uTime:{value:0},uPulse:{value:0},uBend:{value:.0009},uCurl:{value:0},uFog:{value:col('#000')},uFogD:{value:.012},
 uSun:{value:V(.4,.8,.5).normalize()},uSunC:{value:col('#fff')},uSkyC:{value:col('#88f')},uGndC:{value:col('#202')},uRimC:{value:col('#fff')},
 uFlash:{value:col('#000')},uFlashP:{value:V()},uScroll:{value:0}};
export const BEND=`uniform float uBend,uCurl;vec4 bend(vec4 w){float z=max(0.,-w.z);w.y-=uBend*z*z;w.x+=uCurl*z*z;return w;}`;
const VS=`attribute vec3 acol;attribute float aemi;uniform float uTime,uPulse,uSway,uBeatS,uFlap;${BEND}
varying vec3 vN,vC,vW;varying float vE;
void main(){vec3 c=acol;mat4 m=modelMatrix;
#ifdef USE_INSTANCING
 m=modelMatrix*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
 c*=instanceColor;
#endif
 vec3 p=position;float id=m[3].x*1.7;
 p*=1.+uBeatS*uPulse;
 p.y+=uFlap*abs(p.x)*sin(uTime*9.+id*3.);
 vec4 w=m*vec4(p,1.);
 float hh=max(p.y,0.);
 w.x+=uSway*hh*hh*sin(uTime*1.9+id);w.z+=uSway*.5*hh*hh*cos(uTime*1.4+id);
 w=bend(w);vW=w.xyz;vN=mat3(m)*normal;vC=c;vE=aemi;
 gl_Position=projectionMatrix*viewMatrix*w;}`;
const FS=`uniform vec3 uFog,uSun,uSunC,uSkyC,uGndC,uRimC,uFlash,uFlashP,uTint;uniform float uFogD,uPulse,uGloss,uSpec,uEmi,uRim,uOp,uFogK,uIn;
varying vec3 vN,vC,vW;varying float vE;
void main(){vec3 N=normalize(vN);vec3 Vv=normalize(cameraPosition-vW);if(!gl_FrontFacing)N=-N;
 vec3 b=vC*uTint;float nl=dot(N,uSun);float d=smoothstep(-.35,.95,nl);
 vec3 amb=mix(uGndC,uSkyC,N.y*.5+.5);
 vec3 c=b*(amb+uSunC*d);
 float nv=max(dot(N,Vv),0.);
 c+=b*uIn*pow(nv,2.)*.6;
 vec3 H=normalize(uSun+Vv);float s=pow(max(dot(N,H),0.),uGloss)*uSpec;
 vec3 R=reflect(-Vv,N);float win=smoothstep(.55,.75,R.y)*uSpec*.25;
 c+=uSunC*(s+win);
 float r=pow(1.-nv,3.)*uRim;c+=uRimC*r;
 vec3 q=vW-uFlashP;c+=(b*.8+.15)*uFlash/(1.+dot(q,q)*.09);
 float e=vE*uEmi*(.75+.55*uPulse);c=mix(c,b*(1.05+.45*uPulse)+.12*e,clamp(vE,0.,1.));
 float ds=length(vW-cameraPosition);float f=(1.-exp(-pow(ds*uFogD,2.2)))*uFogK;
 c=mix(c,uFog,f);
 gl_FragColor=vec4(c,uOp<1.?uOp:clamp(e*.6*(1.-f*.8)+s*.25,0.,1.));}`;
export function toon(o={}){
 const m=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,side:o.side??THREE.FrontSide,transparent:!!o.op,depthWrite:!o.op,
  uniforms:{...U,uTint:{value:col(o.tint??'#fff')},uGloss:{value:o.gloss??40},uSpec:{value:o.spec??.35},uEmi:{value:o.emi??1},uRim:{value:o.rim??.45},
   uOp:{value:o.op??1},uFogK:{value:o.fog??1},uSway:{value:o.sway??0},uBeatS:{value:o.beat??0},uFlap:{value:o.flap??0},uIn:{value:o.inner??0}}});
 if(o.op){m.blending=THREE.CustomBlending;m.blendSrc=THREE.SrcAlphaFactor;m.blendDst=THREE.OneMinusSrcAlphaFactor;m.blendSrcAlpha=THREE.ZeroFactor;m.blendDstAlpha=THREE.OneFactor}
 return m}
// matériau additif générique (halos, faisceaux, anneaux)
export function glow(frag,o={}){
 return new THREE.ShaderMaterial({uniforms:{uTime:U.uTime,uPulse:U.uPulse,uBend:U.uBend,uCurl:U.uCurl,uC:{value:col(o.c??'#fff')},uK:{value:o.k??1},uMap:{value:o.map??null},uQ:{value:0},...(o.u||{})},
  vertexShader:`${BEND}varying vec2 vU;varying vec3 vW;varying vec3 vI;void main(){vU=uv;mat4 m=modelMatrix;vI=vec3(1.);
#ifdef USE_INSTANCING
 m=m*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
 vI=instanceColor;
#endif
 vec4 w=bend(m*vec4(position,1.));vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform float uTime,uPulse,uK,uQ;uniform vec3 uC;uniform sampler2D uMap;varying vec2 vU;varying vec3 vW,vI;${o.pre||''}void main(){vec3 c=uC*vI;float a=1.;${frag};gl_FragColor=vec4(c*a*uK,a*uK*${(o.b??.5).toFixed(2)});}`,
  transparent:true,depthWrite:false,depthTest:o.depth??true,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneFactor})}
// ---------- modelage : chaque pièce porte ses couleurs, puis on fusionne tout
const M4=new THREE.Matrix4(),Q=new THREE.Quaternion(),E=new THREE.Euler();
export function P(g,c,o={}){ // o: p,r,s (position, rotation, échelle), e (émission), c2 (dégradé haut), f(pos)->[couleur,emi]
 g=g.index?g.toNonIndexed():g.clone();for(const k of Object.keys(g.attributes))if(!['position','normal'].includes(k))g.deleteAttribute(k);
 const pos=g.attributes.position,n=pos.count,ac=new Float32Array(n*3),ae=new Float32Array(n);g.computeBoundingBox();const bb=g.boundingBox;
 const a=col(c),b=o.c2?col(o.c2):a,t=new THREE.Color(),v=V();
 for(let i=0;i<n;i++){v.fromBufferAttribute(pos,i);let e=o.e??0;t.copy(a).lerp(b,clamp((v.y-bb.min.y)/((bb.max.y-bb.min.y)||1)));
  if(o.f){const r=o.f(v,i);if(r){if(r[0])t.set(r[0]);if(r[1]!==undefined)e=r[1]}}
  ac[i*3]=t.r;ac[i*3+1]=t.g;ac[i*3+2]=t.b;ae[i]=e}
 g.setAttribute('acol',new THREE.BufferAttribute(ac,3));g.setAttribute('aemi',new THREE.BufferAttribute(ae,1));
 const s=o.s??1;M4.compose(V(...(o.p||[0,0,0])),Q.setFromEuler(E.set(...(o.r||[0,0,0]))),Array.isArray(s)?V(...s):V(s,s,s));g.applyMatrix4(M4);return g}
export const J=(...a)=>mergeGeometries(a.flat(9).filter(Boolean));
export const mv=(g,o)=>{g=g.clone();const s=o.s??1;M4.compose(V(...(o.p||[0,0,0])),Q.setFromEuler(E.set(...(o.r||[0,0,0]))),Array.isArray(s)?V(...s):V(s,s,s));return g.applyMatrix4(M4)};
export const box=(w,h,d,r=.1,k=3)=>r<=.03?new THREE.BoxGeometry(w,h,d):new RoundedBoxGeometry(w,h,d,k,Math.min(r,w/2.01,h/2.01,d/2.01));
export const sph=(r=1,a=24,b=16)=>new THREE.SphereGeometry(r,a,b);
export const cyl=(a,b,h,n=20)=>new THREE.CylinderGeometry(a,b,h,n);
export const cone=(r,h,n=12)=>new THREE.ConeGeometry(r,h,n);
export const tor=(r,t,a=12,b=32,arc=TAU)=>new THREE.TorusGeometry(r,t,a,b,arc);
export const cap=(r,l,n=12)=>new THREE.CapsuleGeometry(r,l,6,n);
export const ico=(r,d=0)=>new THREE.IcosahedronGeometry(r,d);
export const lathe=(pts,n=28)=>new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),n);
export const tube=(pts,r,n=24,k=8)=>new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,k);
export function star(n,a,b,d){const s=new THREE.Shape();for(let i=0;i<n*2;i++){const r=i%2?b:a,t=i/n/2*TAU+Math.PI/2;s[i?'lineTo':'moveTo'](Math.cos(t)*r,Math.sin(t)*r)}s.closePath();
 const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.04*a,bevelThickness:.04*a,bevelSegments:2});g.translate(0,0,-d/2);return g}
// cristal : prisme facetté
export function crystal(r,h,n=6){const g=lathe([[0,0],[r*.7,0],[r,h*.55],[r*.86,h*.72],[0,h]],n).toNonIndexed();g.computeVertexNormals();return g}
// surface tendue sur des sections le long de z : [z, demi-largeur, hauteur, y bas, décalage x, arrondi]
export function loft(sec,o={}){const N=o.n??32,K=o.k??40,pt=[],idx=[];const n=sec.length;
 const at=(u,j)=>{const x=u*(n-1),i=Math.min(n-2,Math.floor(x)),f=x-i,g=q=>sec[clamp(q,0,n-1)][j]??(j==5?.8:0),a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);
  return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))};
 for(let k=0;k<=K;k++){const u=k/K,z=at(u,0),w=Math.max(.001,at(u,1)),h=Math.max(.001,at(u,2)),y=at(u,3),x=at(u,4),e=at(u,5);
  for(let i=0;i<N;i++){const t=i/N*TAU,c=Math.cos(t),s=Math.sin(t),ee=s<0?.35:e;pt.push(x+w*Math.sign(c)*Math.pow(Math.abs(c),s<0?.45:e),y+h*(s<0?.28+.28*Math.sign(s)*Math.pow(Math.abs(s),ee):.28+.72*Math.pow(s,ee)),z)}}
 for(let k=0;k<K;k++)for(let i=0;i<N;i++){const a=k*N+i,b=k*N+(i+1)%N;idx.push(a,a+N,b,b,a+N,b+N)}
 const c0=pt.length/3;pt.push(at(0,4),at(0,3)+at(0,2)*.3,at(0,0));const c1=c0+1;pt.push(at(1,4),at(1,3)+at(1,2)*.3,at(1,0));
 for(let i=0;i<N;i++){idx.push(c0,i,(i+1)%N,c1,K*N+(i+1)%N,K*N+i)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pt,3));g.setIndex(idx);g.computeVertexNormals();
 // orientation vers l'extérieur
 const p=g.attributes.position,nn=g.attributes.normal;const m=(K>>1)*N;if(nn.getX(m)<0){const ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}g.computeVertexNormals()}
 return g}
// poils : petits cônes piqués sur une surface
export function fur(g,n,o={}){const s=g.index?g.toNonIndexed():g,p=s.attributes.position,out=[],a=V(),b=V(),c=V(),nn=V(),q=new THREE.Quaternion(),up=V(0,1,0);const T=p.count/3;const area=[];let tot=0;
 for(let i=0;i<T;i++){a.fromBufferAttribute(p,i*3);b.fromBufferAttribute(p,i*3+1).sub(a);c.fromBufferAttribute(p,i*3+2).sub(a);tot+=b.cross(c).length();area.push(tot)}
 const cg=cone(o.r??.05,o.l??.3,4);cg.translate(0,(o.l??.3)*.4,0);let i=0;
 for(let k=0;k<n;k++){const t=(k+hash(k))/n*tot;while(i<T-1&&area[i]<t)i++;let u=hash(k*3.1),v=hash(k*7.7);if(u+v>1){u=1-u;v=1-v}
  a.fromBufferAttribute(p,i*3);b.fromBufferAttribute(p,i*3+1).sub(a);c.fromBufferAttribute(p,i*3+2).sub(a);nn.crossVectors(b,c).normalize();
  a.addScaledVector(b,u).addScaledVector(c,v);if(o.skip&&o.skip(a))continue;
  nn.add(V(...(o.dir||[0,.2,.6]))).add(V(hash(k)-.5,hash(k+9)-.5,hash(k+5)-.5).multiplyScalar(.6)).normalize();q.setFromUnitVectors(up,nn);
  const g2=cg.clone(),sc=.7+hash(k*1.3)*.7;g2.applyMatrix4(new THREE.Matrix4().compose(a,q,V(sc,sc,sc)));const [cc,e]=o.col(a,hash(k*5.3));out.push(P(g2,cc,{e:e??0}))}
 return J(out)}
export function text(t,o={}){const c=document.createElement('canvas');c.width=o.w??512;c.height=o.h??160;const x=c.getContext('2d');x.font=o.font??`900 ${o.px??110}px Mont`;x.textAlign=o.align??'center';x.textBaseline='middle';
 const px=o.align=='left'?8:o.align=='right'?c.width-8:c.width/2;if(o.stroke){x.lineWidth=o.sw??16;x.lineJoin='round';x.strokeStyle=o.stroke;x.strokeText(t,px,c.height/2)}x.fillStyle=o.fill??'#fff';x.fillText(t,px,c.height/2);
 const tx=new THREE.CanvasTexture(c);tx.generateMipmaps=true;tx.minFilter=THREE.LinearMipmapLinearFilter;tx.anisotropy=4;return tx}
