"""What everybody does, second by second. Timings were measured in the original clip; times are seconds from the start of the video.
Angles in degrees. Body part pose = (forward, sideways, twist); arms: forward lifts the arm to the front, sideways lifts it away from the body (minus: across the chest)."""
import numpy as np,math
FPS=24;DUR=55.0
CAST=['lumpain','abyss909','smilezz90','octoxxxy']
# scenes: who, room, start, end, sway seconds, first moment of the sway
SC=[(0,'day',6.50,18.05,2.0,.2),(1,'dusk',18.05,29.72,2.75,.3),(2,'day',29.72,41.36,2.55,.1),(3,'dusk',41.36,49.05,2.9,.9),(2,'dusk',49.05,53.50,2.55,.1)]
# lines: scene, starts typing, finished, text (own words, same rhythm as the clip)
LN=[(0,6.53,8.17,'Hey, hey... you came back!'),(0,8.60,10.93,'Did you log on for me, or just the loot?'),(0,11.33,13.50,'I even saved you a seat next to the crafting table, okay?'),(0,14.23,16.83,"So stay on my server a while. The night's too long alone."),
    (1,18.10,19.33,'Uh... hi there.'),(1,20.07,22.43,'I baked you a cake. It took three buckets!'),(1,22.97,25.33,"If a creeper gets you, I'll grab your stuff."),(1,26.07,28.63,"Every world I start has room for you. I hope that's not weird..."),
    (2,29.77,31.23,'Care for one more duel?'),(2,31.80,33.87,"I'd let you win. Well... maybe once."),(2,34.63,36.67,"It's only blocks, I know."),(2,37.70,40.33,'But out of everyone on the tab list, you are the one I respawn for.'),
    (3,41.40,42.73,"Don't log off yet."),(3,43.36,45.33,'I counted every block you ever broke.'),(3,46.20,48.20,'I check if you are on.. EVERY NIGHT!'),
    (4,49.40,51.83,"Everyone else got kicked. It's only you and me on here now! ;)")]
POP=[(49.37,.050,.045),(50.55,.700,.175)]          # the little windows: when, where (share of the picture)
FADE=(53.08,53.50)
# title: each silhouette's start, centre x, foot y (share of the picture at the end of the zoom), size, colour, pose
SIL=[(3,.58,.545,.425,.415,'#dcbcd7'),(1,1.30,.775,.53,.43,'#d782f0'),(0,2.28,.425,.83,.50,'#af64e4'),(2,2.86,.745,.985,.70,'#e655af')]
Z0,ZT=1.83,1.55                                    # the zoom at the start and how fast it eases out
# ---------- poses.  Each scene has a base and changes during the lines
Z=(0,0,0)
def P(torso=Z,head=Z,ra=(0,4,0),la=(0,4,0),dx=0,dy=0,dz=0):return dict(torso=torso,head=head,ra=ra,la=la,off=(dx,dy,dz))
A1=P((2,0,-7),(3,-5,10),(66,-77,0),(84,-60,0));A2=P((4,2,-10),(8,8,16),(68,-77,0),(87,-60,0));A3=P((1,-2,10),(-2,-7,-16),(60,-74,0),(74,30,0));A3b=P((2,-3,4),(0,8,6),(60,-74,0),(66,24,0));A4=P((6,0,-2),(6,5,2),(70,-75,0),(88,-58,0));A5=P((2,-3,-6),(-3,-10,8),(67,-77,0),(84,-60,0))
B1=P((6,3,14),(12,8,-6),(72,-30,0),(74,-30,0));B2=P((3,-2,10),(2,-7,-12),(84,-27,0),(86,-27,0));B3=P((8,2,8),(8,9,4),(66,-31,0),(80,-29,0));B4=P((4,4,16),(14,10,-14),(74,-31,0),(74,-31,0));B5=P((4,-2,8),(-2,-6,0),(80,-28,0),(82,-28,0))
C1=P((5,0,0),(-2,-3,0),(104,26,0),(18,14,0));C2=P((8,3,-6),(4,7,8),(122,16,0),(18,16,0));C3=P((2,-2,6),(8,-6,-8),(92,34,0),(16,12,0));C4=P((11,0,0),(-6,4,0),(112,20,0),(22,14,0));C5=P((13,2,8),(-8,7,-6),(90,4,0),(26,14,0))
D1=P((4,-2,-6),(4,-8,4),(64,-29,0),(60,-29,0));D2=P((8,2,-10),(10,8,10),(72,-28,0),(67,-28,0));D3=P((7,-3,-9),(-3,-12,-2),(84,2,0),(62,-29,0));D4=P((16,0,0),(-14,15,0),(80,-26,0),(75,-26,0),dy=2.2)
E1=P((6,0,0),(-2,-3,0),(108,22,0),(20,14,0));E2=P((16,1,0),(-12,5,0),(118,14,0),(28,10,0),dy=2.2)
KEY=[(6.3,A1),(8.55,A2),(11.2,A3),(12.75,A3b),(14.1,A4),(16.0,A5),(18.05,B1),(20.0,B2),(22.8,B3),(24.4,B5),(25.95,B4),(28.0,B2),(29.72,C1),(31.65,C2),(34.5,C3),(37.5,C4),(39.15,C5),(41.36,D1),(43.2,D2),(44.35,D3),(46.1,D1),(47.42,D4),(49.05,E1),(50.5,E2)]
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
    for s,a,b,x in LN:
        if a<=t<b+.05:
            n=int((t-a)/(b-a)*len(x));c=x[min(n,len(x)-1)].lower();k=1 if c in'aeiouy' else 0
            if int(t*8)%2==0 and c!='.' and c!=' ':k=max(k,int(((t-a)*4.2)%1<.55))
    return e,k
# ---------- soft springs: a pose is eased into, goes a touch past and settles; the head arrives a little later than the body
HZ=240;NN=int(DUR*HZ)+HZ
def flat(p):return np.array([*p['torso'],*p['head'],*p['ra'],*p['la'],*p['off']],float)
def spring():
    X=np.zeros((NN,15));T=[flat(p) for _,p in KEY];w=np.array([2*math.pi/v for v in[.95]*3+[1.12]*3+[1.0]*3+[1.08]*3+[.95]*3]);z=np.array([.80]*3+[.70]*3+[.74]*3+[.72]*3+[.85]*3);x=T[0].copy();v=x*0;j=0
    for i in range(NN):
        t=i/HZ
        while j+1<len(KEY) and KEY[j+1][0]<=t:
            j+=1
            if KEY[j][0] in CUT:x=T[j].copy()+np.array([-3,0,0,5,0,0,-9,0,0,-9,0,0,0,0,0]);v=x*0
        fast=1.9 if KEY[j][1] is D4 else 1;a=(w*fast)**2*(T[j]-x)-2*z*w*fast*v;v=v+a/HZ;x=x+v/HZ;X[i]=x
    return X
_X=spring()
def scene(t):
    for k,s in enumerate(SC):
        if s[2]<=t<s[3]:return k,s
    return None,None
def pose(t):
    """-> dict of angles, body offset in pixels of the skin, sway included"""
    x=_X[int(min(max(t,0),DUR)*HZ)].copy();k,s=scene(t);k,s=(0,SC[0]) if s is None else(k,s);w=2*math.pi*(t-s[2]-s[5])/s[4];br=2*math.pi*t/3.1
    sw=math.sin(w);sl=math.sin(w-.55);x[1]+=2.2*sw;x[4]+=2.4*sl;x[5]+=2.0*math.sin(w/2-.4);x[3]+=1.4*math.sin(2*w-.6);x[6]+=2.0*math.sin(w-.7);x[9]+=2.0*math.sin(w-.9);x[7]+=.9*math.sin(br);x[10]+=.9*math.sin(br+.3);x[12]+=.55*sw;x[14]+=.18*math.sin(2*w-.5)+.10*math.sin(br)
    for q,a,b,l in LN:   # a small nod while talking
        if a<=t<b+.25:x[3]+=1.5*math.sin(2*math.pi*2.05*(t-a))*min(1,(t-a)/.3,max(0,(b+.25-t)/.3))
    if k==1:g=2.6*(1-math.cos(2*math.pi*1.25*(t-18.05)))*(.35+.65*math.sin(math.pi*((t-18.05)%2.95)/2.95)**2);x[7]+=g;x[10]+=g          # shy: the hands tap together
    if k==2:g=math.exp(-((t-33.35)/.42)**2)+.6*math.exp(-((t-36.2)/.35)**2);x[7]+=8*g*math.sin(2*math.pi*2.1*(t-33.35))                                   # a wagging finger
    if 47.5<=t<49.05:x[4]+=.9*math.sin(t*41)*(1 if int(t*24)%3 else 0);x[12]+=.05*math.sin(t*73)
    return dict(torso=x[0:3],head=x[3:6],ra=x[6:9],la=x[9:12],off=x[12:15])
YAW=[-10,12,-4,10,-4]
