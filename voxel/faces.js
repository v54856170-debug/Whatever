// "Faces": the user's Minimummin9497 model on a plain baseplate, acting sad, happy and excited. Nothing is added to the model or its skin:
// the body stands still, only the head moves, and the eye with the skin's own pixels and colours. At rest the texture is the skin, pixel for pixel.
// 1080 x 1920, 24 pictures a second, 14 s, loops. ?skin=layers shows the version with the extra Blockbench layers. f counts 30 a second, s_() turns seconds into f. render(t) is a pure function of time.
import * as T from 'three';import {loadModel} from './actor.js';import {Body,Post3,prepare,U} from './body3.js';
import {cl,lerp,sm,ss,rnd,track as trk,solve,REST} from './rig4.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1080),H=+(q.get('h')||1920),DUR=14,DRAFT=W<700,{min,max,round,abs,exp,sin,cos,PI,sqrt,log}=Math,s_=x=>x*30,V=(...a)=>new T.Vector3(...a);
const model=await loadModel((q.get('skin')||'all')+'.glb'),gl=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:true,premultipliedAlpha:true});gl.setSize(W,H,false);gl.setClearColor(0,0);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;
const S=new T.Scene(),cam=new T.PerspectiveCamera(26,W/H,.05,900),post=new Post3(gl,W,H),geo=prepare(model,false);post.C.samples=0;S.fog=new T.Fog('#dcebf6',18,95);
// ---------- the eye: 8 x 8 cells, a quarter of a skin pixel each
const SUB=8,FX=8,FY=8,skin0=model.lift(1,0,1).image,sg=skin0.getContext('2d',{willReadFrequently:true}),px=(x,y)=>[...sg.getImageData(x,y,1,1).data].slice(0,3);
const tcv=document.createElement('canvas');tcv.width=tcv.height=64*SUB;const tg=tcv.getContext('2d',{willReadFrequently:true});tg.imageSmoothingEnabled=false;tg.drawImage(skin0,0,0,64*SUB,64*SUB);const SKIN=new T.CanvasTexture(tcv);SKIN.flipY=false;SKIN.colorSpace=T.SRGBColorSpace;SKIN.magFilter=SKIN.minFilter=T.NearestFilter;SKIN.generateMipmaps=false;
const DARK=[px(FX+1,FY+5),px(FX+2,FY+5)],WHITE=px(FX+1,FY+6),IRIS=px(FX+2,FY+6),LID=[px(FX+3,FY+5),px(FX+3,FY+6)],OTHER=px(FX+5,FY+4),OLID=px(FX+4,FY+4);
const cell=(X,Y,x,y,c)=>{tg.fillStyle=`rgb(${c.join()})`;tg.fillRect((FX+X)*SUB+x*2,(FY+Y)*SUB+y*2,2,2)};
// o: open 0..1, arc: closed as a smile, slant: outer corner hangs, wide: opened further than usual, g: looks sideways
let LAST='';function eye({o,arc,slant,wide,g}){const id=[o,arc,slant,wide,g].map(v=>v.toFixed(3)).join();if(id===LAST)return;LAST=id;tg.drawImage(skin0,FX,FY,8,8,FX*SUB,FY*SUB,8*SUB,8*SUB);const k=1-cl(o),B=round(4+g);
 if(k>.01||slant>.01||wide>.01||abs(g)>.4)for(let x=0;x<8;x++){const u=(x+.5)/4-1,shut=4.4+arc*(1.5-3.6*(1-u*u))+slant*(-u*1.1+.4),L=round(lerp(0,shut,k)+slant*(1-k)*(1-u)*1.5),th=round(lerp(lerp(4,3,wide),2,k)),low=round(lerp(8+wide*2,shut+2,k*k));
  for(let y=0;y<(wide>.2?10:8);y++){let c;if(y<L)c=LID[y>>2]||LID[1];else if(y<L+th)c=DARK[x>>2];else if(y<low){const b=round(B-wide);c=x<b?WHITE:wide>.5&&y<7?DARK[1]:IRIS;if(wide>.55&&(x>b&&x<b+3&&y>th&&y<th+3||x===6&&y===8))c=WHITE}else if(y<8)c=LID[y>>2];else continue;cell(1,5,x,y,c)}}
 // the bit of the other eye that shows between the leaves closes with it
 if(k>.05)for(let x=0;x<4;x++)for(let y=0;y<round(k*3);y++)cell(5,4,x,y,OLID);SKIN.needsUpdate=true}
window.plain=()=>{const a=tg.getImageData(0,0,64*SUB,64*SUB).data,b=sg.getImageData(0,0,64,64).data;let n=0;for(let y=0;y<64*SUB;y++)for(let x=0;x<64*SUB;x++){const i=(y*64*SUB+x)*4,j=((y>>3)*64+(x>>3))*4;if(b[j+3]&&(a[i]!==b[j]||a[i+1]!==b[j+1]||a[i+2]!==b[j+2]))n++}return n};
// ---------- acting
const lids=(ks,f)=>{let v=ks[0][1];for(let i=1;i<ks.length;i++){const[t,x,d=.25]=ks[i];v=lerp(v,x,ss((f/30-t+d/2)/d))}return v};
const LOOKS=f=>({o:lids([[0,1],[.8,0,.14],[.96,1,.2],[2.1,.6,.7],[3.75,0,.4],[4.2,.52,.5],[5.05,0,.16],[5.3,1,.3],[5.85,0,.24],[8.6,0,.1],[8.95,1,.2],[12.5,0,.18],[13,1,.3],[13.45,0,.14],[13.61,1,.2]],f),
 arc:lids([[0,0],[5.65,1,.2],[8.85,0,.16],[12.35,1,.1],[13.1,0,.2]],f),slant:lids([[0,0],[2.1,1,.8],[5.05,0,.2]],f),wide:lids([[0,0],[9.1,1,.24],[12.42,0,.18]],f),g:lids([[0,0],[2.5,-1.6,.6],[4.5,1,.5],[5.05,0,.2]],f)});
// the body never moves; H: the head [yaw, pitch, roll]
const STAND={...REST,R:[-6.1,-2,.5,0],L:[6.1,-2,.5,0]},SW={e:'flow',d:15};
const act=trk([[1,{H:[0,0,0]}],
 // sad: the head sinks, turns away, a slow no
 [s_(2.3),{H:[7,14,-7]},{e:'drift',d:32}],[s_(3.3),{H:[-7,16,-4]},{e:'drift',d:28}],[s_(4.2),{H:[5,17,6]},{e:'drift',d:28}],
 // looks up: happy, swaying from side to side
 [s_(5.2),{H:[0,-3,0]},{e:'flow',d:15}],[s_(6),{H:[4,-2,10]},SW],[s_(6.7),{H:[-4,-2,-10]},SW],[s_(7.4),{H:[4,-2,10]},SW],[s_(8.1),{H:[-4,-2,-9]},SW],[s_(8.8),{H:[0,0,0]},{e:'calm',d:11}],
 // excited: a gasp, then it cannot keep still
 [s_(9.15),{H:[0,-9,0]},{e:'hit'}],[s_(9.75),{H:[0,-3,0]},{e:'calm',d:10}],[s_(12.55),{H:[0,1,8]},{e:'flow',d:14}],[s_(13.3),{H:[0,0,0]},{e:'drift',d:20}]],.5);
// ---------- the place: a grey baseplate with thin lines, blue sky
const tile=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#c6cbd6';g.fillRect(0,0,256,256);for(let y=0;y<2;y++)for(let x=0;x<2;x++)if((x+y)%2){g.fillStyle='#c3c9d4';g.fillRect(x*128,y*128,128,128)}g.fillStyle='#9aa2b4';for(const a of[0,128]){g.fillRect(a,0,2,256);g.fillRect(0,a,256,2)}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(150,150);t.anisotropy=16;return t})();
const FT={feet:{value:[V(),V()]}},floorM=new T.MeshLambertMaterial({map:tile});floorM.onBeforeCompile=s=>{Object.assign(s.uniforms,FT);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz*16.;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;uniform vec3 feet[2];').replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nfor(int i=0;i<2;i++){vec2 d=max(abs(vG.xz-feet[i].xz)-1.7,0.);float h=feet[i].y;float k=.5*exp(-dot(d,d)/(2.2+h*5.))/(1.+h*.8);reflectedLight.directDiffuse*=1.-k;reflectedLight.indirectDiffuse*=1.-k;}')};
const floor=new T.Mesh(new T.PlaneGeometry(300,300),floorM);floor.rotation.x=-PI/2;floor.position.set(.5,0,.5);floor.receiveShadow=true;S.add(floor);
const sky=new T.Mesh(new T.PlaneGeometry(1,1),new T.ShaderMaterial({uniforms:{hz:{value:.5},k:{value:1},a:{value:new T.Color('#7fb0ee')},b:{value:new T.Color('#b9d7f5')},c:{value:new T.Color('#dcebf6')}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.99999,1.);}',fragmentShader:'varying vec2 u;uniform vec3 a,b,c;uniform float hz,k;void main(){float y=clamp((u.y-hz)*k,0.,1.);gl_FragColor=vec4(y<.3?mix(c,b,smoothstep(0.,1.,y/.3)):mix(b,a,(y-.3)/.7),1.);}',depthWrite:false,depthTest:false}));sky.frustumCulled=false;sky.renderOrder=-9;S.add(sky);
S.add(new T.AmbientLight('#dfe8f6',1.55));const sun=new T.DirectionalLight('#fff3e2',2.5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-2.6,right:2.6,top:2.6,bottom:-2.6,near:.1,far:30});sun.shadow.bias=-.0006;sun.shadow.normalBias=.015;sun.shadow.radius=2;S.add(sun,sun.target);
const ME=new Body(geo,false,S);ME.id=1;const CUBE=[[.47,.46,.5],[.6,.62,.68],[.52,.51,.54],[.36,.39,.47],[.3,.31,.34],[.3,.33,.4]];CUBE.forEach((c,i)=>ME.u.cube.value[i].set(...c));
// ---------- camera: stands still, so only the head moves in the picture
let CAM={};function camera(f){const y=24.7,D=59,A=-7*PI/180,E=5*PI/180,h=Math.tan(cam.fov*PI/360);cam.position.set(D*sin(A)*cos(E)*U,(y+D*sin(E))*U,D*cos(A)*cos(E)*U);cam.lookAt(0,y*U,0);cam.updateMatrixWorld();CAM={p:cam.position.clone(),q:cam.quaternion.clone(),D};sky.material.uniforms.hz.value=.5+Math.tan(E)/h/2;sky.material.uniforms.k.value=h*2/.5}
function stage(f){const t=f/30,h=act(f).H,ex=sm(9.4,9.9,t)*(1-sm(11.9,12.4,t)),w=t*2*PI*2.1,sn=exp(-(((t-4.55)/.09)**2))+.7*exp(-(((t-4.8)/.09)**2)),b=t*2*PI/7;
 const H_=[h[0]+1.1*sin(b*2)+ex*5*sin(w*.5),h[1]+.9*sin(b*3+1)-4*sn+ex*4.2*sin(w),h[2]+.8*sin(b*2+2)+ex*7*sin(w*.5+.9)];
 ME.pose(solve({...STAND,H:H_})).skin(SKIN,'none',1);ME.u.spread.value=2;FT.feet.value[0].set(-2.1,0,0);FT.feet.value[1].set(2.1,0,0);camera(f)}
// ---------- picture: many looks averaged: soft edges, soft shadows, an open shutter
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},src=gl.domElement,out=document.getElementById('out');out.width=W;out.height=H;const o2=out.getContext('2d'),[bc,bx]=mk(W>>2,H>>2),N=post.m.uniforms;N.k.value=0;N.px.value.set(1/W,1/H);
window.render=t=>{const f=cl(t*30,0,DUR*30),n=+(q.get('n')||(DRAFT?5:12));eye(LOOKS(f));o2.globalCompositeOperation='source-over';for(let j=0;j<n;j++){stage(f+((j+.5)/n-.5)*.6);const r=sqrt((j+.5)/n),a=((j*7)%n)*2.39996;sun.position.set(5.2+cos(a)*r*.62,9.2,5.4+sin(a)*r*.62).add(sun.target.position.set(0,1,0));cam.setViewOffset(W,H,(rnd(j*3.3)-.5),(rnd(j*5.9)-.5),W,H);post.render(S,cam);cam.clearViewOffset();o2.globalAlpha=1/(j+1);o2.drawImage(src,0,0)}
 o2.globalAlpha=1;bx.filter=`blur(${W/120}px)`;bx.drawImage(out,0,0,bc.width,bc.height);bx.filter='none';o2.globalCompositeOperation='soft-light';o2.globalAlpha=.16;o2.drawImage(bc,0,0,W,H);o2.globalAlpha=1;o2.globalCompositeOperation='source-over'};
window.DUR=DUR;window.ok=1;if(!q.get('r')){const t0=performance.now();(function go(){render((performance.now()-t0)/1000%DUR);requestAnimationFrame(go)})()}
