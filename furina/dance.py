"""The dance, measured picture by picture in the clip (24 pictures a second) and played back with springs, so it can be drawn at any speed (here 60 a second).
One round has two shots: A, close: one arm after the other reaches for the camera (0..46), and B, the hall, seen from behind (0..55).
On every beat the body is pressed down, springs into the next pose, swings a little too far and then drifts slowly on.  Arms, hat, hair and coat tails follow later than the body.
Sideways values are as seen in the picture (+ = right).  Arms: (outwards, forwards, up).  Lengths in pixels of a skin (a player is 32 high)."""
import numpy as np,math
FPS=60;ROUND=[(0,46),(102,149),(205,252),(307,354),(410,457),(513,560),(616,663),(719,766)];END=822;K=24.                       # first picture of A and of B in every round
A0,B0=[a for a,_ in ROUND],[b for _,b in ROUND];N=round(END/K*FPS);NA,NB=round(47/K*FPS)+1,round(56/K*FPS)+1
def where(i):
    """picture i of the film -> shot, picture of that shot, round"""
    for r in range(7,-1,-1):
        for s,L in(('B',B0),('A',A0)):
            f=round(L[r]/K*FPS)
            if i>=f:return s,i-f,r
smooth=lambda q:q*q*(3-2*q)
def key(f,L,ease=smooth):
    """L: (time, value); the value moves softly from one to the next"""
    if f<=L[0][0]:return np.array(L[0][1],float)
    for (a,u),(b,v) in zip(L,L[1:]):
        if f<b:q=ease((f-a)/(b-a));return np.array(u,float)*(1-q)+np.array(v,float)*q
    return np.array(L[-1][1],float)
def curve(f,X,Y):return float(np.interp(f,X,Y))
class Spring:
    """a value that is pulled to its goal: hz how quick, z how much it swings (1 = not at all)"""
    def __init__(s,x,hz,z):s.x=np.array(x,float);s.v=np.zeros_like(s.x);s.w=2*math.pi*hz;s.z=z
    def step(s,goal,dt):s.v+=((goal-s.x)*s.w*s.w-2*s.z*s.w*s.v)*dt;s.x=s.x+s.v*dt;return s.x
class Swing:
    """the same for directions (upper arm, forearm): they turn around the joint and never jump through it; a half turn goes around the outside"""
    WAY=np.array([[.55,.75,.1],[.45,.85,.1]])
    def __init__(s,x,hz,z):s.x=np.array(x,float);s.x/=np.linalg.norm(s.x,axis=1,keepdims=True);s.v=np.zeros_like(s.x);s.w=2*math.pi*hz;s.z=z
    def step(s,goal,dt):
        g=goal/np.linalg.norm(goal,axis=1,keepdims=True);u=s.x;c=(g*u).sum(1,keepdims=True);t=g-c*u;p=s.WAY-(s.WAY*u).sum(1,keepdims=True)*u;t=t+p*np.clip(-c-.35,0,1)*.9;t/=np.maximum(1e-6,np.linalg.norm(t,axis=1,keepdims=True));a=np.arccos(np.clip(c,-1,1))
        s.v+=(t*a*s.w*s.w-2*s.z*s.w*s.v)*dt;s.v-=(s.v*u).sum(1,keepdims=True)*u;u=u+s.v*dt;s.x=u/np.linalg.norm(u,axis=1,keepdims=True);return s.x
# how quick and how loose every part is
SP=dict(hip=(7,.72),sq=(6.5,.42),torso=(6.2,.58),head=(4.6,.50),la=(6.0,.52),ra=(6.0,.52),stretch=(7,.6),legs=(9,.86),root=(6,1.),air=(10,.95))
SUB=16;LEAD=dict(A=1.5,B=1.2)                                               # springs come a little late, so their goals start this many pictures earlier
# ---------- shot B.  Arms: U upper arm, F forearm
SA=((.45,.05,-.85),(.35,.25,-.9))
def poseB(f):
    P=dict(
     hip=[(-1,(-.4,0,10.4)),(.7,(-.2,0,10.6)),(1.6,(2.4,0,12.6)),(3.2,(3.0,0,12.5)),(8,(3.1,0,12.4)),(10,(2.6,0,12.5)),(12.2,(1.6,0,12.4)),(13.7,(.3,0,9.9)),(14.5,(.3,0,9.9)),(15.4,(1.4,0,12.4)),(20,(1.9,0,12.4)),(26.2,(1.5,0,12.4)),(27.8,(.6,0,9.9)),(28.5,(.4,0,10)),(29.4,(.5,0,12.4)),(31,(1.4,0,12.4)),(38,(1.3,0,12.4)),(39.8,(.3,0,12.2)),(41,(0,0,9.8)),(41.7,(0,0,9.9)),(42.9,(-.2,0,12.4)),(45,(.2,0,12.4)),(51.4,(.4,0,12.4)),(53,(0,0,9.9)),(53.8,(0,0,10.2)),(55.2,(0,0,12.4)),(57,(1,0,12.4))],
     sq=[(-1,.80),(.4,.82),(1.5,1.08),(3,1.0),(12.3,1.0),(13.8,.76),(14.4,.77),(15.4,1.05),(17,1.0),(26.3,1.),(27.9,.77),(28.5,.79),(29.5,1.04),(31.2,1.0),(39,1.0),(40,1.05),(41.1,.75),(41.7,.77),(42.8,1.06),(44.6,1.),(51.5,1.0),(52.2,1.04),(53.2,.76),(53.9,.80),(55.2,1.07),(57,1.)],
     # to the front, sideways, twist
     torso=[(-1,(8,-9,4)),(.6,(8,-10,4)),(1.7,(4,-30,8)),(5,(3,-34,10)),(12,(4,-29,6)),(13.8,(10,-8,0)),(14.5,(9,-2,0)),(15.6,(-3,10,-12)),(20,(-4,13,-16)),(26.2,(-3,9,-18)),(28,(10,-3,0)),(28.6,(8,0,4)),(29.6,(-1,3,14)),(32,(2,8,26)),(38.5,(3,5,22)),(40,(0,0,6)),(41.3,(11,-4,0)),(41.9,(9,2,-4)),(43.2,(1,19,-14)),(47,(2,22,-18)),(51.4,(2,18,-16)),(53.2,(11,-4,0)),(54,(9,-6,0)),(55.4,(2,-12,4)),(57,(3,-26,8))],
     # down, sideways (on top of the body), turned (+ = to the left of the picture)
     head=[(-1,(12,-10,0)),(.6,(10,-10,4)),(2,(2,-17,10)),(6,(4,-19,14)),(12,(6,-16,8)),(13.8,(16,-4,0)),(14.6,(12,0,-14)),(16,(2,8,-42)),(21,(8,11,-50)),(26.2,(5,8,-44)),(28,(16,-6,0)),(29,(6,-3,16)),(31.5,(-2,-4,46)),(35,(3,-5,52)),(38.5,(4,-5,44)),(41.3,(17,-6,0)),(42.2,(10,0,-20)),(44,(3,12,-46)),(48,(9,14,-54)),(51.4,(6,11,-46)),(53.2,(17,-6,0)),(54.2,(12,-8,6)),(56,(4,-14,10))],
     la=[(-1,SA),(.6,SA),(1.3,((.8,.1,-.3),(.7,.1,.1))),(2.4,((.30,.25,-.92),(.90,.30,.36))),(6,((.34,.28,-.90),(.95,.22,.20))),(12.2,((.40,.25,-.88),(.96,.2,.10))),(13.8,((.5,0,-.8),(.6,0,-.8))),(14.4,((.6,.1,-.6),(.5,.1,.2))),(15.7,((.92,.05,.10),(.10,.10,1.))),(20,((.95,.05,-.14),(.12,.15,1.))),(26.3,((.95,.05,-.05),(.18,.2,1.))),(27.6,((.7,0,-.7),(.4,.1,-.2))),(28.4,SA),(29.6,((.22,0,-1),(.14,.1,-1))),(30.4,((.5,-.1,-.8),(.3,.1,-.95))),(31.6,((.97,-.05,.16),(.12,.15,-.97))),(38.6,((.97,-.05,.10),(.02,.2,-.97))),(40.2,((.7,0,-.7),(.4,.1,-.9))),(41.2,SA),(41.8,((.6,.1,-.2),(.4,.1,.7))),(43.2,((.52,.05,.85),(.0,.1,1.))),(47,((.58,.05,.81),(-.16,.12,.98))),(51.3,((.56,.05,.83),(-.08,.15,.98))),(52.3,((.50,.05,.86),(.16,.1,.98))),(53.6,((.86,.1,-.3),(.7,.2,.2))),(54.5,SA),(56,SA)],
     ra=[(-1,SA),(.6,SA),(1.3,((.8,.1,.1),(.6,.1,.8))),(2.4,((.74,.05,.66),(-.10,.10,.98))),(6,((.78,.05,.60),(-.38,.15,.92))),(12.2,((.76,.05,.60),(-.30,.15,.94))),(13.8,((.7,0,-.6),(.6,0,-.2))),(14.4,((.7,0,-.7),(.7,0,-.7))),(15.7,((.95,0,-.10),(.98,.05,.0))),(20,((.94,.05,-.30),(.97,.10,-.20))),(26.3,((.95,.05,-.18),(.97,.12,-.02))),(27.6,((.7,0,-.7),(.8,.1,-.5))),(28.4,SA),(29.6,((.22,0,-1),(.14,.1,-1))),(30.4,((.5,.1,-.8),(.5,.1,-.8))),(31.8,((.88,.1,-.40),(.96,.15,-.10))),(35,((.95,.05,-.10),(.97,.15,.05))),(38.6,((.95,.05,.0),(.95,.15,-.12))),(40.2,((.7,0,-.7),(.5,.1,-.85))),(41.2,SA),(41.8,((.5,.1,-.8),(.6,.1,-.6))),(43.2,((.42,.05,-.90),(.80,.25,-.10))),(47,((.40,-.05,-.92),(.72,.35,.36))),(51.5,((.42,.0,-.90),(.74,.35,.24))),(52.4,((.7,0,-.5),(.8,.2,-.2))),(53.3,SA),(56,SA)],
     # feet: left and right in the picture (sideways, to the front, height), and where the knee points
     fl=[(0,(-2.,0,0)),(1.6,(-2,0,0)),(3.1,(-2.2,.4,2.0)),(8,(-2.2,.4,1.8)),(10,(-2.0,.2,.6)),(12,(-1.9,0,0)),(14.4,(-1.2,0,0)),(15.4,(-.2,0,0)),(27,(-.2,0,0)),(28.4,(-1.7,0,0)),(29.3,(-2,0,0)),(30.6,(-3.4,-.8,.9)),(31.9,(-7.0,-4.6,4.6)),(35,(-7.6,-5.2,5.6)),(38,(-6.0,-4.2,4.0)),(39.7,(-2.6,0,.6)),(40.4,(-1.8,0,0)),(42.3,(-1.6,0,0)),(44,(-.2,0,.4)),(51,(-.1,0,1.0)),(52.4,(-1.4,0,0)),(56,(-1.7,0,0))],
     fr=[(0,(2.2,0,0)),(12,(2.2,0,0)),(13.9,(2.4,0,0)),(14.6,(4.5,0,2.)),(15.8,(14.2,-3.6,11.0)),(20,(14.6,-3.8,13.2)),(26,(14.2,-3.6,14.4)),(27.5,(6.5,-1,5)),(28.5,(2,0,0)),(29.3,(2,0,0)),(30.6,(3.4,-.8,.9)),(31.9,(4.4,-5.0,4.0)),(35,(4.8,-5.6,5.0)),(38,(4.2,-4.4,3.6)),(39.7,(2.8,0,.6)),(40.4,(1.8,0,0)),(42.3,(1.8,0,0)),(44,(1.5,-.6,2.6)),(47,(1.0,-.7,3.4)),(51,(1.2,-.7,3.2)),(52.4,(1.8,0,0)),(54.4,(1.9,0,0)),(56,(3.4,-.4,1.5))],
     air=[(29.7,0),(31.8,4.2),(35.2,5.0),(38,3.8),(39.9,0),(42.5,0),(44.1,2.7),(50.8,3.3),(52.3,0)],
     root=[(-1,(11.2,0)),(12.6,(10.6,0)),(15.4,(7.2,0)),(27,(6.2,0)),(30,(6.0,.2)),(39.8,(5.0,2)),(42.6,(4.9,2.5)),(52.3,(4.4,10)),(56,(4.5,10))])
    o={k:key(f,v) for k,v in P.items()};o['kl']=np.array([-.9,.75,0]) if f<29.8 or f>40 else np.array([-.7,1,.1]);o['kr']=key(f,[(29,(.25,1,0)),(31,(.4,1,.1)),(39,(.4,1,.1)),(41,(.4,1,0)),(43.5,(1,.35,0)),(51.5,(1,.35,0)),(53,(.3,1,0))]);o['stretch']=key(f,[(.6,1.),(1.4,1.14),(3.4,1.),(14,1.),(15.2,1.16),(17,1.),(28.6,1),(29.6,1.08),(31,1.),(41.6,1),(42.8,1.18),(44.6,1.),(51.6,1),(52.4,1.12),(53.5,1.)])
    return o
# ---------- shot A
NEUT=((.24,.02,-1),(.20,.18,-.97));BACK=((.52,-.42,-.80),(.50,-.10,-.86))
REACH=[(-11.4,NEUT),(-9.8,((.24,.06,-.97),(.12,.24,-.95))),(-8,((.10,.34,-.93),(-.12,.60,-.78))),(-5.4,((-.12,.66,-.74),(-.34,.76,-.56))),(-2.4,((-.20,.74,-.66),(-.38,.84,-.42))),(-1.1,((-.24,.74,-.66),(-.38,.88,-.24))),(-.2,((-.34,.56,-.80),(-.44,.74,.42))),(.8,((-.34,.54,-.82),(-.44,.62,.60))),(1.4,((-.04,.50,-.86),(-.05,.6,.3))),(2.5,NEUT),(4.6,BACK),(10,BACK),(12.6,NEUT)]
HITS=[(-12.2,'l'),(0.2,'r'),(12.6,'l'),(24.4,'r'),(36.3,'l'),(48.4,'r'),(60.6,'l')]                                                       # when the hand is up, and which one (l: the hand on the right of the picture, her left)
def last(f):return max([k for k,h in enumerate(HITS) if h[0]<=f+.45] or [0])
UP_T=[-.45,.35,1,2,3,4,6,8,10.4,11.4];UP_V=[.02,.0,.12,.42,.66,.80,.90,.95,1.,.96]                                                  # how far the body is up again after a hit
def poseA(f):
    k=last(f);u=f-HITS[k][0];up=curve(u,UP_T,UP_V);nxt=HITS[min(k+1,len(HITS)-1)][1];g=1 if nxt=='l' else -1                           # g: the next arm that reaches
    tw=curve(u,[-.4,.9,2.0,4.5,8,11.2,12],[-34,-26,0,20,33,38,36])*g                                                                  # at first still the twist of the last one
    o=dict(hip=(-.3*g*curve(u,[1,6,12],[0,1,1]),0,10.7+1.4*up),sq=.91+.10*up,torso=(10-3*up,-2.4*g*curve(u,[-.4,1,3,8,12],[-1,-.6,0,.8,1]),-tw),head=(-2+10*(1-up),(4 if g>0 else -1.5)*curve(u,[0,3,8],[0,.4,1]),tw*.86),stretch=1.,root=(0,0),air=0.)
    for n in 'lr':
        T=[h[0] for h in HITS if h[1]==n];a=min(T,key=lambda q:abs(f-q-(.0 if f<q else -1.)) if -12.4<f-q<12.4 else 99);v=f-a
        if v>12.4 or v<-12.4:v=6.
        q=key(v,REACH);o['la' if n=='l' else 'ra']=q
        o['st'+n]=curve(v,[-8,-5,-2,-.4,.8,1.6],[1,1.16,1.30,1.36,1.28,1.])
    o.update(fl=(-2,0,0),fr=(2,0,0),kl=(-.3,1,0),kr=(.3,1,0));return {k_:np.array(v,float) for k_,v in o.items()}
FAST={'A':dict(hip=(11,.80),sq=(10,.62),torso=(8,.66),head=(6.5,.60),la=(11,.66),ra=(11,.66),stl=(10,.8),str=(10,.8)),'B':{}}
_R={}
def run(shot):
    """-> all values of the shot, SUB steps for every picture, from one second before it begins"""
    if shot in _R:return _R[shot]
    P=poseA if shot=='A' else poseB;lead=LEAD[shot];PRE=1.0 if shot=='A' else .5;dt=1/FPS/SUB;n=int(((NA if shot=='A' else NB)/FPS+PRE+.1)/dt);t0=-PRE;S=None;out={}
    for i in range(n):
        t=t0+i*dt;g=P(t*K+lead)
        if S is None:
            S={k:(Swing if k in('la','ra') else Spring)(v,*FAST[shot].get(k,SP.get(k,SP['legs' if k[0] in 'fk' else 'root']))) for k,v in g.items()};out={k:np.empty((n,)+np.shape(v)) for k,v in g.items()}
        for k,v in g.items():out[k][i]=S[k].step(v,dt)
    out['t0']=t0;out['dt']=dt;_R[shot]=out;return out
def pose(shot,i,late=0.):
    """the pose of picture i of a shot (late: seconds earlier, for things that follow)"""
    R=run(shot);x=(i/FPS-late-R['t0'])/R['dt'];return at(R,x)
def at(R,x):
    n=len(R['sq']);x=min(max(x,0),n-1.001);a=int(x);q=x-a;return {k:v[a]*(1-q)+v[a+1]*q for k,v in R.items() if k not in('t0','dt')}
# ---------- the eyes
E=dict(lid=0.,low=0.,arc=0.,lx=0.,ly=0.,size=1.,wide=0.,shine=1.,brow=.1,slant=0.,red=0.);e=lambda **k:{**E,**k}
OPEN=e(lid=.14,brow=.25,slant=.30,wide=.2);PEEK=e(lid=.30,brow=.0,slant=.55);JOY=e(lid=1.,arc=1.,brow=.55,slant=-.15)
def mix(a,b,q):q=smooth(min(1,max(0,q)));x={n:a[n]*(1-q)+b[n]*q for n in a};x['arc']=b['arc'] if b['lid']>.9 else a['arc'];return x
def eyes(shot,i):
    f=i/FPS*K
    if shot=='B':return mix(OPEN,JOY,(f-29)/2)
    x=mix(OPEN,PEEK,(f-9)/3);x=mix(x,OPEN,(f-13)/2.5);x=mix(x,PEEK,(f-21)/3);return mix(x,JOY,(f-26.3)/2.2)
