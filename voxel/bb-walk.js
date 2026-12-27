// Baseplate shot of the Blockbench model. 1 s seamless loop.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1920),H=+(q.get('h')||1080),DUR=6,TAU=Math.PI*2,{sin,cos,min,max}=Math;
const gl=new T.WebGLRenderer({canvas:document.getElementById('out'),antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);
gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.toneMapping=T.NeutralToneMapping;gl.toneMappingExposure=1;
const S=new T.Scene(),HAZE='#dcecf6';S.fog=new T.Fog(HAZE,8,30);const cam=new T.PerspectiveCamera(27,W/H,.1,300);
// sky
S.add(new T.Mesh(new T.SphereGeometry(150,32,32),new T.ShaderMaterial({side:T.BackSide,fog:false,depthWrite:false,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 uniforms:{a:{value:new T.Color(HAZE)},b:{value:new T.Color('#7fb0f0')}},fragmentShader:`varying vec3 d;uniform vec3 a,b;void main(){float y=normalize(d).y;gl_FragColor=vec4(mix(a,b,smoothstep(.0,.2,y)),1.);
 #include <colorspace_fragment>
 }`})));
// soft sun: several jittered lights share the intensity, so shadows blur with distance
const NL=13;for(let i=0;i<NL;i++){const l=new T.DirectionalLight('#fff3e2',3.7/NL),a=i*2.4,r=.72*Math.sqrt(i/NL);l.position.set(4.3+cos(a)*r,6.0+sin(a)*r*.7,4.9+sin(a)*r);l.target.position.set(0,.6,0);l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.radius=4;l.shadow.normalBias=.012;l.shadow.bias=-.0006;Object.assign(l.shadow.camera,{left:-2.6,right:2.6,top:2.6,bottom:-2.6,near:1,far:18});S.add(l,l.target)}
S.add(new T.HemisphereLight('#e6efff','#cfc9d8',2.35));
// baseplate
const c=document.createElement('canvas');c.width=c.height=1024;const g=c.getContext('2d');for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#b9bfca':'#b2b8c4';g.fillRect(i*512,j*512,512,512);g.strokeStyle='#979eae';g.lineWidth=5;g.strokeRect(i*512,j*512,512,512)}
const TILE=.93,tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(60,60);tx.anisotropy=16;
const plate=new T.Mesh(new T.PlaneGeometry(TILE*120,TILE*120),new T.MeshLambertMaterial({map:tx}));plate.rotation.x=-Math.PI/2;plate.receiveShadow=true;S.add(plate);
const bc=document.createElement('canvas');bc.width=bc.height=128;{const k=bc.getContext('2d'),r=k.createRadialGradient(64,64,4,64,64,64);r.addColorStop(0,'rgba(50,55,85,.5)');r.addColorStop(1,'rgba(50,55,85,0)');k.fillStyle=r;k.fillRect(0,0,128,128)}
const blob=()=>{const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(bc),transparent:true,depthWrite:false,fog:false}));m.rotation.x=-Math.PI/2;S.add(m);return m},blobs=[blob(),blob()];
// ---- model + walk animation exported from Blockbench (blockbench-model/build.js). ?skin=marlo.glb | blank.glb
const G=await new GLTFLoader().loadAsync(q.get('skin')||'marlo.glb'),M=G.scene,root=new T.Group();root.add(M);S.add(root);
M.traverse(o=>{if(o.isMesh){const m=o.material.map;m.magFilter=T.NearestFilter;m.minFilter=T.NearestFilter;m.generateMipmaps=false;m.needsUpdate=true;o.material=new T.MeshLambertMaterial({map:m,alphaTest:.5});o.castShadow=o.receiveShadow=true;o.frustumCulled=false}});
const mix=new T.AnimationMixer(M);mix.clipAction(G.animations[0]).play();mix.setTime(0);M.updateMatrixWorld(true);
const bx=new T.Box3().setFromObject(M,true),K=2.62/(bx.max.y-bx.min.y);root.scale.setScalar(K);root.rotation.y=Math.PI;const KZ=-1,PXU=K*(bx.max.y-bx.min.y)/33;
function render(t){t=((t%1)+1)%1;tx.offset.y=-t%1;mix.setTime(t);const a=t*TAU,r=.5585*sin(a);
 blobs.forEach((b,i)=>{const z=(i?1:-1)*sin(r)*11*PXU*KZ;b.position.set((i?1:-1)*.2,.004+i*.001,z);b.scale.set(.85,1,1);b.material.opacity=.8});
 cam.position.set(-4.0,1.8,5.35);cam.lookAt(-.05,1.27,0);gl.render(S,cam)}
window.render=render;window.ok=true;if(!q.has('r'))gl.setAnimationLoop(()=>render(performance.now()/1000));
