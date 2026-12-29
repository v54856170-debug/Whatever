"""Eight times "say you love me", and octo wears something else every time.  Cuts, words and movement are measured in the clip (30 pictures a second, move.json);
for its intro (pictures 0 to 13) octo is already there, out of focus.  Angles and arms like in ../trend/play.py"""
import json,os,numpy as np
FPS=24;F0=.25;IN=14;CUT=[14,59,102,144,190,235,277,319,364];N=round((364-F0)/30*FPS);HERE=os.path.dirname(os.path.abspath(__file__))
WORDS=[(14,24,39,48),(58,69,81,91),(103,114,126,138),(144,154,169,178),(189,199,214,223),(234,244,256,266),(279,289,301,313),(319,329,344,353)];SAY=['SAY','SAY YOU','SAY YOU LOVE','SAY YOU LOVE\nME']
src=lambda i:F0+i*30/FPS                                                     # picture of the clip that belongs to picture i
FIRST=[int(np.ceil((c-F0)*FPS/30-1e-6)) for c in CUT]                          # first picture of every shot
def shot(i):return max([0]+[k for k in range(8) if FIRST[k]<=i])
def word(i):
    if src(i)<IN:return -1                                                     # no words yet
    k=shot(i);return max([0]+[j for j,w in enumerate(WORDS[k]) if src(i)>=w-.5])
MOVE=[np.array(m) for m in json.load(open(HERE+'/move.json'))]
def move(i,lag=0.):
    k=shot(i);m=MOVE[k];x=src(i)-CUT[k]-lag;at=lambda x:(lambda x:m[:,int(x)]*(1-x%1)+m[:,int(x)+1]*(x%1))(min(max(x,0),m.shape[1]-1.001))
    if k or x>=0:return at(x)
    q=at(21.8+x)+(m[:,0]-at(21.8))*np.exp(x/4)                                 # the intro: the same bounce two beats earlier, drifting a little
    q[[0,3]]=m[[0,3],0]-np.array([6,5])*(1-np.exp(x/7));return q
Z=(0,0,0)
# body (forward, sideways, twist), head, right arm, left arm (upper arm, forearm, shoulder), turned, moved (pixels of the skin)
POSE=[dict(torso=(3,-3,0),head=(8,-7,-6),ra=((.42,.42,-.80),(-.50,.42,.80),(-.2,.75,-.70)),la=((.10,.26,-.96),(-.86,.42,-.30),(0,.4,0)),yaw=-17,off=(.7,0,0)),          # a hand at the cheek, shy
      dict(torso=(-3,3,0),head=(6,5,14),ra=((-.16,.42,-.92),(-.97,.22,.06),(-.6,.8,-.6)),la=((-.20,.74,-.96),(-.98,.12,.12),(-.7,2.0,-1.45)),yaw=-42,off=(.6,0,0)),      # turned away with folded arms, looking back
      dict(torso=(2,3,0),head=(7,-5,-6),ra=((.55,.30,-.80),(-.62,.36,.76),(-.1,.3,-.50)),la=((.16,-.04,-1),(.10,.16,-1),(0,0,0)),yaw=-24,off=(.3,0,0)),                     # a finger at the collar
      dict(torso=(3,0,0),head=(9,7,-9),ra=((-.02,.30,-.95),(-.86,.30,-.42),(-.4,.6,-1.0)),la=((-.04,.52,-.90),(-.90,.16,-.34),(-.5,1.5,-1.3)),yaw=-5,off=(.4,0,0))]     # arms folded in front, head to the side
E=dict(lid=0.,low=0.,arc=0.,lx=0.,ly=0.,size=1.,wide=0.,shine=1.,brow=.1,slant=-.8,red=0.);e=lambda **k:{**E,**k}
LOOK=[[e(lid=.42,brow=-.1),e(lid=.22),e(lid=1.,arc=-.35,brow=-.1),e(lid=0.,wide=.6,brow=.45,slant=-1.)],                                                            # one look for every word
      [e(lid=.50,brow=-.35,slant=-.3),e(lid=.30,slant=-.4),e(lid=.10,wide=.3,brow=.3),e(lid=.45,brow=-.1,slant=-.9)],
      [e(lid=.30),e(lid=1.,arc=-.35),e(lid=.12,wide=.3,brow=.3,slant=-1.),e(lid=.36,brow=.1,slant=-1.)],
      [e(lid=.55,brow=-.2,slant=-1.),e(lid=.38,slant=-1.),e(lid=1.,arc=-.35,slant=-1.),e(lid=.25,wide=.3,brow=.35,slant=-1.)]]
def eyes(i):
    k=shot(i);w=max(word(i),0);L=LOOK[k%4];x=dict(L[w])
    if w:
        q=min(1,max(0,(src(i)-WORDS[k][w]+1.2)/3.2));q=q*q*(3-2*q);a=L[w-1];x={n:a[n]*(1-q)+x[n]*q for n in x}
        if L[w]['lid']<.9<a['lid']:x['arc']=a['arc']*(1-q)
    return x
SIDE=[14,0,0,0]                                                                # pixels of the clip to the right: in the first pose the hood would touch the edge
S=29.5                                                                         # one pixel of the skin is 29.5 of the 576 pixels of the clip
def pose(i):
    k=shot(i);p=POSE[k%4];hx,hy,hr,bx,by,br=move(i);r=np.radians(br);dx,dy=350-310,170-557                                       # the points that were measured: middle of head and body
    ex,ey=bx+dx*np.cos(r)-dy*np.sin(r)-dx,by+dx*np.sin(r)+dy*np.cos(r)-dy;rx,ry=np.clip(hx-ex,-14,14),np.clip(hy-ey,-12,12)       # what the head does on its own
    q={n:np.array(p[n],float) for n in('torso','head','ra','la','off')};q['head'][1]+=np.clip((hr-br)*.9,-7,7)+rx*.16;q['head'][2]+=rx*.35;q['head'][0]-=ry*.45
    l=move(i,2.5);a=(l[4]-by)*.010;q['ra'][1,2]-=a;q['la'][1,2]-=a;q['ra'][0,0]+=a*.5;q['torso'][0]+=(by-l[4])*.10                    # the arms follow a little later
    return dict(**q,yaw=p['yaw']),(bx,by,br)
