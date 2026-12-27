// Acting rig for the solid-limb model: a pose is a handful of numbers, a move is a list of keyed poses.
// The timing comes from the user's own animation, measured frame by frame: a pose lands on the beat, settles for about half a second and never quite stops.
// Hips lead, then chest, head and arms, so nothing starts or ends all at once.
import * as T from 'three';
const {min,max,exp,sin,cos,PI,abs,sqrt,hypot,atan2,asin,floor}=Math,D2=PI/180,E3=new T.Euler(0,0,0,'YXZ');
export const cl=(v,a=0,b=1)=>min(b,max(a,v)),lerp=(a,b,p)=>a+(b-a)*p,sm=(a,b,v)=>{const p=cl((v-a)/(b-a));return p*p*(3-2*p)},ss=p=>{p=cl(p);return p*p*p*(p*(6*p-15)+10)},rnd=n=>{const s=sin(n*127.1+311.7)*43758.5453;return s-floor(s)};
export const key=(t,x)=>{if(x<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(x<=t[i][0])return lerp(t[i-1][1],t[i][1],(x-t[i-1][0])/(t[i][0]-t[i-1][0]));return t[t.length-1][1]};
export const q3=a=>new T.Quaternion().setFromEuler(E3.set(a[1]*D2,a[0]*D2,a[2]*D2,'YXZ'));const V=(...a)=>new T.Vector3(...a);
// at: ground position + heading of the whole figure; p: hips away from standing; T,H: chest and head [yaw,pitch,roll]; R,L: where the hands are, in chest space (px, waist = 0); r,l: slide of the shoulders; fR,fL: feet [x,y,z,turn]; kR,kL: where the top of the leg goes instead of the hip; tr: tremble
export const REST={at:[0,0,0,0],p:[0,0,0],T:[0,0,0],H:[0,0,0],n:[0,0,0],R:[-6.2,-2,.4,0],L:[6.2,-2,.4,0],r:[0,0,0],l:[0,0,0],fR:[-2.1,0,0,8],fL:[2.1,0,0,-8],kR:[0,0,0],kL:[0,0,0],tr:[0]};
// ---------- timing. A key says when a pose LANDS. The body leaves early, dips the other way first, arrives on the beat, swings a little past and settles.
// Every move is the answer of a damped spring to one smooth push, and moves are added up, so a new one can start before the last has finished and nothing ever jumps.
const HS=.05,TABS=new Map(),bump=u=>u<=0||u>=1?0:16*u*u*(1-u)*(1-u);
const STYLE={calm:{d:9,a:4,w:.05,per:11,z:.66},slow:{d:20,a:0,w:0,per:14,z:.78},flow:{d:9,a:6,w:.1,per:15,z:.48},drift:{d:18,a:8,w:.06,per:18,z:.6},hit:{d:6.5,a:4.5,w:.07,per:8.5,z:.6},slam:{d:4.6,a:6.5,w:.12,per:7,z:.52},soft:{d:12,a:0,w:0,per:11,z:.85},move:{d:12,a:0,w:0,per:5,z:1},fall:{d:9,a:5,w:.1,per:6,z:.55}};
function table(e,d,a,w,per,z){const id=[e,d,a,w,per,z].join();let t=TABS.get(id);if(t)return t;const go=x=>(e==='fall'?cl(x/d)**2.2:ss(x/d))-(a?w*bump((x+a*.7)/a):0),om=2*PI/per,x0=-a-1,n=floor((d+a+70)/HS),Y=new Float32Array(n);let y=0,v=0,hit=-1;
 for(let i=0;i<n;i++){const x=x0+i*HS;v+=(om*om*(go(x)-y)-2*z*om*v)*HS;y+=v*HS;Y[i]=y;if(hit<0&&y>.94)hit=x}t={Y,x0:x0-(e==='move'?0:hit),n};TABS.set(id,t);return t}
const resp=(t,x)=>{const q=(x-t.x0)/HS;if(q<=0)return 0;if(q>=t.n-1)return 1;const i=floor(q);return t.Y[i]+(t.Y[i+1]-t.Y[i])*(q-i)};
// hips first, then chest, arms and head: [delay, how loose, how much it rings]
const PART={at:[0,1,9],p:[-.6,1,0],T:[0,1,0],H:[1.3,1.25,-.08],n:[1,1.2,0],R:[.9,1.15,-.05],L:[1.7,1.2,-.07],r:[.4,1,0],l:[.9,1,0],fR:[-1,1,9],fL:[-.2,1,9],kR:[0,1,9],kL:[0,1,9],tr:[0,1,9]};
// arms are kept as angles round the shoulder (0 down, -90 forward, -180 up), so they always travel in an arc and go overhead by the front
const enc=(h,off,s)=>{const d=[h[0]-s*5.5-off[0],h[1]-7.7-off[1],h[2]-off[2]],n=hypot(...d)||1;let p=atan2(-d[2],-d[1]);if(p>1.75)p-=2*PI;return[p,asin(cl(d[0]/n,-1,1)),n,h[3]]};
// keys: [frame, pose changes, {e:'hit'|'soft'|'slam'|'fall' (land on the frame) | 'move' (start on it), d,a,w: length, wind-up frames and size, h: drift during the hold}]
// loose: how far head and arms trail behind the body
export function track(keys,loose=1){let cur=REST,last=null;const K=keys.map(([f,p,o={}])=>{cur={...cur,...p};const v={...cur,R:enc(cur.R,cur.r,-1),L:enc(cur.L,cur.l,1),at:[...cur.at]};if(last)while(v.at[3]-last>180)v.at[3]-=360;if(last)while(v.at[3]-last<-180)v.at[3]+=360;last=v.at[3];return{f,v,o:{e:'hit',h:.05,...STYLE[o.e||'hit'],...o}}});
 const M={};for(const k in REST){const[lag,soft,ring]=PART[k];M[k]=[];for(let i=1;i<K.length;i++){const D=K[i].v[k].map((x,j)=>x-K[i-1].v[k][j]);if(!D.some(x=>abs(x)>1e-6))continue;const o=K[i].o;M[k].push({f:K[i].f+lag*loose,D,h:ring>1||k==='tr'?0:o.h,t:table(o.e,o.d,ring>1?0:o.a,ring>1?0:o.w,o.per*soft,cl(o.z+ring,.3,1)),hop:k==='fR'||k==='fL'?min(2.6,hypot(D[0],D[2])*.5):0})}}
 return f=>{const o={};for(const k in REST){const v=[...K[0].v[k]];for(const m of M[k]){const x=f-m.f,r=resp(m.t,x);if(!r)continue;const q=r+(x>0?m.h*x/18*exp(1-x/18)*(1-exp(-x/3)):0);for(let j=0;j<v.length;j++)v[j]+=m.D[j]*q;if(m.hop)v[1]+=m.hop*max(0,4*r*(1-r))}o[k]=v}
  for(const[k,r,s]of[['R','r',-1],['L','l',1]]){const[p,a,n,t]=o[k],c=cos(a);o[k]=[s*5.5+o[r][0]+sin(a)*n,7.7+o[r][1]-c*cos(p)*n,o[r][2]-c*sin(p)*n,t]}return o}}
export const blendPose=(a,b,p)=>{const o={};for(const k in REST)o[k]=a[k].map((v,i)=>lerp(v,b[k][i],p));return o};
export const spring=(e,x,o={})=>{const s={...STYLE[e],...o};return resp(table(e,s.d,s.a,s.w,s.per,s.z),x)};
// smooth noise, -1..1
export const wob=(x,s=0)=>{const i=floor(x);return lerp(rnd(i*1.7+s*13.3),rnd((i+1)*1.7+s*13.3),ss(x-i))*2-1};
// breathing, a slow shift of weight over the planted feet, and a shiver that flows instead of flickering
export function alive(o,f,seed=0,k=1){const t=f/30,a=t*2.3+seed*2.4,b=t*1.05+seed*5.1,s=o.tr[0]*.55,j=i=>wob(t*8.5+i*3.7,seed*3+i)*s;return{...o,p:[o.p[0]+sin(b)*.32*k,o.p[1],o.p[2]+sin(b*.7+1)*.2*k],
 T:[o.T[0]+sin(b)*1.5*k+j(1),o.T[1]+sin(a)*1.3*k+j(2),o.T[2]-sin(b)*1.3*k+j(3)],H:[o.H[0]+sin(b*1.3+2)*2*k+j(4)*1.6,o.H[1]-sin(a-.5)*1.5*k+j(5)*1.4,o.H[2]+sin(b-.5)*1.5*k+j(6)*1.2],R:[o.R[0]+j(7)*.2,o.R[1]+sin(a-.7)*.2*k+j(8)*.2,o.R[2]+sin(b+2)*.4*k,o.R[3]],L:[o.L[0]+j(9)*.2,o.L[1]+sin(a-.9)*.2*k+j(10)*.2,o.L[2]+sin(b+2.6)*.4*k,o.L[3]]}}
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
