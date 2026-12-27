// The user's Minimummin9497 model as six solid parts that can be placed freely (position + quaternion per part, px units),
// lit by light that was measured on the original video, with blood / tear pixels painted on in body space.
import * as T from 'three';
export const U=1/16;export const FLOOR={value:-1e4};export const PART=['head','torso','R','L','lR','lL'];
const BOX=[[4,0,8,4],[4,0,12,2],[1.5,-10,2,2],[1.5,-10,2,2],[2,-12,0,2],[2,-12,0,2]];
// ---- blood map, read off the original's own pixels. rows top to bottom, columns left to right as seen when looking at the face
const PAL={d:'#650a06',k:'#200405',r:'#840d06',o:'#c9764c',p:'#e39c9b',m:'#7c1f10',b:'#2c3fe0'};
const E='....',e='...',Z='........';export const HERO={
 0:{F:[Z,Z,'.......d',Z,Z,Z,'dpdmoopp','kd.d....'],X:[Z,Z,'d.......',Z,Z,Z,Z,Z],x:[Z,Z,Z,Z,'....dk..',Z,'....d.kk','......kk']},
 1:{F:[Z,Z,Z,Z,'....ddr.','....ddr.','....rd..','..rr....','.r......','d.......',Z,Z],x:[E,E,E,E,E,E,E,E,E,'...d',E,E]},
 2:{F:[e,e,e,e,'..r',e,'..d','.dr','drr','rdd','kkd','kkk'],B:[e,e,e,e,e,'d..','d..','d.d','d.d','dkd','kkk','kkk'],x:[E,E,E,'.d..',E,'..d.','.kdd','kd.d','dddd','kdkd','kkdk','kkkk'],X:[E,E,E,E,'.d..',E,'dd..','dddd','dddd','dkdd','kkdk','kkkk'],y:['kkk','kkk','kkk','kkk']},
 3:{F:[e,e,e,e,'.r.',e,'r.k','r.k','kd.','krd','kkk','kkk'],B:[e,e,e,e,e,'d..','..d','ddd','d.d','ddd','kkd','kkk'],X:[E,E,E,E,E,'.d..','kd.d','kd.d','.ddd','ddkd','kkdk','kkkk'],x:[E,E,E,E,E,E,'d..d','d.dd','dddd','dkdd','kddk','kkkk'],y:['kkk','kkk','kkk','kkk']}};
const FACE='FBXxYy',CELL=16;
function decal(map,tears){const c=document.createElement('canvas');c.width=CELL*6*4;c.height=CELL*6*4;const g=c.getContext('2d'),q=4; // 4 samples per pixel, for the half-pixel tears
 for(const p in map)for(const f in map[p])map[p][f].forEach((r,y)=>[...r].forEach((k,x)=>{if(k==='.')return;g.fillStyle=PAL[k];g.fillRect((FACE.indexOf(f)*CELL+x)*q,(p*CELL+y)*q,q,q)}));
 if(tears){g.fillStyle=PAL.b;for(const x of[.5,6.75])g.fillRect(x*q,5.75*q,.75*q,.5*q)}
 const t=new T.CanvasTexture(c);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.magFilter=t.minFilter=T.NearestFilter;t.generateMipmaps=false;return t}
export const DECAL={none:decal({},0),tears:decal({},1),blood:decal(HERO,0),bloodTears:decal(HERO,1)};
// ---- geometry: tag every triangle with its part and whether it belongs to the outer layer; optional mirror image
const outer=(p,u,v)=>{u*=64;v*=64;return p==='head'?u>=32&&v<16:p==='L'?u>=48:p==='lL'?u<16:v>=32&&v<48};
export function prepare(model,mirror){const out={};PART.forEach((k,i)=>{const src=mirror?({R:'L',L:'R',lR:'lL',lL:'lR'})[k]||k:k,g=model.geo[src].clone(),P=g.attributes.position,N=g.attributes.normal,V=g.attributes.uv,n=P.count,tag=new Float32Array(n*2);
  for(let t=0;t<n;t+=3){const o=outer(src,(V.getX(t)+V.getX(t+1)+V.getX(t+2))/3,(V.getY(t)+V.getY(t+1)+V.getY(t+2))/3)?1:0;for(let j=0;j<3;j++){tag[(t+j)*2]=i;tag[(t+j)*2+1]=o}}
  if(mirror){for(let v=0;v<n;v++){P.setX(v,-P.getX(v));N.setX(v,-N.getX(v))}for(let t=0;t<n;t+=3)for(const A of[P,N,V])for(let j=0;j<A.itemSize;j++){const a=A.array[(t+1)*A.itemSize+j];A.array[(t+1)*A.itemSize+j]=A.array[(t+2)*A.itemSize+j];A.array[(t+2)*A.itemSize+j]=a}}
  g.setAttribute('tag',new T.BufferAttribute(tag,2));out[k]=g});return out}
const V3=()=>new T.Vector3();
export class Body{
 constructor(geo,mirror,scene){this.id=0;this.g=new T.Group();this.u={cube:{value:Array.from({length:6},V3)},lp:{value:Array.from({length:8},V3)},lc:{value:Array.from({length:8},V3)},dec:{value:DECAL.none},bx:{value:BOX.map(b=>new T.Vector4(...b))},mir:{value:mirror?-1:1},gain:{value:1},hot:{value:new T.Vector3()},spread:{value:.5},sun:{value:1},floor_:FLOOR,bias:{value:[0,0,0,0,0,0]}};
  this.mat=new T.MeshLambertMaterial({alphaTest:.5});this.mat.onBeforeCompile=s=>{Object.assign(s.uniforms,this.u);
   s.vertexShader=s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\n{vec4 v_=mvPosition;v_.z-=bias[int(tag.x+.5)]/16.;vec4 q_=projectionMatrix*v_;gl_Position.z=q_.z/q_.w*gl_Position.w;}').replace('#include <common>','#include <common>\nuniform float bias[6];attribute vec2 tag;varying vec2 vTag;varying vec3 vL,vLN,vW,vWN;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTag=tag;vL=position*16.;vLN=normal;vW=(modelMatrix*vec4(position,1.)).xyz*16.;vWN=mat3(modelMatrix)*normal;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vTag;varying vec3 vL,vLN,vW,vWN;uniform vec3 cube[6],lp[8],lc[8];uniform sampler2D dec;uniform vec4 bx[6];uniform float mir,gain,sun,floor_,spread;
vec4 blood(){int p=int(vTag.x+.5);if(p>3)return vec4(0.);if(mir<0.&&p>1)p=5-p;vec4 b=bx[p];vec3 L=vec3(vL.x*mir,vL.yz),n=vec3(vLN.x*mir,vLN.yz),a=abs(n);vec2 c,w;float f;
 if(a.z>.5){w=vec2(2.*b.x,b.z-b.y);c=vec2(n.z>0.?L.x+b.x:b.x-L.x,b.z-L.y);f=n.z>0.?0.:1.;}else if(a.x>.5){w=vec2(2.*b.w,b.z-b.y);c=vec2(n.x>0.?b.w-L.z:L.z+b.w,b.z-L.y);f=n.x>0.?2.:3.;}else{w=vec2(2.*b.x,2.*b.w);c=vec2(L.x+b.x,n.y>0.?L.z+b.w:b.w-L.z);f=n.y>0.?4.:5.;}
 c=clamp(c,vec2(.02),w-.02);return texture2D(dec,(vec2(f,float(p))*${CELL}.+c)/${CELL*6}.);}
vec3 lamp(vec3 N){vec3 s=N*N,E=vec3(0.),avg=vec3(0.);for(int i=0;i<6;i++)avg+=cube[i]/6.;vec3 m=avg*.3;
 E+=s.x*max(N.x>0.?cube[0]:cube[3],m)+s.y*max(N.y>0.?cube[1]:cube[4],m)+s.z*max(N.z>0.?cube[2]:cube[5],m);
 for(int i=0;i<8;i++){vec3 v=lp[i]-vW;float d2=dot(v,v);E+=lc[i]*max(dot(v,N),0.)/sqrt(d2)/(d2+9.)*100.;}return E;}`)
    
    .replace('#include <map_fragment>','if(vW.y<floor_)discard;\n#include <map_fragment>\n vec4 bl=blood();diffuseColor.rgb=mix(diffuseColor.rgb,bl.rgb*min(1.,1.05/gain),step(spread,bl.a));')
    .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\n reflectedLight.directDiffuse*=sun;reflectedLight.indirectDiffuse*=sun;reflectedLight.directDiffuse+=diffuseColor.rgb*lamp(normalize(vWN))*gain;')};
  this.m=PART.map(k=>{const m=new T.Mesh(geo[k],this.mat);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.layers.enable(1);m.onBeforeRender=(a,b,c,d,mt)=>{if(mt.uniforms&&mt.uniforms.bias){mt.uniforms.bias.value=this.u.bias.value;mt.uniforms.id.value=this.id;mt.uniformsNeedUpdate=true}};this.g.add(m);return m});this.g.visible=false;scene.add(this.g);this.mirror=mirror}
 // P: six parts [x,y,z,qx,qy,qz,qw] in px
 pose(P,ox=0,oy=0,oz=0){this.g.visible=true;this.m.forEach((m,i)=>{const p=P[i];m.position.set((p[0]+ox)*U,(p[1]+oy)*U,(p[2]+oz)*U);m.quaternion.set(p[3],p[4],p[5],p[6])});return this}
 // how far each part is pushed back in depth only (px): the crouch keeps the order head, hands, legs
 order(k,chest=3*k){this.u.bias.value=[0,chest,2.8*k,2.8*k,5*k,5*k];return this}
 // light: {cube:[6][3], pts:[[x,y,z,r,g,b]]} lamps sit in torso space
 light(l,k=1,l2=null,t=0,anchor=null){const t0=this.m[1],a2=anchor?{quaternion:new T.Quaternion(...anchor.slice(3)),position:new T.Vector3(...anchor.slice(0,3)).multiplyScalar(U)}:t0,mx=(a,b)=>a+(b-a)*t,C=this.u.cube.value;for(let i=0;i<6;i++)C[i].set(...[0,1,2].map(j=>(l2?mx(l.cube[i][j],l2.cube[i][j]):l.cube[i][j])*k));
  const S=[...l.pts.map(p=>[p,l2?1-t:1,t0]),...(l2?l2.pts.map(p=>[p,t,a2]):[])].sort((a,b)=>b[1]*(b[0][3]+b[0][4]+b[0][5])-a[1]*(a[0][3]+a[0][4]+a[0][5]));
  for(let i=0;i<7;i++){const s=S[i];if(!s){this.u.lc.value[i].set(0,0,0);continue}const p=s[0];this.u.lp.value[i].set(p[0],p[1],p[2]).applyQuaternion(s[2].quaternion).add(s[2].position.clone().multiplyScalar(16));this.u.lc.value[i].set(p[3],p[4],p[5]).multiplyScalar(k*s[1])}return this}
 // the warm glow on top of a bowed head: a small lamp just above the crown
 glow(k,c=[.13,.105,.065]){const h=this.m[0];this.u.lp.value[7].set(-.6,11.6,.6).applyQuaternion(h.quaternion).add(h.position.clone().multiplyScalar(16));this.u.lc.value[7].set(...c).multiplyScalar(k);return this}
 skin(t,d,gain=1){this.mat.map=t;this.u.dec.value=DECAL[d||'none'];this.u.gain.value=gain;return this}}
// colour pass (MSAA) + normal/depth pass. Lines: silhouettes everywhere, inner creases only on the big boxes, like the original's thin light outline
export class Post3{
 constructor(gl,W,H){this.gl=gl;const o={type:T.HalfFloatType,colorSpace:T.LinearSRGBColorSpace};this.C=new T.WebGLRenderTarget(W,H,{...o,samples:4});this.N=new T.WebGLRenderTarget(W,H,{...o,minFilter:T.NearestFilter,magFilter:T.NearestFilter});
  this.nm=new T.ShaderMaterial({uniforms:{fl:FLOOR,bias:{value:[0,0,0,0,0,0]},id:{value:0}},vertexShader:'uniform float bias[6];attribute vec2 tag;varying vec3 n;varying float d,o,wy;void main(){vec4 w=vec4(position,1.);vec3 q=normal;\n#ifdef USE_INSTANCING\nw=instanceMatrix*w;q=normalize(mat3(instanceMatrix)*q);\n#endif\nvec4 p=modelViewMatrix*w;wy=(modelMatrix*w).y*16.;n=normalMatrix*q;o=tag.y;float b_=bias[int(tag.x+.5)]/16.;d=-p.z+b_;gl_Position=projectionMatrix*p;p.z-=b_;vec4 q_=projectionMatrix*p;gl_Position.z=q_.z/q_.w*gl_Position.w;}',fragmentShader:'varying vec3 n;varying float d,o,wy;uniform float fl,id;void main(){if(wy<fl)discard;gl_FragColor=vec4((o>1.5?vec3(9.):o>.5?vec3(0.):normalize(n))+vec3(id*20.,0.,0.),d);}'});
  this.m=new T.ShaderMaterial({uniforms:{c:{value:this.C.texture},n:{value:this.N.texture},px:{value:new T.Vector2(1/W,1/H)},k:{value:1},gain:{value:1.5},add:{value:new T.Vector3(.03,.03,.03)},mode:{value:0},dk:{value:.02},step0:{value:.05},fa:{value:new T.Vector4(0,0,0,0)},fb:{value:new T.Vector4(0,0,0,0)},mk:{value:new T.Vector4(0,0,0,0)},mr:{value:new T.Vector4(0,0,.006,0)},asp:{value:W/H}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
   fragmentShader:`varying vec2 u;uniform sampler2D c,n;uniform vec2 px;uniform float k,gain,dk,step0;uniform vec3 add;uniform int mode;uniform vec4 fa,fb,mk,mr;uniform float asp;
    vec3 s(vec3 x){x=clamp(x,0.,1.);return mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));}
    // simple editing: fa works outside the mask, fb inside. x monochrome, y how much red survives it, z invert, w darken. mk = kind (1 circle/ring, 2 the figure with that number), centre, number; mr = outer radius, inner radius, pixel size, rim light
    float id=0.;vec4 nn_(vec2 p){vec4 t=texture2D(n,p);float i=floor((t.x+2.)/20.);t.x-=i*20.;if(p==u)id=i;return t;}
    vec3 ed(vec3 r,vec4 f){float l=dot(r,vec3(.3,.59,.11)),m=max(r.g,r.b),red=smoothstep(.12,.42,(r.r-1.7*m)/(r.r+.04))*smoothstep(.05,.14,r.r);l=mix(l,smoothstep(.02,.92,l),.7);r=mix(r,mix(vec3(l),r,red*f.y),f.x);r=mix(r,1.-r,f.z);return r*(1.-f.w);}
    vec3 cut(vec3 r){if(mk.x<.5)return ed(r,fa);float M=0.,g=0.;if(mk.x<1.5){vec2 p=(floor(vec2(u.x*asp,u.y)/mr.z)+.5)*mr.z-mk.yz;float d=length(p);M=step(d,mr.x)*step(mr.y,d);g=step(abs(d-mr.x),mr.z*.9)*mr.w;}else M=step(abs(id-mk.w),.5);return mix(ed(r,fa),ed(r,fb),M)+g;}
    void main(){vec4 a=texture2D(c,u),m=nn_(u);float e=0.;vec2 o[4];o[0]=vec2(1,0);o[1]=vec2(-1,0);o[2]=vec2(0,1);o[3]=vec2(0,-1);bool sk=dot(m.xyz,m.xyz)>.1,ln=m.x<5.;
     for(int i=0;i<4;i++){vec4 q=nn_(u+o[i]*px);if(m.a>0.&&!ln)continue;if(m.a>0.){float fz=sk?clamp(abs(m.z)*2.5,.05,1.):.5;float far=q.a<=0.?1.:step(dk*m.a/fz+step0,q.a-m.a);float nn=(sk&&q.a>0.&&dot(q.xyz,q.xyz)>.1&&q.x<5.&&abs(q.a-m.a)<.05*m.a)?smoothstep(.15,.4,1.-dot(m.xyz,q.xyz)):0.;e=max(e,max(far,nn));}else if(mode==1&&q.a>0.)e=1.;}
     vec3 r=s(a.rgb);
     if(mode==1){for(int i=0;i<4;i++){vec4 q=texture2D(c,u+o[i]*px);e=max(e,smoothstep(.10,.24,length(s(q.rgb)-s(a.rgb)))*a.a*q.a);}gl_FragColor=vec4(vec3(e),1.);return;}
     r=cut(mix(r,min(r*gain+add,vec3(1.)),e*k));gl_FragColor=vec4(r*a.a,a.a);}`,depthTest:false,depthWrite:false,transparent:true,blending:T.NoBlending,toneMapped:false});
  this.q=new T.Mesh(new T.PlaneGeometry(2,2),this.m);this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);this.cam=new T.Camera()}
 render(S,cam){const gl=this.gl;gl.setRenderTarget(this.C);gl.clear();gl.render(S,cam);gl.setRenderTarget(this.N);gl.clear();const f=S.fog,bg=S.background,sh=gl.shadowMap.autoUpdate;S.fog=S.background=null;S.overrideMaterial=this.nm;gl.shadowMap.autoUpdate=false;cam.layers.set(1);gl.render(S,cam);cam.layers.set(0);S.overrideMaterial=null;S.fog=f;S.background=bg;gl.shadowMap.autoUpdate=sh;gl.setRenderTarget(null);gl.clear();gl.render(this.s,this.cam)}}
