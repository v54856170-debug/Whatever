// One-to-one remake (v3) of the user's own 16.77 s edit with their Minimummin9497 model.
// remake3.json: camera and all six body parts of every character for every frame, recovered from the original picture.
// town3.json: the flat town, voted from the original frames. light3.json: the light on every character, measured on the original. render(t) is a pure function of time.
import * as T from 'three';import {loadModel} from './actor.js';import {Body,Post3,prepare,U,FLOOR} from './body3.js';import {buildGarden} from './garden3.js';
const q=new URLSearchParams(location.search),W=+(q.get('w')||1440),H=+(q.get('h')||1080),K=W/768,DUR=503/30,{min,max,floor,round,abs}=Math;
const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)};
const J=async u=>(await fetch(u)).json(),[D,TW,LI,model]=[await J('remake3.json'),await J('town3.json'),await J('light3.json'),await loadModel('all.glb')];
const gl=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,alpha:true,premultipliedAlpha:true});gl.setSize(W,H,false);gl.setClearColor(0,0);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;
const S=new T.Scene(),cam=new T.PerspectiveCamera(30,W/H,.05,400),post=new Post3(gl,W,H),geo=prepare(model,false),geoM=prepare(model,true);
const skin=model.lift(.74,.02,1.06),skinB=model.lift(.66,.04,1.04); // the user's colours, opened up a little so the dark clothes read in these lights
const HB=new Body(geo,false,S),PB=new Body(geoM,true,S),N=Array.from({length:60},()=>new Body(geo,false,S)),NM=Array.from({length:5},()=>new Body(geoM,true,S)),all=[HB,PB,...N,...NM];
const garden=await buildGarden(T,S,D,W,H);
const setCam=(c,fov)=>{cam.fov=fov;cam.updateProjectionMatrix();cam.position.set(c[0]*U,c[1]*U,c[2]*U);cam.rotation.set(c[4],c[3],c[5],'YXZ')};
const at=(a,s,f)=>a[cl(round(f)-s.f0,0,a.length-1)];
const mul=(l,k)=>({cube:l.cube.map(c=>c.map((v,j)=>v*k[j])),pts:l.pts.map(p=>[p[0],p[1],p[2],p[3]*k[0],p[4]*k[1],p[5]*k[2]])});
const key=(t,x)=>{if(x<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(x<=t[i][0])return lerp(t[i-1][1],t[i][1],(x-t[i-1][0])/(t[i][0]-t[i-1][0]));return t[t.length-1][1]};
// ---- A: four poses in front of the flat town, lit up one after the other on the beat
const BEAT=[24,39,54,69,84,99,114,129];
function shotA(f){const s=D.A;setCam(at(s.cam,s,f),s.fov);let b=-1;BEAT.forEach((x,i)=>{if(f>=x)b=i});if(b<0)return;const P=at(s.ch,s,f);
 for(let c=0;c<4;c++){if(b<c)continue;const h=c===b%4;N[c].pose(P[c]).light(LI[(h?'A_hot':'A_dim')+c]).skin(h?skinB:skin,c===2?'tears':'none',h?1.95:2.6)}}
// ---- B: over the shoulder; the partner is the hero's mirror image
function shotB(f){const s=D.B,P=s.ch[0],Q=at(s.pair,s,f),c=at(s.cam,s,f);setCam(c,2*Math.atan(Math.tan(s.fov*Math.PI/360)*Math.exp(-c[6]))*180/Math.PI); // c[6]: the lens zooms in while the picture un-pixelates
 HB.pose(Q[0]).light(LI.B0).skin(skinB,'blood',1.85);PB.pose(Q[1]).light(LI.B1).skin(skinB,'blood',1.6);
 for(let c=2,m=0;c<P.length;c++){const far=P[c][1][2]<-20,l=c<6?c:far?4:c===10?2:5;(far?NM[m++]:N[c]).pose(P[c]).light(LI['B'+l]).skin(skin,'none',2.4)}}
// ---- C: the two endless rows, fading into the dark on the left (measured per figure)
const tab=key;
const ROW=[{c:[.034,.0165,.012],k:[[-260,0],[-244,.03],[-214,.08],[-183,.13],[-153,.16],[-122,.21],[-92,.26],[-61,.34],[-31,.43],[31,.68],[61,.78],[122,1]]},{c:[.0215,.0112,.0195],k:[[-230,0],[-214,.03],[-184,.1],[-153,.16],[-123,.33],[-92,.68],[-31,1],[122,1]]}];
// how the light shrinks towards the pair during the shot: [frame,[[x,brightness]...]] for the near and the far row
const KC=[[[204,[[-214,3.5],[-153,5],[-122,5.2],[-92,6],[-61,6],[-31,5.5],[31,3.8],[61,3.4],[92,3.3],[122,3.2]]],[206,[[-214,1.5],[-183,1.8],[-153,2.1],[-122,2.4],[-92,2.6],[-61,3],[-31,3.5],[31,2.8],[61,2.6],[92,2.5],[122,2.4]]],[209,[[-214,0.7],[-183,1.17],[-153,1.46],[-122,1.76],[-92,1.9],[-61,2.14],[-31,2.46],[31,2.19],[61,2.35],[92,2.09],[122,2.2],[153,2.1]]],[212,[[-214,0.27],[-183,0.54],[-153,1.08],[-122,1.2],[-92,1.46],[-61,1.43],[-31,1.51],[31,1.72],[61,1.82],[92,1.9],[122,1.55],[153,1.7]]],[216,[[-214,0],[-183,0.29],[-153,0.68],[-122,0.95],[-92,1.21],[-61,1.21],[-31,1.34],[31,1.45],[61,1.56],[92,1.62],[122,1.56],[153,1.6]]],[222,[[-214,0],[-183,0.15],[-153,0.48],[-122,0.74],[-92,0.92],[-61,0.99],[-31,1.08],[31,1.24],[61,1.3],[92,1.4],[122,1.41],[153,1.45]]],[230,[[-214,0],[-183,0.13],[-153,0.44],[-122,0.68],[-92,0.87],[-61,0.97],[-31,1.06],[31,1.2],[61,1.27],[92,1.37],[122,1.39],[153,1.41]]]],[[204,[[-214,3],[-184,4],[-153,4.2],[-123,4.3],[-92,4.8],[-62,6.5],[30,5.5],[61,5.8],[91,6.4],[122,6.4]]],[206,[[-214,2.94],[-184,2.13],[-153,2.21],[-123,2.13],[-92,2.84],[-62,3.66],[30,4.48],[61,5.02],[91,6.46],[122,6.08]]],[209,[[-214,1.59],[-184,1.22],[-153,1.42],[-123,1.6],[-92,1.68],[-62,2.78],[30,3.15],[61,3.64],[91,3.93],[122,4.4]]],[212,[[-214,0.81],[-184,0.73],[-153,0.97],[-123,1.19],[-92,1.21],[-62,1.7],[30,2.3],[61,2.81],[91,3.29],[122,3.51]]],[216,[[-214,0.04],[-184,0.28],[-153,0.57],[-123,0.92],[-92,0.94],[-62,1.4],[30,1.78],[61,2.19],[91,2.82],[122,2.61]]],[222,[[-214,0],[-184,0],[-153,0.4],[-123,0.7],[-92,0.78],[-62,1.11],[30,1.49],[61,1.77],[91,2.3],[122,2.61]]],[230,[[-214,0],[-184,0],[-153,0.32],[-123,0.64],[-92,0.75],[-62,1.03],[30,1.43],[61,1.71],[91,2.16],[122,2.47]]]]],kc=(i,f,x)=>{const t=KC[i];if(f<=t[0][0])return key(t[0][1],x);for(let j=1;j<t.length;j++)if(f<=t[j][0])return lerp(key(t[j-1][1],x),key(t[j][1],x),(f-t[j-1][0])/(t[j][0]-t[j-1][0]));return key(t[t.length-1][1],x)};
const KH=[[204,3.7],[207,2.56],[210,1.93],[213,1.5],[216,1.32],[219,1.19],[225,1.04],[231,1]],KP=[[204,7],[207,4.15],[210,3.08],[213,2.18],[216,1.88],[219,1.53],[222,1.21],[225,1.07],[230,1]];
function shotC(f){const s=D.C,P=at(s.ch,s,f),n=s.crowd.length/2;setCam(at(s.cam,s,f),s.fov);HB.pose(P[0]).light(LI.D0).skin(skinB,'blood',.6*key(KH,f));PB.pose(P[1]).light(LI.D1).skin(skinB,'blood',.45*key(KP,f));
 s.crowd.forEach((p,i)=>{const x=p[1][0],r=ROW[i<n?0:1],k=tab(r.k,x)*kc(i<n?0:1,f,x);N[i].pose(p).light({cube:[1.3,2.6,1.1,.8,.5,1.3].map(v=>r.c.map(c=>c*v)),pts:[]},k).skin(skin,'none',2.4)})}
// ---- D: close on the reaching hands
function shotD(f){const s=D.D,P=at(s.ch,s,f);setCam(at(s.cam,s,f),s.fov);HB.pose(P[0]).light(LI.D0).skin(skinB,'blood',1.65);PB.pose(P[1]).light(LI.D1).skin(skinB,'blood',1.6);N[0].pose(P[2]).light(LI.D2).skin(skin,'none',2.3);NM[1].pose(at(s.more[2],s,f)).light(LI.B4).skin(skin,'none',2.4);NM[0].pose(at(s.more[0],s,f)).light(LI.B4).skin(skin,'none',2.4);N[1].pose(s.more[1]).light(LI.B5).skin(skin,'none',2.4)}
for(const k of['E_up','E_hang'])LI[k].pts.forEach(p=>{const w=p[1]<=4?[1.25,.92,.58]:[1,.9,.8];w.forEach((v,i)=>p[3+i]*=v)}); // the belly light is orange; the original's is blown out in the middle
// ---- E: hands come up, the drop, the crouch
const Q0=new T.Quaternion(),V0=new T.Vector3();
const E_N={cube:[[.05,.031,.021],[.12,.085,.08],[.165,.122,.13],[.05,.031,.021],[.03,.02,.015],[.05,.031,.021]],pts:[]};
function shotE(f){const s=D.E,P=at(s.ch,s,f)[0];setCam(s.cam[0],s.fov);const a=sm(292,300,f),b=sm(345,364,f);HB.pose(P).order(sm(354,364,f),14*sm(294,302,f)).skin(skinB,f>=333&&f<353?'bloodTears':'blood',lerp(1.5,1.9,b));HB.glow(sm(350,364,f));b>0?HB.light(LI.E_up,1,LI.E_low,b,at(s.ch,s,max(f,374))[0][1]):HB.light(LI.E_hang,1,LI.E_up,a);
 if(f<288){Q0.set(...P[1].slice(3));const nl=key([[272,3.5],[274,2.6],[276,1.9],[278,1.5],[280,1.2],[282,.4],[285,0]],f),nr=-1.8;[-60,-30,30,60].forEach((x,i)=>{x+=x<0?nl*(x/-30):nr*(x/30);const R=[[0,24,0],[0,12,0],[-5.5,20,0],[5.5,20,0],[-2,12,0],[2,12,0]].map(r=>{V0.set(r[0]+x,r[1]-12,r[2]).applyQuaternion(Q0);return[V0.x+P[1][0],V0.y+P[1][1],V0.z+P[1][2],...P[1].slice(3)]});N[i].pose(R).light(E_N).skin(skin,'none',2.1)})}}
// ---- F: the garden
const mixN=f=>{const t=[[403,0],[404,.05],[406,.12],[408,.24],[410,.5],[412,.8],[414,.94],[416,1]];if(f<=403)return 0;for(let i=1;i<t.length;i++)if(f<=t[i][0])return lerp(t[i-1][1],t[i][1],(f-t[i-1][0])/(t[i][0]-t[i-1][0]));return 1};
const seen=f=>key([[403,0],[404,.03],[405,.09],[406,.16],[407,.24],[408,.33],[409,.47],[410,.67],[411,.84],[412,.89],[414,.93],[416,1]],f);
function shotF(f,mode){const s=D.F,P=at(s.ch,s,f),n=mixN(f);setCam(at(s.cam,s,f),s.fov);garden.show(mode<2,f);FLOOR.value=mode===3?-1e4:1.7;all.forEach(b=>b.g.visible=false);if(mode===1)return;
 HB.pose(P[0]).order(1).skin(skinB,'blood',key([[404,1.85],[408,1.95],[411,2.45],[413,2.45],[417,2.2]],f));keyed(HB,HK,f);HB.glow(1-sm(446,464,f));[1,2,3,4].forEach(i=>{const t=f-[0,16,0,.6,16.6][i];N[i].pose(P[i]).order(sm(422,430,t)).skin(skinB,'none',lerp(1.5,2.3,sm(412,424,t))*(i===1||i===4?lerp(.6,1,sm(412,421,f)):lerp(.75,1,sm(408,411,f))));keyed(N[i],i===2||i===3?NI:NO,t);N[i].glow(.8*sm(420,434,t))})}
// light over time: the hero by frame, every neighbour by where it is in its own drop
const HK=[[403,'E_low'],[405,'F_404'],[409,'F_404'],[417,'F_bow'],[440,'F_bow'],[456,'F_mid'],[464,'F_mid'],[478,'F_hero']],NI=[[411,'F_in'],[418,'F_dr'],[422,'F_dr'],[432,'F_low']],NO=[[408,'F_st'],[418,'F_dr'],[422,'F_dr'],[432,'F_low']];
function keyed(b,k,t){if(t<=k[0][0])return b.light(LI[k[0][1]]);for(let i=1;i<k.length;i++)if(t<k[i][0])return b.light(LI[k[i-1][1]],1,LI[k[i][1]],(t-k[i-1][0])/(k[i][0]-k[i-1][0]));return b.light(LI[k[k.length-1][1]])}
// ================= flat town
const TC=['','#b61eff','#941af8','#6a12d3','#480e98'],TE=['','','','#7e35ea','#6a2cc4'],paths={},SKY=[[-20,211,34,254],[24,213,33,254],[48,218,41,255],[72,223,50,255],[96,229,60,255],[120,231,69,255],[144,235,79,254],[168,237,87,255]];
for(const l of[1,2,3,4]){const p=new Path2D();for(const poly of TW.poly[l].p){poly.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath()}paths[l]={p,g:TW.poly[l].g}}
const tf=(o,l,f)=>{const m=TW.town[l][cl(round(f)-1,0,138)];o.setTransform(m[0]*K,m[1]*K,-m[1]*K,m[0]*K,m[2]*K,m[3]*K)},base=(o,l,c)=>{o.fillStyle=c;o.fillRect(-4000,paths[l].g-.2,9000,2400)};
function ground(o,f,ink){tf(o,4,f);base(o,4,ink?'#fff':TC[4]);if(ink){o.fillStyle='#10102a';o.fillRect(-4000,paths[4].g,9000,2.3)}o.setTransform(1,0,0,1,0,0)}
function town(o,f,ink){tf(o,1,f);if(ink)o.fillStyle='#fff';else{const g=o.createLinearGradient(0,-20,0,168);for(const[y,r,a,b]of SKY)g.addColorStop((y+20)/188,`rgb(${r},${a},${b})`);o.fillStyle=g}o.fillRect(-4000,-3000,9000,6000);
 for(const l of[1,2,3,4]){tf(o,l,f);o.fillStyle=ink?'#fff':TC[l];o.fill(paths[l].p,'evenodd');base(o,l,ink?'#fff':TC[l]);if(ink||TE[l]){o.strokeStyle=ink?'#10102a':TE[l];o.lineWidth=ink?2.3:.55;o.stroke(paths[l].p)}}o.setTransform(1,0,0,1,0,0)}
// ================= output
const CAPS=[[24,140,'パリラあなたのヒビを頂戴'],[141,201,'叫びたくなる'],[201,271,'不安鏡人不安鏡人'],[271,391,'誰もかもがうつる症状'],[391,999,'騙し続けどうかしているんだ']];
const out=document.getElementById('out');out.width=W;out.height=H;const o=out.getContext('2d'),mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},[bcv,bx]=mk(W/4,H/4),[pc,pxx]=mk(W,H);await document.fonts.load('20px IPAGothic');
function caption(f){const c=CAPS.find(a=>f>=a[0]&&f<a[1]);if(!c)return;o.fillStyle='#fff';o.strokeStyle='#fff';o.lineWidth=.12*K;o.font=`${26.6*K}px IPAGothic, "Noto Sans CJK JP", sans-serif`;o.textAlign='center';o.textBaseline='middle';[...c[2]].forEach((ch,i)=>{o.fillText(ch,732.5*K,(33.2+i*28.6)*K);o.strokeText(ch,732.5*K,(33.2+i*28.6)*K)})}
const fill=(...cs)=>{const g=o.createLinearGradient(0,0,0,H);cs.forEach((c,i)=>g.addColorStop(cs.length>1?i/(cs.length-1):0,c));o.fillStyle=g;o.fillRect(0,0,W,H)};
const L0={k:1,gain:1.45,add:[.05,.035,.03],bloom:.1,dk:.02};
function look(f){if(f<141)return{...L0,gain:1.35,add:[.07,.035,.035]};if(f<204)return{...L0,bloom:.16};if(f<235)return{...L0,k:.6,bloom:.05};if(f<271)return{...L0,bloom:.16};if(f<404)return{...L0,bloom:.22};const n=mixN(f);return{...L0,gain:lerp(1.45,1.3,n),add:[.055+.09*n,.035+.075*n,.03+.045*n],bloom:lerp(.22,.06,n)}}
const MOSA={141:[34.55,27.6,23.65,20.9,18.75,16.85,15.35,14,12.75,11.7,10.75,9.85,9.05,8.35,7.65,7.05,6.5,5.95,5.45,5,4.6,4.2,3.85,3.5,3.2,2.9,2.6,2.3,2.1],204:[11.9,10.05,8.85,7.9,7.1,6.4,5.75,5.2,4.65,4.15,3.7,3.25,2.9,2.55,2.25,2],272:[19.2,15.65,13.3,11.4,9.95,8.7,7.6,6.65,5.85,5.1,4.45,3.9,3.4,2.95,2.55,2.2]};
const MOS=f=>{for(const a in MOSA)if(f>=+a&&f-a<MOSA[a].length)return MOSA[a][f-a];return 0};
function render(t){t=cl(t,0,DUR-1e-4);const f=round(t*30)+1,u=post.m.uniforms,ink=f===140,wire=f===271,A=look(f);garden.show(false,f);all.forEach(b=>{b.g.visible=false;b.order(0);b.glow(0)});o.globalCompositeOperation='source-over';o.globalAlpha=1;o.imageSmoothingEnabled=true;
 u.mode.value=ink||wire?1:0;const z=(ink?1.5:wire?.8:.55)*K;u.px.value.set(z/W,z/H);u.k.value=A.k;u.gain.value=A.gain;u.add.value.set(...A.add);u.dk.value=A.dk;const src=gl.domElement,n=mixN(f);
 if(f<141)shotA(f);else if(f<204)shotB(f);else if(f<235)shotC(f);else if(f<271)shotD(f);else if(wire)wireRow();else if(f<404)shotE(f);
 if(f<404)post.render(S,cam);
 if(f<141){town(o,min(f,139),ink)}else if(f<204||(f>=235&&f<271))fill('#120d14','#110b14','#100a13');else if(f<235){const t=key([[204,1],[207,.62],[210,.42],[214,.24],[220,.08],[228,0]],f),u=key([[204,1],[205,.6],[207,.1],[210,0]],f),g=o.createLinearGradient(W*.85,0,W*.3,H*.62),c=(...v)=>`rgb(${v.map(x=>x.toFixed(1))})`;g.addColorStop(0,c(lerp(9.4,16.8,t),lerp(6.4,11.8,t),lerp(12.5,19.2,t)));g.addColorStop(1,c(7.6*u,4.5*u,10.7*u));o.fillStyle=g;o.fillRect(0,0,W,H)}else fill('#000');
 if(f>=404){fill('#000');if(f<422){const s=seen(f);shotF(f,1);post.render(S,cam);o.drawImage(src,0,0);if(f<416){shotF(f,3);post.render(S,cam);o.globalAlpha=1-s;o.drawImage(src,0,0);o.globalAlpha=1}shotF(f,2);post.render(S,cam);o.drawImage(src,0,0)}else{shotF(f,0);garden.sky(o,W,H);post.render(S,cam);o.drawImage(src,0,0)}FLOOR.value=-1e4}
 else if(ink){pxx.globalCompositeOperation='source-over';pxx.drawImage(src,0,0);const d=pxx.getImageData(0,0,W,H).data,c=o.getImageData(0,0,W,H),e=c.data;u.mode.value=0;post.render(S,cam);pxx.clearRect(0,0,W,H);pxx.drawImage(src,0,0);const a=pxx.getImageData(0,0,W,H).data;for(let i=0;i<d.length;i+=4){const l=d[i]/255;if(a[i+3]>40)e[i]=e[i+1]=e[i+2]=255;e[i]=lerp(e[i],14,l);e[i+1]=lerp(e[i+1],12,l);e[i+2]=lerp(e[i+2],40,l)}o.putImageData(c,0,0)}
 else o.drawImage(src,0,0);
 if(f<141)ground(o,min(f,139),ink);
 if(wire){const g=o.createRadialGradient(W*.505,H*.55,0,W*.505,H*.55,W*.115);g.addColorStop(0,'#ffeabc');g.addColorStop(.9,'#ffeabc');g.addColorStop(1,'#5c524e');o.globalCompositeOperation='multiply';o.fillStyle=g;o.fillRect(0,0,W,H);o.globalCompositeOperation='source-over'}
 const px=MOS(f);if(px){const p=px*K,nx=2*Math.ceil(W/2/p),ny=2*Math.ceil(H/2/p),x0=W/2-nx/2*p,y0=H/2-ny/2*p,s=o.getImageData(0,0,W,H).data,d=pxx.createImageData(nx,ny);for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=cl(floor(x0+(i+.5)*p),0,W-1),y=cl(floor(y0+(j+.5)*p),0,H-1),k=(y*W+x)*4,q=(j*nx+i)*4;d.data[q]=s[k];d.data[q+1]=s[k+1];d.data[q+2]=s[k+2];d.data[q+3]=255}
  pxx.globalCompositeOperation='source-over';pxx.clearRect(0,0,W,H);pxx.putImageData(d,0,0);o.imageSmoothingEnabled=false;o.drawImage(pc,0,0,nx,ny,x0,y0,nx*p,ny*p);o.imageSmoothingEnabled=true}
 if(!ink&&!wire&&A.bloom>.02){bx.globalCompositeOperation='source-over';bx.fillStyle='#000';bx.fillRect(0,0,W/4,H/4);bx.filter=`brightness(.8) contrast(2) blur(${W/150}px)`;bx.drawImage(out,0,0,W/4,H/4);bx.filter='none';if(f>=141){o.globalCompositeOperation='lighter';o.globalAlpha=px?A.bloom*.25:A.bloom;o.drawImage(bcv,0,0,W,H);o.globalAlpha=1;o.globalCompositeOperation='source-over'}}
 caption(f)}
// frame 271: five of them in one row, only their outlines
function wireRow(){setCam([-.3,22.5,127,0,0,0],D.E.fov);const rest=(x,z)=>[[x,24,z],[x,12,z],[x-5.5,20,z],[x+5.5,20,z],[x-2,12,z],[x+2,12,z]].map(p=>[...p,0,0,0,1]);[-56.5,-28.2,27.8,55.8].forEach((x,i)=>N[i].pose(rest(x,0)).light(E_N).skin(skin,'none',2));HB.pose(rest(0,4)).light(LI.B1).skin(skin,'blood',1)}
window.render=render;window.DUR=DUR;window.ok=true;
