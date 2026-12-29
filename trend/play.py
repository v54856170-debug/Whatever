"""What everybody does, second by second.  Everything here follows the original clip: the heads move exactly like there (move.json: turn, sideways, up and down of every
head, measured picture by picture), the bodies and the pointing hand swing with the same length and strength, the eyes change on the same picture.
Times are seconds from the start of the video.  Angles in degrees for body and head: (forward, sideways, twist).  An arm has an elbow: (direction of the upper arm,
direction of the forearm, shoulder moved by), all as (outwards, to the front, up) seen from that arm, so the same numbers mirror the pose on the other side."""
import numpy as np,math,json,os
FPS=24;DUR=55.0
CAST=['lumpain','octoxxxy','minimummin9497','ALICEGAMERPRO27'];NAME=['lumpain','octo','mini','Alice']          # the skins, and the names shown in the video
# scenes: who, room, start, end
SC=[(0,'front',6.50,18.05),(1,'back',18.05,29.72),(2,'front',29.72,41.36),(3,'back',41.36,49.36),(2,'back',49.36,53.50)]
RED=(49.05,49.36)                                  # the short red glitch at the end of scene 3
POP=[(49.767,.0445,.0435),(50.50,.692,.1715)]      # the little windows: when, where (share of the picture)
FADE=(53.10,53.50)
def scene(t):
    for k,s in enumerate(SC):
        if s[2]<=t<s[3]:return k,s
    return None,None
# ---------- one pose for each scene, like in the clip
Z=(0,0,0);HANG=((.06,.05,-1),(.02,.18,-1),Z)
def P(torso=Z,head=Z,ra=HANG,la=HANG):return dict(torso=torso,head=head,ra=ra,la=la,off=Z)
AR=((-.16,.42,-.92),(-.97,.22,.06),(-.6,.8,-.4));AL=((-.20,.74,-.96),(-.98,.10,.02),(-.7,2.0,-.9))          # arms crossed
BR=((-.05,.42,-.90),(-.70,.52,.50),(-.2,.5,0));BL=((.02,.46,-.88),(-.76,.56,.36),(-.2,.6,0))                  # both hands up, the finger tips meet
CR=((.40,.20,-.90),(.80,.40,.58),Z);CL=((.80,-.30,-.52),(-.80,.34,-.50),(.2,0,0))                             # one hand points to the side, the other one is on the hip
DR=((-.12,.46,-.92),(-.64,.44,.53),(-.3,.5,-.3));DL=((-.06,.62,-.84),(-.81,.40,.38),(-.3,1.0,-.3))           # hands folded at the chest, close to the chin
# body, head (sideways: + leans to the right of the picture; twist: - faces the left), right arm, left arm, moved by, the whole figure turned
BASE=[dict(torso=(2,5,0),head=(1,-3,-3),ra=AR,la=AL,off=(-1.2,0,0),yaw=-8),dict(torso=(5,-6,0),head=(3,6,-5),ra=BR,la=BL,off=(1.4,0,0),yaw=-7),
      dict(torso=(1,0,0),head=(0,0,0),ra=CR,la=CL,off=(0,0,0),yaw=-3),dict(torso=(4,3,0),head=(2,-2,-4),ra=DR,la=DL,off=(-.6,0,0),yaw=-7),dict(torso=(1,0,0),head=(0,0,0),ra=CR,la=CL,off=(0,0,0),yaw=-3)]
# swing of the body: seconds, moment it leans furthest to the right, degrees; seconds sideways, moment, clip pixels
SW=[(1.94,8.43,1.5,1.90,7.30,2.5),(2.24,20.27,1.0,2.24,19.17,9.1),(2.17,30.85,1.1,2.17,30.82,2.2),(2.82,41.71,1.4,2.82,41.71,3.0),(2.16,51.17,1.1,2.16,51.18,2.2)]
HAND={2:(2.44,35.90),4:(2.44,51.92)}               # the pointing hand: seconds, moment it is highest
MOVE=[np.array(m) for m in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'move.json')))];PX=24.5        # one pixel of a skin is 24.5 pixels of the clip
def pose(t):
    """-> body and head angles, both arms (upper arm, forearm, shoulder), body offset in pixels of the skin"""
    k,s=scene(t);k=0 if k is None else k;b=BASE[k];W=2*math.pi;P,p0,A,Q,q0,X=SW[k];co=lambda per,at,d=0.:math.cos(W*(t-at-d)/per)
    to,he=np.array(b['torso'],float),np.array(b['head'],float);ra,la=[np.array(b[n],float) for n in('ra','la')];of=np.array(b['off'],float)
    m=MOVE[k];x=(t-SC[k][2])*FPS;i=int(min(max(x,0),m.shape[1]-2));f=min(max(x-i,0),1);turn,mx,my=m[:,i]*(1-f)+m[:,i+1]*f
    lean=A*co(P,p0);side=X*co(Q,q0);to[1]+=lean*1.25;to[2]+=1.6*co(P,p0,.25);to[0]+=.7*co(P,p0,.5);of[0]+=side/PX;of[2]+=.10*co(P,p0,.55)
    rest=mx-side-math.sin(math.radians(turn))*4.2*PX
    he[1]+=turn-to[1]+b['torso'][1]*.35;he[2]+=.55*rest;he[0]+=.75*my                                      # what is left of the sideways and up-and-down movement turns the head
    d=.03*co(P,p0,.45);ra[1,2]+=d;la[1,2]+=d;ra[0,1]+=.015*co(P,p0,.3);la[0,1]+=.015*co(P,p0,.3)              # the arms follow a little later
    if k in HAND:h,h0=HAND[k];ra[1]+=np.array([-.10,.05,.17])*co(h,h0);ra[0,0]+=.03*co(h,h0,.2);la[0,0]+=.02*co(P,p0,.4)
    return dict(torso=to,head=he,ra=ra,la=la,off=of,yaw=b['yaw'])
# ---------- the eyes.  lid (0 open, 1 shut), low (lower lid), arc (closed and smiling), lx, ly (where they look), size (of the iris), wide (0..1), shine;
#            brow: how high the eyebrows are, slant: + angry, - worried; red: only for the glitch
EY=dict(lid=0.,low=0.,arc=0.,lx=0.,ly=0.,size=1.,wide=0.,shine=0.,brow=0.,slant=0.,red=0.)
def E(**k):return {**EY,**k}
STARE=E(wide=1.,brow=.5,slant=-.35);ASIDE=E(lid=.10,lx=-1.,size=.85,wide=.4,brow=-.1,slant=-1.);SHUT=E(lid=1.,brow=-.2,slant=-1.)
SOFT=E(shine=1.,size=1.05,wide=.5,brow=.35,slant=-.2);SMILE=E(lid=1.,arc=1.,brow=.55,slant=-.15)
OPEN=E(shine=1.,wide=.7,size=1.05,brow=.4,slant=-.45);LOVE=E(lid=1.,arc=1.,brow=.3,slant=-.45)
WORRY=E(lid=.12,size=1.1,wide=.35,brow=.15,slant=-1.);CALM=E(lid=1.,arc=-.35,brow=0.,slant=-.8);SHOCK=E(wide=1.,size=.42,brow=.8,slant=-.75)
# scene, time, look: exactly the pictures on which the clip changes them
EX=[(0,6.5,STARE),(0,11.40,ASIDE),(0,14.33,SHUT),(0,14.967,STARE),(1,18.05,SOFT),(1,20.133,SMILE),(1,23.10,SOFT),(2,29.72,OPEN),(2,32.667,LOVE),(2,35.633,OPEN),
    (3,41.36,WORRY),(3,46.40,CALM),(3,48.0,SHOCK),(4,49.36,OPEN)]
def eyes(t,who=None):
    k=scene(t)[0] or 0;L=[q for q in EX if q[0]==k];j=max([0]+[i for i,q in enumerate(L) if q[1]<=t+.045]);x=dict(L[j][2])
    if j:
        a=L[j-1][2];q=min(1,max(0,(t-L[j][1]+.045)/(.09 if L[j][2] is not SHOCK else .05)));q=q*q*(3-2*q)
        x={n:a[n]*(1-q)+x[n]*q for n in x}
        if L[j][2]['lid']<.5<a['lid']:x['arc']=a['arc']*(1-q)
    if RED[0]<=t<RED[1]:x['red']=1.
    return x
STICK=[EY,SOFT,OPEN,WORRY]                      # the stickers keep one face, like in the clip
# ---------- the chibis of the title, one pose for each: hands on the hips, a happy wave, pointing to the side, shy
HIP=((.86,-.10,-.52),(-.72,.30,-.62),(.2,0,0));WAVE=((.92,.10,-.52),(.97,.10,-.02),(.2,0,0))
CHIBI=[dict(torso=(0,0,0),head=(0,-4,0),ra=HIP,la=HIP,legs=((0,4),(0,4)),yaw=-14,look=OPEN),
       dict(torso=(0,3,0),head=(0,7,0),ra=WAVE,la=WAVE,legs=((0,1),(0,11)),yaw=14,look=SMILE),
       dict(torso=(0,0,0),head=(0,4,0),ra=((.88,.05,-.52),(.98,.10,.02),(.2,0,0)),la=HIP,legs=((0,4),(0,4)),yaw=-3,look=OPEN),
       dict(torso=(0,-2,0),head=(7,-7,0),ra=((.72,.10,-.72),(.42,.20,-.90),(.2,0,0)),la=((.50,.30,-.80),(-.80,.55,.10),(0,.6,0)),legs=((0,1),(0,6)),yaw=-10,look=SOFT)]
