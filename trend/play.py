"""What everybody does, second by second. Timings were measured in the original clip; times are seconds from the start of the video.
Angles in degrees for body and head: (forward, sideways, twist).  An arm has an elbow: (direction of the upper arm, direction of the forearm, shoulder moved by), all as
(outwards, to the front, up) seen from that arm, so the same numbers mirror the pose on the other side."""
import numpy as np,math
FPS=24;DUR=55.0
CAST=['lumpain','octoxxxy','minimummin9497','ALICEGAMERPRO27']
# scenes: who, room, start, end, sway seconds, first moment of the sway
SC=[(0,'front',6.50,18.05,2.0,.2),(1,'back',18.05,29.72,2.75,.3),(2,'front',29.72,41.36,2.55,.1),(3,'back',41.36,49.05,2.9,.9),(3,'back',49.05,53.50,2.55,.1)]
# when somebody talks: scene, from, to (the text boxes stay empty)
LN=[(0,6.53,8.17),(0,8.60,10.93),(0,11.33,13.50),(0,14.23,16.83),(1,18.10,19.33),(1,20.07,22.43),(1,22.97,25.33),(1,26.07,28.63),(2,29.77,31.23),(2,31.80,33.87),(2,34.63,36.67),(2,37.70,40.33),(3,41.40,42.73),(3,43.36,45.33),(3,46.20,48.20),(4,49.40,51.83)]
POP=[(49.37,.050,.045),(50.55,.700,.175)]          # the little windows: when, where (share of the picture)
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
KEY=[(6.3,A1),(8.55,A2),(11.2,A3),(14.1,A4),(16.0,A5),(18.05,B1),(20.0,B2),(22.8,B3),(24.4,B5),(25.95,B4),(28.0,B2),(29.72,C1),(31.65,C2),(34.5,C3),(37.5,C4),(39.15,C5),(41.36,D1),(43.2,D2),(44.35,D3),(46.1,D1),(47.42,D4),(49.05,E1),(50.5,E2)]
CUT={6.3,18.05,29.72,41.36,49.05}
# ---------- faces: open, blink, closed (happy), wide, talk
BL=[7.4,9.9,12.2,15.1,17.3,19.2,21.6,24.9,27.2,30.6,33.2,36.9,39.3,42.3,45.7,51.6]
def face(t):
    e='open'
    for b in BL:
        if b<=t<b+.13:e='blink'
    if 13.55<=t<14.15 or 25.4<=t<26.05 or 33.0<=t<34.55 or 45.35<=t<46.15:e='happy'
    if 47.45<=t<49.05:e='wide'
    k=0
    for i,(s,a,b) in enumerate(LN):       # the mouth: open and shut at the pace of syllables, a little uneven
        if a<=t<b+.05:x=(t-a)*4.3+.22*math.sin((t-a)*5.1+i);k=int(x%1<.56)
    return e,k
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
    for q,a,b in LN:   # a small nod while talking
        if a<=t<b+.25:x[3]+=1.5*math.sin(2*math.pi*2.05*(t-a))*min(1,(t-a)/.3,max(0,(b+.25-t)/.3))
    if k==1:g=.5*(1-math.cos(2*math.pi*1.25*(t-18.05)))*(.35+.65*math.sin(math.pi*((t-18.05)%2.95)/2.95)**2);x[9]+=.13*g;x[18]+=.13*g                       # shy: the finger tips tap together
    if k in(2,4):g=math.exp(-((t-33.35)/.42)**2)+.6*math.exp(-((t-36.2)/.35)**2)+.5*math.exp(-((t-51.0)/.4)**2);x[11]+=.13*g*math.sin(2*math.pi*2.1*(t-33.35))    # the pointing hand wags
    if 47.5<=t<49.05:x[4]+=.9*math.sin(t*41)*(1 if int(t*24)%3 else 0);x[24]+=.05*math.sin(t*73)
    q=lambda o:(x[o:o+3],x[o+3:o+6],x[o+6:o+9]);return dict(torso=x[0:3],head=x[3:6],ra=q(6),la=q(15),off=x[24:27])
YAW=[-10,12,-4,10,-4]
