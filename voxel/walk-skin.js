// Blank walk cycle on a baseplate. 8 s seamless loop: 10 cycles, 10 tiles, one camera orbit.
import * as T from 'three';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1920),H=+(q.get('h')||1080),DUR=8,CYC=.8,TAU=Math.PI*2;
const {sin,cos,acos,atan2,sqrt,max,min,hypot}=Math,cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)};
const gl=new T.WebGLRenderer({canvas:document.getElementById('out'),antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);
gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.1;
const S=new T.Scene();S.background=new T.Color('#bfe0ee');S.fog=new T.Fog('#bfe0ee',9,38);
const cam=new T.PerspectiveCamera(32,W/H,.1,200);
const sun=new T.DirectionalLight('#fff1d8',2.6);sun.position.set(4,8,5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-3,right:3,top:3,bottom:-3,near:1,far:20});sun.shadow.normalBias=.02;S.add(sun);
S.add(new T.HemisphereLight('#d8eeff','#a9bdb4',2.1));
// baseplate: plain tiles, slightly checkered, thin grooves
const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');
for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#62bfa3':'#59b599';g.fillRect(i*256,j*256,256,256);g.strokeStyle='#479b83';g.lineWidth=7;g.strokeRect(i*256,j*256,256,256)}
const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(50,50);tx.anisotropy=16;
const plate=new T.Mesh(new T.PlaneGeometry(100,100),new T.MeshLambertMaterial({map:tx}));plate.rotation.x=-Math.PI/2;plate.receiveShadow=true;S.add(plate);
// rig, faces +z
// the figure wears a standard 64x64 skin; ?skin=file.png swaps it
const img=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=q.get('skin')||'blank-skin.png'});
const UP=16;function skinTex(shut){const k=document.createElement('canvas');k.width=k.height=64*UP;const g=k.getContext('2d');g.imageSmoothingEnabled=false;g.fillStyle='#dedcd8';g.fillRect(0,0,k.width,k.height);g.drawImage(img,0,0,k.width,k.height);
 if(shut)for(const x of[10,13]){g.drawImage(img,x,10,1,1,x*UP,11*UP,UP,UP);g.fillStyle='#57515f';g.fillRect(x*UP,12*UP,UP,UP)}
 const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
const skin=new T.MeshLambertMaterial({map:skinTex(false)}),shut=new T.MeshLambertMaterial({map:skinTex(true)});
const grp=(p,x,y,z)=>{const o=new T.Group();o.position.set(x,y,z);p.add(o);return o};
// box textured from skin part at (u,v) sized (pw,ph,pd) pixels, using side rows r0..r1
function box(p,w,h,d,[u,v,pw,ph,pd],r0,r1,x,y,z){const geo=new T.BoxGeometry(w,h,d),uv=geo.attributes.uv,e=.5/UP,sy=v+pd+r0,sh=r1-r0;
 [[u+pd+pw,sy,pd,sh],[u,sy,pd,sh],[u+pd,v,pw,pd],[u+pd+pw,v,pw,pd],[u+pd,sy,pw,sh],[u+2*pd+pw,sy,pw,sh]].forEach(([a,b,c,f],i)=>{const X=[a+e,a+c-e],Y=[b+e,b+f-e];
  [[0,0],[1,0],[0,1],[1,1]].forEach(([m,n],k)=>uv.setXY(i*4+k,X[m]/64,1-Y[n]/64))});
 const o=new T.Mesh(geo,skin);o.castShadow=o.receiveShadow=true;o.position.set(x,y,z);p.add(o);return o}
const hips=grp(S,0,.86,0),torso=grp(hips,0,.02,0);box(torso,.66,.84,.42,[16,16,8,12,4],0,12,0,.4,0);
const head=grp(torso,0,.82,0),skull=box(head,1.0,.9,.9,[0,0,8,8,8],0,8,0,.45,0);
const L1=.44,L2=.4,ANK=.085;
const arms=[1,-1].map(s=>{const P=s>0?[32,48,4,12,4]:[40,16,4,12,4],a=grp(torso,s*.47,.7,0);box(a,.26,.48,.28,P,0,5,0,-.16,0);const f=grp(a,0,-.38,0);box(f,.25,.4,.27,P,5,9,0,-.14,0);const h=grp(f,0,-.32,0);box(h,.29,.26,.31,P,9,12,0,-.08,0);return{s,a,f,h}});
const legs=[1,-1].map(s=>{const P=s>0?[16,48,4,12,4]:[0,16,4,12,4],a=grp(S,s*.18,0,0);box(a,.31,.52,.32,P,0,6,0,-.2,0);const f=grp(a,0,-L1,0);box(f,.29,.44,.3,P,6,10,0,-.17,0);const n=grp(f,0,-L2,0);box(n,.33,.17,.46,P,10,12,0,0,.07);return{s,a,f,n}});
const ST=.6,STEP=.75; // stance share of the cycle; stance travel = speed*ST*CYC = 1.25*.48
function foot(p){p-=Math.floor(p);if(p<ST){const u=p/ST,roll=u<.16?-.32*(1-u/.16):.62*sm(.62,1,u);return{z:lerp(.32,-.28,u),y:ANK+max(0,sin(roll))*.26+max(0,-sin(roll))*.12,r:roll}}
 const u=(p-ST)/(1-ST),e=u*u*(3-2*u),e2=lerp(u,e,.75);return{z:lerp(-.28,.32,e2),y:lerp(ANK+.151,ANK+.038,sm(0,1,u))+sin(u*Math.PI)*.13,r:lerp(.62,-.32,sm(.05,.85,u))}}
function render(t){t=((t%DUR)+DUR)%DUR;const p=t/CYC,a=p*TAU;tx.offset.y=(-t/CYC/2)%1;
 // hips: lowest just after each contact, highest as the legs pass
 const bob=-cos(2*a-.75);hips.position.set(sin(a+.3)*.035,.852+bob*.026,0);hips.rotation.set(.045,cos(a)*-.1,-sin(a+.3)*.035,'YXZ');
 torso.rotation.set(.02+.02*sin(2*a-1),cos(a)*.24,sin(a+.3)*.05,'YXZ');head.rotation.set(-.05+.035*sin(2*a-1.7),cos(a)*-.13,-sin(a)*.03,'YXZ');torso.scale.y=1+bob*.012;
 legs.forEach((l,i)=>{const f=foot(p+i*.5),hy=hips.position.y,dy=f.y-hy,zz=f.z+(i?1:-1)*cos(a)*0,d=min(hypot(dy,zz),L1+L2-.002),k=acos(cl((L1*L1+L2*L2-d*d)/(2*L1*L2),-1,1)),h=acos(cl((L1*L1+d*d-L2*L2)/(2*L1*d),-1,1)),aim=atan2(-zz,-dy);
  l.a.position.set(l.s*.18+hips.position.x*.6,hy,0);l.a.rotation.x=aim-h;l.f.rotation.x=Math.PI-k;l.n.rotation.x=f.r-(aim-h)-(Math.PI-k)});
 arms.forEach((m,i)=>{const w=cos(a+i*Math.PI),lag=cos(a+i*Math.PI-.55);m.a.rotation.set(w*.62+.02,0,m.s*.07);m.f.rotation.x=-.32+lag*.24;m.h.rotation.x=cos(a+i*Math.PI-1)*.18});
 const bl=[1.9,5.3,5.55].reduce((v,b)=>max(v,1-Math.abs(t-b)/.09),0);skull.material=bl>.15?shut:skin;
 const th=t/DUR*TAU+.5;cam.position.set(sin(th)*6.3,1.75+.35*sin(th+.6),cos(th)*6.3);cam.lookAt(0,1.2,0);gl.render(S,cam)}
window.render=render;window.ok=true;if(!q.has('r'))gl.setAnimationLoop(()=>render(performance.now()/1000));
// expose ankle height/position for the foot-slide check
window.probe=t=>{render(t);S.updateMatrixWorld(true);return legs.map((l,i)=>{const v=new T.Vector3();l.n.getWorldPosition(v);const f=foot(t/CYC+i*.5),ph=(t/CYC+i*.5)%1;return[ph,v.z,v.y,f.z,f.y]})};
