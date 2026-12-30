"""The puppets: layers of chars.js on joints.  Turning the head = the parts slide by different amounts (depth)."""
from fx import *
ORDER=dict(mizar=['back','neck','body','face','EYES','MOUTH','brows','locks','hair','pin'],alcor=['back','neck','body','tail','scarf','face','pin','EYES','MOUTH','brows','hair'])
DEEP=dict(back=-.12,neck=0,face=.35,EYES=1.,MOUTH=1.05,brows=1.05,locks=.5,hair=.60,pin=.80);NECK=(600,900)
class Actor:
    def __init__(s,n):
        s.n=n;s.p={k:Pic(f'{n}_{k}',1200,raw=True) for k in ORDER[n]+['white','iris','lash','lids','happy','smile','open','sad'] if k.islower()};s.f={};q=s.p;s.d=dict(DEEP,**(dict(pin=.35) if n=='alcor' else {}))
        if n=='mizar':
            s.f['back']=Rig(q['back']).wave([(300,620),(900,620),(900,1000),(300,1000)],(600,480),26,1.9,2.6,40,0.);s.f['locks']=Rig(q['locks']).wave([(350,560),(850,560),(850,900),(350,900)],(600,470),24,1.6,2.2,30,0.);s.f['hair']=Rig(q['hair']).wave([(380,500),(820,500),(820,660),(380,660)],(600,300),9,1.5,2.,24,0.);s.f['body']=Rig(q['body']).wave([(200,1100),(1000,1100),(1000,1420),(200,1420)],(600,900),12,2.2,2.6,60,0.)
        else:s.f['tail']=Rig(q['tail']).wave([(660,980),(900,980),(900,1300),(660,1300)],(740,940),34,1.7,1.8,20,0.);s.f['hair']=Rig(q['hair']).wave([(340,280),(860,280),(860,660),(340,660)],(600,560),9,1.4,2.,40,0.)
        h,w=int(q['lash'].h/8)+2,int(q['lash'].w/8)+2;s.y,s.x=np.mgrid[0:h,0:w].astype(F32)*8
    def off(s,k,yaw,pitch,t,breath=1.):
        d=s.d.get(k,0);br=4*math.sin(t*2.2)*breath;return (yaw*46*d,pitch*34*d+br) if k not in('body','tail','scarf','neck') else (0,br*.5)
    def pt(s,P,t,at,z=1.,r=0.,head=0.,yaw=0.,pitch=0.,**k):
        """a point of the face -> its place on the screen"""
        dx,dy=s.off('EYES',yaw,pitch,t);a=math.radians(r+head);x,y=P[0]-NECK[0]+dx,P[1]-NECK[1]+dy;return (at[0]+z*(math.cos(a)*x-math.sin(a)*y),at[1]+z*(math.sin(a)*x+math.cos(a)*y))
    def __call__(s,t,at,z=1.,r=0.,head=0.,yaw=0.,pitch=0.,open_=1.,gaze=(0,0),mouth='smile',eyes=None,brow=0.,wind=1.,blur=0.):
        """yaw / pitch -1..1, open_ 0..1; `at` = where the neck is on the screen"""
        o=np.zeros((H,W,4),F32)
        def put(p,f,k,mul=None):
            dx,dy=s.off(k,yaw,pitch,t);a=r+(head if k not in('body','tail','scarf','neck') else 0);v=(NECK[0]-dx,NECK[1]-dy);R=region(mul[0] if mul else p,v,at,z,a,45*max(1,abs(wind)) if f is not None else 2)
            if R[0].stop<=R[0].start or R[1].stop<=R[1].start:return
            q=samp(p,v,at,z,a,f,R)
            if mul:q=q*samp(mul[0],v,at,z,a,mul[1],R)[...,3:]
            o[R]=o[R]*(1-q[...,3:])+q
        for k in ORDER[s.n]:
            if k=='EYES':
                if eyes in('happy','lids') or open_<.12:put(s.p[eyes or 'lids'],None,k);continue
                e=max(.12,min(1.15,open_));D=np.zeros((*s.y.shape,2),F32);D[...,1]=(s.y-700)*(1/e-1);E=D.copy();E[...,0]-=gaze[0]*15;E[...,1]-=gaze[1]*11;l=np.zeros_like(D);l[...,1]=(s.y-712)*(1/(.35+.65*e)-1);put(s.p['white'],D,k);put(s.p['iris'],E,k,(s.p['white'],D));put(s.p['lash'],l,k)
            elif k=='MOUTH':put(s.p[mouth],None,k)
            else:
                f=s.f[k](t)*wind if k in s.f else None
                if k=='brows' and brow:f=np.zeros((*s.y.shape,2),F32);f[...,1]=brow*(np.abs(s.x-600)-88)*.22*-1 if brow>0 else -brow*(np.abs(s.x-600)-88)*.22
                put(s.p[k],f,k)
        return gb(o,blur) if blur else o
blink=lambda t,*T:min([1.]+[abs(t-b)/.09 for b in T])
