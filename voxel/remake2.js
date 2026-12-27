// One-to-one remake of the user's own 16.77 s edit with their Minimummin9497 model.
// Cameras, poses, town layers and cuts come from track.json (measured on the original, frame by frame). render(t) is a pure function of time.
import * as T from 'three';import {loadModel,Actor,Post,quat,U} from './actor.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1440),H=+(q.get('h')||1080),K=W/768,DUR=503/30,{sin,cos,min,max,floor,exp,PI,abs,round,sqrt}=Math;
const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)},eo=p=>1-(1-cl(p))**3,rnd=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-floor(s)},D2=PI/180;
const mixA=(a,b,p)=>a.map((v,i)=>lerp(v,b[i],p));
const TR=await(await fetch('track.json')).json(),model=await loadModel('all.glb');
const gl=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:true,premultipliedAlpha:true});gl.setSize(W,H,false);gl.setClearColor(0,0);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;
const TX=model.lift(.62,.10,.95),TD=model.lift(.55,.22,.6),TE_=model.lift(.80,.03,1.05),TN=model.lift(.62,.13,1.0);
const S=new T.Scene(),cam=new T.PerspectiveCamera(30,W/H,.05,200),post=new Post(gl,W,H,K*.55),P=Array.from({length:26},()=>new Actor(model,S));
const hemi=new T.HemisphereLight('#fff','#888',1),key=new T.DirectionalLight('#fff',0);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.1,far:30});key.shadow.bias=-.0004;key.shadow.normalBias=.012;key.shadow.radius=3;S.add(hemi,key,key.target);
const L=[0,1,2,3].map(()=>{const l=new T.PointLight('#fff',0,7,1.6);S.add(l);return l}),pt=(i,c,n,x,y,z,d=7)=>{L[i].color.set(c);L[i].intensity=n;L[i].position.set(x,y,z);L[i].distance=d};
const light=(h,hs,hg,k=0,kc='#fff',kd=[0,1,.5],at=[0,0,0])=>{hemi.intensity=h;hemi.color.set(hs);hemi.groundColor.set(hg);key.intensity=k;key.castShadow=k>0;key.color.set(kc);key.target.position.set(...at);key.position.set(at[0]+kd[0]*9,at[1]+kd[1]*9,at[2]+kd[2]*9);L.forEach(l=>l.intensity=0)};
const setCam=(c,fov)=>{cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(c[0],c[1],c[2]);cam.rotation.set(c[4],c[3],c[5],'YXZ')};
// piecewise tables: [[frame,[...]],...]
const tab=(t,f,ease=x=>x)=>{if(f<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(f<=t[i][0])return mixA(t[i-1][1],t[i][1],ease((f-t[i-1][0])/(t[i][0]-t[i-1][0])));return t[t.length-1][1]};
const cat=(t,f)=>{const n=t.length;if(f<=t[0][0])return t[0][1];if(f>=t[n-1][0])return t[n-1][1];let i=1;while(t[i][0]<f)i++;const[a,A]=t[max(0,i-2)],[b,B]=t[i-1],[c,C]=t[i],[d,Dd]=t[min(n-1,i+1)],u=(f-b)/(c-b),h=c-b;
 return B.map((v,j)=>{const m0=i>1?(C[j]-A[j])/(c-a)*h:C[j]-v,m1=i<n-1?(Dd[j]-v)/(d-b)*h:C[j]-v,u2=u*u,u3=u2*u;const lim=(m,s)=>s===0?0:abs(m)>3*abs(s)?3*s:m*s<0?0:m,s=C[j]-v;return(2*u3-3*u2+1)*v+(u3-2*u2+u)*lim(m0,s)+(-2*u3+3*u2)*C[j]+(u3-u2)*lim(m1,s)})};
const slerpT=(t,f)=>{if(f<=t[0][0])return t[0][1].clone();for(let i=1;i<t.length;i++)if(f<=t[i][0]){const u=(f-t[i-1][0])/(t[i][0]-t[i-1][0]);return t[i-1][1].clone().slerp(t[i][1],u*u*(3-2*u))}return t[t.length-1][1].clone()};
const Q=(y,p,r)=>quat([y*D2,p*D2,r*D2]);
// ================= shot A: flat town + four poses lighting up on the beat
const TC=['','#b61eff','#931afa','#6a11d3','#480e98'],TE=['','','#a52cff','#8f22f4','#6d18cc'],paths={};
for(const l of[1,2,3,4]){const p=new Path2D(),d=TR.poly[l];for(const poly of d.p){poly.map(([x,y])=>[x,y>d.g+30?y+3000:y]).forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath()}paths[l]={p,g:d.g}}
const townM=(l,f)=>{const a=TR.town[l],i=cl(f-1,0,a.length-1),k=floor(i);return k+1<a.length?mixA(a[k],a[k+1],i-k):a[k]};
function ground(o,f,ink){const m=townM(4,f);o.setTransform(m[0]*K,m[1]*K,-m[1]*K,m[0]*K,m[2]*K,m[3]*K);o.fillStyle=ink?'#fff':TC[4];o.fillRect(-3000,paths[4].g+.6,7000,1600);if(ink){o.fillStyle='#10102a';o.fillRect(-3000,paths[4].g,7000,1.6)}o.setTransform(1,0,0,1,0,0)}
function town(o,f,ink){for(const l of[0,1,2,3,4]){const m=townM(l||1,f);o.setTransform(m[0]*K,m[1]*K,-m[1]*K,m[0]*K,m[2]*K,m[3]*K);
  if(!l){if(ink){o.fillStyle='#fff';o.fillRect(-2000,-2000,5000,5000);continue}const g=o.createLinearGradient(0,-180,0,250);g.addColorStop(0,'rgb(196,22,252)');for(const[y,r,a,b]of TR.sky)g.addColorStop(cl((y+180)/430),`rgb(${r},${a},${b})`);o.fillStyle=g;o.fillRect(-2000,-2000,5000,5000);continue}
  o.fillStyle=ink?'#fff':TC[l];o.fill(paths[l].p,'evenodd');o.fillRect(-3000,paths[l].g+1,7000,1600);if(ink||TE[l]){o.strokeStyle=ink?'#10102a':TE[l];o.lineWidth=ink?1.6:.9;o.stroke(paths[l].p)}}
 o.setTransform(1,0,0,1,0,0)}
const BEAT=[24,39,54,69,84,99,114,129],HERO=[0,1,2,3,0,1,2,3];
const dhAt=(c,f)=>{const g=BEAT.map((b,i)=>[b+2,TR.A.dh[i][c]]).filter(x=>x[1].some(v=>abs(v)>1e-3));return g.length?tab(g,f,x=>x*x*(3-2*x)):[0,0,0,0]};
function shotA(f){let b=-1;BEAT.forEach((x,i)=>{if(f>=x-1e-3)b=i});const ca=TR.camA,i=cl(f-24,0,ca.length-1),k=floor(i);setCam(k+1<ca.length&&!BEAT.some(x=>x===k+25)?mixA(ca[k],ca[k+1],i-k):ca[k],30);
 light(.95,'#ffe9d8','#4a2c3c',2.5,'#ffefdc',[.32,1,.62],[.8,0,0]);if(b<0)return;const fr=(f-BEAT[b])/15,fl=exp(-fr*5);
 for(let c=0;c<4;c++){if(b<c)continue;const a=TR.A.ch[c],d=dhAt(c,f),h=c===HERO[b],st=[[2.6,-1.3,.0],[0,0,.9],[.4,-.4,.2],[.5,-.4,.35]][c];
  P[c].pose({x:a[0],z:a[1],yaw:a[2]+d[3],H:[a[3]+d[0],a[4]+d[1],a[5]+d[2]],ho:[a[6],a[7],a[8]],L:[a[9],a[10],a[11]],R:c===0?[0,-.16,-.05]:[a[13],a[14],a[15]],drop:TR.A.g[0],legs:{fR:[-2-st[2],0,st[0]],fL:[2+st[2],0,st[1]]}});
  P[c].skin(h?TX:TD);h?P[c].look('#fff6c4','#ffd850',1.15+.5*fl):P[c].look('#5a3c42','#3a2026',.32)}
 const a=TR.A.ch[HERO[b]];pt(0,'#ffd36a',2.2,a[0]+.1,1.0,a[1]+1.3,2.6)}
// ================= shots B/C/D: the two mirrored rows
const B=TR.B,sp=B.sp,WALK={fR:[-2.2,.15,3.7],fL:[2.2,.15,-3.7]},WALK2={fR:[-2.1,.15,-3.2],fL:[2.1,.15,3.2]};
function rows(f,lo,hi,reach=0,far=0){let n=0;for(let k=lo;k<=hi;k++){const h=k===0,dm=h?1:far?exp(-max(0,-k-1)*.40)*.8:1/(1+max(0,-k-1)*.1),dim=c=>'#'+new T.Color(c).multiplyScalar(dm).getHexString();
  const a=P[n++],hh=h?B.hH:[B.hH[0],...B.ch.slice(0,3)];a.pose({x:k*sp+(h?0:B.co[0]),z:h?0:B.co[1],yaw:PI+hh[0],H:hh.slice(1,4),ho:h?B.ho:[0,0,0],L:[0,.16,.06],R:[0,-.2-reach*1.1,-.06],drop:2.3,legs:WALK});
  a.skin(h?TX:TD);h?a.look('#fff0e0','#ffb070',.66):a.look(dim('#7d5a48'),dim('#5a3826'),.42);
  const p=P[n++],H3=h?[B.pt[3],B.pt[4],B.pt[5]]:B.ch.slice(3,6);p.pose({x:B.pt[0]+k*sp+(h?0:B.co[2]),z:B.pt[1]+(h?0:B.co[3]),yaw:h?B.pt[2]:0,H:H3,L:[0,-.16-reach*1.1,.06],R:[0,.14,-.06],drop:2.3,legs:WALK2});
  p.skin(h?TX:TD);h?p.look('#fff4f6','#ffc4d0',.62):p.look(dim('#8a7a8e'),dim('#55465e'),.42)}}
function rowLight(z){light(1.05,'#f4eaff','#8a5038',1.3,'#ffe6de',[.5,1,.55],[0,0,z/2]);pt(0,'#ffa460',4.2,.3,.75,.9*z/3,3.2);pt(1,'#ffb0b8',1.9,.3,.8,z+1.1,2.6)}
const bc=Object.keys(TR.Bcam).map(Number).filter(f=>f>=162).sort((a,b)=>a-b).map(f=>[f,TR.Bcam[f]]);
function shotB(f){let c=[...tab(bc,f)];if(f<162){const k=tab([[141,[1.5]],[144,[1.38]],[150,[1.13]],[156,[1.05]],[162,[1]]],f,x=>x*(2-x))[0]-1,d=8.6;c[0]+=sin(c[3])*cos(c[4])*d*k;c[1]-=sin(c[4])*d*k;c[2]+=cos(c[3])*cos(c[4])*d*k;c[3]-=1.7*D2*k*2;c[4]-=1.2*D2*k*2;c[5]-=.02*k}
 setCam(c,B.fov);rowLight(-3);rows(f,-3,2)}
const FC=[[204,[8.5,6.3,11.7,34.2*D2,-18.9*D2,3.1*D2]],[208,[11.9,7.8,16.3,35.1*D2,-17.8*D2,2.2*D2]],[214,[13.2,9.0,18.2,34.9*D2,-19.1*D2,2.3*D2]],[234,[13.9,9.45,19.2,34.8*D2,-19.2*D2,2.1*D2]]];
function shotC(f){setCam(cat(FC,f),30);rowLight(-3);rows(f,-7,5,sm(218,234,f),1)}
const DD=TR.D,dc=[[235,DD.cam[0]],...Object.keys(TR.Dcam).map(Number).filter(f=>f>=245).sort((a,b)=>a-b).map(f=>[f,TR.Dcam[f]])];
function shotD(f){setCam(cat(dc,f),DD.fov);const u=eo((f-235)/13),dh=DD.dh,h=DD.ch[0],p=DD.ch[1],c=DD.ch[2],mx=(a,b)=>mixA(a,b,u),dir=a=>new T.Vector3(0,-1,0).applyQuaternion(quat(a)),aim=(a,w)=>new T.Quaternion().setFromUnitVectors(new T.Vector3(0,-1,0),dir(a)).multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),w)),qa=aim(DD.R[0],.35),qb=aim(DD.R[1],.35),R=qa.clone().slerp(qb,u),mir=R.clone();mir.y*=-1;mir.z*=-1;
 light(.95,'#f6eaf8','#a05c3c',1.0,'#ffe6de',[.5,1,.55],[0,0,-.8]);pt(0,'#ff8f45',3.4,.25,.7,-.62,2.4);pt(1,'#ff9a60',1.5,-.7,1.1,.9,2.2);pt(2,'#ff9fae',.9,.5,1.35,-1.0,1.8);
 P[0].pose({x:h[0],z:h[1],yaw:PI+h[2],T:[0,h[3],h[4]],H:mixA(h.slice(5).map((v,i)=>v+dh[0][0][i]),h.slice(5).map((v,i)=>v+dh[1][0][i]),u),L:DD.L,qR:R,sh:DD.sh,drop:DD.drop,legs:{fR:[-2.2,.2,3.8],fL:[2.2,.2,-3.6]}});P[0].look('#fff0e0','#ffb070',.62);
 P[1].pose({x:p[0],z:p[1],yaw:p[2],T:[0,p[3],p[4]],H:mixA(p.slice(5).map((v,i)=>v+dh[0][1][i]),p.slice(5).map((v,i)=>v+dh[1][1][i]),u),R:[0,.2,-.08],qL:mir,drop:DD.drop,legs:{fR:[-2.1,.4,-4],kL:[2.2,6.6,4.6],fL:[2.2,.4,4.2]}});P[1].look('#fff4f6','#ffc4d0',.52);
 P[2].pose({x:c[0],z:c[1],yaw:PI+c[2],T:[0,c[3],c[4]],H:c.slice(5),drop:DD.drop,legs:WALK});P[2].skin(TD);P[2].look('#7a5441','#5a3626',.4);
 P[3].skin(TD);P[3].pose({x:-2.95,z:-1.0,yaw:0,H:[-.1,-.2,0],drop:DD.drop,legs:WALK2});P[3].look('#8a7a8e','#55465e',.42);}
// ================= shot E: front, arms out at the camera, crouch
const EQ=TR.E.fr.map((f,i)=>[f,TR.E.q[i]]),deg=(y,p,r)=>[y*D2,p*D2,r*D2];
const EC=[[271,[.05,1.72,6.75,1.4*D2,-3.1*D2,.3*D2]],[272,[.05,1.75,4.5,1.4*D2,-3.6*D2,.3*D2]],[274,[.05,1.77,3.66,1.4*D2,-3.8*D2,.4*D2]],[276,[.05,1.78,3.22,1.5*D2,-4.1*D2,.4*D2]],[280,[.05,1.80,2.95,1.5*D2,-4.8*D2,.5*D2]],...EQ.filter(e=>e[0]<404).map(([f,v])=>[f,v.slice(0,6)])];
const EH=[[272,[0,0,0]],[280,deg(.3,3,.5)],...EQ.filter(e=>e[0]<404).map(([f,v])=>[f,v.slice(9,12)])],EB=[[272,[12,0,0]],...EQ.filter(e=>e[0]<404).map(([f,v])=>[f,v.slice(6,9)])];
const hangL=Q(0,-3,5),hangR=Q(0,-3,-5),TQ=28.3*D2,down=(x,y,z)=>new T.Quaternion().setFromUnitVectors(new T.Vector3(0,-1,0),new T.Vector3(x,y*cos(TQ)+z*sin(TQ),-y*sin(TQ)+z*cos(TQ)).normalize()),sqL=down(-.40,-.86,.30),sqR=down(.40,-.86,.30),knL=down(-.42,-.46,.78),knR=down(.42,-.46,.78),e351=EQ.find(e=>e[0]===351)[1],e326=EQ.find(e=>e[0]===326)[1],qa=(v,i)=>quat(v.slice(i,i+3));
const EL=[[280,hangL],[297,Q(-4,-90,4)],[326,qa(e326,12)],[340,qa(e326,12)],[351,qa(e351,12)],[355,qa(e351,12)],[360,knL],[367,sqL]],ER=[[280,hangR],[297,Q(4,-90,-4)],[326,qa(e326,15)],[340,qa(e326,15)],[351,qa(e351,15)],[355,qa(e351,15)],[360,knR],[367,sqR]];
function crouch(p,cr,side=1){ // foot/knee points for a crouch amount 0..1; feet stay on the ground
 const kx=lerp(2,3.9,cr),ky=6*lerp(1,1.02,cr),dy=p[1]-ky,dz=sqrt(max(0,36-dy*dy-(kx-2)**2));if(cr<.004)return{};const z=p[2]+dz;return{kR:[-kx,ky,z],fR:[-lerp(2,2.25,cr),0,z+.3*cr],kL:[kx,ky,z],fL:[lerp(2,2.25,cr),0,z+.3*cr]}}
const poseE=f=>{const b=cat(EB,f),cr=cl((12-b[0])/9.6);return{p:[0,b[0],b[1]],T:[0,b[2],0],H:cat(EH,f),qL:slerpT(EL,f),qR:slerpT(ER,f),drop:2.3,legs:crouch([0,b[0],b[1]],cr),cr}};
const tear=[-1,1].map(s=>{const m=new T.Mesh(new T.BoxGeometry(1.05*U,.55*U,.35*U),new T.MeshBasicMaterial({color:'#2338d8'}));m.userData.s=s;P[0].head.add(m);return m});
function glow(k,cr){light(.95*k,'#ffeaf0','#a86c56',3.6*k,'#ffdde4',[.12,1,.42],[0,.8,0]);pt(0,'#ffcfa4',lerp(4.2,.9,cr)*k,0,lerp(.78,.62,cr),lerp(.75,.9,cr),1.9);pt(1,'#ffe0d0',.7*k,.12,lerp(2.35,1.5,cr),lerp(.75,.7,cr),1.0)}
function shotE(f){setCam(cat(EC,f),TR.E.fov);const p=poseE(f);glow(1,p.cr);P[0].pose(p);P[0].skin(TE_);P[0].look('#fff6f6','#ffb0a0',.16);if(f<281)for(const k of[-2,-1,1,2]){const a=P[k+3];a.pose({x:k*sp,L:[0,-.05,.06],R:[0,-.05,-.06],drop:2.3});a.skin(TD);a.look('#6d5054','#4a3030',.3)}
 const s=sm(334,336,f)*(1-sm(347,350,f));tear.forEach(m=>{m.visible=s>.02;m.position.set(m.userData.s*2.5*U,lerp(2.0,1.3,sm(334,347,f))*U,4.25*U)})}
// ================= shot F: misty garden
const garden=new T.Group();S.add(garden);const px16=(f,n=16)=>{const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');for(let i=0;i<n*n;i++){const v=f(i%n,floor(i/n),i);if(v){g.fillStyle=v;g.fillRect(i%n,floor(i/n),1,1)}}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.NearestFilter;t.minFilter=T.NearestMipmapLinearFilter;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const g3=(v,a=1,b=1,c=1)=>`rgb(${round(v*a)},${round(v*b)},${round(v*c)})`;
const tGrav=px16((x,y,i)=>{const a=rnd(floor((x+y%3)/3)*7+y*31),b=rnd(i*1.7);return g3(118+floor(a*4)*13+b*10-(a<.12?20:0),1.0,.97,1.13)},32),tLeaf=px16((x,y,i)=>{const r=rnd(i+3);return r<.15?null:g3(r<.34?62:96+floor(rnd(i+50)*4)*36)}),tHedge=px16((x,y,i)=>{const r=rnd(i+703);return g3(r<.2?52:104+floor(rnd(i+750)*4)*30)}),tPlank=px16((x,y,i)=>g3(168+rnd(i)*26-(y%4===0?52:0)));tGrav.repeat.set(1,1);
const uvBox=(sx,sy,sz)=>{const g=new T.BoxGeometry(sx,sy,sz),u=g.attributes.uv;for(let i=0;i<24;i++){const f=floor(i/4),a=f<2?sz:sx,b=f===2||f===3?sz:sy;u.setXY(i,u.getX(i)*a*.5,u.getY(i)*b*.5)}return g};
const mGrav=new T.MeshLambertMaterial({map:tGrav,color:'#f4ecff'});
const slab=(x0,x1,y0,y1,z0,z1,c='#fff')=>{const m=new T.Mesh(uvBox(x1-x0,y1-y0,z1-z0),c==='#fff'?mGrav:new T.MeshLambertMaterial({map:tGrav,color:c}));m.position.set((x0+x1)/2,(y0+y1)/2,(z0+z1)/2);m.receiveShadow=true;m.castShadow=true;m.layers.enable(1);garden.add(m)};
slab(-.5,.5,-1.2,0,-1.0,.32);slab(-1.02,1.02,-1.2,-.33,.32,3.25);slab(-40,40,-2,-1.05,-8,9,'#a9a2d0');
for(const s of[-1,1]){const S2=(a,b,...r)=>slab(min(s*a,s*b),max(s*a,s*b),...r);S2(1.08,9,-1.2,0,-2.6,1.3);S2(9.3,30,-1.2,0,-4,1.8);S2(1.75,3.5,-1.3,-.5,1.75,4.2);S2(4.0,6.2,-1.3,-.28,2.0,3.4);S2(6.7,12,-1.3,-.5,1.9,4.4);S2(3.0,3.55,-1.2,.0,-4.4,-3.0);S2(1.35,2.6,-1.2,0,-4.6,-3.1);S2(4.3,8,-1.2,0,-4.6,-3.0);S2(1.3,1.6,-1.2,.0,3.6,8)}
slab(-1.15,1.15,-1.2,0,-5,-1.55);slab(-30,30,-1.2,0,-9,-4.9);slab(-1.25,1.25,-1.2,-.02,-70,-9);slab(-40,40,-1.2,-.05,-70,-9.1,'#8f9ac0');
const blocks=(map,list,o={})=>{const m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshLambertMaterial({map,...o}),list.length),d=new T.Object3D(),c=new T.Color();list.forEach(([x,y,z,col,sx=1,sy=1,sz=1],i)=>{d.position.set(x,y,z);d.scale.set(sx,sy,sz);d.updateMatrix();m.setMatrixAt(i,d.matrix);c.set(col).multiplyScalar(.86+rnd(i*3.1+x)*.28);m.setColorAt(i,c)});m.castShadow=!!o.sh;m.receiveShadow=true;m.frustumCulled=false;garden.add(m);return m};
{const he=[],lf=[],ro=[],tr=[],gr=[];
 for(const s of[-1,1]){for(let x=0;x<17;x++)for(let z=0;z<9;z++){if(z>0&&x>0&&z<8&&false)continue;he.push([s*(1.85+x),.47,-9.5-z,'#a4c455',1,.94,1])}
  for(let x=0;x<17;x++)for(let z=0;z<8;z+=1){const n=x*13+z*7+(s>0?400:0),X=s*(2.3+x),Z=-10-z;if(z===0||rnd(n)<.7){lf.push([X,1.32,Z,'#3d6e3c',.95,.8+rnd(n+1)*.35,.6]);if(rnd(n+2)<.8){const c=rnd(n+9)<.8?'#f0202c':'#b84a9a';for(let k=0;k<11;k++)if(rnd(n+k*11)<.55)ro.push([X+(rnd(n+k*5)-.5)*1.0,1.5+rnd(n+k*3)*.85,Z+.36+(rnd(n+k)-.5)*.3,k%4?c:'#ff5a55',.18,.17,.17])}else for(let k=0;k<5;k++)gr.push([X+(rnd(n+k*5)-.5)*.9,1.55+rnd(n+k*3)*.3,Z+.2,'#2f5f4e',.1,.7,.1])}}}
 const tree=(x,z,h,w,n,col)=>{const c=.4;for(let y=0;y<h*1.3;y+=.8)tr.push([x,1+y,z,'#5a3f48',.26,.82,.26]);for(let k=0;k<7;k++){const y=1.5+rnd(n+k)*h*.8,d=(rnd(n+k+9)-.5)*w*1.2;tr.push([x+d/2,1+y,z+.05,'#5a3f48',abs(d),.12,.12])}
  const lobes=[[0,h+1.6,w*.62],[-w*.35,h+.7,w*.6],[w*.4,h+.55,w*.6],[-w*.72,h*.55+.7,w*.55],[w*.72,h*.5+.8,w*.55],[0,h*.55+1.2,w*.7],[w*.1,h+2.3,w*.35]];
  for(const[lx,ly,lr]of lobes)for(let a=-lr;a<=lr;a+=c)for(let b=-lr;b<=lr;b+=c)for(let e=-1;e<=1;e++){const q=n+(lx+a)*17+(ly+b)*31+e*7;if(abs(a)+abs(b)<lr*1.45&&rnd(q)<.46)lf.push([x+lx+a,1+ly+b,z+e*c,col,c*1.04,c*1.04,c])}};
 for(const s of[-1,1]){[[2.5,-19,3.6,1.0,1],[6.0,-20,2.6,1.05,2],[10.6,-20,2.8,1.2,4],[17,-20,2.9,1.2,6]].forEach(([x,z,h,w,k])=>tree(s*x,z,h,w,k*97+s*31,'#5fae62'));[[4.2,-31,3,1.3,7],[11.5,-32,2.8,1.4,8],[17.4,-31,3.2,1.4,9],[2.4,-40,2.8,1.3,11],[8.5,-41,3.4,1.5,12]].forEach(([x,z,h,w,k])=>tree(s*x,z,h,w,k*97+s*31,'#62a884'))}
 for(let i=0;i<520;i++){const s=i%2?1:-1,n=i*3.7,k=floor(rnd(n+5)*5),X=1.6+k*3.0+(rnd(n)-.5)*2.2;lf.push([s*X,8.0+(rnd(n+1)-.5)*.9-abs(rnd(n)-.5),-11-floor(rnd(n+7)*3)*3.4+rnd(n+2)*1.2,'#4f8a74',.42,.42,.42])}
 blocks(tHedge,he,{sh:1});blocks(tLeaf,lf,{alphaTest:.5,side:T.DoubleSide});blocks(null,ro);blocks(null,gr);blocks(tPlank,tr);
 // overhead lattice: teal beams with pink and lilac panes, running away from the camera
 const tC=px16((x,y,i)=>{const bx=x%8<1||y%8<1,d=(x+y)%16<1||(x-y+64)%16<1,k=rnd(floor(x/8)*13+floor(y/8)*7);return bx?g3(92,.75,1.05,1.2):d?g3(120,.8,1.1,1.25):k<.3?g3(150+rnd(i)*20,1.12,.62,.92):k<.55?g3(140+rnd(i)*20,.92,.72,1.25):rnd(i)<.35?null:g3(128+rnd(i)*24,.8,.95,1.3)},32);tC.repeat.set(16,14);
 for(const s of[-1,1]){const m=new T.Mesh(new T.PlaneGeometry(36,34),new T.MeshBasicMaterial({map:tC,alphaTest:.5,side:T.DoubleSide,color:'#a9b6d2',fog:false}));m.rotation.set(PI/2,s*.10,0);m.position.set(s*18.6,8.6,-24);garden.add(m)}
 const be=[];for(const s of[-1,1]){for(let i=0;i<9;i++)be.push([s*9,8.2+.14*i,-10-i*3,'#4a6c80',15,.22,.26]);for(let i=0;i<6;i++)be.push([s*(1.35+i*2.6),7.7+i*.42,-23,'#527a88',.24,.28,30])}
 const m=blocks(tPlank,be);m.material=new T.MeshBasicMaterial({map:tPlank,color:'#c8d2e6'});}
const FOG=new T.Fog('#93b2ee',17,66),SKY=['#6272ae','#7f99d8','#93b2ee','#93b2ee'];
const FC2=[...EQ.filter(e=>e[0]>=392).map(([f,v])=>[f,v.slice(0,6)]),...TR.F.fr.map((f,i)=>[f,TR.F.q[i].slice(0,6)])].filter(a=>a[0]!==406),FHP=[[392,EQ[EQ.length-1][1][10]],[404,EQ[EQ.length-1][1][10]],...TR.F.fr.map((f,i)=>[f,TR.F.q[i][6]])].filter(a=>a[0]<451||a[0]>470);{const l=FC2[FC2.length-1];FC2.push([503,l[1].map((v,j)=>j===2?v*.80:v)],[504,l[1].map((v,j)=>j===2?v*.66:v)])}
const hpAt=f=>f<452?cat(FHP.filter(a=>a[0]<451),f)[0]:lerp(FHP.find(a=>a[0]===450)[1][0],TR.F.q[TR.F.fr.indexOf(480)][6],sm(452,474,f));
FHP.forEach(a=>{if(!Array.isArray(a[1]))a[1]=[a[1]]});
const mixN=f=>f<399?0:cat([[399,[0]],[404,[.07]],[406,[.12]],[408,[.22]],[410,[.5]],[412,[.8]],[414,[.93]],[416,[1]],[417,[1]]],f)[0];
// mode 0: everything, 1: garden only, 2: characters only
function shotF(f,mode=0){const n=mode===1?1:mode===2?mixN(f):1;garden.visible=mode!==2;S.fog=FOG;S.fog.color.set('#93b2ee');if(mode===2)S.fog=null;setCam(cat(FC2,f),TR.E.fov);
 const lift=sm(452,474,f),b=poseE(404);b.H=[lerp(b.H[0],0,lift),hpAt(f),0];b.qL.slerp(sqL,lift);b.qR.slerp(sqR,lift);glow(lerp(1,.62,n),1);hemi.intensity+=1.15*n;hemi.color.lerp(new T.Color('#e4e9ff'),n);hemi.groundColor.lerp(new T.Color('#8f7fae'),n);key.intensity=lerp(3.6,2.7,n);key.color.lerp(new T.Color('#fff0dc'),n);key.position.x+=4.5*n;
 if(mode===1)return;P[0].pose(b);P[0].skin(n>.5?TN:TE_);P[0].look('#fff2e6','#ffb0a0',lerp(.16,.24,n));
 for(let i=0;i<8;i++){const s=i%2?1:-1,k=1+floor(i/2),st=413.5+(k-1)*11,u=cl((f-st)/11),e=u*u*(3-2*u),r=lerp(12,2.4,e),z=lerp(0,-6,e),pp=[0,r,z],o={x:s*k*sp,yaw:-s*.05,p:pp,T:[0,lerp(0,28.3,e)*D2,0],H:[-s*.12*e,lerp(24,66,e)*D2,s*.05*e],drop:2.3,legs:crouch(pp,e)};
  o.qL=hangL.clone().slerp(sqL,sm(0,.9,u));o.qR=hangR.clone().slerp(sqR,sm(0,.9,u));P[1+i].skin(TN);P[1+i].pose(o);P[1+i].look('#fff0e4','#ffc09c',lerp(.12,.34,n))}}
// ================= output
const CAPS=[[24,139.5,'パリラあなたのヒビを頂戴'],[141,200.5,'叫びたくなる'],[201,270.5,'不安鏡人不安鏡人'],[271,390.5,'誰もかもがうつる症状'],[391,999,'騙し続けどうかしているんだ']];
const out=document.getElementById('out');out.width=W;out.height=H;const o=out.getContext('2d'),mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},[bcv,bx]=mk(W/4,H/4),[pc,pxx]=mk(W,H);await document.fonts.load('20px IPAGothic');
function caption(f){const c=CAPS.find(a=>f>=a[0]-.01&&f<a[1]);if(!c)return;o.fillStyle='#fff';o.strokeStyle='#fff';o.lineWidth=.45*K;o.font=`${26*K}px IPAGothic, "Noto Sans CJK JP", sans-serif`;o.textAlign='center';o.textBaseline='middle';[...c[2]].forEach((ch,i)=>{o.fillText(ch,732.5*K,(33.6+i*28.6)*K);o.strokeText(ch,732.5*K,(33.6+i*28.6)*K)})}
const bgGrad=(cs)=>{const g=o.createLinearGradient(0,0,0,H);cs.forEach((c,i)=>g.addColorStop(i/(cs.length-1),c));o.fillStyle=g;o.fillRect(0,0,W,H)};
function render(t){t=cl(t,0,DUR-1e-4);const f=round(t*30*1000)/1000+1,u=post.m.uniforms;garden.visible=false;S.fog=null;P.forEach(p=>{p.g.visible=false;p.skin(TX)});tear.forEach(m=>m.visible=false);o.globalCompositeOperation='source-over';o.globalAlpha=1;o.imageSmoothingEnabled=true;let n=0,bloom=.3;const ink=f>=140&&f<141,wire=f>=271&&f<272;
 u.mode.value=ink||wire?1:0;{const z=wire?.8:ink?.9:.55;u.px.value.set(z*K/W,z*K/H)}u.gain.value=1.5;u.add.value.set(.04,.03,.03);u.k.value=1;u.expo.value=1;u.dk.value=.012;
 if(f<141){shotA(min(f,139));u.add.value.set(.05,.04,.03);bloom=.1}else if(f<204)shotB(f);else if(f<235){shotC(f);u.k.value=.35}else if(f<271)shotD(f);else if(f<404&&f<399)shotE(f);else{n=mixN(f);shotF(f,n<1?1:0)}
 if(f>=399){u.gain.value=lerp(1.5,1.22,n);u.add.value.set(.1*n,.1*n,.12*n);bloom=lerp(.3,.05,n)}
 post.render(S,cam);const src=gl.domElement;
 if(f<141)town(o,min(f,139),ink);else if(f>=399&&n<1){o.fillStyle='#000';o.fillRect(0,0,W,H);o.globalAlpha=n;bgGrad(SKY);o.drawImage(src,0,0);o.globalAlpha=1;shotF(f,2);u.gain.value=1.4;u.add.value.set(.05,.05,.05);post.render(S,cam)}else if(f>=399){const c=new T.Color();bgGrad(SKY.map(h=>'#'+c.set(h).multiplyScalar(n).getHexString()))}else if(f<271)bgGrad(f>=204&&f<235?['#07060a','#040305','#020203']:['#121018','#0f0c13','#0b090d']);else{o.fillStyle='#000';o.fillRect(0,0,W,H)}
 if(ink){pxx.globalCompositeOperation='source-over';pxx.drawImage(src,0,0);const im=pxx.getImageData(0,0,W,H),d=im.data,c=o.getImageData(0,0,W,H),e=c.data;post.m.uniforms.mode.value=0;post.render(S,cam);pxx.clearRect(0,0,W,H);pxx.drawImage(src,0,0);const a=pxx.getImageData(0,0,W,H).data;for(let i=0;i<d.length;i+=4){const l=d[i]/255;if(a[i+3]>40){e[i]=e[i+1]=e[i+2]=255}e[i]=lerp(e[i],14,l);e[i+1]=lerp(e[i+1],12,l);e[i+2]=lerp(e[i+2],40,l)}o.putImageData(c,0,0)}
 else o.drawImage(src,0,0);if(f<141)ground(o,min(f,139),ink);
 if(wire){const g=o.createRadialGradient(W*.5,H*.42,0,W*.5,H*.42,W*.16);g.addColorStop(0,'rgba(255,236,190,1)');g.addColorStop(.7,'rgba(255,236,190,1)');g.addColorStop(1,'rgba(96,84,80,1)');o.globalCompositeOperation='multiply';o.fillStyle=g;o.fillRect(0,0,W,H);o.globalCompositeOperation='source-over'}
 let px=0;for(const[a,k,N]of[[141,W/22,4],[204,W/44,4.2],[272,W/46,4.6]])if(f>=a&&f<a+26)px=k*2**(-(f-a)/N);
 if(px>1.7){px=round(px);const w=Math.ceil(W/px),h=Math.ceil(H/px);pxx.imageSmoothingEnabled=false;pxx.clearRect(0,0,W,H);pxx.drawImage(out,0,0,W,H,0,0,W/px,H/px);o.imageSmoothingEnabled=false;o.drawImage(pc,0,0,w,h,0,0,w*px,h*px);o.imageSmoothingEnabled=true}
 if(!ink&&!wire){bx.globalCompositeOperation='source-over';bx.fillStyle='#000';bx.fillRect(0,0,W/4,H/4);bx.filter=`saturate(.7) brightness(.75) contrast(1.9) blur(${W/170}px)`;bx.drawImage(out,0,0,W/4,H/4);bx.filter='none';o.globalCompositeOperation='lighter';o.globalAlpha=px>1.7?bloom*.3:bloom;o.drawImage(bcv,0,0,W,H);o.globalAlpha=1;o.globalCompositeOperation='source-over'}
 caption(f)}
window.render=render;window.DUR=DUR;window.ok=true;
