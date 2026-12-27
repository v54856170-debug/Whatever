// "Last Train": an original edit to the user's song clip with their Minimummin9497 model, in the look and with the acting of their own video.
// A railway crossing at dusk. Someone with your face waits on the other side; the train takes you; everyone in it catches the symptom; in the morning you pretend nothing happened.
// 24 pictures a second, twelve to a beat. Few shots and a camera that hardly moves; the life is in the acting: something happens on every beat, the body leads, head and arms follow, and nobody ever stands quite still.
// f counts the song's own 30 frames a second (beat k lands on 9+15k). render(t) is a pure function of time.
import * as T from 'three';import {loadModel} from './actor.js';import {Body,Post3,prepare,U,HERO} from './body3.js';
import {cl,lerp,sm,ss,rnd,key,track as trk,alive,solve,walk,blendPose,spring,wob,REST} from './rig4.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1440),H=+(q.get('h')||1080),K=W/768,DUR=503/30,{min,max,floor,round,abs,exp,sin,cos,PI,hypot,ceil}=Math;
const model=await loadModel('all.glb'),gl=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:true,premultipliedAlpha:true});gl.setSize(W,H,false);gl.setClearColor(0,0);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;
const S=new T.Scene(),cam=new T.PerspectiveCamera(30,W/H,.05,400),post=new Post3(gl,W,H),geo=prepare(model,false),geoM=prepare(model,true);S.background=new T.Color('#000');
const skinA=model.lift(.74,.02,1.06),skinB=model.lift(.66,.04,1.04),C=(c,k=1)=>new T.Color(c).multiplyScalar(k),mix=(a,b,p)=>a.map((v,i)=>lerp(v,b[i],p));
const ME=new Body(geo,false,S),IT=new Body(geoM,true,S),N=Array.from({length:44},()=>new Body(geo,false,S)),all=[ME,IT,...N];
// ---------- the symptom: the blood of the original, but every pixel knows when it appears (hands first, then arms, chest, face)
const SYM=(()=>{const c=document.createElement('canvas');c.width=c.height=384;const g=c.getContext('2d'),PAL={d:[101,10,6],k:[32,4,5],r:[132,13,6],o:[132,13,6],p:[132,13,6],m:[124,31,16]};
 for(const p in HERO)for(const F in HERO[p])HERO[p][F].forEach((r,y)=>[...r].forEach((k,x)=>{if(!PAL[k])return;const o=(p>1?(11-y)/11*.5:p==1?.45+y/12*.2:.62+(7-y)/8*.3)+rnd(x*7+y*13+p*31+'FBXxYy'.indexOf(F)*5)*.08;g.fillStyle=`rgba(${PAL[k]},${1-cl(o)*.85})`;g.fillRect(('FBXxYy'.indexOf(F)*16+x)*4,(p*16+y)*4,4,4)}));
 const t=new T.CanvasTexture(c);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.magFilter=t.minFilter=T.NearestFilter;t.generateMipmaps=false;return t})();
// ---------- light: one ambient cube and any number of small lamps, in px. Figures take the seven that matter most to them, the set takes eight
const L={cube:null,lamps:[]},V6=()=>Array.from({length:6},()=>new T.Vector3()),V8=()=>Array.from({length:8},()=>new T.Vector3()),EU={cube:{value:V6()},lp:{value:V8()},lc:{value:V8()},occ:{value:Array.from({length:40},()=>new T.Vector4(0,-999,0,1))},no:{value:0},amp:{value:.09}};
const key3=new T.DirectionalLight('#fff',0);key3.castShadow=true;key3.shadow.mapSize.set(2048,2048);Object.assign(key3.shadow.camera,{left:-11,right:11,top:11,bottom:-11,near:.1,far:60});key3.shadow.bias=-.0006;key3.shadow.normalBias=.03;key3.shadow.radius=3;S.add(key3,key3.target);
const sun=(c,k,dir,at=[0,0,0])=>{key3.color.set(c);key3.intensity=k;key3.target.position.set(at[0]*U,at[1]*U,at[2]*U);key3.position.set(at[0]*U+dir[0]*25,at[1]*U+dir[1]*25,at[2]*U+dir[2]*25)};
const cube=(top,side,bot,k=1,front=side,back=side)=>{L.cube=[side,top,front,side,bot,back].map(c=>c.map(v=>v*k))},lamp=(x,y,z,c,k=1)=>L.lamps.push([x,y,z,c[0]*k,c[1]*k,c[2]*k]);
const nearest=(x,y,z,n)=>L.lamps.map(l=>[l,(l[3]+l[4]+l[5])/((l[0]-x)**2+(l[1]-y)**2+(l[2]-z)**2+60)]).sort((a,b)=>b[1]-a[1]).slice(0,n).map(a=>a[0]);
const setLights=(u,ls,k=1,k2=1)=>{for(let i=0;i<6;i++)u.cube.value[i].set(...L.cube[i]).multiplyScalar(k2);for(let i=0;i<8;i++){const l=ls[i];if(!l)u.lc.value[i].set(0,0,0);else{u.lp.value[i].set(l[0],l[1],l[2]);u.lc.value[i].set(l[3],l[4],l[5]).multiplyScalar(k)}}};
// put a body on stage. own: lamps that travel with it, in its own space
let OC=0;
function act(b,o,{tex=skinB,sym=0,gain=1.8,k=1,amb=k,own=[],order=0,occ=1,scale=1}={}){const P=solve(o,scale),a=o.at[3]*PI/180,s=sin(a),c=cos(a);b.pose(P).order(order).skin(tex,'none',gain);b.u.dec.value=SYM;b.u.spread.value=sym<=0?2:1.02-sym*.88;
 const me=own.map(l=>[o.at[0]+l[0]*c+l[2]*s,o.at[1]+l[1],o.at[2]-l[0]*s+l[2]*c,l[3],l[4],l[5]]);setLights(b.u,[...me,...nearest(P[1][0],P[1][1]+8,P[1][2],8-me.length)],k,amb);if(occ&&OC<40)EU.occ.value[OC++].set(P[1][0],o.at[1],P[1][2],8*scale*occ);return P}
// ---------- the set: boxes with a pixel grain on them, one size of pixel everywhere
const LAMP=`uniform vec3 cube[6],lp[8],lc[8];uniform vec4 occ[40];uniform int no;uniform float amp;varying vec3 vP,vW,vWN,vN0;varying float vS;float h3(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719))+vS*4.1)*43758.5453);}
vec3 lamps(vec3 N){vec3 s=N*N,E=vec3(0.),avg=vec3(0.);for(int i=0;i<6;i++)avg+=cube[i]/6.;vec3 m=avg*.3;E+=s.x*max(N.x>0.?cube[0]:cube[3],m)+s.y*max(N.y>0.?cube[1]:cube[4],m)+s.z*max(N.z>0.?cube[2]:cube[5],m);
 for(int i=0;i<8;i++){vec3 v=lp[i]-vW;float d2=dot(v,v);E+=lc[i]*max(dot(v,N)*.85+sqrt(d2)*.12,0.)/sqrt(d2)/(d2+9.)*100.;}if(N.y>.7)for(int i=0;i<40;i++){if(i>=no)break;vec4 o=occ[i];if(abs(vW.y-o.y)<3.)E*=1.-.62*exp(-dot(vW.xz-o.xz,vW.xz-o.xz)/(o.w*o.w));}return E;}`;
const grain=m=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,EU);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP,vW,vWN,vN0;varying float vS;').replace('#include <begin_vertex>','#include <begin_vertex>\nmat4 IM=instanceMatrix;vec3 sc=vec3(length(IM[0].xyz),length(IM[1].xyz),length(IM[2].xyz));vP=(position+.5)*sc*16.;vN0=normal;vWN=normalize(mat3(IM)*(normal/sc));vW=(modelMatrix*IM*vec4(position,1.)).xyz*16.;vS=dot(floor(IM[3].xyz*16.+.5),vec3(.37,.71,.53));');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+LAMP).replace('#include <map_fragment>','#include <map_fragment>\nvec3 g_=floor(vP-vN0*.02+.001);diffuseColor.rgb*=1.+amp*(floor(h3(g_)*4.)/1.5-1.)+amp*.6*(h3(floor(g_/vec3(4.,3.,4.))+9.)-.5);').replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directDiffuse+=diffuseColor.rgb*lamps(normalize(vWN));')};return m};
const M4=new T.Matrix4(),QE=new T.Quaternion(),EE=new T.Euler(),VP=new T.Vector3(),VS=new T.Vector3();
class Pool{constructor(n,mat,line,cast=true){const g=new T.BoxGeometry(1,1,1),c=g.attributes.position.count;g.setAttribute('tag',new T.BufferAttribute(new Float32Array(c*2).map((_,i)=>i%2?(line?0:2):0),2));this.n=n;this.m=new T.InstancedMesh(g,mat,n);this.m.frustumCulled=false;this.m.castShadow=this.m.receiveShadow=cast;this.m.layers.enable(1);this.m.setColorAt(0,C('#fff'));this.k=0;S.add(this.m)}
 // centre x,y,z and size a,b,c in px
 put(x,y,z,a,b,c,col,rx=0,ry=0,rz=0){if(this.k>=this.n){this.over=(this.over||0)+1;return}QE.setFromEuler(EE.set(rx,ry,rz,'YXZ'));this.m.setMatrixAt(this.k,M4.compose(VP.set(x*U,y*U,z*U),QE,VS.set(max(a*U,1e-4),max(b*U,1e-4),max(c*U,1e-4))));this.m.setColorAt(this.k++,col)}
 end(){this.m.count=this.k;this.m.visible=this.k>0;this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true;this.k=0}}
const env=new Pool(6000,grain(new T.MeshLambertMaterial()),false),line=new Pool(3000,grain(new T.MeshLambertMaterial()),true),glow=new Pool(2500,new T.MeshBasicMaterial(),false,false),pools=[env,line,glow];
window.over=()=>pools.map(p=>p.over||0);
// ---------- flat scenery far away, drawn once in white and coloured by the scene
const flat=(w,h,draw)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#fff';draw(g,w,h);const t=new T.CanvasTexture(c);t.magFilter=T.NearestFilter;t.minFilter=T.LinearFilter;t.generateMipmaps=false;t.colorSpace=T.SRGBColorSpace;return t};
const card=(t,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w*U,h*U),new T.MeshBasicMaterial({map:t,transparent:true,side:T.DoubleSide,depthWrite:false,fog:false}));m.frustumCulled=false;m.visible=false;S.add(m);return m};
const R=(s=>()=>rnd(s++*1.37))(5);
const tHouse=flat(640,150,(g,w,h)=>{let x=-6;while(x<w){const bw=18+floor(R()*26),bh=18+floor(R()*26),r=R();g.fillRect(x,h-bh,bw,bh);if(r<.55){for(let i=0;i<bw/2+3;i+=2)g.fillRect(x-3+i,h-bh-floor(i*.6)-2,bw+6-2*i,3)}else if(r<.8){g.fillRect(x+3,h-bh-5,9,5);g.fillRect(x+bw-8,h-bh-3,5,3)}else{for(let i=0;i<4;i++)g.fillRect(x+4+i*2,h-bh-4-i*2,bw-8-i*4,3)}if(R()<.6){const a=x+6+floor(R()*8);g.fillRect(a,h-bh-22,1,22);g.fillRect(a-4,h-bh-20,9,1);g.fillRect(a-3,h-bh-17,7,1)}x+=bw+floor(R()*7)-1}});
const tTall=flat(640,190,(g,w,h)=>{let x=0;while(x<w){const bw=22+floor(R()*30),bh=40+floor(R()*95);if(R()<.75){g.fillRect(x,h-bh,bw,bh);if(R()<.5)g.fillRect(x+4,h-bh-7,bw-12,7);if(R()<.4)g.fillRect(x+floor(bw/2),h-bh-20,2,20)}else g.fillRect(x,h-18,bw,18);x+=bw+2+floor(R()*8)}});
const tPole=flat(640,220,(g,w,h)=>{const ps=[];for(let x=40;x<w;x+=150){g.fillRect(x,20,4,h);g.fillRect(x-20,34,44,3);g.fillRect(x-15,50,34,3);g.fillRect(x+6,62,7,12);ps.push(x)}for(let i=-1;i<ps.length;i++)for(const[dx,y]of[[-18,31],[-2,31],[20,31],[-13,47],[15,47]]){const a=i<0?-110:ps[i];for(let k=0;k<=150;k++)g.fillRect(a+k+dx,round(y+18*(1-(k/75-1)**2)),1.5,1.5)}
 for(let i=0;i<70;i++){const x=floor(R()*w),r=6+floor(R()*13);for(let j=0;j<r;j++)g.fillRect(x-j+floor(R()*3),h-r-10+j,2*j+1,4)}g.fillRect(0,h-12,w,12)});
const tHill=flat(640,120,(g,w,h)=>{for(let x=0;x<w;x+=2){const y=34+sin(x*.012)*22+sin(x*.031+1)*11+floor(rnd(x)*3);g.fillRect(x,h-floor(y/2)*2,2,h)}for(let x=70;x<w;x+=210){for(let i=0;i<70;i++){const a=round((1-i/70)*11);g.fillRect(x-a,h-40-i,1,1);g.fillRect(x+a,h-40-i,1,1);if(i%9<1)g.fillRect(x-a,h-40-i,2*a,1)}for(const i of[44,54,64])g.fillRect(x-13,h-40-i,27,1)}});
const tDisc=flat(128,128,(g)=>{for(let y=0;y<128;y+=2)for(let x=0;x<128;x+=2)if(hypot(x-63,y-63)<62){if(y>70&&(y-70)%14>=14-(y-70)/14*1.9-1)continue;g.fillRect(x,y,2,2)}});
const sky=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({uniforms:{a:{value:C('#000')},b:{value:C('#000')},c:{value:C('#000')},m:{value:.5}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.99999,1.);}',fragmentShader:'varying vec2 u;uniform vec3 a,b,c;uniform float m;void main(){float y=floor(u.y*46.)/46.;gl_FragColor=vec4(y<m?mix(c,b,y/m):mix(b,a,(y-m)/(1.-m)),1.);}',depthWrite:false,depthTest:false}));sky.frustumCulled=false;sky.renderOrder=-9;S.add(sky);
const setSky=(top,mid,low,m=.4)=>{sky.visible=true;const u=sky.material.uniforms;u.a.value.set(top);u.b.value.set(mid);u.c.value.set(low);u.m.value=m};
const cards={tall:card(tTall,2600,770),house:card(tHouse,2000,470),pole:card(tPole,1500,515),hill:card(tHill,3000,560),sun:card(tDisc,620,620)};let CO=0;
const place=(n,x,y,z,col,ry=0,s=1,op=1)=>{const m=cards[n];m.visible=true;m.position.set(x*U,y*U,z*U);m.rotation.y=ry;m.scale.setScalar(s);m.material.color.copy(col);m.material.opacity=op;m.renderOrder=-8+CO++*.1};
// ---------- camera: one path per shot. Moves are eased pushes added together, so it glides through them instead of stopping at each; the hand that holds it is slow and small
const PX=[0,0,0,0];
const beat=f=>{const x=((f-7)%15+15)%15-2;return x<1?ss((x+2)/3):exp(-(x-1)/4.5)*(1-ss((x-7)/6))},thump=(f,t,a,k=5)=>f<t-1?0:a*(1-exp(-(f-t+1)/1.2))*exp(-max(0,f-t)/k)*sin((f-t+1)*1.1);
// keys: [frame,[px,py,pz, lx,ly,lz, fov, roll],{d}] = start then, take d frames. The first key's v is a drift that runs through the whole shot. o: {hand, pulse, y: bump, roll: bump}
function shoot(keys,f,o={}){const[f0,v0,k0={}]=keys[0],c=v0.map((a,i)=>a+(k0.v?k0.v[i]||0:0)*(f-f0));for(let i=1;i<keys.length;i++){const[a,b,k={}]=keys[i],p=ss((f-a)/(k.d||16));for(let j=0;j<8;j++)c[j]+=((b[j]||0)-(keys[i-1][1][j]||0))*p}
 const t=f/30,D=hypot(c[0]-c[3],c[1]-c[4],c[2]-c[5])*.0032*(o.hand??1),h=k=>sin(t*1.25+k*1.7)+.45*sin(t*2.7+k*2.9);cam.up.set(0,1,0);cam.fov=c[6]*(1-.014*(o.pulse??1)*beat(f));cam.updateProjectionMatrix();
 cam.position.set((c[0]+h(1)*D)*U,(c[1]+h(2)*D+(o.y||0))*U,(c[2]+h(3)*D)*U);cam.lookAt((c[3]+h(4)*D*.6)*U,(c[4]+h(5)*D*.6+(o.y||0)*.4)*U,c[5]*U);cam.rotateZ(((c[7]||0)+h(6)*.2*(o.hand??1)+(o.roll||0))*PI/180);cam.updateMatrixWorld();return c}
const PV=new T.Vector3(),proj=(x,y,z)=>{PV.set(x*U,y*U,z*U).project(cam);return[(PV.x+1)/2,(PV.y+1)/2]};
// beats
const B=k=>9+15*k,since=(f,a)=>a.reduce((m,x)=>f>=x?f-x:m,1e9),blink=(f,ks)=>max(...ks.map(k=>{const x=f-B(k);return sm(-1.6,1.3,x)*(.42+.58*exp(-max(0,x)/7))*(1-sm(11,16.5,x))}));
// ================= the crossing
const YEL=C('#e8b21e'),BLK=C('#191522'),STEEL=C('#8f8aa6'),ASPH=C('#55506a'),CONC=C('#8a84a0'),GRAV=C('#5a4e66'),WOOD=C('#4a3340'),WHITE=C('#d9d4e6');
const stripes=(p,x,y,z,len,w,ax,n,rz=0,ox=0,oy=0)=>{for(let i=0;i<n;i++){const d=(i+.5)*len/n,c=i%2?BLK:YEL;if(ax==='y')p.put(x,y+d,z,w,len/n,w,c);else{const X=ox+d,c0=cos(rz),s0=sin(rz);p.put(x+X*c0-oy*s0,y+X*s0+oy*c0,z,len/n,w,w,c,0,0,rz)}}};
function signal(x,z,face,a,b){const s=face;env.put(x,2,z,10,4,10,CONC);stripes(line,x,4,z,56,3.2,'y',8);for(const r of[1,-1])for(let i=0;i<5;i++){const d=(i-2)*7;line.put(x+cos(r*.62)*d,56+sin(r*.62)*d,z+s*2.6,7,5,1.2,i%2?BLK:YEL,0,0,r*.62)}
 line.put(x,39,z+s*2,30,3,2,BLK);[[-9,a],[9,b]].forEach(([dx,on])=>{line.put(x+dx,39,z+s*2.8,12,9,3,BLK);line.put(x+dx,39,z+s*2.8,9,12,3,BLK);line.put(x+dx,44.4,z+s*6,9,1.4,6,BLK);const c=C('#ff2a14',.1+on*3.6),h=C('#ffb08a',.05+on*3.4);glow.put(x+dx,39,z+s*4.5,7,5,.8,c);glow.put(x+dx,39,z+s*4.5,5,7,.8,c);glow.put(x+dx,39,z+s*4.9,3,3,.8,h)})}
function gate(x,z,dir,rise){line.put(x,9,z,9,18,9,YEL);line.put(x,14,z,9.4,4,9.4,BLK);const a=rise*1.35;stripes(line,x,17,z,92,1.8,'x',12,dir>0?a:PI-a,3);line.put(x-dir*cos(a)*7,17-sin(a)*7,z,8,4,4,BLK,0,0,dir>0?a:-a)}
function road(o={}){const as=o.as||ASPH;env.put(0,-6,0,3000,12,3000,o.gr||GRAV);env.put(0,-5.6,0,104,12,1600,as);for(const s of[-1,1]){env.put(s*48,-5.15,0,3,12,1600,WHITE);env.put(0,-5.3,s*48,90,12,5,WHITE);env.put(0,-5.4,s*22,104,12,14,CONC);for(let i=0;i<9;i++)env.put(-46.2+i*11.55,-5.3,s*9.5-s*9.5,11.1,12,15,i%2?CONC:C('#7d7793'))}
 for(const s of[-1,1])line.put(0,.55,s*10,2400,1.5,1.8,STEEL);for(let x=-900;x<=900;x+=14)if(abs(x)>54)env.put(x,-.4,0,6,1.6,34,WOOD);for(let i=0;i<150;i++){const x=(rnd(i*3)-.5)*900,z=(rnd(i*3+1)-.5)*70;if(abs(x)>56)env.put(x,.2,z,3,2,3,GRAV,0,rnd(i)*3)}
 for(const s of[-1,1])for(let i=0;i<14;i++){const x=s*(62+i*22);for(const z of[-44,44]){line.put(x,8,z,2.6,16,2.6,o.fence||WOOD);line.put(x+s*11,12,z,22,2,1.4,o.fence||WOOD);line.put(x+s*11,6,z,22,2,1.4,o.fence||WOOD)}}}
const HALF=(f)=>[blink(f,[0,2,4,6,8]),blink(f,[1,3,5,7])];
const VIO={top:[.34,.10,.52],side:[.13,.045,.24],bot:[.08,.02,.16]};
const dusk=(o={})=>{setSky(o.a||'#a81cf0',o.b||'#e833ff',o.c||'#ff7be0',o.m??.42);cube(VIO.top,VIO.side,VIO.bot,o.k??1)};
// ================= the train. x runs along it; doors every 112 px
const SHELL=C('#c9c2dc'),RED2=C('#b3202e'),DARK=C('#231c30'),SEAT=C('#7a2348'),TUBE=C('#fff2dc'),PER=336,DOOR=112;
function train(X,o={}){const hd=o.head??-1e9;const x0=cam.position.x/U,far=o.far||760,c0=ceil((x0-far-X)/PER),c1=floor((x0+far-X)/PER),sh=o.shell||SHELL,lit=o.lit??1;
 for(let c=c0;c<=c1;c++){const cx=X+c*PER,L0=PER-8;if(cx-L0/2<hd||cx+L0/2>(o.nose??1e9))continue;for(const s of[-1,1]){const z=s*22;if(s<0&&o.near)continue;line.put(cx,17,z,L0,8,2,sh);line.put(cx,22.6,z,L0,3.2,2.2,RED2);line.put(cx,54,z,L0,9,2,sh);line.put(cx,50.2,z,L0,1.4,2.4,DARK);
   for(let d=-1;d<=1;d++){const dx=cx+d*DOOR;for(const e of[-13.5,13.5])line.put(dx+e,36,z,3,28,2.6,sh);if(s>0&&o.door!=null){const op=(c===0&&d===0?o.door:0)*12.4;for(const e of[-1,1]){const px=dx+e*(6.1+op);line.put(px,28.4,z-.6,11.8,12.8,1,sh);line.put(px,48.6,z-.6,11.8,2.8,1,sh);for(const g of[-1,1])line.put(px+g*4.9,41,z-.6,2,12.6,1,sh)}}else line.put(dx,36,z+s*.2,.8,28,1.4,DARK);for(const e of[-1,1]){line.put(dx+e*18.5,37,z,8,26,2,sh);line.put(dx+e*35.6,37,z,3.4,26,2,sh);line.put(dx+e*52.5,37,z,7,26,2,sh);line.put(dx+e*39,26,z,42,3.6,2,sh)}}}
  env.put(cx,12.4,0,L0,2.4,44,C('#6a6480'));env.put(cx,59.5,0,L0,3,45,C('#a49cba'));env.put(cx,62,0,L0,3,36,C('#8a83a2'));env.put(cx,8.5,0,L0-20,6,30,DARK);for(const e of[-120,-88,88,120])for(const s of[-1,1]){line.put(cx+e,5,s*11,11,9,3,DARK)}
  for(const s of[-1,1])glow.put(cx,57.6,s*8,L0-14,.8,4,C('#fff0d6',1.7*lit));for(let i=-1;i<=1;i+=2)env.put(cx+i*164,36,0,3,44,42,C('#544c68'));}}
// ================= the acting. Keys are the frames where a pose lands. 'flow' winds up, arrives, swings past and settles; 'drift' does the same slowly
const EARS={R:[-5.9,19.4,2.8,-20],L:[5.9,19.4,2.8,20],r:[-2,1.2,1.4],l:[2,1.2,1.4]},DOWN={R:REST.R,L:REST.L,r:[0,0,0],l:[0,0,0]};
const HANDS={R:[-3.8,5.8,9.6,60],L:[3.8,5.8,9.6,-60],r:[.4,.2,1.2],l:[-.4,.2,1.2]},CURL={p:[0,-6.4,-.6],T:[-3,40,-2],H:[2,52,-1],n:[0,.3,.4],R:[-1.4,11.6,8.6,-10],L:[1.6,10.8,8.2,10],r:[.6,.3,.9],l:[-.2,.1,-.4],fR:[-3.2,0,2.2,6],fL:[2.6,0,1.4,-6],kR:[-.6,2.8,11.2],kL:[1.4,3.1,10.4]};
// ---------- the camera moves the way it does in the user's own video: the recorded path of every shot there, read in the camera's own directions (right, up, back) and played here at the same places of the song
const RC=await(await fetch('remake3.json')).json(),WAY={};for(const k of'ABCDF'){const c=RC[k],e=a=>new T.Quaternion().setFromEuler(new T.Euler(a[4],a[3],a[5],'YXZ')),q=e(c.cam[0]).invert(),b=c.cam[0],h=c.ch[0].reduce((m,x)=>m.map((v,i)=>v+x[0][i]/c.ch[0].length),[0,0,0]),raw=c.cam.map(a=>[...new T.Vector3(a[0]-b[0],a[1]-b[1],a[2]-b[2]).applyQuaternion(q).toArray(),a[3]-b[3],a[4]-b[4],a[5]-b[5],a[6]||0]),n=raw.length;
 WAY[k]={f0:c.f0,D:hypot(b[0]-h[0],b[1]-h[1],b[2]-h[2]),v:raw.map((_,i)=>{const w=min(3,i,n-1-i,k==='A'?3:2),o=Array(7).fill(0);let g=0;for(let j=-w;j<=w;j++){const a=1-abs(j)/(w+1);g+=a;raw[i+j].forEach((x,m)=>o[m]+=x*a)}return o.map(x=>x/g)})}}
const way=(k,f)=>{const w=WAY[k],x=cl(f-w.f0,0,w.v.length-1),i=min(w.v.length-2,floor(x));return w.v[i].map((a,j)=>lerp(a,w.v[i+1][j],x-i))};
// base: the framing at frame ref; before and after it the camera is where the recorded move puts it. gx: how much of the sideways part is used, gz: of the depth
function like(k,ref,b,f,{t=0,gx=1,gz=1,gr=1}={}){const a=way(k,f+t),q=way(k,ref+t),d=a.map((v,i)=>v-q[i]),m=hypot(b[0]-b[3],b[1]-b[4],b[2]-b[5])/(WAY[k].D+q[2]);cam.up.set(0,1,0);cam.fov=2*Math.atan(Math.tan(b[6]*PI/360)*exp(-d[6]))*180/PI;cam.updateProjectionMatrix();cam.position.set(b[0]*U,b[1]*U,b[2]*U);cam.lookAt(b[3]*U,b[4]*U,b[5]*U);
 cam.translateX(d[0]*m*gx*U);cam.translateY(d[1]*m*gz*U);cam.translateZ(d[2]*m*gz*U);cam.rotateY(d[3]*gr);cam.rotateX(d[4]*gr);cam.rotateZ(((b[7]||0)*PI/180)+d[5]*gr);cam.updateMatrixWorld()}
const STILL={hand:0,pulse:0},view=(keys,f)=>shoot(keys,f,STILL),face=(x,z,tx=0,tz=0)=>Math.atan2(tx-x,tz-z)*180/PI,CA={e:'calm'},SL={e:'slow'},
// a head never turns alone: the chest starts it, the head follows, and arms that hang free swing after the body and come to rest last
track=k=>{const g=trk(k,1.3);return f=>{const o=g(f),a=g(f+1.8).H,b=g(f-2),c=g(f-5),lead=(q,h)=>q.map((v,i)=>v+[.22,.12,.24][i]*h[i]),T1=lead(b.T,b.H),T2=lead(c.T,c.H),P=T1.map((v,i)=>v+(v-T2[i])*.7),free=h=>cl((4-h[1])/5);o.T=lead(o.T,a);o.p=[o.p[0]-a[2]*.035,o.p[1],o.p[2]];
 for(const h of['R','L']){const w=free(o[h]),q=[...o[h]];q[0]-=w*P[2]*.1;q[2]+=w*(P[1]*.09+(h==='R'?-1:1)*(T1[0]-o.T[0])*.12);o[h]=q}return o}};
// calm, the way the user's own animation is: the body stands still, one small thing moves, it arrives on a beat, and then nothing happens until the next one
// nod: the head dips on the beat and eases back. which: 0 even beats, 1 odd beats, 2 every beat
const dip=f=>{const k=floor((f-5)/15),x=f-B(k);return[k,x<0?ss((x+4)/4):1-ss(x/11)]},nod=(o,f,a,which=2,from=0,to=1e9)=>{const[k,e]=dip(f),[k2,e2]=dip(f-1.2);const on=k=>(which===2||(k%2+2)%2===which)&&B(k)>=from-.1&&B(k)<to?1:0;return{...o,H:[o.H[0],o.H[1]+a*e*on(k),o.H[2]],T:[o.T[0],o.T[1]+a*.3*e2*on(k2),o.T[2]],p:[o.p[0],o.p[1]-a*.05*e*on(k),o.p[2]]}};
// a soft sway that never stops: over four beats the weight goes from one foot to the other and back, turning round on a beat; hips, chest, head and hands one behind the other, and the knees give a little on every beat
const sway=(o,f,k)=>{const w=x=>cos((f-9-x)/60*2*PI),d=x=>.5+.5*cos((f-9-x)/15*2*PI);return{...o,p:[o.p[0]+w(0)*.75*k,o.p[1]-d(0)*.2*k,o.p[2]],T:[o.T[0]+w(4)*1.5*k,o.T[1]+d(1)*.7*k,o.T[2]-w(3)*1.7*k],H:[o.H[0]+w(8)*2.4*k,o.H[1]+d(2)*1.7*k,o.H[2]-w(7)*2.3*k],
 R:[o.R[0]+w(9)*.3*k,o.R[1]+d(3)*.12*k,o.R[2]+w(9)*.75*k,o.R[3]],L:[o.L[0]+w(9)*.3*k,o.L[1]+d(3)*.12*k,o.L[2]-w(9)*.75*k,o.L[3]]}};
const life=(o,f,seed,k=1,g=1)=>sway(alive(o,f,seed,k*.7),f,g*k*1.35);
// a slow wave: the raised hand leans one way on one beat and the other way on the next
const wave=(o,f,t0,t1,s,a=1)=>{const k=sm(t0,t0+12,f)*(1-sm(t1,t1+10,f))*a;if(k<=0)return o;const b=cos((f-9)/15*PI),H=s<0?'R':'L',h=[...o[H]];h[0]+=s*b*2.3*k;h[3]+=s*b*10*k;return{...o,[H]:h,H:[o.H[0],o.H[1],o.H[2]+s*cos((f-11)/15*PI)*2*k],T:[o.T[0],o.T[1],o.T[2]-s*cos((f-10)/15*PI)*1.1*k]}};
const land=(f,t,o)=>spring('calm',f-t,o);
// ---- 1: two of you walk up to the line, step for step. Then one of them stops copying
function signalX(x,z,k){const P=(p,lx,y,lz,a,b,c,col,rz=0)=>p.put(x+lz,y,z-lx,a,b,c,col,0,PI/2,rz);P(env,0,2,0,10,4,10,CONC);for(let i=0;i<8;i++)P(line,0,4+(i+.5)*7,0,3.2,7,3.2,i%2?BLK:YEL);for(const r of[1,-1])for(let i=0;i<5;i++){const d=(i-2)*7;P(line,cos(r*.62)*d,56+sin(r*.62)*d,2.6,7,5,1.2,i%2?BLK:YEL,r*.62)}P(line,0,39,2,30,3,2,BLK);
 for(const dx of[-9,9]){P(line,dx,39,2.8,12,9,3,BLK);P(line,dx,39,2.8,9,12,3,BLK);P(line,dx,44.4,6,9,1.4,6,BLK);const c=C('#ff2a14',.1+k*3.6),h=C('#ffb08a',.05+k*3.4);P(glow,dx,39,4.5,7,5,.8,c);P(glow,dx,39,4.5,5,7,.8,c);P(glow,dx,39,4.9,3,3,.8,h)}}
// one step to a beat; they stop on the third
const T0=33,leftA=f=>{const u=(f-T0)/12,I=u-(u**6-3*u**5+2.5*u**4);return .583*(u<=0?T0-f+6:u>=1?0:12*(.5-I))};
const a1=track([[1,{at:[0,0,40,158],T:[0,3,0],H:[0,22,0]}],[B(3),{H:[0,-4,0],T:[0,-2,0],p:[0,0,-.7]},CA],[B(5)-4,{H:[2,-5,-4],T:[0,4,0],p:[0,0,.9]},{e:'slow',d:18}]]);
const b1=track([[1,{at:[0,0,-40,22],T:[0,3,0],H:[0,22,0]}],[B(4),{H:[0,-4,0],T:[0,-2,0],p:[0,0,-.7]},CA],[B(5)-1,{L:[7.4,12.6,10.4,0],l:[.2,.6,1.2],H:[0,-3,6]},{e:'slow',d:21}]]);
const come=(p,f,x,z,h,ph)=>{const d=leftA(f);if(d<=.01)return p;const a=h*PI/180,w=walk(-d*1.12/9.8+ph,{at:[x-sin(a)*d,0,z-cos(a)*d,h]},9.8,1);w.H=mix(w.H,[0,22,0],.85);return blendPose({...p,at:w.at},w,sm(0,8,d))};
function shotA(f){const[a,b]=HALF(f),RD=[1,.13,.05];dusk({m:.38});road();TX=0;for(const s of[1,-1]){gate(-48,s*27,1,1-land(f,B(3),{d:26}));signalX(-14,s*61,s>0?a:b);lamp(6,39,s*58,RD,34*(s>0?a:b))}
 place('tall',-1500,330,40,C('#a915f2'),PI/2);place('house',-1080,190,-40,C('#7c12e0'),PI/2);place('pole',-800,205,60,C('#4a0ca4'),PI/2);const g=sm(30,84,f);glow.put(-760,31,0,3,7+5*g,9+7*g,C('#ffe9c4',.5+2.4*g));
 const lit=k=>[[24,20,7,3.9*k,2.35*k,1.35*k],[14,34,-9,1.5*k,.5*k,.3*k]];act(ME,come(life(a1(f),f,1,1,sm(45,60,f)),f,0,40,158,0),{gain:1.9,k:1,amb:.4+.5*a,own:lit(.18+.82*a).map(l=>[-l[0]*.4,l[1],l[0],l[3],l[4],l[5]])});act(IT,come(life(b1(f),f,1,1,sm(45,60,f)),f,0,-40,22,1),{gain:1.9,sym:.75,amb:.4+.5*b,own:lit(.18+.82*b).map(l=>[l[0]*.4,l[1],l[0],l[3],l[4],l[5]])});
 like('A',52,[205,24.5,3,0,24.5,3,23.5,0],f<24?24-(24-f)*.35:f,{gx:.42})}
// ---- 2: one picture. They wave, you reach out, the train tears through between you. It stops, the doors open, and they are in it
const STOP=B(11),IN=138,far0=f=>f>=STOP?2.6*exp(-(f-STOP)/7)*sin((f-STOP)*.42):-.9*(STOP-f)**2,rush=f=>abs(far0(f+.5)-far0(f-.5));
const a2=track([[84,{at:[0,0,60,180],T:[0,0,0],H:[0,-2,0]}],[B(6),{H:[-4,-2,8],p:[.4,0,0]},CA],[B(8),{R:[-9,8.8,8.8,0],T:[4,4,-1],H:[-3,-4,4],p:[.2,0,.7]},{e:'slow',d:25}],
 [IN+6,{T:[-4,-6,2],H:[4,8,-4],p:[0,0,-1.6],R:[-7.4,6,7.6,0]},{e:'calm',d:9}],[B(10)+4,{...DOWN,T:[0,0,0],H:[-7,1,0],p:[0,0,0]},{e:'slow',d:22}],[B(11)+7,{H:[1,-7,-6],p:[-.3,0,.6]},CA]]);
const b2=track([[84,{at:[13,0,-54,-3],T:[0,0,0],H:[0,-2,8],L:[9.6,15,4,0],l:[.3,.7,.4]}],[B(7),{H:[0,-2,-9],p:[.5,0,0]},CA],[B(8)+4,{H:[0,-3,6],p:[-.3,0,.5]},{e:'slow',d:14}]]);
const b2in=track([[IN,{at:[4.5,13.6,12,-4],T:[0,2,0],H:[0,8,0]}],[B(11)+1,{H:[0,-2,-4]},CA],[B(12)-3,{T:[-6,9,0],H:[3,-8,-15],p:[0,0,1.6],L:[5.4,10,11,0],l:[-.2,.4,2],at:[4.5,13.6,14.5,-4]},{e:'slow',d:14}]]);
const wx=i=>[-43,-28,0,28,43][((i+20)%5)]+(floor((i+20)/5)-4)*DOOR,open=f=>ss((f-STOP-3)/10);
function riders(f,X,n=0){for(let i=-20;i<=20;i++){const x=wx(i);if(!(x%DOOR)||abs(x+X)>120||n>12)continue;const l=2.4*land(f,STOP,{d:9})*(1-land(f,STOP+14,{d:14}));act(N[n++],nod({...REST,at:[x+X,13.6,9,0],T:[0,3,l*1.2-3*(1-sm(STOP-14,STOP,f))],H:[(rnd(i+5)-.5)*14,26+rnd(i)*8,(rnd(i+9)-.5)*10-l]},f,3),{tex:skinA,gain:1.9,k:.8,occ:0})}return n}
const inside=(X)=>{const a=max(-900,X-3.5*PER),b=min(900,X+3*PER+160);if(b>a)env.put((a+b)/2,36,-19,b-a,46,2,C('#b3a6c8'))};
function shotB(f){const[a,b]=HALF(f),X=far0(f)+3,v=rush(f),on=f>=IN,w=on?1:sm(118,IN,f);dusk({a:'#5a10c8',b:'#c01cf4',c:'#ff62d0',m:.36});road();TX=on?X:null;for(const s of[1,-1])gate(s*48,s*34,-s,0);signal(66,42,-1,a,b);signal(-40,-42,1,a,b);
 lamp(-40,39,-30,[1,.13,.05],30*max(a,b));lamp(58,39,34,[1,.13,.05],20*a);
 place('sun',-105,150,-1700,C('#ffd0f0',1.05),0,.92);place('hill',120,170,-1500,C('#7a14d8'));place('house',-300,120,-1100,C('#4d0eb0'),0,.8);place('pole',60,205,-800,C('#2f0a78'));
 if(on){cube([.1,.06,.15],[.05,.03,.08],[.03,.015,.05]);train(X,{nose:X+3*PER+170,door:open(f)});inside(X);for(let d=-4;d<=4;d++)lamp(((X%DOOR)+DOOR)%DOOR+d*DOOR,44,14,[1,.82,.6],15);if(X>-420)riders(f,X)}
 else if(w>0)lamp(-150+w*w*60,34,2,[1,.93,.8],110*w*w);
 const o=on?b2in(f):wave(b2(f),f,60,200,1);if(on)o.at=[o.at[0]+X-3,...o.at.slice(1)];act(IT,life(o,f,4,.7),{gain:1.8,sym:.85,amb:.8,k:on?.35:1,own:on?[[-8,24,20,5,3.4,2.5]]:[[0,18,16,1.5,.36,.22].map((v,i)=>i>2?v*(.3+max(a,b)):v)]});
 const win=on?.55+.45*cos(X/DOOR*4*PI)*sm(10,2,v):0,gust=on?sm(IN,IN+4,f)*(1-sm(STOP-18,STOP,f)):0,h=nod(life(a2(f),f,1,.8),f,4,1,B(7),B(8));h.T=[h.T[0],h.T[1]+wob(f*.32,3)*1.3*gust,h.T[2]+wob(f*.27,5)*1.3*gust];h.H=[h.H[0]+wob(f*.3-.6,7)*1.5*gust,h.H[1]+wob(f*.34-.6,8)*1.5*gust,h.H[2]];
 act(ME,h,{gain:1.8,amb:.75,own:on?[[-4,24,18,2.4*win,1.6*win,1.1*win],[10,30,-14,.55,.3,.8]]:[[4,20,-16,.5,.2,.75]]});f<141?like('A',118,[19,27,134,2.5,24.5,-50,29,0],f,{gx:.13,gz:.42,gr:.6}):like('B',188,[19,27,134,2.5,24.5,-50,29,0],f,{gz:.85,gx:.6,gr:.6})}
// from inside: they have your hand
const a2b=track([[188,{at:[-1,0,46,186],T:[4,5,0],H:[0,-7,0],p:[0,0,.6],R:[-5.2,9.4,10,0],fL:[2.6,0,-1.6,-10]}],[202,{at:[-.4,3,38,185],T:[5,12,0],H:[-1,-15,-3],p:[0,0,1.8],R:[-5.2,12.2,11.8,0],fR:[-2.4,1,-3,10]},{e:'slow',d:14}]]);
const b2b=trk([[188,{at:[9.5,13.6,12,6],T:[-8,18,-3],H:[4,-10,-15],p:[0,0,3],L:[-3.4,9.6,12.4,0],l:[-1.6,.2,2.4],R:[-7.4,1,4,0]}],[202,{T:[-9,12,-1],H:[4,-6,-17],p:[0,0,1.4],L:[-2.8,9.4,11.6,0],at:[9.8,13.6,10.5,5]},{e:'slow',d:14}]]);
function shotG(f){const X=far0(f)*.6;TX=null;setSky('#12041f','#2a0a45','#6a1a6e',.34);place('tall',150,330,1500,C('#22083f'));place('house',-60,175,1080,C('#180530'));place('pole',40,205,800,C('#0e0320'));cube([.05,.03,.085],[.028,.016,.05],[.02,.01,.035]);road({as:C('#3a344a')});train(0,{lit:.4,door:1});gate(48,34,-1,0);const a=blink(f,[12]);signal(74,44,-1,a,0);
 for(let d=-3;d<=3;d++)lamp(d*DOOR,43,15,[1,.8,.56],2.6);lamp(40,42,40,[1,.1,.04],15*a);act(IT,life(b2b(f),f,4,.6),{gain:1.8,sym:1,k:.8,own:[[-10,26,-16,.55,.12,.42],[-4,24,18,1.1,.7,.5]]});act(ME,life(a2b(f),f,1,.6),{gain:1.9,amb:.8,own:[[3,23,21,...[1.2,.74,.46].map(v=>v*lerp(1,.6,sm(192,200,f)))],[-14,18,8,.7,.2,1]]});
 view([[188,[-5.5,36,-19,-.6,27.5,45,33,0]]],f)}
// ---- 3: everybody on the train is you, swaying as one. Every time the lights blink they are closer
const SWAY=f=>sin((f-9)/60*2*PI),DIPS=[B(15),B(16)],dark3=f=>f>=B(17)-.5?0:1-DIPS.reduce((m,t)=>max(m,sm(-.8,.4,f-t)*(1-sm(3.4,5.2,f-t))),0);
const BAY=96;
function hall(f,lit){const fl=C('#6d6684');for(let b=1;b>=-6;b--){const z=b*BAY,l=lit(z);env.put(0,-2,z,56,4,BAY,fl);env.put(0,.05,z,3,.4,BAY,C('#8d86a2'));
  for(const s of[-1,1]){const x=s*27;env.put(x+s,8,z,2,16,BAY,C('#554d6c'));env.put(x+s,49,z,2,14,BAY,C('#5d5577'));line.put(x+s*.6,43,z,2,2,BAY,DARK);env.put(x+s*8,30,z,2,28,BAY,C('#0a0612'));for(const e of[-13.5,13.5])line.put(x,29,z+BAY/2+e,2.8,30,3,C('#554d6c'));line.put(x,29,z+BAY/2,1.4,30,1,DARK);for(const e of[-33,0,33])line.put(x+s*.6,29,z+e,2,28,3,C('#554d6c'));
   env.put(s*22,5.6,z,10,5,64,C('#8b2a55'));env.put(s*22,1.6,z,8,3.4,62,DARK);env.put(s*25.8,13,z,2.6,12,64,C('#7a2348'));for(const e of[-34,34])line.put(s*17.4,24,z+e,1.3,48,1.3,C('#7f7896'));
   line.put(s*13,46.4,z,1.2,1.2,BAY,C('#6d6684'));for(let i=0;i<8;i++){const zz=z-42+i*12,a=SWAY(f-3+zz*.01)*.16;line.put(s*13+sin(a)*4,42.4,zz,.9,7,.9,C('#7d7693'),0,0,a);line.put(s*13+sin(a)*9,37,zz,1,4.4,4.4,C('#8f88a6'),0,0,a)}}
  env.put(0,55,z,58,3,BAY,C('#5a5272'));glow.put(0,53.3,z,9,.7,68,C('#fff1dc').multiplyScalar(.03+1.9*l));lamp(0,48,z,[1,.84,.72],14*l)}}
const SIT={p:[0,-2.4,-1],T:[0,3,0],fR:[-2.2,3.4,10.6,0],fL:[2.2,3.4,10.6,0],kR:[0,.3,.9],kL:[0,.3,.9],R:[-3.6,.2,7.4,0],L:[3.6,.2,7.4,0]},seats=[];for(let b=0;b>=-4;b--)for(const s of[-1,1])for(let j=0;j<4;j++)seats.push([s,b*BAY-27+j*18]);seats.sort((a,b)=>b[1]-a[1]);
const swing=(o,f,s=0,k=1)=>{const a=SWAY(f-s*.5),b=SWAY(f-3-s*.5);return{...o,T:[o.T[0],o.T[1],o.T[2]+a*1.5*k],H:[o.H[0],o.H[1],o.H[2]+b*2.2*k],p:[o.p[0]-a*.4*k,o.p[1],o.p[2]]}};
const S3=seats.map(([s,z],i)=>track([[201,{...SIT,at:[s*20.6,0,z,-s*90],H:[(rnd(i)-.5)*8,30+rnd(i+3)*8,(rnd(i+7)-.5)*8]}],[B(14)+(27-z)*.01,{T:[s*5,-1,0],H:[s*(z>2?-50:60),-4,s*(3+rnd(i)*6)]},{e:'calm',d:9}]]));
const P1=[...Array(16).keys()].map(i=>{const s=i%2?1:-1,j=floor(i/2),x=s*(15.5-j*.7+rnd(i)*2),z=5-j*15-rnd(i+2)*4;return{x,z,t:track([[B(15),{at:[x,0,z,face(x,z,0,4)],T:[0,3,0],H:[0,8,0]}],[B(15)+8,{H:[0,-2,s*(9+rnd(i)*7)]},CA]])}});
const P2=[...Array(16).keys()].map(i=>{const s=i%2?1:-1,j=floor(i/2),x=s*(j?14.5-(j%2)*3.5+rnd(i)*1.4:20.5),z=j?-5-j*9:1.5;return{x,z,t:track([[B(16),{at:[x,0,z,face(x,z,0,3)],T:[0,6,0],H:[0,4,s*(9+rnd(i)*7)]}],[B(16)+8,{H:[0,4,-s*(9+rnd(i+2)*7)]},CA]])}});
const a3=track([[190,{at:[0,0,0,2],T:[0,4,0],H:[0,24,0],R:[-6.5,-1.6,1.4,0],L:[6.5,-1.6,1.2,0]}],[B(13)+1,{H:[0,4,0],T:[0,1,0]},{e:'calm',d:9}],[B(14)+8,{H:[22,1,-3],T:[4,1,0]},{e:'slow',d:14}],[B(15)+9,{H:[-15,2,3],T:[-2,1,0]},{e:'slow',d:12}],[B(17)-1,{H:[0,24,0],T:[0,4,0]},{e:'slow',d:14}]]);
function shotC(f){S.background.set('#040107');const k0=dark3(f),L3=z=>k0*(z>-330?1:.35);cube([.05,.034,.07],[.045,.03,.06],[.03,.02,.04],.12+.88*k0);TX=null;hall(f,L3);act(ME,swing(life(a3(f),f,1,.8,.35),f,0,.7),{gain:1.8,sym:.12,k:.5+.35*(1-k0),own:[[3,17,20,...[4,2.6,1.9].map(v=>v*(.35+.65*k0))]]});const o={tex:skinA,gain:1.7,k:.7,amb:.7*k0,occ:.7};
 if(f<B(15)+2)seats.forEach(([s,z],i)=>{if(i<N.length&&z<20)act(N[i],nod(swing(life(S3[i](f),f,i,.6,0),f,0),f,4,2,B(13),B(14)),o)});else(f<B(16)+2?P1:P2).forEach(({t,z},i)=>act(N[i],swing(life(t(f),f,i,.7,0),f,0),{...o,sym:f<B(16)+2?.35:.8,k:.85}));f<B(15)+1.5?like('C',234,[0,29,84,0,24,-10,34,0],f,{t:3,gx:.3}):like('D',269,[0,27.5,68,0,23.5,-10,34,0],f,{t:-1})}
// ---- 4: nothing but you. You try to rub it off; on every beat somebody else has it too
const a4=track([[250,{at:[0,0,0,0],T:[0,4,0],H:[0,24,0],R:[-6.5,-1.6,1.4,0],L:[6.5,-1.6,1.4,0]}],[B(19),{...HANDS,T:[0,2,0],H:[0,25,0]},{e:'slow',d:24}],[B(20),{H:[3,25,10],T:[3,3,0],p:[.3,0,0],R:[-3.4,5,9.8,84],L:[3.6,5.4,9.8,-80]},CA],[B(21),{H:[0,-2,0],T:[0,0,0],R:[-4.4,4.4,9,50],L:[4.4,4.4,9,-50]},{e:'calm',d:11}],
 [B(22),{...EARS,T:[0,5,0],H:[0,11,0]},{e:'calm',d:16}],[B(23),{H:[-3,18,-8],T:[-2,7,0],p:[-.3,-.2,0]},CA],[B(25)-6,{...CURL},{e:'slow',d:22}]]);
// the others: there on their beat, already looking. Every beat they all nod together
const Q4=[[-17,-16],[17,-16],[-28,-36],[28,-36],[-12.5,-48],[12.5,-48],[-40,-62],[40,-62]].map(([x,z],i)=>{const h=B(18+floor(i/2)),s=x<0?-1:1,g=[x*.8,z*.68];return{h,t:track([[240,{at:[x,0,z,face(x,z,0,14)],T:[0,3,0],H:[0,5,-s*(5+i)]}]]),u:track([[330,{at:[g[0],0,g[1],face(...g,0,10)],T:[0,5,0],H:[0,4,s*(8+i)]}],[B(23),{H:[0,4,-s*(6+i)]},CA]])}});
const FIX=[0,30,62,0,16.6,0,35.5,0];
function shotD(f){S.background.set('#050106');cube([.05,.03,.06],[.042,.026,.054],[.028,.018,.036],1);TX=null;const aft=f>=B(22)-.1,dead=1-sm(360,384,f),low=sm(357,380,f);act(ME,life(a4(f),f,1,.9,1-low),{gain:1.9,sym:sm(276,330,f)*.95+.05,order:sm(363,374,f),own:[[1,lerp(12,16,low),lerp(20,26,low),...[2.7,1.6,1.1].map(v=>v*lerp(1,.75,low))],[-9,34,-8,.9*(1-low*.7),.25,.3]]});
 Q4.forEach(({h,t,u},i)=>{const on=aft?dead:sm(-1,.8,f-h);if(on<=0)return;act(N[i],nod(life((aft?u:t)(f),f,i,.8),f,6,2,h+10,B(22)-1),{tex:skinA,gain:1.8,k:1,amb:on,sym:aft?.95:sm(2,24,f-h)*.9,own:[[2,30,15,2.1*on,.62*on,.5*on]]})});
 view([[266,FIX]],f)}
// ---- 5: morning. The same crouch in the same place. Somebody walks past, the blood is gone, and you wave as if nothing had happened
const a5=track([[370,{at:[0,0,0,0],...CURL}],[B(26),{H:[1,44,0]},{e:'calm',d:10}],[B(28)-6,{...DOWN,p:[0,0,0],T:[0,2,0],H:[0,18,0],n:[0,0,0],R:[-6.4,-1.6,1.4,0],L:[6.4,-1.6,1.4,0],fR:[-2.4,0,-.4,8],fL:[2.4,0,.6,-8],kR:[0,0,0],kL:[0,0,0]},{e:'slow',d:22}],[B(29),{H:[0,-2,0],T:[0,0,0]},{e:'calm',d:9}],[B(30)-1,{R:[-9.4,14.8,4.6,0],r:[-.4,.8,.4],H:[0,-2,-8]},{e:'slow',d:20}],[B(32)-2,{...DOWN,H:[9,1,3],p:[.3,0,0]},{e:'slow',d:22}]]);
const VW=9.8/15,WK=Array.from({length:24},(_,i)=>{const s=i%2?1:-1,ln=[15,28,20,39][i%4]*(rnd(i+3)<.5?1:-1);return{x:ln+(rnd(i)-.5)*4,z:(rnd(i+11)-.5)*16+(floor(i/2)-6)*34,d:s,v:VW,ph:i%3?1:0,i}});
const FREEZE=B(30),halt=f=>f<FREEZE-3?f:FREEZE-3+3*(1-exp(-(f-FREEZE+3)/3)),CROSS=B(28),CV=1.3,PZ=24;let CLEAN=0;
function shotE(f){TX=null;setSky('#7d9ff0','#b9c6fb','#ffe3ea',.36);cube([.62,.68,.95],[.36,.38,.56],[.24,.22,.32],.92);sun('#ffe2c0',2.5,[-.62,.62,.5]);road({as:C('#8b88a4'),gr:C('#a39cb4'),fence:C('#8a6a70')});for(const s of[1,-1]){gate(s*48,s*34,-s,1);signal(s*38,s*42,-s,0,0)}
 place('tall',80,330,-1500,C('#a9b9f6'));place('house',-60,150,-1080,C('#8ba0e8'));place('pole',90,195,-800,C('#7387cf'));act(ME,wave(life(a5(f),f,1,.9,sm(412,428,f)),f,FREEZE-6,B(31),-1,.9),{gain:1.25,order:1-sm(404,416,f),sym:CLEAN?0:.95,own:[[2,22,22,1.5,1.2,1.05]]});
 const g=halt(f);let n=0;for(const w of WK){const z=w.z+w.d*w.v*(g-430),zz=((z+204)%408+408)%408-204,p=walk(w.ph+(g-9)/15,{},9.8,1),hd=spring('calm',f-B(31),{d:9});p.at=[w.x*(1+max(0,zz-8)/55),0,zz,w.d>0?0:180];if(hd){let y=face(w.x,zz)-p.at[3];y=((y+540)%360)-180;p.H=mix(p.H,[cl(y,-74,74),-2,(rnd(w.i)-.5)*12],hd)}act(N[n++],p,{tex:skinA,gain:1.3})}
 const cx=(g-CROSS)*CV;if(abs(cx)<60){const p=walk((g-CROSS)*CV/13,{},13,.9);p.at=[cx,0,PZ,90];if(f>B(31)-1){const q=spring('calm',f-B(31),{d:9});p.H=mix(p.H,[-74,0,5],q)}act(N[n++],p,{tex:skinA,gain:1.3})}
 {const n=way('F',f)[2]/115.9,T0=[0,29.5,100,0,20,0,33,0],A=f<434?FIX:[0,27.5,38,0,25,0,30,0];view([[391,A.map((v,i)=>lerp(v,T0[i],cl(n)))]],f)}}
// ---- 6: and it never went away
const a6=track([[470,{at:[0,0,0,0],T:[0,0,0],H:[4,-2,0]}]]),b6=track([[480,{at:[.5,0,-11.5,-6],p:[0,-.4,0],T:[0,8,2],H:[0,3,-4],R:[-6.6,8.6,10,0],L:[4.4,6.8,9.6,0],r:[0,.6,1.6],l:[-1,.4,1.6]}],[B(32)+7,{at:[7.2,0,-9.4,-6],p:[0,.4,1],T:[-4,9,-3],H:[-5,0,-19]},{e:'calm',d:14}]]);
function shotF(f){TX=null;dusk({a:'#3a0a98',b:'#a018e8',c:'#ff52c4',m:.4,k:.8});road();for(const s of[1,-1]){gate(s*48,s*34,-s,0);signal(s*38,s*42,-s,1,0)}place('tall',80,330,-1500,C('#7c14e0'));place('house',-60,150,-1080,C('#4d0eb0'));place('pole',90,195,-800,C('#2f0a78'));lamp(-24,38,26,[1,.12,.05],22);
 act(ME,life(a6(f),f,1,.6),{gain:1.8,sym:1,amb:.6,own:[[-5,17,17,1.5,.5,.3]]});act(IT,life(b6(f),f,4,.6),{gain:1.7,amb:.55,sym:1,own:[[-7,24,16,1,.24,.15]]});{const n=way('F',f)[2]/76;view([[489,mix([-.4,28,25,1.6,27,0,26,0],[-1.6,28.4,38,1.8,27.2,0,26,0],cl(n))]],f)}}
// ================= editing: hard cuts on the words. One idea: black, white and red
const mk2=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},out=document.getElementById('out');out.width=W;out.height=H;const o=out.getContext('2d'),LAY=[0,1,2].map(()=>mk2(W,H)),[bcv,bx]=mk2(W/4,H/4),src=gl.domElement,UNI=post.m.uniforms;await document.fonts.load('20px IPAGothic');
let TX=null;pools.forEach(p=>p.m.onBeforeRender=(a,b,c,d,mt)=>{if(mt.uniforms&&mt.uniforms.id){mt.uniforms.id.value=0;mt.uniformsNeedUpdate=true}});ME.id=1;IT.id=2;N.forEach((b,i)=>b.id=3+i%2);
function stage(fn,f){pools.forEach(p=>p.k=0);all.forEach(b=>{b.g.visible=false;b.order(0);b.glow(0)});for(const k in cards)cards[k].visible=false;CO=0;OC=0;L.lamps=[];sky.visible=false;S.background.set('#000');sun('#fff',0,[.3,1,.2]);fn(f);
 pools.forEach(p=>p.end());EU.no.value=OC;const c=cam.position,d=new T.Vector3();cam.getWorldDirection(d);setLights(EU,nearest(c.x/U+d.x*70,c.y/U+d.y*70,c.z/U+d.z*70,8))}
const LK={k:1,gain:1.42,add:[.055,.035,.035],bloom:.16,dk:.02},LOOK={cross:{...LK,bloom:.12},in:{...LK,bloom:.18},day:{...LK,gain:1.22,add:[.07,.065,.075],bloom:.07},night:{...LK,bloom:.18}};
const setFx=(e={})=>{UNI.fa.value.set(...(e.a||[0,0,0,0]));UNI.fb.value.set(...(e.b||[0,0,0,0]));UNI.mk.value.set(...(e.m||[0,0,0,0]));UNI.mr.value.set(0,0,8/576,0)};
// how far things travel on screen while the shutter is open decides how many pictures are blended into the frame
const SHUT=.62,onS=a=>{PV.set(...a).project(cam);return[PV.x*W/2,PV.y*H/2,PV.z]};
function blur(fn,f){const snap=()=>all.map(b=>b.g.visible?b.m.map(m=>onS([m.position.x,m.position.y,m.position.z])):null);stage(fn,f-SHUT/2);const A=snap(),x0=TX;stage(fn,f+SHUT/2);const B2=snap();let m=0;A.forEach((q,i)=>{if(q&&B2[i])q.forEach((p,j)=>{const r=B2[i][j];if(p[2]<1&&r[2]<1&&abs(p[0])<W*.6&&abs(p[1])<H*.6)m=max(m,hypot(p[0]-r[0],p[1]-r[1])*1.7)})});if(x0!=null&&TX!=null)m=max(m,abs(TX-x0)*W/75);return max(1,min(24,ceil(m/(4*K))))}
function layer(i,fn,f,A,fx,pop){const[c,x]=LAY[i],n=blur(fn,f);UNI.mode.value=0;const z=.55*K;UNI.px.value.set(z/W,z/H);UNI.k.value=A.k;UNI.gain.value=A.gain;UNI.add.value.set(...A.add);UNI.dk.value=A.dk;x.globalCompositeOperation='source-over';
 for(let j=0;j<n;j++){stage(fn,f+((j+.5)/n-.5)*SHUT);setFx(fx);post.render(S,cam);x.globalAlpha=1/(j+1);x.drawImage(src,0,0)}x.globalAlpha=1;stage(fn,f);if(pop){setFx({a:[0,0,0,1],m:ONLY});post.render(S,cam);const p=LAY[2][1];p.clearRect(0,0,W,H);p.drawImage(src,0,0)}
 if(A.bloom>.02){bx.globalCompositeOperation='source-over';bx.fillStyle='#000';bx.fillRect(0,0,W/4,H/4);bx.filter=`brightness(.8) contrast(2) blur(${W/150}px)`;bx.drawImage(c,0,0,W/4,H/4);bx.filter='none';x.globalCompositeOperation='lighter';x.globalAlpha=A.bloom;x.drawImage(bcv,0,0,W,H);x.globalAlpha=1;x.globalCompositeOperation='source-over'}return c}
const CAPS=[[24,140,'ヒビ'],[141,200,'叫'],[201,270,'不安鏡人'],[271,390,'症状'],[391,488,'騙']];
function caption(f){const c=CAPS.find(a=>f>=a[0]&&f<a[1]+1);if(!c)return;o.save();o.fillStyle=o.strokeStyle='#fff';o.lineWidth=.12*K;o.font=`${26.6*K}px IPAGothic, "Noto Sans CJK JP", sans-serif`;o.textAlign='center';o.textBaseline='middle';[...c[2]].forEach((ch,i)=>{o.fillText(ch,732.5*K,(33.2+i*28.6)*K);o.strokeText(ch,732.5*K,(33.2+i*28.6)*K)});o.restore()}
// the shape of the picture acts too: [frame, width, height, {d: how long it takes, y: centre, s: springs a little past}] in parts of the whole 4:3 picture
const WIDE=.56,FR=[[1,1,.26,{y:.47}],[24,1,WIDE,{d:9,s:1}],[84,1,.72,{d:.1}],[IN,1,1,{d:7}],[189,.56,.94,{d:.1}],[201,.36,1,{d:.1}],[B(14)-3,1,1,{d:16,s:1}],[B(15)+2,.8,1,{d:.1}],[B(16)+2,.58,1,{d:.1}],[271,.44,.86,{d:.1}],[B(18),.66,.86,{d:8,s:1}],[B(19),.8,.86,{d:8,s:1}],[B(20),.92,.9,{d:8,s:1}],[B(22),1,1,{d:.1}],[B(24)-10,.4,.54,{d:20,y:.66,e:1}],[402,1,1,{d:17}],[FREEZE,1,WIDE,{d:9,s:1}],[489,1,.36,{d:.1,y:.47}],[498,1,0,{d:4.5,y:.44}]];
const frame=f=>{let[,w,h,k]=FR[0],y=k.y;for(let i=1;i<FR.length;i++){const[a,b,c,q]=FR[i],p=f<a?0:q.d<1?1:q.s?spring('calm',f-a-q.d*.7,{d:q.d}):q.e?ss((f-a+1)/q.d):1-(1-cl((f-a+1)/q.d))**3;w=lerp(w,b,p);h=lerp(h,c,p);y=lerp(y,q.y??.5,p)}h=max(0,h);return[(.5-w/2)*W,cl(y-h/2)*H,w*W,h*H]};
// black outside it. pop: that figure stays in front of the black, so it steps out of the picture
function crop(f,pop){let[x,y,w,h]=frame(f).map(round);if(w>=W-1&&h>=H-1)return;x=max(0,x);y=max(0,y);o.save();o.beginPath();o.rect(0,0,W,H);o.rect(x,y,min(w,W-x),min(h,H-y));o.clip('evenodd');o.fillStyle='#000';o.fillRect(0,0,W,H);if(pop){o.globalCompositeOperation='lighten';o.drawImage(pop,0,0)}o.restore()}
const put=c=>o.drawImage(c,0,0),BW=[1,1,0,0],ONLY=[2,0,0,1]; // everything in black, white and red; everything but the hero
let LAST=-1;
function render(t){const n=min(401,max(0,floor(t*24+1e-4)));if(n===LAST)return;LAST=n;const f=1.5+n*1.25;o.globalAlpha=1;o.globalCompositeOperation='source-over';
 if(f<84)put(layer(0,shotA,f,LOOK.cross,f<24?{a:BW}:{}));                       // colour arrives with the first word
 else if(f<189)put(layer(0,shotB,f,LOOK.cross,f>=IN+1?{a:BW,m:ONLY}:{},true)); // the train takes it away again, all but yours
 else if(f<201)put(layer(0,shotG,f,LOOK.in,{a:BW,m:ONLY}));
 else if(f<271)put(layer(0,shotC,f,LOOK.in,{}));
 else if(f<391){const x=f>=B(22)&&f<B(22)+4;put(layer(0,shotD,f,LOOK.in,x?{a:[1,0,1,0]}:{a:BW,m:ONLY}))} // an instant of negative at the scream
 else if(f<489){const fr=f>=FREEZE?{a:[1,.2,0,.1],m:ONLY}:{};CLEAN=f>=CROSS+15;put(layer(0,shotE,f,LOOK.day,fr));if(abs(f-CROSS)<15){CLEAN=1;const c=layer(1,shotE,f,LOOK.day,fr),x=W*proj((f-CROSS)*CV,20,PZ)[0];CLEAN=0;if(x>0){o.save();o.beginPath();o.rect(0,0,x,H);o.clip();put(c);o.restore()}}}
 else put(layer(0,shotF,f,LOOK.night,{}));
 crop(f,f>=84&&f<189&&LAY[2][0]);caption(f)}
window.poses=f=>{stage(f<84?shotA:f<189?shotB:f<201?shotG:f<271?shotC:f<391?shotD:f<489?shotE:shotF,f);return[ME,IT,N[0],N[1]].map(b=>b.g.visible?b.m.map(m=>[...m.position.toArray().map(v=>v/U),...m.quaternion.toArray()]):null)};
window.render=render;window.DUR=402/24;window.ok=true;
