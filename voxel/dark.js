// "Dark": one still picture of the user's Minimummin9497 model lying on a dark floor, blood behind it, the face behind a black box.
// Colour: everything sits in cold, nearly black teal; red, its opposite, is the only strong colour; pure black only on the box. The model and its skin are not changed.
// Light is gathered over many looks: a cold light through a tall window (moved a little each time: soft edges) and a dim sky from every direction (true soft shading where things touch).
import * as T from 'three';import {loadModel} from './actor.js';import {Body,prepare,U,PART} from './body3.js';import {rnd,cl,lerp,sm,solve,REST} from './rig4.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1080),H=+(q.get('h')||1920),NS=+(q.get('n')||16),{min,max,floor:fl,round,abs,exp,sin,cos,PI,hypot,sqrt}=Math,V=(...a)=>new T.Vector3(...a),num=(k,d)=>q.has(k)?+q.get(k):d;
const model=await loadModel('all.glb'),out=document.getElementById('out');out.width=W;out.height=H;
const gl=new T.WebGLRenderer({canvas:out,antialias:false,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFShadowMap;gl.toneMapping=T.NoToneMapping;gl.outputColorSpace=T.LinearSRGBColorSpace;
const S=new T.Scene(),cam=new T.PerspectiveCamera(28,W/H,.5,60);S.background=new T.Color(0);
// ---------- the avatar on its back; every part is let down until it touches the floor
const SK=new T.CanvasTexture(model.lift(1,0,1).image);SK.flipY=false;SK.colorSpace=T.SRGBColorSpace;SK.magFilter=SK.minFilter=T.NearestFilter;SK.generateMipmaps=false;
const geo=prepare(model,false),ME=new Body(geo,false,S);ME.skin(SK,'none',1);ME.u.spread.value=2;
const TURN=num('turn',-24)*PI/180,LAY=new T.Quaternion().setFromAxisAngle(V(0,1,0),TURN).multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),-PI/2));
const parts=solve({...REST,H:[num('hy',-12),num('hp',0),num('hr',13)],R:[-12.6,14.6,0,20],r:[.7,1.1,0],L:[13.2,1.2,0,-10],l:[.2,0,0],fR:[-3.1,0,0,16],fL:[5.4,.4,0,-24]}).map((p,i)=>{const v=V(p[0],p[1]-20,p[2]).applyQuaternion(LAY),Q=LAY.clone().multiply(new T.Quaternion(p[3],p[4],p[5],p[6])),A=geo[PART[i]].attributes.position,t=V();let lo=1e9;for(let k=0;k<A.count;k++)lo=min(lo,t.fromBufferAttribute(A,k).applyQuaternion(Q).y*16);return[v.x,-lo+.06,v.z,Q.x,Q.y,Q.z,Q.w]});
ME.pose(parts);
const at=(i,x,y,z)=>V(x,y,z).applyQuaternion(new T.Quaternion(...parts[i].slice(3))).add(V(...parts[i].slice(0,3)));
// ---------- floor: stone tiles drawn in the skin's own pixel size, damp in places
const n2=(x,y,s=0)=>{const i=fl(x),j=fl(y),a=(i,j)=>rnd(i*1.31+j*57.7+s*9.1),e=v=>v*v*(3-2*v),u=e(x-i),v=e(y-j);return lerp(lerp(a(i,j),a(i+1,j),u),lerp(a(i,j+1),a(i+1,j+1),u),v)},fbm=(x,y,s=0)=>(n2(x,y,s)*4+n2(x*2.1,y*2.1,s+1)*2+n2(x*4.3,y*4.3,s+2))/7;
const G=160,TL=16,groove=(x,y)=>{const r=fl(y/TL),o=(r&1)*8;return(((x+o)%TL)+TL)%TL===0||((y%TL)+TL)%TL===0};
const tex=(fn,srgb)=>{const c=document.createElement('canvas');c.width=c.height=G;const g=c.getContext('2d'),d=g.createImageData(G,G);for(let y=0;y<G;y++)for(let x=0;x<G;x++){const p=fn(x-G/2,y-G/2);d.data.set([...p.map(v=>cl(v,0,255)),255],(y*G+x)*4)}g.putImageData(d,0,0);const t=new T.CanvasTexture(c);t.magFilter=T.NearestFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=8;if(srgb)t.colorSpace=T.SRGBColorSpace;return t};
const stone=(x,y)=>{const r=fl(y/TL),o=(r&1)*8,cx=fl((x+o)/TL),t=rnd(cx*7.7+r*31.3),a=(((x+o)%TL)+TL)%TL,b=((y%TL)+TL)%TL;let v=56+t*16+(rnd(x*3.1+y*77.7)-.5)*15+(fbm(x/5,y/5,4)-.5)*36;if(groove(x,y))v=17+rnd(x+y*9.7)*10;else if(a===1||b===1)v+=11;else if(a===15||b===15)v-=12;return v};
const wet=(x,y)=>sm(.5,.68,fbm(x/13+3,y/13,7));
const fm=new T.MeshStandardMaterial({map:tex((x,y)=>{const v=stone(x,y)*(1-.3*wet(x,y));return[v*.74,v*1.0,v*1.1]},true),roughnessMap:tex((x,y)=>{const r=lerp(205,92,wet(x,y))+(rnd(x*5.3+y*3.9)-.5)*26+(groove(x,y)?30:0);return[r,r,r]}),roughness:1,metalness:0});
const FL=new T.Mesh(new T.PlaneGeometry(G*U,G*U),fm);FL.rotation.x=-PI/2;FL.receiveShadow=true;S.add(FL);
// ---------- blood: grows out from under head and chest, runs along the joints of the tiles. Raised by a third of a pixel, so its steps catch the light
const hd=at(0,0,4,0),ch=at(1,0,8,0),wa=at(1,0,1,0),side=V(cos(TURN),0,-sin(TURN));
const BL=[[hd.x+side.x*2,hd.z-1,11.5],[ch.x+side.x*5,ch.z+side.z*5,11.5],[ch.x-side.x*5,ch.z-side.z*5-1,9],[wa.x+side.x*6,wa.z+3,7.5],[hd.x-side.x*7,hd.z-3,6.5],[hd.x+side.x*10,hd.z-7,4.5]];
const field=(x,y,j=1)=>{let s=0;for(const[a,b,r]of BL){const d=hypot(x-a,y-b)/r;s+=exp(-d*d*1.15)}return s+(fbm(x/8,y/8,num('seed',11))-.5)*1.15+(fbm(x/2.6,y/2.6,15)-.5)*.24+(j&&groove(fl(x),fl(y))?.27*sm(.05,.4,s):0)},on=new Map(),key=(x,y)=>x+','+y;
for(let y=-60;y<60;y++)for(let x=-60;x<60;x++){const f=field(x+.5,y+.5);if(f>.5)on.set(key(x,y),f)}
// drops that flew off, fewer and smaller further out
for(let i=0;i<54;i++){const a=rnd(i*3.3)*2*PI,d=15+rnd(i*7.1)**1.6*17,x=round(ch.x+cos(a)*d*.95),y=round((hd.z+ch.z)/2+sin(a)*d*1.1),s=d<20&&rnd(i*9.7)>.8?2:1;for(let u=0;u<s;u++)for(let v=0;v<s;v++)if(!on.has(key(x+u,y+v)))on.set(key(x+u,y+v),.5+rnd(i)*.1)}
// the surface bends down towards the rim and ripples a little: only where it leans to the window does it flash
const slope=(x,y)=>{const g=(a,b)=>max(.3,min(1.1,field(x+a+.5,y+b+.5,0))),k=num('bend',.8),w=num('rip',.34),n=V(-(g(1,0)-g(-1,0))*k+(n2(x/2.7,y/2.7,31)-.5)*w,1,-(g(0,1)-g(0,-1))*k+(n2(x/2.7,y/2.7,37)-.5)*w).normalize();return[n.x,n.y,n.z]};
{const P=[],N=[],CO=[],h=.34,quad=(a,b,c,d,n,k)=>{for(const p of[a,b,c,a,c,d]){P.push(p[0]*U,p[1]*U,p[2]*U);N.push(...n);CO.push(...k)}};
 for(const[k]of on){const[x,y]=k.split(',').map(Number),t=sm(.42,1.4,field(x+.5,y+.5,0)),r=rnd(x*1.7+y*41.3),c=[lerp(.27,.06,t)*(.86+r*.28),lerp(.008,.002,t),lerp(.012,.004,t)];
  quad([x,h,y+1],[x+1,h,y+1],[x+1,h,y],[x,h,y],slope(x,y),c);const e=[c[0]*1.5,c[1],c[2]];
  if(!on.has(key(x-1,y)))quad([x,0,y],[x,0,y+1],[x,h,y+1],[x,h,y],[-1,0,0],e);if(!on.has(key(x+1,y)))quad([x+1,0,y+1],[x+1,0,y],[x+1,h,y],[x+1,h,y+1],[1,0,0],e);
  if(!on.has(key(x,y-1)))quad([x+1,0,y],[x,0,y],[x,h,y],[x+1,h,y],[0,0,-1],e);if(!on.has(key(x,y+1)))quad([x,0,y+1],[x+1,0,y+1],[x+1,h,y+1],[x,h,y+1],[0,0,1],e)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('color',new T.Float32BufferAttribute(CO,3));
 const m=new T.MeshPhysicalMaterial({vertexColors:true,roughness:num('ro',.3),metalness:0,specularIntensity:num('sp',.05)});
 const M=new T.Mesh(g,m);M.receiveShadow=true;M.castShadow=false;S.add(M)}
// ---------- light. The window is a real wall with two tall openings that only the light can see
const KEY=V(-3.4,6.2,-4.6).normalize(),sun=new T.DirectionalLight('#d6ecf0',num('key',4.6)),dome=new T.DirectionalLight('#3f8ea3',1);for(const[l,r]of[[sun,2.9],[dome,3.2]]){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:.1,far:24});l.shadow.bias=-.0007;l.shadow.normalBias=.012;S.add(l,l.target)}
sun.shadow.camera.left=sun.shadow.camera.bottom=-3.4;sun.shadow.camera.right=sun.shadow.camera.top=3.4;
const wall=new T.Group(),wm=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide}),pane=(x0,x1,y0,y1)=>{const m=new T.Mesh(new T.PlaneGeometry(x1-x0,y1-y0),wm);m.position.set((x0+x1)/2,(y0+y1)/2,0);m.castShadow=true;wall.add(m)};
{const w=num('ww',.85),h=num('wh',1.35),b=num('wb',.06),m=num('wm',0),y=num('wy',.3),o=6;pane(-o,-w,-o,o);pane(w,o,-o,o);pane(-w,w,h,o);pane(-w,w,-o,-h);pane(m-b,m+b,-h,h);pane(-w,w,h*y-b,h*y+b);wall.position.copy(KEY).multiplyScalar(5).add(V(num('wx',.1),0,num('wz',0)));wall.lookAt(wall.position.clone().add(KEY));wall.rotateZ(num('wr',-.35));S.add(wall)}
// the pool throws a little red back up on the body
[[hd.x+side.x*9,1.6,hd.z+1],[ch.x+side.x*10,1.6,ch.z+2],[ch.x-side.x*9,1.6,ch.z],[hd.x-side.x*8,1.6,hd.z-4]].forEach((p,i)=>{ME.u.lp.value[i].set(...p);ME.u.lc.value[i].set(.55,.02,.03).multiplyScalar(num('red',.13))});ME.u.cube.value.forEach(c=>c.set(.004,.009,.012));
// ---------- camera: from above, a little from the feet
const EL=num('el',77)*PI/180,D=num('d',114)*U,L=V(num('cx',.5)*U,0,num('cz',1.5)*U);cam.fov=num('fov',30);cam.position.set(L.x,L.y+sin(EL)*D,L.z+cos(EL)*D);cam.up.set(0,1,0);cam.lookAt(L);cam.rotateZ(num('roll',0)*PI/180);cam.updateProjectionMatrix();cam.updateMatrixWorld();
// ---------- gather, glow, grade
const RT=(w,h,t=T.FloatType,f=T.NearestFilter)=>new T.WebGLRenderTarget(w,h,{type:t,minFilter:f,magFilter:f,colorSpace:T.LinearSRGBColorSpace}),A=RT(W,H,T.HalfFloatType);let B0=RT(W,H),B1=RT(W,H);B0.depthBuffer=B1.depthBuffer=false;
const qs=new T.Scene(),qm=new T.Mesh(new T.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm);const qc=new T.Camera(),VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',mat=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:'varying vec2 u;'+f,depthTest:false,depthWrite:false}),pass=(m,t)=>{qm.material=m;gl.setRenderTarget(t);gl.render(qs,qc)};
const add=mat({a:{value:null},b:{value:null},k:{value:1}},'uniform sampler2D a,b;uniform float k;void main(){gl_FragColor=vec4(mix(texture2D(a,u).rgb,min(texture2D(b,u).rgb,vec3(6.)),k),1.);}');
const blur=mat({a:{value:null},d:{value:new T.Vector2()}},'uniform sampler2D a;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-12;i<=12;i++){float w=exp(-float(i*i)/50.);c+=texture2D(a,u+d*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}');
// the box: four corners laid over the face, tilted with the head, flat and dead black
const box=(()=>{const c=[num('bx0',-4.95),num('bx1',4.95)],r=[num('by0',-.4),num('by1',5.45)],p=[[c[0],r[0]],[c[1],r[0]],[c[1],r[1]],[c[0],r[1]]].map(([x,y])=>{const v=at(0,x,y,4.6).multiplyScalar(U).project(cam);return new T.Vector2((v.x*.5+.5)*W,(v.y*.5+.5)*H)});return p})();
const fin=mat({a:{value:null},g1:{value:null},g2:{value:null},bx:{value:box},R:{value:new T.Vector2(W,H)},ex:{value:num('ex',1.25)},c:{value:new T.Vector2(num('vx',.5),num('vy',.56))}},`uniform sampler2D a,g1,g2;uniform vec2 bx[4],R,c;uniform float ex;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec3 x=texture2D(a,u).rgb*.9+texture2D(g1,u).rgb*.10+texture2D(g2,u).rgb*.09;vec2 v=(u-c)*vec2(1.25,1.);float vg=1.-smoothstep(.22,.72,length(v))*.86;x*=ex*vg;
 // red keeps its full strength, everything else leans to teal
 float l=dot(x,vec3(.25,.6,.15)),m=max(x.g,x.b),red=smoothstep(.45,.85,(x.r-m)/(x.r+1e-4));x=mix(mix(vec3(l)*vec3(.80,1.03,1.12),x,.96),x*vec3(1.18,.75,.8),red);
 x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=clamp(x,0.,1.);x=mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));
 x=x+vec3(.004,.013,.018)*(1.-x);float gr=h(floor(gl_FragCoord.xy*1080./R.x))-.5;x+=gr*.022*(.35+1.3*sqrt(max(l,0.)));x+=(h(gl_FragCoord.xy+91.7)-.5)/255.;
 float d=1e9;for(int i=0;i<4;i++){vec2 p=bx[i],e=bx[(i+1)%4]-p,w=gl_FragCoord.xy-p;d=min(d,(e.x*w.y-e.y*w.x)/length(e));}x*=1.-clamp(d+.5,0.,1.);gl_FragColor=vec4(x,1.);}`);
const vdc=(i,b)=>{let r=0,f=1;while(i>0){f/=b;r+=f*(i%b);i=fl(i/b)}return r};
window.render=()=>{for(let j=0;j<NS;j++){const a=vdc(j+1,2),b=vdc(j+1,3),c=vdc(j+1,5),d=vdc(j+1,7),r=sqrt(a),t=b*2*PI,o=V(cos(t),0,sin(t));
  const e=V(0,1,0).cross(KEY).normalize(),g=KEY.clone().cross(e),k=sqrt(c)*num('soft',.02),w=d*2*PI;sun.position.copy(KEY).addScaledVector(e,cos(w)*k).addScaledVector(g,sin(w)*k).multiplyScalar(11);sun.target.position.set(0,0,0);
  const cy=max(.12,sqrt(1-a));dome.position.set(o.x*r,cy,o.z*r).normalize().multiplyScalar(10);dome.intensity=num('sky',.42);sun.updateMatrixWorld();dome.updateMatrixWorld();
  cam.setViewOffset(W,H,vdc(j+1,2)-.5,vdc(j+1,3)-.5,W,H);gl.setRenderTarget(A);gl.clear();gl.render(S,cam);cam.clearViewOffset();add.uniforms.a.value=B0.texture;add.uniforms.b.value=A.texture;add.uniforms.k.value=1/(j+1);pass(add,B1);[B0,B1]=[B1,B0]}
 const w=W>>2,h=H>>2,mkb=(src,w,h,s)=>{const p=RT(w,h,T.HalfFloatType,T.LinearFilter),z=RT(w,h,T.HalfFloatType,T.LinearFilter);blur.uniforms.a.value=src;blur.uniforms.d.value.set(s/w,0);pass(blur,p);blur.uniforms.a.value=p.texture;blur.uniforms.d.value.set(0,s/h);pass(blur,z);return z.texture};
 const s=W/1080,g1=mkb(B0.texture,w,h,.6*s),g2=mkb(g1,W>>3,H>>3,1.5*s);Object.assign(fin.uniforms.a,{value:B0.texture});fin.uniforms.g1.value=g1;fin.uniforms.g2.value=g2;pass(fin,null)};
window.ok=1;if(!q.get('r'))render();
