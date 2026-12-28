"""What everybody does, second by second. Timings were measured in the original clip; times are seconds from the start of the video.
Angles in degrees for body and head: (forward, sideways, twist).  An arm has an elbow: (direction of the upper arm, direction of the forearm, shoulder moved by), all as
(outwards, to the front, up) seen from that arm, so the same numbers mirror the pose on the other side."""
import numpy as np,math
FPS=24;DUR=55.0
CAST=['lumpain','octoxxxy','minimummin9497','ALICEGAMERPRO27']
# scenes: who, room, start, end, sway seconds, first moment of the sway
SC=[(0,'front',6.50,18.05,2.0,.2),(1,'back',18.05,29.72,2.75,.3),(2,'front',29.72,41.36,2.55,.1),(3,'back',41.36,49.36,2.9,.9),(3,'back',49.36,53.50,2.55,.1)]
HIT=47.93;RED=(49.05,49.36)             # the word the eyes snap open on, and the short red glitch after that line
# when somebody talks: scene, from, to (the text boxes stay empty, there are no mouths: eyes and head follow the words)
LN=[(0,6.53,8.17),(0,8.60,10.93),(0,11.33,13.50),(0,14.23,16.83),(1,18.10,19.33),(1,20.07,22.43),(1,22.97,25.33),(1,26.07,28.63),(2,29.77,31.23),(2,31.80,33.87),(2,34.63,36.67),(2,37.70,40.33),(3,41.40,42.73),(3,43.36,45.33),(3,46.20,48.20),(4,49.40,51.83)]
POP=[(49.77,.050,.045),(50.50,.700,.175)]          # the little windows: when, where (share of the picture)
FADE=(53.08,53.50)
# ---------- poses, the same as in the clip.  Each scene has one and changes it a little with every line
Z=(0,0,0);HANG=((.06,.05,-1),(.02,.18,-1),Z)
def P(torso=Z,head=Z,ra=HANG,la=HANG,dx=0,dy=0,dz=0):return dict(torso=torso,head=head,ra=ra,la=la,off=(dx,dy,dz))
def m(arm,u=Z,f=Z,s=Z):return tuple(tuple(np.add(p,q)) for p,q in zip(arm,(u,f,s)))
# 1: arms crossed
AR=((-.30,.60,-.74),(-.97,.06,.26),(-.9,1.0,.2));AL=((-.30,1.0,-.86),(-.97,.10,.20),(-.9,2.2,-.6))
A1=P((2,0,-7),(2,-5,9),AR,AL);A2=P((4,2,-10),(6,7,14),m(AR,f=(0,0,.05)),m(AL,f=(0,0,.05)));A3=P((0,-2,8),(-3,-6,-14),m(AR,u=(0,.04,.06)),m(AL,u=(0,.04,.06)));A4=P((6,0,-2),(6,5,3),AR,AL);A5=P((2,-3,-6),(-3,-9,8),m(AR,f=(0,0,.06)),m(AL,f=(0,0,.06)))
# 2: both hands up in front of the chest, the finger tips meet
BR=((-.05,.42,-.90),(-.70,.52,.50),(-.2,.5,0));BL_=((.02,.46,-.88),(-.76,.56,.36),(-.2,.6,0))
B1=P((6,3,14),(10,8,-8),BR,BL_);B2=P((3,-2,10),(2,-7,-12),m(BR,f=(0,.06,.10)),m(BL_,f=(0,.06,.10)));B3=P((8,2,8),(8,9,4),BR,BL_);B4=P((4,4,16),(13,10,-14),m(BR,f=(0,0,.06)),m(BL_,f=(0,0,.06)));B5=P((4,-2,8),(-2,-6,0),m(BR,f=(0,.05,.12)),m(BL_,f=(0,.05,.12)))
# 3 and 5: one hand up and pointing to the side, the other one on the hip
CR=((.40,.20,-.90),(.74,.44,.66),Z);CL=((.80,-.30,-.52),(-.80,.34,-.50),(.2,0,0))
C1=P((3,0,-4),(-2,-3,4),CR,CL);C2=P((6,3,-8),(3,7,10),m(CR,f=(-.10,.05,.22)),CL);C3=P((1,-2,2),(5,-6,-8),m(CR,f=(.05,0,-.08)),CL);C4=P((8,0,-3),(-5,4,2),m(CR,f=(-.06,.12,.12)),CL);C5=P((9,2,2),(-6,7,-5),m(CR,u=(.04,.08,.04),f=(-.10,.20,.16)),CL)
# 4: hands folded at the chest, close to the chin
DR=((-.12,.46,-.92),(-.64,.44,.53),(-.3,.5,-.3));DL=((-.06,.62,-.84),(-.81,.40,.38),(-.3,1.0,-.3))
D1=P((4,-2,-6),(4,-8,4),DR,DL);D2=P((8,2,-10),(9,8,10),m(DR,f=(0,0,.05)),m(DL,f=(0,0,.05)));D3=P((5,-3,-9),(-3,-11,-2),m(DR,f=(.05,.08,0)),m(DL,f=(.05,.08,0)));D4=P((16,0,0),(-14,13,0),m(DR,f=(0,.12,0)),m(DL,f=(0,.12,0)),dy=2.2)
E1=P((4,0,-4),(-2,-3,4),CR,CL);E2=P((13,1,-3),(-10,5,2),m(CR,f=(-.08,.14,.16)),CL,dy=2.0)
KEY=[(6.3,A1),(8.55,A2),(11.2,A3),(14.1,A4),(16.0,A5),(18.05,B1),(20.0,B2),(22.8,B3),(24.4,B5),(25.95,B4),(28.0,B2),(29.72,C1),(31.65,C2),(34.5,C3),(37.5,C4),(39.15,C5),(41.36,D1),(43.2,D2),(44.35,D3),(46.1,D1),(HIT,D4),(49.36,E1),(50.5,E2)]
CUT={6.3,18.05,29.72,41.36,49.36}
# ---------- eyes and head on the words.  WD: when a stressed word starts and how strong it is, read off the clip picture by picture (its text is typed along with the voice)
WD=[(6.53,1),(7.05,.9),(7.73,1),(8.87,.7),(9.57,1),(10.13,.5),(10.73,1),(11.40,.9),(11.80,.9),(12.10,.6),(12.73,.9),(13.30,1),(14.30,.6),(14.67,.6),(15.33,1),(15.80,1),(16.37,.9),(16.90,.6),(17.40,1),
    (18.13,.7),(18.53,.6),(18.90,1),(20.10,.5),(20.63,.9),(21.13,1),(21.67,.8),(22.20,1),(23.00,.8),(23.40,.8),(24.17,1),(24.60,.6),(25.13,1),(26.10,.6),(26.83,1),(27.35,1),(27.80,.5),(28.20,.9),(28.70,.6),(29.00,1),
    (29.80,.7),(30.40,1),(31.07,1),(31.83,.6),(32.20,1),(32.87,.6),(33.10,.7),(33.57,1),(34.67,.7),(35.00,.8),(35.53,.5),(35.90,1),(36.25,1),(37.73,.8),(38.33,1),(38.95,1),(39.43,.5),(39.83,.9),(40.30,.6),(40.70,1),
    (41.43,.9),(41.80,.6),(42.35,1),(43.40,.5),(43.60,1),(44.07,.9),(44.40,.6),(44.90,1),(45.25,.8),(46.40,1),(46.75,.7),(47.23,.8),(47.43,.9),(47.64,1),(49.42,.6),(50.00,1),(50.57,1),(50.97,.5),(51.35,.9),(51.75,.6),(52.05,1)]
def beat(t,late=.05,wide=.09):
    """0..1: how much t sits on a stressed word"""
    return min(1.,sum(k*math.exp(-((t-w-late)/wide)**2) for w,k in WD if abs(t-w)<.5))
SHAKE=[(11.38,4.2),(16.37,3.6),(23.05,3.0),(28.15,2.2),(35.88,2.6),(39.80,2.2),(51.32,2.2)]     # words that say no: a small shake of the head
BL=[20.05,22.64,24.86,26.36,30.10,31.52,35.52,37.20,38.02,40.32,42.76,45.84,49.66,51.02]
EY=dict(lid=0.,low=0.,arc=0.,slant=0.,lx=0.,ly=0.,size=1.,wide=0.,shine=0.,red=0.,wink=0.)
def E(**k):return {**EY,**k}
HAPPY=E(lid=.66,low=.34,arc=.42);SHUT=E(lid=.78,low=.22,arc=.06);SAD=E(lid=.26,slant=-.7,ly=-.15);BIG=E(wide=1.,size=1.15,shine=1.);HOPE=E(size=1.25,shine=1.);FIRM=E(lid=.28,slant=.5);MAD=E(wide=1.,size=.74,red=1.)
# scene, the word's time, the look (and how long the change takes)
EX=[(0,6.5,EY),
    # a worried question, hopeful at its end; shy; then love: eyes closed; opens on "you"; looks down at the fingers
    (1,18.05,E(lid=.18,slant=-.55)),(1,18.77,HOPE),(1,19.45,E(lx=.9,ly=-.2,lid=.25)),(1,20.50,E(size=1.1,shine=.5)),(1,21.13,HAPPY),(1,21.67,HOPE),(1,22.20,E(lx=-.9,ly=-.25,lid=.22)),
    # firm, twice with a bright accent; happy on together, big on forever, firm on never, happy to the end
    (1,22.95,FIRM),(1,24.17,E(size=1.2,shine=.6)),(1,24.45,E(lid=.28,slant=.5,lx=.5)),(1,25.13,E(size=1.3,shine=1.)),(1,26.05,E(lid=.15)),(1,26.67,HAPPY),(1,27.27,HOPE),(1,28.13,FIRM),(1,28.95,HAPPY),
    # asks, looks away on leaving, back at the viewer for the answer; love: closed; wide open on free
    (2,29.72,E(lid=.05)),(2,30.40,E(lid=.36,lx=-.8,slant=-.35)),(2,31.07,E(wide=.5,size=1.08,shine=.6)),(2,31.80,E(lid=.2,low=.08)),(2,32.12,HAPPY),(2,33.57,BIG),
    # doubt: looks down, sad on not, the lid sinks on the last word
    (2,34.60,E(lid=.16,low=.10)),(2,35.00,E(lid=.28,ly=-.2,lx=-.3)),(2,35.90,SAD),(2,36.30,E(lid=.55,slant=-.6,ly=-.25)),
    (2,37.68,E(lid=.06,shine=.6)),(2,38.33,HAPPY),(2,38.90,BIG),(2,39.80,E(lid=.34,slant=.35,low=.10)),(2,40.66,HAPPY),
    # helpless, searching, asking; love: closed; you; then the eyes follow something that flies away
    (3,41.36,SAD),(3,41.80,E(lx=-.8,lid=.2,slant=-.4)),(3,42.23,E(size=1.1,shine=.8,slant=-.4,lid=.12)),(3,42.98,E(lid=.4,slant=-.5,ly=-.2)),(3,43.60,HAPPY),(3,44.07,E(size=1.1,shine=1.,lid=.08)),(3,44.67,E(wide=.5,lx=.4,ly=.1)),(3,44.90,E(wide=.3,lx=.8,ly=.25),.3),(3,45.28,E(lid=.3,lx=.6,slant=-.7)),
    # thinks with closed eyes; they crack open as the last word starts and snap wide on its hit
    (3,46.05,E(lid=.35,low=.10,slant=-.3)),(3,46.40,SHUT),(3,47.62,E(lid=.45,low=.10),.12),(3,HIT+.03,MAD,.08),
    (4,49.36,E(lid=.06)),(4,49.93,HAPPY),(4,50.57,E(wide=.6,size=1.1,shine=1.)),(4,51.30,E(lid=.38,low=.14,slant=.3)),(4,52.00,HAPPY),(4,52.45,E(size=1.05,shine=1.,wink=1.))]
def eyes(t,who=None):
    """the eyes at t, rounded a little so that equal looks share one picture"""
    s=scene(t)[1];k_=scene(t)[0] or 0;j=max(i for i,q in enumerate(EX) if q[0]==k_ and (q[1]-.05<=t or EX[i-1][0]!=k_));k,a,e,*d=EX[j];x=dict(e)
    if j and EX[j-1][0]==k:q=min(1,max(0,(t-a+.05)/(d[0] if d else .17)));q=q*q*(3-2*q);x={n:EX[j-1][2][n]*(1-q)+e[n]*q for n in e}       # the change is half done when the word starts
    p=beat(t,.06,.07)                                                                                                             # and they stay alive on every stressed word
    if x['arc']>.3:x['arc']+=.15*p
    elif x['red']<.5 and x['lid']<.6:x['size']+=.10*p;x['lid']=max(0,x['lid']-.08*p)
    for b in BL:                                                                                                                  # a blink: quick down, a bit slower up
        if x['arc']<.2 and -.02<=t-b<.23:u=t-b;c=min(1,max(0,(u+.02)/.07)) if u<.09 else max(0,1-(u-.09)/.13);x['lid']=x['lid']+(1-x['lid'])*c
    x={n:round(round(v/.05)*.05,2) for n,v in x.items()};x['red']=float(x['red']>=.5);w=who or CAST[s[0] if s else 0];return dict(EY) if w=='lumpain' else x          # lumpain's face has no eyes: only the head speaks
def head_name(i,e):return f'h{i}_'+'_'.join(f'{round(e[n]*100)}' for n in('lid','low','arc','slant','lx','ly','size','wide','shine','red','wink'))
def head_pictures(i):return {head_name(i,e):e for e in(eyes(q/FPS) for q in range(round(SC[0][2]*FPS),round(FADE[1]*FPS)+1) if (scene(q/FPS)[1] or [None])[0]==i)}
# ---------- soft springs: a pose is eased into, goes a touch past and settles; the head arrives a little later than the body, the forearm later than the upper arm
HZ=240;NN=int(DUR*HZ)+HZ
def flat(p):return np.array([*p['torso'],*p['head'],*[v for k in('ra','la') for q in p[k] for v in q],*p['off']],float)      # 3 body, 3 head, 9+9 arms, 3 place
def spring():
    G=([.95]*3,[1.12]*3,[.98]*3,[1.10]*3,[1.0]*3,[1.04]*3,[1.16]*3,[1.0]*3,[.95]*3);DZ=(.80,.70,.76,.70,.85,.74,.68,.85,.85);X=np.zeros((NN,27));T=[flat(p) for _,p in KEY];w=2*math.pi/np.array([v for q in G for v in q]);z=np.repeat(DZ,3);x=T[0].copy();v=x*0;j=0;IN=np.zeros(27);IN[0]=-3;IN[3]=5;IN[11]=IN[20]=-.16;IN[8]=IN[17]=-.05
    for i in range(NN):
        t=i/HZ
        while j+1<len(KEY) and KEY[j+1][0]<=t:
            j+=1
            if KEY[j][0] in CUT:x=T[j].copy()+IN;v=x*0
        fast=1.9 if KEY[j][1] is D4 else 1;a=(w*fast)**2*(T[j]-x)-2*z*w*fast*v;v=v+a/HZ;x=x+v/HZ;X[i]=x
    return X
_X=spring()
def scene(t):
    for k,s in enumerate(SC):
        if s[2]<=t<s[3]:return k,s
    return None,None
def pose(t):
    """-> body and head angles, both arms (upper arm, forearm, shoulder), body offset in pixels of the skin, sway included"""
    x=_X[int(min(max(t,0),DUR)*HZ)].copy();k,s=scene(t);k,s=(0,SC[0]) if s is None else(k,s);w=2*math.pi*(t-s[2]-s[5])/s[4];br=2*math.pi*t/3.1
    sw=math.sin(w);sl=math.sin(w-.55);x[1]+=2.2*sw;x[4]+=2.4*sl;x[5]+=2.0*math.sin(w/2-.4);x[3]+=1.4*math.sin(2*w-.6);x[24]+=.55*sw;x[26]+=.18*math.sin(2*w-.5)+.10*math.sin(br)
    for o in(6,15):x[o+2]+=.018*math.sin(br);x[o+5]+=.045*math.sin(w-.8)+.02*math.sin(br+.4);x[o+1]+=.012*math.sin(br+.3)
    q=1.45 if s[0]==0 else 1;x[3]+=2.3*q*(beat(t,.05,.105)-.25*beat(t,.30,.13))                                                  # a nod on every stressed word, more where there are no eyes
    for a,g in SHAKE:
        if 0<=t-a<.95:x[4]+=g*q*math.sin(2*math.pi*(t-a)/.62)*math.sin(math.pi*(t-a)/.95)**.7
    if k==0:x[5]+=4*math.exp(-((t-10.55)/.38)**2)-3.5*math.exp(-((t-9.55)/.4)**2);x[3]+=3.5*math.exp(-((t-13.55)/.45)**2)+2.5*math.exp(-((t-7.85)/.35)**2)            # asks with a tilt, sinks into the dream, begs
    if k==1:g=.5*(1-math.cos(2*math.pi*1.25*(t-18.05)))*(.35+.65*math.sin(math.pi*((t-18.05)%2.95)/2.95)**2);x[9]+=.13*g;x[18]+=.13*g                       # shy: the finger tips tap together
    if k in(2,4):g=math.exp(-((t-33.35)/.42)**2)+.6*math.exp(-((t-36.2)/.35)**2)+.5*math.exp(-((t-51.0)/.4)**2);x[11]+=.13*g*math.sin(2*math.pi*2.1*(t-33.35))    # the pointing hand wags
    if HIT+.05<=t<RED[1]:x[4]+=.9*math.sin(t*41)*(1 if int(t*24)%3 else 0);x[24]+=.05*math.sin(t*73)
    q=lambda o:(x[o:o+3],x[o+3:o+6],x[o+6:o+9]);return dict(torso=x[0:3],head=x[3:6],ra=q(6),la=q(15),off=x[24:27])
YAW=[-10,12,-4,10,-4]
