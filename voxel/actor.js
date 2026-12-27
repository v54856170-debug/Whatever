// The user's Minimummin9497 model as six SOLID parts: head, torso, two one-piece arms, two one-piece legs.
// No elbow joint at all; the knee is a filled, mitred bend, so there is never a seam or gap.
// Actor space: faces +z, 16 px = 1 unit. A pose is {p:[x,y,z] px of the hip joint, yaw, T,H,L,R:[yaw,pitch,roll], legs}.
import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export const U=1/16;const PIV={head:[0,24,0],torso:[0,12,0],R:[-5.5,22,0],L:[5.5,22,0],lR:[-2,12,0],lL:[2,12,0]};
const PART={Head:'head',Torso:'torso',Root:'torso',RightArm:'R',RightForearm:'R',LeftArm:'L',LeftForearm:'L',RightThigh:'lR',RightShin:'lR',LeftThigh:'lL',LeftShin:'lL'},SEAM={R:18,L:18,lR:6,lL:6};
export async function loadModel(url){const G=await new GLTFLoader().loadAsync(url),bag={};let tex;G.scene.updateMatrixWorld(true);const flip=new T.Matrix4().makeRotationY(Math.PI);
 G.scene.traverse(m=>{if(!m.isMesh)return;let b=m;while(b&&!PART[b.name])b=b.parent;const part=PART[b.name];tex=tex||m.material.map;let g=m.geometry.clone();for(const k of Object.keys(g.attributes))if(!['position','normal','uv'].includes(k))g.deleteAttribute(k);if(g.index)g=g.toNonIndexed();
  g.applyMatrix4(flip.clone().multiply(m.matrixWorld));const s=SEAM[part];
  if(s){const p=g.attributes.position,keep=[];for(let i=0;i<p.count;i+=3){let c=0;for(let j=0;j<3;j++)if(Math.abs(p.getY(i+j)/U-s)<.02)c++;g.computeBoundingBox();const z=g.boundingBox.getSize(new T.Vector3());if(!(c===3&&Math.min(z.x,z.y,z.z)>.15))keep.push(i,i+1,i+2)}
   const n=new T.BufferGeometry();for(const k of ['position','normal','uv']){const a=g.attributes[k],o=new Float32Array(keep.length*a.itemSize);keep.forEach((v,i)=>{for(let j=0;j<a.itemSize;j++)o[i*a.itemSize+j]=a.array[v*a.itemSize+j]});n.setAttribute(k,new T.BufferAttribute(o,a.itemSize))}g=n}
  const[x,y,z]=PIV[part];g.translate(-x*U,-y*U,-z*U);(bag[part]=bag[part]||[]).push(g)});
 tex.magFilter=tex.minFilter=T.NearestFilter;tex.generateMipmaps=false;tex.needsUpdate=true;const geo={};for(const k in bag)geo[k]=mergeGeometries(bag[k]);
 const lift=(g,a,b)=>{const im=tex.image,c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d');x.drawImage(im,0,0);const d=x.getImageData(0,0,c.width,c.height),p=d.data;for(let i=0;i<p.length;i+=4){const m=(p[i]+p[i+1]+p[i+2])/3;for(let j=0;j<3;j++){const v=m+(p[i+j]-m)*b;p[i+j]=255*Math.min(1,a+(1-a)*Math.pow(Math.max(0,v)/255,g))}}x.putImageData(d,0,0);const t=new T.CanvasTexture(c);t.flipY=tex.flipY;t.colorSpace=T.SRGBColorSpace;t.magFilter=t.minFilter=T.NearestFilter;t.generateMipmaps=false;return t};
 return{geo,tex,lift}}
const e3=new T.Euler(0,0,0,'YXZ'),q0=(o,a)=>o.quaternion.setFromEuler(e3.set(a[1],a[0],a[2],'YXZ')),v=(...a)=>new T.Vector3(...a);
export class Actor{
 constructor({geo,tex},scene,opt={}){this.g=new T.Group();this.mat=new T.MeshLambertMaterial({map:tex,emissiveMap:tex,emissive:'#000',alphaTest:.5});const M=(k,own)=>{const m=new T.Mesh(own?geo[k].clone():geo[k],this.mat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.layers.enable(1);return m};
  this.hip=new T.Group();this.torso=new T.Group();this.head=M('head');this.R=M('R');this.L=M('L');this.torso.add(M('torso'),this.head,this.R,this.L);this.hip.add(this.torso);this.lR=M('lR',1);this.lL=M('lL',1);this.g.add(this.hip,this.lR,this.lL);this.src={lR:geo.lR,lL:geo.lL};this.key={};scene.add(this.g);this.g.visible=false}
 // leg: hip joint + knee + foot points in px (actor space); straight if no knee is given
 leg(n,hip,knee,foot){const m=this[n],k=[...hip,...(knee||[]),...foot].map(a=>a.toFixed(3)).join();if(this.key[n]===k)return;this.key[n]=k;const S=this.src[n],P=S.attributes.position,N=S.attributes.normal,oP=m.geometry.attributes.position,oN=m.geometry.attributes.normal;
  const h=v(...hip).multiplyScalar(U),f=v(...foot).multiplyScalar(U),K=knee?v(...knee).multiplyScalar(U):h.clone().lerp(f,.5);
  const fr=(a,b)=>{const y=a.clone().sub(b).normalize();let x=v(1,0,0).addScaledVector(y,-y.x).normalize();return new T.Matrix4().makeBasis(x,y,x.clone().cross(y))};
  const A=fr(h,K),B=fr(K,f),Yt=v().setFromMatrixColumn(A,1),Ys=v().setFromMatrixColumn(B,1),Nb=Yt.clone().add(Ys).normalize(),p=v(),w=v();
  for(let i=0;i<P.count;i++){const d=P.getY(i)+6*U,cy=(P.getY(i-i%3)+P.getY(i-i%3+1)+P.getY(i-i%3+2))/3+6*U,up=d>1e-4||(Math.abs(d)<=1e-4&&cy>0),Q=up?A:B,Y=up?Yt:Ys;p.set(P.getX(i),d,P.getZ(i)).applyMatrix4(Q);const s=p.dot(Nb);if(Math.abs(d)<1e-4||(up?s<0:s>0))p.addScaledVector(Y,-s/Y.dot(Nb));p.add(K);oP.setXYZ(i,p.x,p.y,p.z);w.set(N.getX(i),N.getY(i),N.getZ(i)).applyMatrix4(Q);oN.setXYZ(i,w.x,w.y,w.z)}
  oP.needsUpdate=oN.needsUpdate=true}
 pose(o){const g=this.g;g.visible=true;g.position.set(o.x||0,o.y||0,o.z||0);g.rotation.set(0,o.yaw||0,0);const p=o.p||[0,12,0],drop=o.drop??2.6;this.hip.position.set(p[0]*U,p[1]*U,p[2]*U);q0(this.torso,o.T||[0,0,0]);
  const ho=o.ho||[0,0,0];this.head.position.set(ho[0]*U,(12+ho[1])*U,ho[2]*U);q0(this.head,o.H||[0,0,0]);const sh=o.sh||[0,0,0];this.R.position.set((-5.5+sh[0])*U,(10-drop+sh[1])*U,sh[2]*U);this.L.position.set(5.5*U,(10-drop)*U,0);
  if(o.qL)this.L.quaternion.copy(o.qL);else q0(this.L,o.L||[0,0,0]);if(o.qR)this.R.quaternion.copy(o.qR);else q0(this.R,o.R||[0,0,0]);
  const l=o.legs||{};this.leg('lR',[p[0]-2,p[1],p[2]],l.kR,l.fR||[p[0]-2,p[1]-12,p[2]]);this.leg('lL',[p[0]+2,p[1],p[2]],l.kL,l.fL||[p[0]+2,p[1]-12,p[2]])}
 skin(t){if(this.mat.map!==t){this.mat.map=this.mat.emissiveMap=t}}
 look(c,e,ei){this.mat.color.set(c);this.mat.emissive.set(e||'#000');this.mat.emissiveIntensity=ei||0}}
export const quat=a=>new T.Quaternion().setFromEuler(new T.Euler(a[1],a[0],a[2],'YXZ'));
// colour pass (MSAA) + normal/depth pass -> thin light edge lines like the original's
export class Post{
 constructor(gl,W,H,lw=1){this.gl=gl;const o={type:T.HalfFloatType,colorSpace:T.LinearSRGBColorSpace};this.C=new T.WebGLRenderTarget(W,H,{...o,samples:4});this.N=new T.WebGLRenderTarget(W,H,{...o,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
  this.nm=new T.ShaderMaterial({vertexShader:'varying vec3 n;varying float d;void main(){vec4 w=vec4(position,1.);vec3 o=normal;\n#ifdef USE_INSTANCING\nw=instanceMatrix*w;o=normalize(mat3(instanceMatrix)*o);\n#endif\nvec4 p=modelViewMatrix*w;n=normalMatrix*o;d=-p.z;gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec3 n;varying float d;void main(){gl_FragColor=vec4(normalize(n),d);}',side:T.FrontSide});
  this.m=new T.ShaderMaterial({uniforms:{c:{value:this.C.texture},n:{value:this.N.texture},px:{value:new T.Vector2(lw/W,lw/H)},k:{value:1},gain:{value:1.5},add:{value:new T.Vector3(.03,.03,.03)},mode:{value:0},dk:{value:.012},expo:{value:1}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
   fragmentShader:`varying vec2 u;uniform sampler2D c,n;uniform vec2 px;uniform float k,gain,dk,expo;uniform vec3 add;uniform int mode;
    vec3 s(vec3 x){x=clamp(x,0.,1.);return mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));}
    void main(){vec4 a=texture2D(c,u),m=texture2D(n,u);float e=0.;vec2 o[4];o[0]=vec2(1,0);o[1]=vec2(-1,0);o[2]=vec2(0,1);o[3]=vec2(0,-1);
     for(int i=0;i<4;i++){vec4 q=texture2D(n,u+o[i]*px);if(m.a>0.){float far=q.a<=0.?1.:step(dk*m.a/clamp(abs(m.z)*2.5,.03,1.)+.012,q.a-m.a);float nn=(q.a>0.&&abs(q.a-m.a)<.05*m.a)?smoothstep(.15,.4,1.-dot(m.xyz,q.xyz)):0.;e=max(e,max(far,nn));}else if(mode==1&&q.a>0.)e=1.;}
     a.rgb*=expo;a.rgb=a.rgb/(1.+max(vec3(0.),a.rgb-.72)*.62);vec3 r=s(a.rgb);
     if(mode==1){for(int i=0;i<4;i++){vec4 q=texture2D(c,u+o[i]*px);e=max(e,.85*smoothstep(.07,.2,length(s(q.rgb)-s(a.rgb)))*a.a*q.a);}vec3 b=vec3(e);gl_FragColor=vec4(b,1.);return;}
     r=mix(r,min(r*gain+add,vec3(1.)),e*k);gl_FragColor=vec4(r*a.a,a.a);}`,depthTest:false,depthWrite:false,transparent:true,blending:T.NoBlending,toneMapped:false});
  this.q=new T.Mesh(new T.PlaneGeometry(2,2),this.m);this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);this.cam=new T.Camera()}
 render(S,cam,edges=true){const gl=this.gl;gl.setRenderTarget(this.C);gl.clear();gl.render(S,cam);gl.setRenderTarget(this.N);gl.setClearColor(0,0);gl.clear();if(edges){const b=S.background,f=S.fog,sh=gl.shadowMap.autoUpdate;S.background=null;S.fog=null;S.overrideMaterial=this.nm;gl.shadowMap.autoUpdate=false;cam.layers.set(1);gl.render(S,cam);cam.layers.set(0);S.overrideMaterial=null;S.background=b;S.fog=f;gl.shadowMap.autoUpdate=sh}gl.setRenderTarget(null);gl.clear();gl.render(this.s,this.cam)}}
