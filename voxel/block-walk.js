// Stiff-limbed block walk on a grey baseplate. 6 s seamless loop, 1 s per cycle. ?skin=file.png
import * as T from 'three';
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
const NL=14;for(let i=0;i<NL;i++){const l=new T.DirectionalLight('#fff3e2',3.7/NL),a=i*2.4,r=.72*Math.sqrt(i/NL);l.position.set(4.3+cos(a)*r,6.0+sin(a)*r*.7,4.9+sin(a)*r);l.target.position.set(0,.6,0);l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.radius=4;l.shadow.normalBias=.012;l.shadow.bias=-.0006;Object.assign(l.shadow.camera,{left:-2.6,right:2.6,top:2.6,bottom:-2.6,near:1,far:18});S.add(l,l.target)}
S.add(new T.HemisphereLight('#e6efff','#cfc9d8',2.35));
// baseplate
const c=document.createElement('canvas');c.width=c.height=1024;const g=c.getContext('2d');for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?'#b9bfca':'#b2b8c4';g.fillRect(i*512,j*512,512,512);g.strokeStyle='#979eae';g.lineWidth=5;g.strokeRect(i*512,j*512,512,512)}
const TILE=.9,tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.repeat.set(60,60);tx.anisotropy=16;
const plate=new T.Mesh(new T.PlaneGeometry(TILE*120,TILE*120),new T.MeshLambertMaterial({map:tx}));plate.rotation.x=-Math.PI/2;plate.receiveShadow=true;S.add(plate);
const bc=document.createElement('canvas');bc.width=bc.height=128;{const k=bc.getContext('2d'),r=k.createRadialGradient(64,64,4,64,64,64);r.addColorStop(0,'rgba(50,55,85,.5)');r.addColorStop(1,'rgba(50,55,85,0)');k.fillStyle=r;k.fillRect(0,0,128,128)}
const blob=()=>{const m=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(bc),transparent:true,depthWrite:false,fog:false}));m.rotation.x=-Math.PI/2;S.add(m);return m},blobs=[blob(),blob()];
// ---- skin pixels -> geometry: flat quads for layer 1, extruded blocks for layer 2
const img=await new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=q.get('skin')||'marlo-skin.png'});
const k=document.createElement('canvas');k.width=k.height=64;const kg=k.getContext('2d',{willReadFrequently:true});kg.drawImage(img,0,0);const D=kg.getImageData(0,0,64,64).data,PX=(u,v)=>{const i=(v*64+u)*4;return D[i+3]>127?[D[i],D[i+1],D[i+2]]:null};
const mat=new T.MeshLambertMaterial({vertexColors:true}),V=(a,b,c)=>new T.Vector3(a,b,c),RAISE=.042;
// seg: rows r0..r1 occupying y0(top)..y1(bottom), width w, depth d, z offset dz
function part(parent,[o,ov,pw,ph,pd],segs){const pos=[],nor=[],col=[],idx=[],C=new T.Color();
 const quad=(p,n,rgb)=>{const b=pos.length/3;p.forEach(v=>{pos.push(v.x,v.y,v.z);nor.push(n.x,n.y,n.z);col.push(rgb.r,rgb.g,rgb.b)});idx.push(b,b+1,b+2,b,b+2,b+3)};
 segs.forEach((s,si)=>{const[r0,r1,w,d,y0,y1,dz=0]=s,h=y0-y1,ym=(y0+y1)/2,X=V(1,0,0),Y=V(0,1,0),Z=V(0,0,1),n=v=>v.clone().negate();
  // face: [u offset, v offset, cols, rows, outward, right, down, half-out, width, height]
  const F=[[0,pd+r0,pd,r1-r0,n(X),Z,n(Y),w/2,d,h],[pd,pd+r0,pw,r1-r0,Z,X,n(Y),d/2,w,h],[pd+pw,pd+r0,pd,r1-r0,X,n(Z),n(Y),w/2,d,h],[2*pd+pw,pd+r0,pw,r1-r0,n(Z),n(X),n(Y),d/2,w,h],
   [pd,0,pw,pd,Y,X,Z,h/2,w,d,1],[pd+pw,0,pw,pd,n(Y),X,n(Z),h/2,w,d,2]];
  for(const[fu,fv,nc,nr,N,R,Dn,out,fw,fh,cap]of F)for(let i=0;i<nc;i++)for(let j=0;j<nr;j++){const ctr=V(0,ym,dz).addScaledVector(N,out),A=(a,b,e)=>ctr.clone().addScaledVector(R,(a/nc-.5)*fw).addScaledVector(Dn,(b/nr-.5)*fh).addScaledVector(N,e);
   let rgb;if(cap===1&&si>0||cap===2&&si<segs.length-1)rgb=PX(o[0]+pd+min(pw-1,i),o[1]+pd+(cap===1?r0:r1-1));else rgb=PX(o[0]+fu+i,o[1]+fv+j);
   const set=c=>C.setRGB(c[0]/255,c[1]/255,c[2]/255,T.SRGBColorSpace);
   if(rgb)quad([A(i,j,0),A(i,j+1,0),A(i+1,j+1,0),A(i+1,j,0)],N,set(rgb));
   if(cap&&(cap===1?si>0:si<segs.length-1))continue;const up=PX(ov[0]+fu+i,ov[1]+fv+j);if(!up)continue;set(up);
   // extend blocks at the outer columns/rows so neighbouring faces meet at the corner
   const e=RAISE,L=i===0?-e*nc/fw:0,Rr=i===nc-1?e*nc/fw:0,a0=i+L,a1=i+1+Rr,b0=j,b1=j+1;
   const has=(a,b)=>a>=0&&b>=0&&a<nc&&b<nr&&PX(ov[0]+fu+a,ov[1]+fv+b);
   quad([A(a0,b0,e),A(a0,b1,e),A(a1,b1,e),A(a1,b0,e)],N,C);
   if(!has(i-1,j))quad([A(a0,b0,0),A(a0,b1,0),A(a0,b1,e),A(a0,b0,e)],n(R),C);if(!has(i+1,j))quad([A(a1,b0,e),A(a1,b1,e),A(a1,b1,0),A(a1,b0,0)],R,C);
   if(!has(i,j-1))quad([A(a0,b0,0),A(a0,b0,e),A(a1,b0,e),A(a1,b0,0)],n(Dn),C);if(!has(i,j+1))quad([A(a0,b1,e),A(a0,b1,0),A(a1,b1,0),A(a1,b1,e)],Dn,C)}});
 const G=new T.BufferGeometry();for(const[nm,a]of[['position',pos],['normal',nor],['color',col]])G.setAttribute(nm,new T.Float32BufferAttribute(a,3));G.setIndex(idx);const m=new T.Mesh(G,mat);m.castShadow=m.receiveShadow=true;parent.add(m);return m}
const grp=(p,x,y,z)=>{const o=new T.Group();o.position.set(x,y,z);p.add(o);return o};
// own proportions: large head, short coat, mitts and boots that flare out
const LEG=.88,root=grp(S,0,0,0),body=grp(root,0,LEG,0);
part(body,[[16,16],[16,32],8,12,4],[[0,12,.74,.4,.88,0]]);
const head=grp(body,0,.88,0);part(head,[[0,0],[32,0],8,8,8],[[0,8,.88,.84,.84,0,.02]]);
const arms=[[1,[32,48],[48,48]],[-1,[40,16],[40,32]]].map(([s,o,v])=>{const a=grp(body,s*.532,.78,0);part(a,[o,v,4,12,4],[[0,9,.31,.34,.1,-.58],[9,12,.345,.375,-.58,-.82]]);return a});
const legs=[[1,[16,48],[0,48]],[-1,[0,16],[0,32]]].map(([s,o,v])=>{const a=grp(root,s*.186,LEG,0);part(a,[o,v,4,12,4],[[0,9,.362,.38,0,-.66],[9,12,.39,.46,-.66,-LEG,.03]]);return a});
function render(t){t=((t%DUR)+DUR)%DUR;const a=t*TAU,sw=sin(a),AL=.56,AA=.62;tx.offset.y=-t%1;   // 2 tiles per 1 s cycle
 const L=[-sw*AL,sw*AL],low=L.map(r=>{let m=9;for(const z of[-.2,.26])m=min(m,-LEG*cos(r)-z*sin(r));return m}),y=-min(...low);
 legs.forEach((l,i)=>{l.position.y=y;l.rotation.x=L[i]});body.position.y=y;
 arms.forEach((m,i)=>{const s=i?-1:1;m.rotation.set(s*sw*AA,0,s*(.045+.02*sin(a*2)))});
 head.rotation.set(.03+.015*sin(a*2+.6),0,0);
 blobs.forEach((b,i)=>{const z=-LEG*sin(-L[i])*-1,h=y+low[i];b.position.set(i?-.19:.19,.004+i*.001,-LEG*sin(L[i]));b.scale.set(.95,1.05,1);b.material.opacity=max(.15,.95-h*3.2)});
 cam.position.set(-4.0,1.75,5.35);cam.lookAt(-.08,1.27,0);gl.render(S,cam)}
window.render=render;window.ok=true;if(!q.has('r'))gl.setAnimationLoop(()=>render(performance.now()/1000));
