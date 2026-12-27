// Acting rig for the solid-limb model: a pose is a handful of numbers, a move is a list of keyed poses.
// The timing comes from the user's own animation, measured frame by frame: a pose lands within a frame or two of the beat, settles for about half a second and never quite stops.
// Hips lead, then chest, head and arms, so nothing starts or ends all at once.
import * as T from 'three';
const {min,max,exp,sin,cos,PI,abs,sqrt,hypot,atan2,asin,floor}=Math,D2=PI/180,E3=new T.Euler(0,0,0,'YXZ');
export const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)},ss=p=>{p=cl(p);return p*p*p*(p*(6*p-15)+10)},rnd=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-floor(s)};
export const key=(t,x)=>{if(x<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(x<=t[i][0])return lerp(t[i-1][1],t[i][1],(x-t[i-1][0])/(t[i][0]-t[i-1][0]));return t[t.length-1][1]};
export const q3=a=>new T.Quaternion().setFromEuler(E3.set(a[1]*D2,a[0]*D2,a[2]*D2,'YXZ'));const V=(...a)=>new T.Vector3(...a);
// at: ground position + heading of the whole figure; p: hips away from standing; T,H: chest and head [yaw,pitch,roll]; R,L: where the hands are, in chest space (px, waist = 0); r,l: slide of the shoulders; fR,fL: feet [x,y,z,turn]; kR,kL: where the top of the leg goes instead of the hip; tr: tremble
export const REST={at:[0,0,0,0],p:[0,0,0],T:[0,0,0],H:[0,0,0],n:[0,0,0],R:[-6.2,-2,.4,0],L:[6.2,-2,.4,0],r:[0,0,0],l:[0,0,0],fR:[-2.1,0,0,8],fL:[2.1,0,0,-8],kR:[0,0,0],kL:[0,0,0],tr:[0]};
const LAG={at:0,p:0,T:.5,H:1.6,n:1.6,R:1.2,L:2,r:.6,l:1,fR:0,fL:0,kR:0,kL:0,tr:0},OVER={at:0,p:.03,T:.05,H:.07,n:0,R:.08,L:.08,r:.03,l:.03,fR:0,fL:0,kR:0,kL:0,tr:0};
const EASE={hit:x=>.72*exp(-x/1.25)+.28*exp(-x/5.5),soft:x=>.3*exp(-x/2.5)+.7*exp(-x/8),slam:x=>.93*exp(-x/.7)+.07*exp(-x/7)};
// how far along a move is: 0 = the old pose, 1 = the new one (it may overshoot, and it drifts on a little during the hold)
const prog=(q,k,x)=>{if(q.e==='move')return ss(x/q.d);if(q.e==='fall')return x<q.d?(x/q.d)**2.4:1+.05*exp(-(x-q.d)/3)*sin((x-q.d)*.8);return 1-EASE[q.e](x)+OVER[k]*(x/3)*exp(1-x/3)+(k==='at'||k[0]==='f'||k[0]==='k'?0:q.h*(1-exp(-x/22)))};
// arms swing round the shoulder instead of cutting through it; from hanging to overhead they go by the front
const SH=s=>[s*5.5,7.7,0],unit=a=>{const n=hypot(...a)||1;return a.map(v=>v/n)},turn=(a,b,p)=>{const d=cl(a[0]*b[0]+a[1]*b[1]+a[2]*b[2],-1,1),w=Math.acos(d);if(w<1e-3)return b;const s=sin(w);return a.map((v,i)=>(sin((1-p)*w)*v+sin(p*w)*b[i])/s)},swing=(A,B,p,s)=>{const a=A.slice(0,3),b=B.slice(0,3);if(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]>-.25)return unit(turn(a,b,p));const m=unit([a[0]+b[0]+s*.45,a[1]+b[1],a[2]+b[2]+.95]);return unit(p<.5?turn(a,m,p*2):turn(m,b,p*2-1))};
const enc=(h,off,s)=>{const S=SH(s),v=[0,1,2].map(i=>h[i]-S[i]-off[i]);return[...unit(v),hypot(...v),h[3]]},blend=(k,a,b,p)=>k==='R'||k==='L'?[...swing(a,b,p,k==='R'?-1:1),lerp(a[3],b[3],p),lerp(a[4],b[4],p)]:a.map((v,i)=>v+(b[i]-v)*p);
// keys: [frame, pose changes, {e:'hit'|'soft'|'slam'|'move'|'fall', d:frames for move/fall, a:wind-up frames, w:wind-up size, h:drift during the hold}]
export function track(keys){let cur=REST;const K=keys.map(([f,p,o={}])=>{cur={...cur,...p};return{f,p:{...cur,R:enc(cur.R,cur.r,-1),L:enc(cur.L,cur.l,1)},e:'hit',d:12,a:0,w:.12,h:.05,...o}});
 const val=(n,k,f)=>{if(n<=0)return K[0].p[k];const q=K[n],x=f-q.f;return x<0?val(n-1,k,f):blend(k,val(n-1,k,min(f,q.f)),q.p[k],prog(q,k,x))};
 const at=(k,f)=>{const ff=f-LAG[k];let n=0;while(n<K.length-1&&ff>=K[n+1].f)n++;const v=val(n,k,ff),q=K[n+1];return q&&q.a&&ff>q.f-q.a&&k!=='at'&&k[0]!=='f'?blend(k,v,q.p[k],-q.w*sm(0,.85,(ff-q.f+q.a)/q.a)):v};
 return f=>{const o={};for(const k in REST)o[k]=at(k,f);for(const[k,r,s]of[['R','r',-1],['L','l',1]]){const S=SH(s),v=o[k];o[k]=[...[0,1,2].map(i=>S[i]+o[r][i]+v[i]*v[3]),v[4]]}return o}}
// breathing, a slow shift of weight, and the shiver
export function alive(o,f,seed=0,k=1){const t=f/30,a=t*2.1+seed*2.4,b=t*.9+seed*5.1,s=o.tr[0],j=i=>(rnd(floor(f*.8)*7.3+i*3.1+seed)-.5)*2*s;return{...o,T:[o.T[0]+sin(b)*1.1*k+j(1),o.T[1]+sin(a)*1*k+j(2),o.T[2]+sin(b+1)*.8*k+j(3)],H:[o.H[0]+sin(b*1.3+2)*1.6*k+j(4)*1.6,o.H[1]-sin(a-.5)*1.3*k+j(5)*1.4,o.H[2]+sin(b*.8+3)*1.1*k+j(6)*1.2],R:[o.R[0]+j(7)*.2,o.R[1]+sin(a-.7)*.16*k+j(8)*.2,o.R[2]+sin(b+2)*.25*k,o.R[3]],L:[o.L[0]+j(9)*.2,o.L[1]+sin(a-.9)*.16*k+j(10)*.2,o.L[2]+sin(b+2.6)*.25*k,o.L[3]]}}
const X=V(1,0,0),Y=V(0,1,0),Zz=V(0,0,1),M=new T.Matrix4();
function arm(s,h,off,tw){const S=V(s*5.5+off[0],7.7+off[1],off[2]),d=V(h[0],h[1],h[2]).sub(S),n=d.length()||1;d.multiplyScalar(1/n);S.addScaledVector(d,cl((n-10)*.85,-4.5,3));const r=asin(cl(d.x,-1,1)),p=atan2(-d.z,-d.y);return[S,new T.Quaternion().setFromAxisAngle(X,p).multiply(new T.Quaternion().setFromAxisAngle(Zz,r)).multiply(new T.Quaternion().setFromAxisAngle(Y,tw*D2))]}
// numbers -> six solid parts [x,y,z,qx,qy,qz,qw] in px. Feet stay where they are planted; the hips come down when the stance is wide.
export function solve(o,scale=1){const Qa=new T.Quaternion().setFromAxisAngle(Y,o.at[3]*D2),A=V(o.at[0],o.at[1],o.at[2]),hip=V(o.p[0],12+o.p[1],o.p[2]),QT=q3(o.T),out=[],push=(p,q)=>{p=p.clone().multiplyScalar(scale).applyQuaternion(Qa).add(A);q=Qa.clone().multiply(q);out.push([p.x,p.y,p.z,q.x,q.y,q.z,q.w])};
 const hy=new T.Quaternion().setFromAxisAngle(Y,o.T[0]*.6*D2),J=[-1,1].map(s=>V(s*2,0,0).applyQuaternion(hy)),F=[o.fR,o.fL],K=[o.kR,o.kL];
 J.forEach((j,i)=>{if(hypot(...K[i])>.5)return;const h=hypot(hip.x+j.x-F[i][0],hip.z+j.z-F[i][2]);hip.y=min(hip.y,F[i][1]+sqrt(max(1,144-min(h,11.5)**2)))});
 const at=v=>v.applyQuaternion(QT).add(hip);push(at(V(o.n[0],12+o.n[1],o.n[2])),QT.clone().multiply(q3(o.H)));push(hip.clone(),QT);
 for(const[s,h,off]of[[-1,o.R,o.r],[1,o.L,o.l]]){const[S,q]=arm(s,h,off,h[3]);push(at(S),QT.clone().multiply(q))}
 J.forEach((j,i)=>{const f=V(F[i][0],F[i][1],F[i][2]),t=hip.clone().add(j).add(V(...K[i])),y=t.sub(f).normalize(),a=F[i][3]*D2,z=V(sin(a),0,cos(a)),x=y.clone().cross(z).normalize();z.crossVectors(x,y);push(f.addScaledVector(y,12),new T.Quaternion().setFromRotationMatrix(M.makeBasis(x,y,z)))});return out}
// straight-legged walk: c = steps taken, s = stride in px, k = how much of the swing shows
export function walk(c,o={},s=9,k=1){const a=c*PI,sw=sin(a),foot=(ph)=>{const u=((c+ph)/2%1+1)%1,st=u<.56;if(st){const q=u/.56;return[lerp(s/2,-s/2,q),0]}const q=(u-.56)/.44;return[lerp(-s/2,s/2,ss(q)),sin(q*PI)*1.7]},l=foot(0),r=foot(1),w=cos(a);
 return{...REST,...o,p:[-sin(a)*.0+cos(a+.5)*.35*k,.1,.3],T:[w*7*k,3+abs(sw)*1.4,cos(a+.5)*1.6*k].map((v,i)=>v+(o.T||REST.T)[i]),H:[-w*5*k,-2-abs(sw)*1.2,-cos(a+.2)*1.4*k].map((v,i)=>v+(o.H||REST.H)[i]),R:o.R||[-6.1,-1.8+abs(w)*.5,.3+w*5.6*k,0],L:o.L||[6.1,-1.8+abs(w)*.5,.3-w*5.6*k,0],fL:[2,l[1],l[0]*k,-3],fR:[-2,r[1],r[0]*k,3]}}
