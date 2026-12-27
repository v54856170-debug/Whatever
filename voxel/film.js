// "Blank" - an original voxel short. render(t) draws the frame at t seconds; nothing depends on previous frames.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1920),H=+(q.get('h')||1080),DUR=34;
const {sin,cos,abs,min,max,floor,exp,PI,hypot}=Math;
const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)};
const rnd=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-floor(s)};
const n2=(x,z)=>{const X=floor(x),Z=floor(z),f=x-X,g=z-Z,h=(a,b)=>rnd(a*17.3+b*91.7),u=f*f*(3-2*f),v=g*g*(3-2*g);return lerp(lerp(h(X,Z),h(X+1,Z),u),lerp(h(X,Z+1),h(X+1,Z+1),u),v)};
const V=(x,y,z)=>new T.Vector3(x,y,z);
// keyframes: numbers or arrays, smooth between
function K(t,ks){if(t<=ks[0][0])return ks[0][1];for(let i=1;i<ks.length;i++)if(t<ks[i][0]){const p=sm(ks[i-1][0],ks[i][0],t),a=ks[i-1][1],b=ks[i][1];return Array.isArray(a)?a.map((v,j)=>lerp(v,b[j],p)):lerp(a,b,p)}return ks[ks.length-1][1]}
const pulse=(t,t0,k=8)=>t<t0?0:exp(-(t-t0)*k);

const gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);
gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.12;
const S=new T.Scene();S.fog=new T.Fog('#cfe9f2',45,170);
const cam=new T.PerspectiveCamera(40,W/H,.1,600);
const sun=new T.DirectionalLight('#fff0d0',3.1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0004;sun.shadow.normalBias=.04;
S.add(sun,sun.target);const hemi=new T.HemisphereLight('#cfeaff','#9a7f9e',1.5);S.add(hemi);
const lam=(c,o={})=>new T.MeshLambertMaterial({color:c,...o});

// ---------- sky
const skyU={top:{value:new T.Color()},mid:{value:new T.Color()},low:{value:new T.Color()},sd:{value:V(0,1,0)},sc:{value:new T.Color()}};
const sky=new T.Mesh(new T.SphereGeometry(400,32,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:skyU,
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;uniform vec3 top,mid,low,sd,sc;void main(){vec3 n=normalize(d);vec3 c=n.y>0.?mix(mid,top,pow(n.y,.55)):mix(mid,low,pow(-n.y,.5));
 float s=max(dot(n,normalize(sd)),0.);c+=sc*(pow(s,8.)*.25+pow(s,90.)*.5+smoothstep(.9984,.9988,s)*1.6);gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`}));S.add(sky);

// ---------- voxel mesher with corner ambient occlusion
function mesh(vox,ox=0,oy=0,oz=0,s=1){const pos=[],nor=[],col=[],idx=[],has=(x,y,z)=>vox.has(x+','+y+','+z),c=new T.Color();
 const F=[[0,1],[0,-1],[1,1],[1,-1],[2,1],[2,-1]];
 for(const[k,hex]of vox){const v=k.split(',').map(Number),j=rnd(v[0]*3.1+v[1]*7.7+v[2]*13.3);
  for(const[a,d]of F){const n=[0,0,0];n[a]=d;if(has(v[0]+n[0],v[1]+n[1],v[2]+n[2]))continue;
   const b=(a+1)%3,e=(a+2)%3,base=pos.length/3,ao=[];
   for(const[u,w]of[[0,0],[1,0],[1,1],[0,1]]){const p=[...v];p[a]+=d>0?1:0;p[b]+=u;p[e]+=w;pos.push(p[0]*s+ox,p[1]*s+oy,p[2]*s+oz);nor.push(...n);
    const o=[v[0]+n[0],v[1]+n[1],v[2]+n[2]],A=[...o],B=[...o],C=[...o];A[b]+=u?1:-1;B[e]+=w?1:-1;C[b]+=u?1:-1;C[e]+=w?1:-1;
    const s1=has(...A),s2=has(...B),l=s1&&s2?0:3-s1-s2-has(...C);ao.push(l);
    c.set(hex).multiplyScalar((.9+.17*j)*[.5,.68,.85,1][l]);col.push(c.r,c.g,c.b)}
   const f=ao[0]+ao[2]>=ao[1]+ao[3]?[0,1,2,0,2,3]:[1,2,3,1,3,0];if(d<0)f.reverse();idx.push(...f.map(i=>base+i))}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);
 const m=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true}));m.castShadow=m.receiveShadow=true;return m}
const GR=['#56c4a4','#4db89c','#66cdaa'],DIRT='#8d6a8a',STONE='#6d6992',STONE2='#5b577f';
const groundY=x=>x<-15?1:0;
function island(cx,cz,rx,rz,seed,main){const v=new Map(),put=(x,y,z,c)=>v.set(x+','+y+','+z,c),top={};
 for(let x=floor(cx-rx-3);x<=cx+rx+3;x++)for(let z=floor(cz-rz-3);z<=cz+rz+3;z++){
  const d=hypot((x+.5-cx)/rx,(z+.5-cz)/rz)+(n2(x*.22+seed,z*.22)-.5)*.34,path=main&&abs(z+.5)<4.2&&x>=-25&&x<12;
  if(d>1&&!path)continue;const dd=min(d,.97);
  let h=main?groundY(x)+floor(3.6*sm(-5.5,-11,z)*n2(x*.2+3,z*.25)+.15)+(x>9?floor(sm(8,14,x)*3*n2(x*.3,z*.2+9)):0):floor(n2(x*.2+seed,z*.2)*3);
  if(path&&x<9)h=groundY(x);
  const bot=-floor(2+(1-dd**2.2)*(main?10:7)+n2(x*.4,z*.4+seed)*3);top[x+','+z]=h;
  for(let y=bot;y<h;y++)put(x,y,z,y===h-1?GR[floor(rnd(x*7+z*31)*3)]:y>h-4?DIRT:(rnd(x+y*9+z*5)>.5?STONE:STONE2))}
 return{v,put,top}}
const LEAF=[['#ff8f78','#ff7d6b','#ffa287'],['#ffc566','#ffb84f','#ffd27f'],['#f59ac0','#ee86b2','#ffb0cf']];
function tree(I,x,z,h,k){const y=I.top[x+','+z];if(y===undefined)return;for(let i=0;i<h;i++)I.put(x,y+i,z,'#efe0c8');
 for(let a=-3;a<=3;a++)for(let b=-2;b<=2;b++)for(let c=-3;c<=3;c++)if(a*a+b*b*2.1+c*c<7.6+rnd(a*5+b*11+c*17+x)*2.2)I.put(x+a,y+h+b,z+c,LEAF[k][floor(rnd(a+b*3+c*7+x)*3)])}
const M=island(-6,0,19,13,1,true);
[[-19,-8,5,0],[-13,-10,6,2],[-7,-8,5,1],[-1,-10,7,0],[5,-9,5,2],[9,6,5,1],[-20,8,4,2]].forEach(a=>tree(M,...a));S.add(mesh(M.v));
[[-46,-40,11,9,5,-6],[30,-48,13,10,11,3],[-8,-75,16,12,21,9],[52,-10,9,9,31,-4],[-60,20,9,8,41,2],[20,50,8,8,51,-7]].forEach(([x,z,a,b,s,y],i)=>{const I=island(0,0,a,b,s);tree(I,1,0,5,i%3);tree(I,-5,2,4,(i+1)%3);S.add(mesh(I.v,x,y,z))});

// grass tufts and small blooms
const dummy=new T.Object3D(),tuft=new T.InstancedMesh(new T.BoxGeometry(.1,.42,.1).translate(0,.2,0),lam('#7ddcb8'),420);let ti=0;
for(let i=0;i<1500&&ti<420;i++){const x=-25+rnd(i)*34,z=-6+rnd(i+3000)*17,h=M.top[floor(x)+','+floor(z)];if(h===undefined||(abs(z)<1.6)||hypot(x-3,z)<4)continue;
 dummy.position.set(x,h,z);dummy.rotation.set(0,i,.25*(rnd(i+9)-.5));dummy.scale.setScalar(.6+rnd(i+5)*.8);dummy.updateMatrix();tuft.setMatrixAt(ti++,dummy.matrix)}
tuft.count=ti;tuft.receiveShadow=true;S.add(tuft);
const clouds=new T.Group(),cm=new T.MeshLambertMaterial({color:'#fff',emissive:'#b9cfe0',emissiveIntensity:.35});
for(let i=0;i<46;i++){const g=new T.Group(),low=i<30;for(let j=0;j<5;j++){const w=5+rnd(i*9+j)*9,b=new T.Mesh(new RoundedBoxGeometry(w,2+rnd(i+j*7)*2.6,4+rnd(i*3+j)*6,3,.9),cm);b.position.set((j-2)*4.5,rnd(i*5+j)*2,rnd(i+j)*5);g.add(b)}
 const a=rnd(i+77)*PI*2,r=low?32+rnd(i+7)*95:80+rnd(i+7)*70;g.position.set(cos(a)*r,low?-22-rnd(i)*9:24+rnd(i)*28,sin(a)*r);g.userData.x=g.position.x;clouds.add(g)}S.add(clouds);

// ---------- helpers for rigs
const box=(w,h,d,m,r=.06)=>{const o=new T.Mesh(new RoundedBoxGeometry(w,h,d,3,min(r,w/2.1,h/2.1,d/2.1)),m);o.castShadow=o.receiveShadow=true;return o};
const grp=(p,x,y,z)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
// ---------- Blank: an unpainted toy figure
const white=lam('#f4f2ee'),shade=lam('#dcd9d6'),eyeM=new T.MeshBasicMaterial({color:'#23202b'});
const B=(()=>{const root=new T.Group();S.add(root);const hips=grp(root,0,.92,0);const torso=grp(hips,0,0,0);
 const b=box(.66,.84,.44,white,.12);b.position.y=.42;torso.add(b);
 const head=grp(torso,0,.86,0),hd=box(1.02,.86,.9,white,.17);hd.position.y=.45;head.add(hd);
 const eyes=[-1,1].map(s=>{const e=new T.Mesh(new RoundedBoxGeometry(.13,.27,.05,3,.024),eyeM);e.position.set(s*.23,.44,.45);head.add(e);return e});
 const arm=s=>{const a=grp(torso,s*.46,.72,0),u=box(.25,.46,.27,white,.09);u.position.y=-.18;a.add(u);const f=grp(a,0,-.38,0),l=box(.24,.4,.26,white,.08);l.position.y=-.16;f.add(l);const h=box(.3,.26,.32,shade,.1);h.position.y=-.42;f.add(h);return{a,f,h}};
 const leg=s=>{const a=grp(hips,s*.18,0,0),u=box(.29,.52,.31,white,.09);u.position.y=-.21;a.add(u);const f=grp(a,0,-.44,0),l=box(.27,.44,.3,white,.08);l.position.y=-.17;f.add(l);const h=box(.32,.17,.46,shade,.07);h.position.set(0,-.4,.07);f.add(h);return{a,f}};
 return{root,hips,torso,head,eyes,aL:arm(1),aR:arm(-1),lL:leg(1),lR:leg(-1)}})();
// ---------- Grumble: the boulder that isn't one
const rock=lam('#6d6992'),rock2=lam('#57537a'),moss=lam('#56c4a4'),eyeG=new T.MeshBasicMaterial({color:'#ffb23e'});
const G=(()=>{const root=new T.Group();S.add(root);const body=grp(root,0,1.6,0);const add=(w,h,d,x,y,z,m,p=body)=>{const o=box(w,h,d,m,.16);o.position.set(x,y,z);p.add(o);return o};
 add(4.2,3.3,2.6,0,0,0,rock);add(3.4,.9,2.9,-.2,-.9,0,rock2);add(1.3,1.5,2.95,1.35,.7,0,rock2);add(1.2,1.0,2.9,-1.4,.9,0,rock2);
 add(4.4,.36,2.5,0,1.72,-.15,moss);add(1.5,.5,1.1,1.2,2.0,-.4,moss);add(.9,.6,.22,-1.5,1.45,1.35,moss);
 const socket=add(1.0,1.2,.2,0,-.1,1.3,lam('#2b2740'));
 const tr=grp(body,-1.2,1.8,-.4);add(.24,1.1,.24,0,.5,0,lam('#efe0c8'),tr);[[0,1.4,0,1.2],[.4,1.1,.2,.7],[-.4,1.2,-.2,.8]].forEach(a=>add(a[3],a[3]*.8,a[3],a[0],a[1],a[2],lam('#ff8f78'),tr));
 const head=grp(body,.35,1.7,.55);add(1.9,1.25,1.5,0,.5,0,rock,head);add(2.1,.34,1.7,0,1.12,-.05,moss,head);add(1.5,.3,.3,0,.12,.72,rock2,head);
 const eyes=[-1,1].map(s=>{const e=new T.Mesh(new RoundedBoxGeometry(.32,.32,.08,3,.03),eyeG);e.position.set(s*.45,.58,.75);head.add(e);return e});
 const seg=(w,m)=>{const o=box(w,1,w,m,.14);body.add(o);return o};
 const arms=[1,-1].map(s=>({s,u:seg(1.0,rock2),f:seg(1.2,rock),h:add(1.35,1.1,1.35,0,0,0,rock2)}));
 const legs=[1,-1].map(s=>{const g=grp(root,s*1.15,0,0);const l=add(1.35,2.3,1.5,0,1.1,0,rock2,g);add(1.6,.6,1.9,0,.3,.15,rock,g);return g});
 return{root,body,head,eyes,arms,legs,socket}})();
const seat=(o,a,b,pad)=>{const d=b.clone().sub(a),L=d.length();o.position.copy(a).addScaledVector(d,.5);o.scale.y=L+pad;o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize())};
function gArm(A,tgt){const sh=V(A.s*2.35,.75,.2),l1=1.9,l2=1.9,d=tgt.clone().sub(sh),D=cl(d.length(),.6,l1+l2-.02);d.normalize();
 const a=Math.acos(cl((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1)),out=V(A.s*.7,.5,-.6);out.addScaledVector(d,-out.dot(d)).normalize();
 const el=sh.clone().addScaledVector(d,cos(a)*l1).addScaledVector(out,sin(a)*l1),hn=sh.clone().addScaledVector(d,D);
 seat(A.u,sh,el,.5);seat(A.f,el,hn,.3);A.h.position.copy(hn);A.h.quaternion.copy(A.f.quaternion)}

// ---------- crystal, glow, particles, flowers
const cry=new T.Group();S.add(cry);const cMat=new T.MeshLambertMaterial({color:'#59f0ff',emissive:'#1fb7e6',emissiveIntensity:1.1,flatShading:true});
[[0,0,0,.36,.62,0],[.22,-.12,.06,.2,.36,-.4],[-.22,-.14,.04,.19,.34,.45]].forEach(a=>{const o=new T.Mesh(new T.CylinderGeometry(.02,a[3],a[4],5).translate(0,a[4]/2,0),cMat),p=new T.Mesh(new T.CylinderGeometry(a[3],.05,a[4]*.6,5).translate(0,-a[4]*.3,0),cMat);const g=new T.Group();g.add(o,p);g.position.set(a[0],a[1],a[2]);g.rotation.z=a[5];o.castShadow=true;cry.add(g)});
const cL=new T.PointLight('#5fe9ff',8,9,1.6);cry.add(cL);cL.position.z=.5;
const gc=document.createElement('canvas');gc.width=gc.height=128;{const g=gc.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,.9)');r.addColorStop(.25,'rgba(255,255,255,.32)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128)}
const gt=new T.CanvasTexture(gc),glow=c=>new T.Sprite(new T.SpriteMaterial({map:gt,color:c,blending:T.AdditiveBlending,depthWrite:false,fog:false}));
const cG=glow('#48d8ff');cry.add(cG);const wave=glow('#8ff4ff');S.add(wave);
const EV=[]; // burst: time,pos,count,colour,speed,size,life
const burst=(t,x,y,z,n,c,v,s,l=1.1)=>EV.push({t,x,y,z,n,c,v,s,l});
const HITS=[10.15,10.65,11.15,11.65];HITS.forEach((t,i)=>burst(t,1.45,1.5,0,12+i*8,'#8783ad',3+i*.6,.13));burst(11.65,1.3,1.5,0,16,'#7ff2ff',4,.09);
for(let i=0;i<9;i++)burst(13.9+i*.2,1.6+rnd(i)*3,.1,(rnd(i+4)-.5)*5,10,i%2?'#8d6a8a':'#56c4a4',3.6,.2,1.3);
const parts=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshLambertMaterial(),900);parts.castShadow=true;parts.frustumCulled=false;S.add(parts);
const flG=new T.InstancedMesh(new T.BoxGeometry(.07,.42,.07).translate(0,.21,0),lam('#5ad0a0'),150),flP=new T.InstancedMesh(new RoundedBoxGeometry(.3,.13,.3,2,.05).translate(0,.45,0),new T.MeshLambertMaterial({emissiveIntensity:.2}),150),flC=new T.InstancedMesh(new T.BoxGeometry(.11,.1,.11).translate(0,.54,0),lam('#fff3b8'),150);
const FL=[];for(let i=0;FL.length<150&&i<900;i++){const a=rnd(i+40)*PI*2,r=1.2+rnd(i+70)*7,x=-21+cos(a)*r,z=sin(a)*r,h=M.top[floor(x)+','+floor(z)];if(h===undefined||hypot(x+18.8,z)<2.5&&abs(z)<2.4||hypot(x+22.6,z)<.7)continue;FL.push([x,h,z,r,i])}
FL.forEach((f,i)=>flP.setColorAt(i,new T.Color(['#ff8f9c','#ffd166','#c79bff','#ffffff','#7fd9ff'][i%5])));[flG,flP,flC].forEach(o=>{o.frustumCulled=false;o.castShadow=true;S.add(o)});

// ---------- action
const GS=[];for(let i=0;i<14;i++)GS.push(18.15+i*.42);               // golem footfalls
const gX=t=>K(t,[[18,3]])+(t<18?0:-(21.6)*(()=>{const u=cl((t-18)/5.9);return u<.12?u*u/.24*1.09:min(1,(u-.06)*1.09)})());
const golemX=t=>max(-18.6,gX(t)),gGround=x=>sm(-13.6,-15.6,x);
GS.forEach((t,i)=>{if(golemX(t)>-18.5){const x=golemX(t)-1;burst(t,x,groundY(x)+.05,i%2?1.2:-1.2,12,i%2?'#8d6a8a':'#56c4a4',3,.17,.9)}});
burst(22.05,-23.9,1.05,0,14,'#8d6a8a',2.4,.12,1.6);
const bX=t=>t<6.8?-9:t<17.75?K(t,[[6.8,-9],[7.1,-8.7]])+cl((t-7)/2.6)*9.05-.0:t<22.1?lerp(.35,-24.15,(()=>{const u=cl((t-17.75)/4.3);return u<.1?u*u*5:u>.92?1-(1-u)**2*5.9:lerp(.05,.962,(u-.1)/.82)})()):K(t,[[24.2,-24.15],[25,-22.7]]);
const JT=20.15; // hop up the step
function blank(t){const x=t>=31?-24.3:bX(t);let y=groundY(x),yaw=K(t,[[3,-.4],[5.4,-.4],[6.4,PI/2],[12.55,PI/2],[13.1,PI*1.5]]);
 if(t>17.3)yaw=PI*1.5;if(t>22.9)yaw=K(t,[[22.9,PI*1.5],[23.5,PI*2.5]]);if(t>=31)yaw=-PI/2;
 if(t>17.75&&t<22){const u=(t-JT+.3)/.6;y=x<-15?1:0;const h=u>0&&u<1?4*u*(1-u)*.95:0;y=u>0&&u<1?lerp(0,1,u)+h*.7:u>=1?1:0}
 // locomotion cycle
 const walk=t>6.9&&t<9.65?sm(6.9,7.2,t)*(1-sm(9.4,9.65,t)):0,run=t>17.7&&t<22.15?sm(17.7,17.95,t)*(1-sm(21.8,22.1,t)):0,ph=walk?(t-6.9)*8.4:(t-17.7)*15,m=walk*.65+run*1.05,sw=sin(ph);
 let P={hy:.92,pit:0,tor:0,roll:0,hY:0,hP:0,hR:0,aL:[0,.08,-.15],aR:[0,-.08,-.15],lL:[0,0],lR:[0,0],eo:1,es:1,sq:1};
 const br=sin(t*2.6)*.018;P.sq=1+br;
 if(t<6.2){const k=K(t,[[3.9,[.24,-1.52,0,0,0,-.05]],[4.5,[.24,-.1,-1.5,.1,-.7,.2]],[4.85,[.24,.05,-1.5,.1,-.5,.1]],[5.15,[.5,.35,-1.5,1.75,-.9,.3]],[5.5,[.94,0,0,0,.1,0]]]);
  P.hy=k[0];P.pit=k[1];P.lL=[k[2],k[3]];P.lR=[k[2]*.97,k[3]];P.aL[0]=P.aR[0]=k[4];P.hP=k[5];if(t<4.2){P.aL[1]=.55;P.aR[1]=-.5}
  P.eo=t<4.05?.12:t<4.3?K(t,[[4.05,.12],[4.3,.7]]):1}
 if(t>=5&&t<7)P.hY=K(t,[[5.4,0],[5.65,.65],[5.95,.65],[6.2,-.4],[6.5,0]]);
 if(t>6.1&&t<7)P.es=1+.3*sm(6.3,6.45,t)*(1-sm(6.8,7,t));
 if(m){P.lL=[-sw*.85*m,max(0,cos(ph))*1.25*m];P.lR=[sw*.85*m,max(0,-cos(ph))*1.25*m];P.aL=[sw*.9*m,.1,-.35-run*.9];P.aR=[-sw*.9*m,-.1,-.35-run*.9];P.hy=.92-.05*m+abs(cos(ph))*.1*m;P.pit=.08*walk+.24*run;P.tor=0;P.hP=-.12*run;P.hR=sin(ph)*.05*m}
 if(t>=9.65&&t<12.3){P.pit=.08;P.lL=[-.35,.3];P.lR=[.3,.15];P.hy=.88;P.hP=.12;P.aL=[-.9,.1,-1.3];P.aR=[-.8,-.1,-1.4];P.hy+=0;
  HITS.forEach((h,i)=>{const w=K(t,[[h-.3,0],[h-.1,-1],[h,1.2],[h+.18,0]]),A=i%2?P.aL:P.aR;if(w<0){A[0]+=-w*1.1;A[2]+=w*.5}else{A[0]-=w*.62;A[2]+=w*1.05;P.pit+=w*.1}P.tor+=(i%2?-1:1)*w*.32})}
 // hold the crystal
 const hold=t>12.05&&t<26.1;if(t>12&&t<17.6){const u=K(t,[[12,0],[12.3,1]]),up=K(t,[[13.05,0],[13.4,1],[14.0,1],[14.35,0]]);P.aL=[lerp(-.9,-1.0-up*1.25,u),-.32,lerp(-1.3,-.65+up*.3,u)];P.aR=[P.aL[0],.32,P.aL[2]];P.hP=.28-up*.75;P.es=1+up*.22;P.hy=.92+up*.05;
  if(t>14.2){const sh=t>14.6?sin(t*70)*.02:0;P.hP=K(t,[[14.2,.2],[14.7,0]]);P.hR=sh;P.es=K(t,[[14.6,1],[14.9,1.25]])}
  if(t>16.2){P.hY=K(t,[[16.35,0],[16.8,1.15],[17.15,1.15],[17.3,0]]);P.hP=K(t,[[16.35,0],[16.8,-.35],[17.15,-.35],[17.3,0]]);P.es=K(t,[[17.25,1.25],[17.35,1.55]]);P.eo=t>16.25&&t<16.35?.1:1;P.sq=K(t,[[17.2,1],[17.35,1.09],[17.5,.9],[17.7,1]])}}
 if(run){P.aL=[-1.15+sw*.12,-.32,-.7];P.aR=[-1.15-sw*.12,.32,-.7];P.es=1.3}
 if(t>=JT-.3&&t<JT+.3){P.lL=[-1.1,1.2];P.lR=[.5,.9]}
 if(t>=22.05&&t<23.1){const d=1-sm(22.7,23,t),w=sin(t*26);P.pit=.38*d*(1+.3*w);P.aL=[-1.1,.9*d,-.6];P.aR=[-1.1,.32,-.7];P.aL[0]+=w*.6*d;P.lL=[-.35*d,.1];P.lR=[.25*d,.2];P.hy=.9;P.es=1.4}
 if(t>=23.1&&t<27.4){const sh=sin(t*62)*.018*(1-sm(25.6,26.2,t)),off=sm(24.2,25,t)*(1-sm(26.3,26.8,t));P.aL=[-1.05-off*.45,-.3*(off>0?1:1),-.65+off*.5];P.aR=[P.aL[0],-P.aL[1],P.aL[2]];P.hR=sh;P.pit=-.12*(1-off)+.06*off;P.es=1.35;P.hP=K(t,[[23.4,-.25],[24.3,-.42],[25,.15],[25.7,.12],[26.2,-.45]]);P.eo=t>24.9&&t<25.75?.14:1;if(t>26.5){const k=1-sm(26.5,27.1,t);P.aL=[P.aL[0]*k,-.3*k+.08,P.aL[2]*k-.15];P.aR=[P.aL[0],-P.aL[1],P.aL[2]]}
  if(t>24.2&&t<25){const s=sin((t-24.2)*16);P.lL=[-s*.35,.15];P.lR=[s*.35,.15]}}
 if(t>=27.4&&t<31){P.hP=-.42;P.hY=K(t,[[27.6,0],[27.9,.5],[28.3,-.5],[28.7,0]]);P.es=1.2;const pat=max(...PATS.map(p=>pulse(t,p,6)*(t>=p?1:0)),0);P.sq=(1+br)*(1-.2*pat);if(t>29){P.eo=.28;P.hP=.05;P.hR=sin((t-29)*6)*.06}}
 if(t>=31){P.hy=.22;P.lL=[-1.45+sin(t*2.4)*.1,1.25+sin(t*2.4)*.3];P.lR=[-1.45-sin(t*2.4)*.1,1.25-sin(t*2.4)*.3];P.aL=[.45,.35,0];P.aR=[.45,-.35,0];P.pit=-.1;P.hY=K(t,[[31.8,0],[32.3,.75],[33,.75],[33.4,0]]);P.hP=K(t,[[31.8,-.08],[32.3,-.35],[33,-.35],[33.4,-.08]])}
 if([5.6,8.2,14.45,27.7,32.6].some(b=>t>b&&t<b+.11))P.eo=.1;
 const z=t>=31?1.9:0;B.root.position.set(x,y,z);B.root.rotation.y=yaw;B.root.scale.set(1/Math.sqrt(P.sq),P.sq,1/Math.sqrt(P.sq));
 B.hips.position.y=P.hy;B.hips.rotation.x=P.pit;B.torso.rotation.y=P.tor;B.head.rotation.set(P.hP,P.hY,P.hR,'YXZ');
 for(const[k,s]of[['aL',1],['aR',-1]]){B[k].a.rotation.set(P[k][0],0,P[k][1]);B[k].f.rotation.x=P[k][2]}
 for(const k of['lL','lR']){B[k].a.rotation.x=P[k][0];B[k].f.rotation.x=P[k][1]}
 B.eyes.forEach(e=>e.scale.set(P.es,P.es*P.eo,1));B.root.updateMatrixWorld(true)}
const PATS=[29.2,29.75,30.3],FILL=26.75;
const w1=V(),w2=V();
function golem(t){let x=golemX(t),rise=K(t,[[13.8,0],[14.4,.12],[15.3,1.06],[15.7,1]]);if(t>=31){x=-22.6}
 const go=t>18&&x>-18.55,ph=(t-18.15)/.42*PI,st=go?1:0,near=sm(23.6,25.2,t)*(t<31?1:0);
 const wob=t>13.6&&t<15.6?sin(t*55)*.03:0,step=st*abs(sin(ph))*.28;
 G.root.position.set(x+wob,gGround(x),t>=31?-1.9:wob);G.root.rotation.y=-PI/2;
 const sit=t>=31?1:0,by=sit?1.75:lerp(1.6,3.55,rise)+step+sin(t*1.7)*.05*rise;
 G.body.position.set(0,by,near*.35);G.body.rotation.set(st*.13+near*.33-(sit?.06:0),st*sin(ph)*.09,st*sin(ph)*.07);
 G.head.position.y=lerp(.55,1.72,sm(.35,1,rise));G.head.rotation.set(near*.28+K(t,[[15.2,.25],[15.8,0]])*(t<18?1:0),sit?K(t,[[31.5,0],[32,-.55],[33.2,-.55]]):0,t>29&&t<31?sin((t-29)*5.7)*.08:0);G.head.visible=rise>.02;
 G.legs.forEach((l,i)=>{const s=i?1:-1;l.visible=rise>.1;l.scale.y=sit?.45:cl(rise,.05,1);l.position.y=sit?0:st*max(0,s*sin(ph))*.55;l.position.z=sit?1.5:st*s*cos(ph)*.8;l.rotation.x=0});
 // hands, in body space
 const rest=s=>V(s*2.5,lerp(-.5,-2.5,rise),lerp(.5,.5,rise)),A=G.arms;G.root.updateMatrixWorld(true);
 const L=rest(1),R=rest(-1);if(rise<1&&t<16)L.y=R.y=max(-by+.5,lerp(-.6,-2.5,rise));
 if(st){L.z+=cos(ph)*1.5;R.z-=cos(ph)*1.5;L.y+=.5;R.y+=.5}
 const reach=K(t,[[28.5,0],[29.05,1],[30.55,1],[30.95,0]]);
 if(reach>0){B.head.getWorldPosition(w1);w1.y=groundY(-22)+2.72+.42;let up=.9;PATS.forEach(p=>{up=min(up,abs(t-p)<.27?abs(t-p)*3.2-.12*pulse(t,p,9):.9)});w1.y+=up;G.body.worldToLocal(w1);R.lerp(w1,reach)}
 if(sit){L.set(2.6,-1.4,.9);R.set(-2.6,-1.4,.9)}
 gArm(A[0],L);gArm(A[1],R);
 const on=K(t,[[15.25,0],[15.4,1]]),bl=[23.95,28.15,32.9].some(b=>t>b&&t<b+.13)?.12:1,hap=sm(27.1,27.4,t);
 eyeG.color.set('#2b2740').lerp(new T.Color(hap>.5?'#7ff2ff':'#ffb23e'),on);G.eyes.forEach((e,i)=>{e.scale.set(1+hap*.25,(1-hap*.55)*bl,1);e.rotation.z=(1-hap)*(i?-.22:.22)*(t>18&&t<24?1:.3)});
 G.root.updateMatrixWorld(true)}
function crystal(t){const sock=V(0,-.1,1.42);G.body.localToWorld(sock);B.aL.h.getWorldPosition(w1);B.aR.h.getWorldPosition(w2);const hand=w1.clone().add(w2).multiplyScalar(.5);hand.y+=.24;
 let p=sock,s=1.15,r=0;const f=V(sin(B.root.rotation.y),0,cos(B.root.rotation.y));hand.addScaledVector(f,.08);
 if(t>=11.65&&t<12.3){const u=(t-11.65)/.65;p=sock.lerp(hand,sm(0,1,u));p.y+=sin(u*PI)*1.3;r=u*PI*2;s=lerp(1.15,.8,u)}
 else if(t>=12.3&&t<25.8){p=hand;s=.8;r=t*.8}
 else if(t>=25.8&&t<FILL){const u=(t-25.8)/(FILL-25.8);p=hand.lerp(sock,u**2.2);p.y+=sin(u*PI)*.9;r=u*u*PI*4;s=lerp(.8,1.15,u)}
 cry.position.copy(p);cry.scale.setScalar(s*(1+.35*pulse(t,FILL,5)));cry.rotation.set(0,t<11.65||t>=FILL?-PI/2:r,0);
 const e=1+.15*sin(t*5)+3*pulse(t,FILL,2.5)+pulse(t,11.65,4),n=sm(31,31.3,t);cMat.emissiveIntensity=.9*e;cL.intensity=(7+n*7)*e;cG.scale.setScalar(2.1*(1+.25*(e-1)));cG.material.opacity=min(1,.42*e);
 const w=t-FILL;wave.visible=w>0&&w<1;if(wave.visible){wave.position.copy(p);wave.scale.setScalar(2+w*30);wave.material.opacity=(1-w)**2*.75}}
function fx(t){let i=0;const c=new T.Color();EV.forEach((e,k)=>{const u=t-e.t;if(u<0||u>e.l)return;for(let j=0;j<e.n&&i<900;j++){const a=rnd(k*50+j)*PI*2,s=e.v*(.35+rnd(k*31+j*3)*.8),vy=e.v*(.5+rnd(k*7+j*5)*.9),x=e.x+cos(a)*s*u*.7+(e.t<12?-u*1.4:0),z=e.z+sin(a)*s*u*.7,g=x<-25?-99:groundY(x);
   dummy.position.set(x,max(g+e.s*.4,e.y+vy*u-7*u*u),z);dummy.rotation.set(u*6+j,u*5+j*2,0);dummy.scale.setScalar(e.s*(.6+rnd(j+k)*.8)*(1-sm(e.l*.6,e.l,u)));dummy.updateMatrix();parts.setMatrixAt(i,dummy.matrix);parts.setColorAt(i++,c.set(e.c))}});
 parts.count=i;parts.instanceMatrix.needsUpdate=true;if(parts.instanceColor)parts.instanceColor.needsUpdate=true;
 const grow=t>FILL;[flG,flP,flC].forEach(o=>o.visible=grow);if(grow){FL.forEach(([x,y,z,r,n],j)=>{const u=(t-FILL-.25-r*.11-rnd(n)*.15)/.45,s=u<=0?.001:u>=1?1:1+2.2*(u-1)**3+1.2*(u-1)**2;dummy.position.set(x,y,z);dummy.rotation.set(sin(t*2+n)*.07,n,cos(t*1.7+n)*.07);dummy.scale.setScalar(max(.001,s)*(.8+rnd(n+2)*.55));dummy.updateMatrix();for(const o of[flG,flP,flC])o.setMatrixAt(j,dummy.matrix)});[flG,flP,flC].forEach(o=>o.instanceMatrix.needsUpdate=true)}}

// ---------- cameras: [start, fn(t,u) -> [pos,look,fov]]
const SH=[[0,3.6,(t,u)=>[V(lerp(16,-1,sm(-.3,1.25,u)),lerp(21,6,sm(-.3,1.2,u)),lerp(40,17,sm(-.3,1.2,u))),V(-7,lerp(-1,.6,u),0),36]],
[3.6,6.6,(t,u)=>[V(lerp(-7.2,-7.0,u),lerp(1.1,1.6,sm(.2,.7,u)),lerp(4.6,5.0,u)),V(-8.9,K(t,[[4.2,.55],[5.5,1.35]]),0),36]],
[6.6,9.6,(t,u)=>[V(bX(t)-3.6+u*.6,2.5,lerp(5.6,5.2,u)),V(bX(t)+1.7,1.4,-.4),44]],
[9.6,13,(t,u)=>[V(lerp(-1.1,-.7,u),lerp(1.9,2.1,u),lerp(4.9,4.3,u)),V(.95,1.5,0),38]],
[13,16.2,(t,u)=>[V(-4.6,lerp(1.15,.9,u),lerp(1.5,1.2,u)),V(1.2,K(t,[[13.6,1.9],[15.5,2.9]]),-.2),52]],
[16.2,17.95,(t,u)=>[V(-1.9-.0+u*.15,2.2,.55),V(.6,2.1,-.12),36]],
[17.95,21.1,(t,u)=>[V(bX(t)*.55+golemX(t)*.45-1.6,3.4,lerp(12.4,11.4,u)),V(bX(t)*.5+golemX(t)*.5,2.5,0),42]],
[21.1,22.05,(t,u)=>[V(bX(t)-4.4,groundY(bX(t))+1.0,1.1),V(bX(t)+2,groundY(bX(t))+2.1,-.1),50]],
[22.05,23.6,(t,u)=>[V(lerp(-29.4,-29,u),lerp(4.4,4.1,u),lerp(4.6,4.2,u)),V(-22,2.6,-.3),46]],
[23.6,26,(t,u)=>[V(-22.0,lerp(2.5,2.7,u),lerp(8.0,7.2,u)),V(-21,3.1,0),46]],
[26,28.6,(t,u)=>[V(lerp(-27.6,-28.6,u),lerp(3.6,4.6,u),lerp(4.4,6,u)),V(-20.8,3.2,0),46]],
[28.6,31,(t,u)=>[V(-24.9+u*.2,2.9,lerp(4.9,4.4,u)),V(-22.0,2.95,-.1),40]],
[31,34.1,(t,u)=>[V(lerp(-14.5,-8,sm(0,1.2,u)),lerp(4.4,7.6,sm(0,1.2,u)),lerp(3.6,6.5,sm(0,1.2,u))),V(-26,lerp(2.6,2.4,u),-.3),42]]];
const SHK=[...HITS.map(t=>[t,.045]),[14,.05],[14.4,.09],[14.9,.09],[15.4,.12],...GS.filter(t=>golemX(t)>-18.5).map(t=>[t,.13]),[FILL,.12]];
const out=document.getElementById('out');out.width=W;out.height=H;const o2=out.getContext('2d');
function render(t){t=cl(t,0,DUR-.001);blank(t);golem(t);
 const s=SH.find(a=>t<a[1])||SH[SH.length-1],[p,l,f]=s[2](t,(t-s[0])/(s[1]-s[0]));
 crystal(t);fx(t);let k=0;SHK.forEach(([a,b])=>k+=pulse(t,a,7)*b);
 cam.fov=W<H?min(80,f*1.45):f;cam.updateProjectionMatrix();cam.position.copy(p);cam.position.x+=sin(t*61)*k;cam.position.y+=cos(t*73)*k;cam.lookAt(l);
 clouds.children.forEach((c,i)=>c.position.x=c.userData.x+t*(.35+rnd(i)*.4));
 const e=t>=31?1:0,cs=e?['#4a5aa8','#ffb48a','#c97b9c','#ffb070','#ff9a5c']:['#3f9fe0','#cfe9f2','#a9cfe4','#fff0d0','#ffe9b0'];
 skyU.top.value.set(cs[0]);skyU.mid.value.set(cs[1]);skyU.low.value.set(cs[2]);sun.color.set(cs[3]);skyU.sc.value.set(cs[4]);S.fog.color.set(cs[1]);
 const sd=e?V(-1,.17,-.12):V(-.42,.95,.62);skyU.sd.value.copy(e?sd:V(-.6,.34,-.8));sun.intensity=e?2.7:3.1;hemi.intensity=e?1.05:1.5;hemi.color.set(e?'#c9b0ee':'#cfeaff');cm.emissive.set(e?'#c56f86':'#b9cfe0');
 const wide=t<3.6||e,c=e?V(-20,1,0):V(t<3.6?-6:B.root.position.x+2,1,0),z=wide?24:12;sun.target.position.copy(c);sun.position.copy(c).addScaledVector(sd.normalize(),50);const sc=sun.shadow.camera;sc.left=-z;sc.right=z;sc.top=z;sc.bottom=-z;sc.near=5;sc.far=110;sc.updateProjectionMatrix();
 sky.position.copy(cam.position);gl.render(S,cam);
 o2.drawImage(gl.domElement,0,0);const v=o2.createRadialGradient(W/2,H/2,H*.45,W/2,H/2,hypot(W,H)*.56);v.addColorStop(0,'rgba(20,10,40,0)');v.addColorStop(1,'rgba(20,10,40,.42)');o2.fillStyle=v;o2.fillRect(0,0,W,H);
 const fd=max(1-t/.6,sm(33.2,33.9,t));if(fd>0){o2.fillStyle=`rgba(12,8,20,${fd})`;o2.fillRect(0,0,W,H)}}
window.render=render;window.DUR=DUR;window.ok=true;
if(!q.has('r')){const t0=performance.now();(function l(){render((performance.now()-t0)/1000%DUR);requestAnimationFrame(l)})()}
