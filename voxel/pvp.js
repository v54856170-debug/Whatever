// Other players: ordinary 64x64 Minecraft skins on the ordinary Minecraft body, cut into the same six solid parts as the user's model so they can act with the same rig.
// The outer layer is built pixel by pixel, so hair, hoods and headphones have thickness like the user's own model.
import * as T from 'three';import {PART,U} from './body3.js';
const LAY={head:[0,0,32,0,8,8,8],torso:[16,16,16,32,8,12,4],R:[40,16,40,32,4,12,4],L:[32,48,48,48,4,12,4],lR:[0,16,0,32,4,12,4],lL:[16,48,0,48,4,12,4]},LOW={head:0,torso:0,R:-10,L:-10,lR:-12,lL:-12};
// a sword of our own: 14 x 14 pixels, tip at the top right. 1 edge, 2 blade, 3 light, 4 guard, 5 grip
const SWORD=['...........111','..........1231','.........1231.','........1231..','.......1231...','......1231....','.44..1231.....','.4441231......','..44431.......','...444........','..55444.......','.55..44.......','55............','5.............'];
const BLADES=[['#0c4a48','#2fd6c8','#b8fff4','#1a6f6a','#5a3a1c'],['#1b171c','#4a4148','#8a7d86','#2c262b','#3a2a1e'],['#5a5a64','#c9ccd6','#ffffff','#7a7c88','#5a3a1c']];
function build(px,slim,armed){const out={};PART.forEach((k,pi)=>{const[u,v,ou,ov,w0,h,d]=LAY[k],arm=k==='R'||k==='L',w=arm&&slim?3:w0,cx=arm&&!slim?(k==='R'?-.5:.5):0,y0=LOW[k],pos=[],nor=[],uv=[],tag=[];
  const quad=(a,b,c,e,n,t,o)=>{for(const[i,p]of[[0,a],[1,b],[2,c],[0,a],[2,c],[3,e]]){pos.push(p[0]*U,p[1]*U,p[2]*U);nor.push(...n);uv.push(...t[i]);tag.push(pi,o)}};
  // a face: origin (its top left as the skin shows it), the way right, the way down, outwards
  const X=w/2,Z=d/2,top=y0+h,F=[['F',[-X,top,Z],[1,0,0],[0,-1,0],[0,0,1],d,d,w,h],['B',[X,top,-Z],[-1,0,0],[0,-1,0],[0,0,-1],2*d+w,d,w,h],['X',[-X,top,-Z],[0,0,1],[0,-1,0],[-1,0,0],0,d,d,h],['x',[X,top,Z],[0,0,-1],[0,-1,0],[1,0,0],d+w,d,d,h],['T',[-X,top,-Z],[1,0,0],[0,0,1],[0,1,0],d,0,w,d],['D',[-X,y0,Z],[1,0,0],[0,0,-1],[0,-1,0],d+w,0,w,d]];
  const at=(o,r,q,n,a,b,c)=>[o[0]+r[0]*a+q[0]*b+n[0]*c+cx,o[1]+r[1]*a+q[1]*b+n[1]*c,o[2]+r[2]*a+q[2]*b+n[2]*c];
  for(const[f,o,r,q,n,fu,fv,fw,fh]of F){const e=.01,U0=(u+fu+e)/64,V0=(v+fv+e)/64,U1=(u+fu+fw-e)/64,V1=(v+fv+fh-e)/64;quad(at(o,r,q,n,0,0,0),at(o,r,q,n,0,fh,0),at(o,r,q,n,fw,fh,0),at(o,r,q,n,fw,0,0),n,[[U0,V0],[U0,V1],[U1,V1],[U1,V0]],0);
   const on=(a,b)=>a>=0&&b>=0&&a<fw&&b<fh&&px(ou+fu+a,ov+fv+b),t=k==='head'?.95:.5,neg=x=>x.map(z=>-z);
   for(let b=0;b<fh;b++)for(let a=0;a<fw;a++)if(on(a,b)){const c=[(ou+fu+a+.5)/64,(ov+fv+b+.5)/64],T4=[c,c,c,c],P=(x,y,z)=>at(o,r,q,n,a+x,b+y,z);quad(P(0,0,t),P(0,1,t),P(1,1,t),P(1,0,t),n,T4,1);
    if(!on(a-1,b))quad(P(0,0,0),P(0,1,0),P(0,1,t),P(0,0,t),neg(r),T4,1);if(!on(a+1,b))quad(P(1,0,t),P(1,1,t),P(1,1,0),P(1,0,0),r,T4,1);if(!on(a,b-1))quad(P(0,0,0),P(0,0,t),P(1,0,t),P(1,0,0),neg(q),T4,1);if(!on(a,b+1))quad(P(0,1,t),P(0,1,0),P(1,1,0),P(1,1,t),q,T4,1)}}
  if(armed&&k==='R'){const s=1.05,ang=-.32,ca=Math.cos(ang),sa=Math.sin(ang),S2=Math.SQRT1_2,M=(x,y)=>{const a=(x-1.5)*s,b=(12.5-y)*s,l=(a+b)*S2,t=(b-a)*S2;return[-9.3+l*-sa*1+t*ca,l*ca+t*sa]}; // along the blade, across it
   SWORD.forEach((row,y)=>[...row].forEach((ch,x)=>{if(ch==='.')return;const c=[(56.5+(+ch))/64,20.5/64],T4=[c,c,c,c],q=[[x,y],[x,y+1],[x+1,y+1],[x+1,y]].map(p=>M(...p)),h=.5,A=q.map(p=>[cx-h,p[0],p[1]]),B=q.map(p=>[cx+h,p[0],p[1]]);quad(B[0],B[1],B[2],B[3],[1,0,0],T4,1);quad(A[3],A[2],A[1],A[0],[-1,0,0],T4,1);
     for(let i=0;i<4;i++){const j=(i+1)%4,dy=q[j][0]-q[i][0],dz=q[j][1]-q[i][1],l=Math.hypot(dy,dz);quad(A[i],A[j],B[j],B[i],[0,-dz/l,dy/l],T4,1);quad(B[i],B[j],A[j],A[i],[0,dz/l,-dy/l],T4,1)}}))}
  const g=new T.BufferGeometry();for(const[n,a,s]of[['position',pos,3],['normal',nor,3],['uv',uv,2],['tag',tag,2]])g.setAttribute(n,new T.BufferAttribute(new Float32Array(a),s));out[k]=g});return out}
export async function loadPlayers(lift=[.74,.02,1.06]){const list=await(await fetch('pvp.json')).json(),im=new Image();im.src='pvp.png';await im.decode();
 return list.map(([name,slim],i)=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,-i*64,0);const D=g.getImageData(0,0,64,64),d=D.data,al=(x,y)=>d[(y*64+x)*4+3]>127,geo=build(al,slim,false),sword=build(al,slim,true);
  const[gm,lo,sat]=lift;for(let j=0;j<d.length;j+=4){const m=(d[j]+d[j+1]+d[j+2])/3;for(let q=0;q<3;q++){const v=m+(d[j+q]-m)*sat;d[j+q]=255*Math.min(1,lo+(1-lo)*Math.pow(Math.max(0,v)/255,gm))}}g.putImageData(D,0,0);BLADES[i%BLADES.length].forEach((h,j)=>{g.fillStyle=h;g.fillRect(57+j,20,1,1)});
  const t=new T.CanvasTexture(c);t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.magFilter=t.minFilter=T.NearestFilter;t.generateMipmaps=false;return{name,geo,sword,tex:t}})}
