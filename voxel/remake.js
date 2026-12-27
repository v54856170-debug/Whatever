// Shot-for-shot remake of the user's own 16.77 s edit with their Minimummin9497 model (all.glb = every animation from the .bbmodel).
// render(t) is a pure function of time. Animation start times follow the original: 01-04 @0.53, 05/06 @4.67, 07 @9.0, 08 @13.0.
import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1440),H=+(q.get('h')||1080),DUR=503/30,{sin,cos,min,max,floor,exp,PI,abs,round}=Math;
const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)},eo=p=>1-(1-cl(p))**3,rnd=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-floor(s)};
const gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.toneMapping=T.NeutralToneMapping;
const S=new T.Scene(),cam=new T.PerspectiveCamera(40,W/H,.05,200),grp=()=>{const g=new T.Group();S.add(g);return g},basic=(c,o={})=>new T.MeshBasicMaterial({color:c,fog:false,...o});
// ---- actors: one merged mesh per bone + a slightly larger back-face shell that draws the thin outline
const NA=28,G=await new GLTFLoader().loadAsync('all.glb'),BN=['Root','Torso','Head','RightArm','RightForearm','LeftArm','LeftForearm','RightThigh','RightShin','LeftThigh','LeftShin'];let tex;
G.scene.updateMatrixWorld(true);for(const n of BN){const b=G.scene.getObjectByName(n),inv=b.matrixWorld.clone().invert(),gs=[],hs=[],rm=[];
 b.children.slice().forEach(c=>{if(BN.includes(c.name))return;c.traverse(m=>{if(!m.isMesh)return;tex=tex||m.material.map;let g=m.geometry.clone();for(const k of Object.keys(g.attributes))if(!['position','normal','uv'].includes(k))g.deleteAttribute(k);if(g.index)g=g.toNonIndexed();
   const M=inv.clone().multiply(m.matrixWorld);const h=g.clone();h.computeBoundingBox();const sz=h.boundingBox.getSize(new T.Vector3()),ce=h.boundingBox.getCenter(new T.Vector3()),p=h.attributes.position;for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)+Math.sign(p.getX(i)-ce.x)*.009,p.getY(i)+Math.sign(p.getY(i)-ce.y)*.009,p.getZ(i)+Math.sign(p.getZ(i)-ce.z)*.009);
   gs.push(g.applyMatrix4(M));if(min(sz.x,sz.y,sz.z)>.15)hs.push(h.applyMatrix4(M))});rm.push(c)});
 rm.forEach(c=>b.remove(c));if(gs.length)b.add(new T.Mesh(mergeGeometries(gs)));if(hs.length){const h=new T.Mesh(mergeGeometries(hs));h.userData.shell=1;b.add(h)}}
tex.magFilter=tex.minFilter=T.NearestFilter;tex.generateMipmaps=false;tex.needsUpdate=true;
const clip={};G.animations.forEach(a=>clip[a.name.slice(0,2)]=a);const P=[];
for(let i=0;i<NA;i++){const root=grp(),m=G.scene.clone(true),mat=new T.MeshLambertMaterial({map:tex,emissiveMap:tex,alphaTest:.5}),line=basic('#fff',{side:T.BackSide,fog:true});m.rotation.y=PI;root.add(m);const shells=[];
 m.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;if(o.userData.shell){o.material=line;shells.push(o)}else{o.material=mat;o.castShadow=o.receiveShadow=true}});P.push({root,mat,line,shells,mix:new T.AnimationMixer(m)})}
function put(i,a,t,x,y,z,ry,o={}){const p=P[i],c=clip[a];p.root.visible=true;p.root.position.set(x,y,z);p.root.rotation.set(0,ry,0);p.mix.stopAllAction();p.mix.clipAction(c).play();p.mix.setTime(cl(t,0,c.duration-.002));
 p.mat.color.set(o.c||'#fff');p.mat.emissive.set(o.e||'#000');p.mat.emissiveIntensity=o.ei||0;p.shells.forEach(s=>s.visible=!!o.ln);if(o.ln)p.line.color.set(o.ln)}
// ---- lights
const hemi=new T.HemisphereLight('#fff','#888',1);S.add(hemi);const key=new T.SpotLight('#fff',0,60,.62,.6,1);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0006;key.shadow.normalBias=.02;key.shadow.radius=3;S.add(key,key.target);
const L=[0,1,2].map(()=>{const l=new T.PointLight('#fff',0,7,1.6);S.add(l);return l}),pt=(i,c,n,x,y,z)=>{L[i].color.set(c);L[i].intensity=n;L[i].position.set(x,y,z)};
const light=(h,hs,hg,k=0,kc='#fff',kp=[0,8,4],kt=[0,0,0])=>{hemi.intensity=h;hemi.color.set(hs);hemi.groundColor.set(hg);key.intensity=k;key.castShadow=k>0;key.color.set(kc);key.position.set(...kp);key.target.position.set(...kt);L.forEach(l=>l.intensity=0)};
const sk=document.createElement('canvas');sk.width=4;sk.height=256;const sg=sk.getContext('2d'),st=new T.CanvasTexture(sk);st.colorSpace=T.SRGBColorSpace;S.background=st;let skKey='';
function sky(...c){const k=c.join();if(k===skKey)return;skKey=k;const g=sg.createLinearGradient(0,0,0,256);c.forEach((v,i)=>g.addColorStop(i/(c.length-1),v));sg.fillStyle=g;sg.fillRect(0,0,4,256);st.needsUpdate=true}
// ---- set A: flat pixel town at dusk (trees, stepped roofs, gates, reeds)
const town=grp();{const B=[],bx=(L,x,y,w,h)=>L.push(new T.PlaneGeometry(w,h).translate(x,y+h/2,0));
 const tree=(L,x,y,s,k)=>{bx(L,x,y,.22*s,1.2*s);bx(L,x,y+1.0*s,1.7*s,.75*s);bx(L,x+(k-.5)*.3*s,y+1.6*s,1.15*s,.65*s);bx(L,x-.75*s,y+1.25*s,.5*s,.5*s);bx(L,x+(k>.5?.8:-.6)*s,y+1.0*s,.45*s,.4*s)};
 const roof=(L,x,y,s)=>{bx(L,x,y,1.7*s,1.0*s);bx(L,x,y+.95*s,2.7*s,.34*s);bx(L,x,y+1.25*s,2.0*s,.34*s);bx(L,x,y+1.55*s,1.2*s,.36*s);bx(L,x,y+1.85*s,.45*s,.3*s)};
 const gate=(L,x,y,s)=>{bx(L,x-.65*s,y,.2*s,1.9*s);bx(L,x+.65*s,y,.2*s,1.9*s);bx(L,x,y+1.35*s,1.7*s,.18*s);bx(L,x,y+1.8*s,2.3*s,.26*s)};
 const reed=(L,x,y,n,s,k)=>{for(let i=0;i<n;i++){const h=(.45+rnd(k+i)*1.0)*s*(1-abs(i/n-.5)*1.1),X=x+(i-n/2)*.17*s;bx(L,X,y,.08*s,h);bx(L,X+(rnd(k+i+7)-.5)*.16*s,y+h,.08*s,.16*s)}};
 const flower=(L,x,y,s)=>{bx(L,x,y,.09*s,.8*s);bx(L,x,y+.7*s,.66*s,.36*s);bx(L,x,y+1.0*s,.4*s,.2*s);bx(L,x+.22*s,y+.25*s,.3*s,.09*s)};
 const lay=(z,c,f)=>{const L=[];f(L);const m=new T.Mesh(mergeGeometries(L),basic(c,{side:T.DoubleSide}));m.position.z=z;town.add(m)};
 lay(-24,'#c92bff',L=>{bx(L,0,-20,140,20.9);for(let i=0;i<52;i++){const x=(i-26)*2.15+rnd(i)*.8,k=rnd(i+90);k<.55?tree(L,x,.7,1.15+rnd(i+5)*.5,rnd(i+1)):k<.8?roof(L,x,.7,1.1+rnd(i+6)*.4):gate(L,x,.7,1.25)}});
 lay(-18,'#9a17ff',L=>{bx(L,0,-20,120,19.6);for(let i=0;i<36;i++)if(rnd(i+200)<.75)tree(L,(i-18)*2.6+rnd(i+30),-.5,1.0+rnd(i+8)*.55,rnd(i+2))});
 lay(-9,'#6f12e6',L=>{bx(L,0,-20,90,20.05);for(let i=0;i<20;i++){const x=(i-10)*2.9+rnd(i+60);rnd(i+70)<.6?reed(L,x,0,11,1.0,i*20):flower(L,x,0,.95)}});
 lay(-4.5,'#4a0fae',L=>{for(let i=0;i<13;i++){const x=(i-6)*3.4+rnd(i+160)*1.2;rnd(i+170)<.5?reed(L,x,-.1,12,.95,i*31):flower(L,x,-.1,.85)}});
 const g=new T.Mesh(new T.BoxGeometry(90,8,7),basic('#410f9c'));g.position.set(0,-4,-1.2);town.add(g)}
// ---- set F: misty garden made of blocks, hand-made 16x16 textures
const garden=grp();const px16=f=>{const c=document.createElement('canvas');c.width=c.height=16;const g=c.getContext('2d');for(let i=0;i<256;i++){const v=f(i%16,i>>4,i);if(v){g.fillStyle=v;g.fillRect(i%16,i>>4,1,1)}}const t=new T.CanvasTexture(c);t.magFilter=T.NearestFilter;t.minFilter=T.NearestMipmapLinearFilter;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t},gr3=(v,a=1,b=1,c=1)=>`rgb(${round(v*a)},${round(v*b)},${round(v*c)})`;
const tStone=px16((x,y,i)=>gr3(150+floor(rnd(floor(x/3)+floor(y/2)*9)*4)*16+rnd(i)*22-((y%8===0||(x+(y>7?5:0))%11===0)?34:0),.93,.92,1.05)),tLeaf=px16((x,y,i)=>rnd(i+3)<.16?null:gr3(105+floor(rnd(i+50)*4)*38)),tPlank=px16((x,y,i)=>gr3(170+rnd(i)*24-(y%4===0?55:0)));
const blocks=(map,list,o={})=>{const m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshLambertMaterial({map,...o}),list.length),d=new T.Object3D(),c=new T.Color();list.forEach(([x,y,z,col,sx=1,sy=1,sz=1],i)=>{d.position.set(x,y,z);d.scale.set(sx,sy,sz);d.updateMatrix();m.setMatrixAt(i,d.matrix);c.set(col).multiplyScalar(.88+rnd(i+x)*.24);m.setColorAt(i,c)});m.castShadow=!!o.sh;m.receiveShadow=true;m.frustumCulled=false;garden.add(m);return m};
{const st=[],lf=[],fl=[],tr=[];
 for(let z=6;z>-34;z--)for(let x=-15;x<=15;x++){const a=abs(x),h=a<=1?(z>0?-.12*z:0):a===2&&z>-3?-.62:z>1?-.28*((z-1)%3===0?2.2:1):0;st.push([x,h-.5-(z===0&&a<=1?0:.0),z,a<=1?'#c3bfe6':'#aaa6cf'])}
 for(const s of[-1,1])for(let x=2;x<16;x++)for(let z=0;z<4;z++){const top=1;for(let y=0;y<top;y++)lf.push([s*x,y+.5,-5.5-z,'#7da545']);if(z===0&&x>1)st.push([s*x,.12,-4.55,'#b6b2d8',1,.3,.7]);
   if(rnd(x*7+z*13+s*3)<.72){const n=x*3+z+s,Y=top;for(let k=0;k<3;k++)fl.push([s*x+(rnd(n+k*5)-.5)*.8,Y+.12+rnd(n+k)*.25,-5.5-z+(rnd(n+k*9)-.5)*.8,rnd(n+k*2)<.75?'#ff2e3c':'#ff7a86',.26,.24,.26])}}
 const T1=(x,z,h,k)=>{for(let y=0;y<h;y++)tr.push([x,y+.5,z,'#5a4a4c',.6,1,.6]);for(let i=0;i<24;i++){const a=rnd(k+i)*6.283,ly=rnd(k+i+40),r=(1-ly*.75)*1.55*Math.sqrt(rnd(k+i+80));lf.push([x+round(cos(a)*r*1.0),h-1.3+ly*3.6,z+round(sin(a)*r),'#4f7f55',1.05,1,1.05])}};
 for(const s of[-1,1]){[[3.8,-11.5,3,1],[8.0,-11,4,2],[12.5,-11.5,3,3],[2.9,-14.5,4,4],[6.4,-15,5,5],[10.6,-14,4,6],[3.2,-21,4,7],[7.5,-21,5,8],[12.5,-20,5,9]].forEach(([x,z,h,k])=>T1(s*x,z,h,k*91+s*17));
  for(let i=0;i<26;i++)lf.push([s*(1+rnd(i+500+s)*11),8.2+rnd(i+530)*1.3,-3-rnd(i+560)*9,'#5d8a66',1.4,.8,1.4])}
 const be=[];for(let i=0;i<9;i++){be.push([0,9.4+(i%2)*.4,-2-i*2.4,i%2?'#a8638f':'#6470b4',34,.28,.35]);be.push([(i-4)*3.6,9.9,-12,i%2?'#6470b4':'#a8638f',.3,.25,26])}
 blocks(tStone,st);blocks(tLeaf,lf,{alphaTest:.5,side:T.DoubleSide});blocks(null,fl);blocks(tPlank,tr);{const m=blocks(tPlank,be);m.material=basic('#fff',{map:tPlank});m.receiveShadow=false}}
const FOG=new T.Fog('#a8c3f4',6,30);
// ---- shots
const DARK='#8d6f78',GOLD='#ffe3a0';
const bell=(t,a,w)=>exp(-(((t-a)/w)**2));
function shotA(t){sky('#d21cff','#d92cff','#ef5cff','#f27bff','#f27bff');town.visible=true;const an=t-.53,b=cl(floor((t-.77)*2+1e-6),-1,7),fr=(t-.77)*2-b,on=b<0?0:b%4,dx=1.32,A=['01','02','03','04'];
 light(.72,'#ffe6ff','#7a4a9a');if(t>=.73)for(let i=0;i<4;i++){if(i>max(b,0))continue;const h=i===on;put(i,A[i],an,i*dx,0,0,0,h?{c:'#fff6da',e:GOLD,ei:.8+.45*exp(-fr*6),ln:'#fff3b8'}:{c:DARK,e:'#6a4a50',ei:.12,ln:'#8a6066'})}
 pt(0,'#ffe08a',3.0,on*dx+.1,.9,1.35);
 // wide and drifting right for beats 1-4, closer for 5-8, a push at the end; the opening is a tilted close-up of the town
 const x1=[.3,.75,1.75,2.75,1.05,1.3,2.15,2.75],e=eo(fr*3.2),cx=b<=0?lerp(-.1,.3,sm(.6,1.1,t)):lerp(x1[b-1],x1[b],b===4?1:e),z=b<4?6.1:lerp(5.1,4.9,(t-2.77)/2)-1.35*sm(4.3,4.62,t),y=b<4?1.42:1.36;
 const o=1-sm(.5,.72,t);return{p:[lerp(cx,cx-2+t*.5,o),lerp(y,2.4,o),z],l:[lerp(cx,cx-3+t*.5,o),lerp(y-.02,2.45,o),lerp(0,-3,o)],f:lerp(b<4?33:36,14-t*1.5,o),r:lerp(b>=0?.012*(b%2?1:-1)*(1-e):0,.15,o)}}
function rows(t,n,gap,sp,far){for(let i=0;i<n;i++){const k=i-far,h=k===0,d=1/(1+max(0,-k)*.16),dim=c=>'#'+new T.Color(c).multiplyScalar(d).getHexString();
  put(i,h?'05':'06',t-4.67+(h?0:-.0),k*sp,0,0,PI,h?{c:'#fff0e2',e:'#ffc79c',ei:.42,ln:'#ffd3a4'}:{c:dim('#a88a7a'),e:'#7a5a48',ei:.22*d,ln:dim('#7d5a46')});
  put(n+i,'06',t-4.67,k*sp,0,-gap,0,h?{c:'#fff0f4',e:'#ffc6d4',ei:.5,ln:'#ffe2e8'}:{c:dim('#a99ab4'),e:'#6a5c78',ei:.22*d,ln:dim('#75657f')})}}
const duo=(gap)=>{light(.55,'#e8dcff','#4a3038');pt(0,'#ffab70',3.6,.25,.75,1.05);if(gap>1.5)pt(1,'#ffc4d2',2.6,.5,1.0,-gap+1.05);else pt(1,'#ffc4d2',1.5,1.0,1.2,-.62)};
const shotB=t=>{const u=(t-4.6)/2.17;sky('#0e0c14','#120f18');rows(t,6,2.05,1.92,3);duo(2.05);return{p:[lerp(2.45,2.3,eo(u*2)),lerp(2.2,2.1,u),lerp(3.2,2.8,eo(u*2))],l:[.5,lerp(.92,.98,u),-.66],f:42,r:lerp(-.03,0,eo(u*2))}};
const shotC=t=>{const u=(t-6.77)/.9;sky('#050409','#070509');rows(t,14,2.05,1.62,8);duo(2.05);const e=eo(u*1.3),k=lerp(.72,1.25,e);return{p:[9.2*k,4.3*k,8.2*k],l:[.9,.35,-.6],f:40,r:.05}};
const shotD=t=>{const u=(t-7.67)/1.2,e=eo(u*1.5);sky('#0e0c14','#120f18');rows(t,5,1.12,1.62,2);duo(1.12);pt(2,'#ff9a58',2.2,-.7,1.1,.9);P[3].root.position.set(1.42,0,-.16);return{p:[lerp(1.95,1.8,e),lerp(.95,1.1,e),lerp(1.75,1.4,e)],l:[.36,lerp(1.2,1.27,e),-.22],f:48,r:lerp(-.09,.0,e)}};
function glowF(t,k=1){light(.34*k,'#ffe4ea','#80686a',17*k,'#ffdfe4',[.3,5.2,2.2],[0,.9,0]);pt(0,'#ffc796',4.6*k,0,lerp(.72,.42,sm(11.4,12.1,t)),1.05);pt(1,'#ffd9c8',1.8*k,.2,2.6,1.1)}
const camE=t=>{const a=eo((t-9)/.75),c=sm(11.45,12.5,t),d=sm(11.85,12.45,t),z=sm(11.95,12.7,t);return{p:[lerp(0,.12,c)-.05*sin((t-9)*.6),lerp(lerp(1.35,2.2,a),2.3,c),lerp(lerp(4.4,2.15,a)+.3*c,1.62,z)],l:[0,lerp(lerp(1.05,1.3,a),.72,d),lerp(.05,.22,d)],f:42,r:lerp(0,-.045,c)}};
function shotE(t){sky('#000','#000');glowF(t);put(0,'07',t-9,0,0,0,0,{c:'#fff6f6',e:'#ffcfc4',ei:.22,ln:'#ffe2d8'});const s=1-sm(9.15,9.6,t);if(s>0)for(let i=0;i<4;i++){const k=[-2,-1,1,2][i];put(1+i,'08',.1,k*1.95*(1+.35*(1-s)),0,0,0,{c:'#6a5058',ln:'#7a5a52'})}return camE(t)}
function shotF(t){const n=sm(13.36,13.74,t)**1.7,back=eo((t-13.33)/.75),push=max(0,(t-15.45)/1.32)**2.3,g=lerp(.015,1,n);garden.visible=true;S.fog=FOG;const mix=(a,b)=>'#'+new T.Color(a).lerp(new T.Color(b),n).getHexString();FOG.color.set(mix('#000','#a8c3f4'));sky(mix('#000','#6f7fc4'),mix('#000','#8fb0f2'),mix('#000','#cfe0ff'),mix('#000','#a8c3f4'));
 light(1.35*g,'#dfe8ff','#8d7fae',95*g,'#fff0e2',[4.5,8.5,6.5],[0,.3,-.5]);pt(0,'#ffb887',lerp(5.6,2.6,n),0,.55,1.1);if(n<.7)pt(1,'#ffd9c8',1.8*(1-n),.2,2.6,1.1);
 put(0,'07',t-9,0,0,0,0,{c:'#ffffff',e:'#ffeee2',ei:.22,ln:'#fff0dc'});for(let i=0;i<8;i++){const s=i%2?1:-1,d=1+floor(i/2);put(1+i,'08',t-13-(d-1)*.5+(s>0?.05:0),s*d*1.75,0,0,-s*.06,{c:mix('#1a1214','#f4eef0'),e:'#ffe6dc',ei:.12*n,ln:mix('#201612','#ffe6cc')})}
 const w={p:[0,1.62,6.3],l:[0,1.18,-1]},a=camE(t),f={p:[.0,1.12,2.55],l:[0,.86,0]},v=(k,j)=>lerp(lerp(a[k][j],w[k][j],back),f[k][j],cl(push));return{p:[0,1,2].map(j=>v('p',j)),l:[0,1,2].map(j=>v('l',j)),f:lerp(42,46,back),r:lerp(-.045,0,back)}}
const SH=[[0,4.6,shotA],[4.6,6.77,shotB],[6.77,7.67,shotC],[7.67,8.87,shotD],[8.87,9,shotE],[9,13.33,shotE],[13.33,99,shotF]];
// ---- post
const out=document.getElementById('out');out.width=W;out.height=H;const o=out.getContext('2d',{willReadFrequently:false}),mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},[bc,bx]=mk(W/4,H/4),[pc,pxx]=mk(W,H),[ec,ex]=mk(W,H);
function render(t){t=cl(t,0,DUR-.001);town.visible=garden.visible=false;S.fog=null;P.forEach(p=>p.root.visible=false);const s=SH.find(a=>t<a[1]-1e-6),c=s[2](t<9&&t>=8.87?9:t);
 cam.fov=c.f;cam.updateProjectionMatrix();cam.position.set(...c.p);cam.lookAt(...c.l);cam.rotateZ(c.r||0);gl.render(S,cam);const src=gl.domElement;
 const edge=t>=8.87&&t<8.985;let n=0;
 if(edge){ex.globalCompositeOperation='source-over';ex.drawImage(src,0,0);ex.globalCompositeOperation='difference';ex.drawImage(src,3,2);o.fillStyle='#000';o.fillRect(0,0,W,H);o.filter='grayscale(.6) brightness(2.6) contrast(1.5)';o.drawImage(ec,0,0);o.filter='none';ex.globalCompositeOperation='source-over'}
 else{n=0;for(const[a,k]of[[4.6,W/22],[6.77,W/44],[8.985,W/52]])if(t>=a-1e-6&&t<a+1)n=max(n,k*2**(-(t-a)/.165));
  if(n>1.6){n=round(n);const w=Math.ceil(W/n),h=Math.ceil(H/n);pxx.imageSmoothingEnabled=true;pxx.imageSmoothingQuality='high';pxx.clearRect(0,0,w,h);pxx.drawImage(src,0,0,w,h);o.imageSmoothingEnabled=false;o.drawImage(pc,0,0,w,h,0,0,w*n,h*n);o.imageSmoothingEnabled=true}else o.drawImage(src,0,0)}
 bx.globalCompositeOperation='source-over';bx.fillStyle='#000';bx.fillRect(0,0,W/4,H/4);bx.filter=`saturate(.4) brightness(.7) contrast(2) blur(${W/160}px)`;bx.drawImage(out,0,0,W/4,H/4);bx.filter='none';o.globalCompositeOperation='lighter';o.globalAlpha=n>1.6?.1:t<4.6?.1:t<13.6?.42:.14;o.drawImage(bc,0,0,W,H);o.globalAlpha=1;o.globalCompositeOperation='source-over';
 const v=o.createRadialGradient(W/2,H/2,H*.5,W/2,H/2,H*.9);v.addColorStop(0,'rgba(10,0,25,0)');v.addColorStop(1,'rgba(10,0,25,.32)');o.fillStyle=v;o.fillRect(0,0,W,H)}
window.render=render;window.DUR=DUR;window.ok=true;
