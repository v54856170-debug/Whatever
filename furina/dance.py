"""The dance, copied picture by picture from the clip (24 pictures a second).  Every number in the tables was read off the clip; between two pictures of the clip there are only smooth in-betweens, so it can be drawn at 60 a second.
One round has two shots: A, close: one arm after the other reaches for the camera (0..46), and B, the hall, seen from behind (0..55).
Sideways values are as seen in the picture (+ = right).  Arms: (outwards, forwards, up).  Lengths in pixels of a skin (a player is 32 high)."""
import numpy as np,math
FPS=60;ROUND=[(0,46),(102,149),(205,252),(307,354),(410,457),(513,560),(616,663),(719,766)];END=822;K=24.                       # first picture of A and of B in every round
A0,B0=[a for a,_ in ROUND],[b for _,b in ROUND];N=round(END/K*FPS);NA,NB=round(47/K*FPS)+1,round(56/K*FPS)+1
def where(i):
    """picture i of the film -> shot, picture of that shot, round"""
    for r in range(7,-1,-1):
        for s,L in(('B',B0),('A',A0)):
            f=round(L[r]/K*FPS)
            if i>=f:return s,(i-f+2 if (s,r)==('A',0) else max(0,i-f-1)),r         # the clip begins one of its pictures late; and a pose is reached in the middle of the time its picture is shown
smooth=lambda q:q*q*(3-2*q)
def through(X,Y,t):
    """a smooth line exactly through the measured values that never swings past them (monotone cubic)"""
    X=np.asarray(X,float);Y=np.asarray(Y,float).reshape(len(X),-1);t=np.clip(np.asarray(t,float),X[0],X[-1]);h=np.diff(X)[:,None];d=np.diff(Y,axis=0)/h;m=np.zeros_like(Y)
    if len(X)>2:
        a,b=d[:-1],d[1:];w1,w2=2*h[1:]+h[:-1],h[1:]+2*h[:-1];ok=a*b>0;m[1:-1]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    i=np.clip(np.searchsorted(X,t,side='right')-1,0,len(X)-2);H=h[i];q=((t-X[i])[:,None])/H
    return Y[i]*(1+2*q)*(1-q)**2+m[i]*H*q*(1-q)**2+Y[i+1]*q*q*(3-2*q)+m[i+1]*H*q*q*(q-1)
def rm(k,a):
    a=np.radians(a);c,s=np.cos(a),np.sin(a);return np.array({'X':[[1,0,0],[0,c,-s],[0,s,c]],'Y':[[c,0,s],[0,1,0],[-s,0,c]],'Z':[[c,-s,0],[s,c,0],[0,0,1]]}[k])
def track(D,t):return through(list(D),[np.atleast_1d(v) for v in D.values()],t)
SUB=16;BIG=dict(A=1.,B=1.15)                                                # Alice is as tall in the hall as Furina
# ---------- shot B
CAM=(913.,81.5,13.7,372.)                                                  # camera of the hall: focal length, distance, height, line of the horizon (pixels of the clip)
# picture: middle of the hips (x), belt (y), neck to belt sideways and up, floor under the feet (y)
BODY={0:(636,331,-11,71,558),1:(638,334,-23,68,558),2:(640,300,-43,103,556),3:(632,272,-50,104,534),5:(622,251,-57,100,525),9:(615,249,-60,100,524),11:(616,260,-57,103,540),12:(617,274,-57,105,550),13:(611,306,-43,97,556),14:(608,334,-9,63,558),15:(606,306,6,92,560),16:(600,271,8,100,562),17:(597,260,5,103,562),21:(588,246,11,97,560),26:(578,269,15,98,556),27:(578,300,9,91,556),28:(581,329,-6,55,552),29:(581,280,-6,72,545),30:(584,266,-11,75,526),31:(585,260,-14,86,525),32:(585,260,-8,89,525),34:(584,254,-3,85,525),38:(576,266,-3,92,525),39:(568,271,-3,85,525),40:(569,323,0,104,527),41:(566,326,0,49,527),42:(562,291,23,71,527),43:(562,271,23,74,524),44:(563,263,25,68,521),48:(558,251,23,68,514),51:(553,269,20,75,511),52:(555,311,3,57,508),53:(555,317,-3,42,508),54:(550,271,-3,46,508),55:(551,260,-3,60,508)}
# shoulder, elbow, hand: the arm on the left of the picture, then the one on the right
ARMS={0:(598,285,585,365,545,440,665,285,672,370,660,440),1:(590,290,560,350,495,225,655,285,697,240,668,120),2:(575,214,529,277,500,220,635,186,667,129,645,60),3:(564,209,541,277,484,226,627,151,679,114,640,48),5:(559,174,553,254,475,228,625,123,676,83,645,38),9:(560,165,554,240,480,212,612,130,661,94,630,35),11:(560,172,552,246,482,208,610,135,654,94,625,38),12:(558,185,547,263,480,208,612,150,655,106,625,60),13:(560,225,540,300,480,220,610,215,676,210,665,120),14:(585,290,566,370,541,431,628,290,645,370,655,430),
 15:(590,230,505,235,518,125,640,235,700,275,765,240),16:(584,174,518,180,525,110,652,197,698,217,740,226),17:(588,171,523,183,528,106,645,186,691,220,737,217),21:(579,154,528,163,525,90,648,177,688,197,740,190),26:(567,177,516,166,516,95,627,197,690,209,722,172),27:(570,215,538,272,512,125,625,220,663,271,712,190),28:(560,290,540,350,527,405,605,290,624,350,630,400),29:(548,231,532,306,522,386,605,231,618,306,612,380),30:(555,205,538,266,525,330,610,205,624,266,615,330),
 31:(550,191,513,226,517,283,616,191,650,226,641,270),32:(543,183,503,197,510,250,612,183,660,197,640,248),34:(549,183,504,191,511,238,615,183,652,191,638,234),38:(545,189,496,191,506,238,605,186,648,191,632,236),39:(541,197,496,197,505,245,600,197,653,197,634,245),40:(545,211,503,222,530,330,590,211,640,222,618,310),41:(535,290,518,350,512,395,590,290,606,350,610,395),42:(550,215,522,262,560,130,595,220,625,275,645,250),43:(570,186,539,151,557,116,616,214,622,277,650,250),44:(565,183,537,151,556,113,610,205,617,271,650,249),48:(567,171,532,146,550,112,608,190,616,266,652,240),51:(562,189,536,154,549,114,605,205,614,271,650,230),52:(530,266,512,283,540,130,580,270,599,289,645,238),53:(530,290,515,345,510,390,575,290,590,345,594,390),54:(530,240,518,290,524,335,572,240,584,290,576,335),55:(525,215,513,265,506,310,572,215,583,265,582,310)}
HEAD={0:(633,226),1:(611,237),2:(572,163),3:(570,131),5:(562,111),9:(553,114),11:(554,117),12:(552,129),13:(573,177),14:(604,240),15:(620,160),16:(627,131),17:(634,128),21:(625,106),26:(610,134),27:(612,157),28:(584,249),29:(571,180),30:(571,160),31:(584,143),32:(583,143),34:(575,134),38:(568,140),39:(570,151),40:(571,190),41:(555,260),42:(609,191),43:(616,174),44:(623,169),48:(612,157),51:(608,171),52:(573,226),53:(551,254),54:(544,209),55:(542,174)}
LONG={0:1,1:1.22,2:1.04,3:1,12:1,13:1.14,14:1,15:1.24,16:1.02,17:1,26:1,27:1.2,28:1,39:1,40:1.2,41:1,42:1.24,43:1.02,44:1,51:1,52:1.24,53:1}             # in the quickest pictures the arms get longer
TWIST={0:4,2:8,5:10,12:6,13:0,14:0,15:-8,16:-14,21:-18,26:-15,27:-6,28:0,29:6,30:10,31:18,34:20,38:18,39:14,40:4,41:0,42:-10,43:-14,48:-16,51:-14,52:-4,53:0,55:4}   # + = to the left of the picture
ROLL={0:-16,1:-32,2:-44,3:-46,5:-48,9:-46,11:-44,12:-42,13:-28,14:-8,15:-2,16:-10,21:-11,26:-12,27:-3,28:-16,29:-2,30:4,31:3,32:3,34:6,38:10,39:10,40:0,41:-14,42:20,43:6,44:7,48:8,51:8,52:18,53:-20,54:-22,55:-16}
YAW={0:12,2:14,5:14,9:10,12:8,13:0,14:-8,15:-22,16:-58,17:-66,21:-70,26:-60,27:-25,28:5,29:35,30:55,31:68,34:70,38:70,39:62,40:15,41:0,42:-28,43:-32,44:-28,51:-26,52:-10,53:5,55:15}
NOD={0:10,2:4,5:6,12:8,13:4,14:14,15:-6,16:10,21:12,26:8,27:-6,28:16,29:2,30:4,38:6,40:-10,41:16,42:-4,43:8,51:8,52:-4,53:16,54:12,55:6}
FL={0:(-2.1,0,0),2:(-2.1,0,0),3:(-2.6,.3,1.0),5:(-3.1,.3,1.2),9:(-3.1,.3,1.1),11:(-2.3,.1,.3),12:(-2.1,0,0),14:(-1.9,0,0),15:(-1.3,0,0),16:(-1.1,0,0),27:(-1.1,0,0),28:(-2.05,0,0),29:(-2.05,0,0),30:(-3.0,-.2,.6),31:(-4.6,-1,1.8),32:(-6.2,-2,4.2),34:(-7.0,-2.2,6.2),38:(-7.2,-2.2,7.0),39:(-3.2,-.6,2.2),40:(-2.05,0,0),42:(-2.05,0,0),43:(-1.3,0,.4),44:(-1.0,0,1.9),48:(-.9,0,2.4),51:(-1.0,0,1.7),52:(-2.05,0,0),55:(-2.05,0,0)}
FR={0:(2.1,0,0),2:(2.1,0,0),3:(1.8,0,.5),5:(1.6,0,.7),9:(1.7,0,.6),11:(2.0,0,.2),12:(2.1,0,0),14:(2.3,0,0),15:(12.8,-1,8.6),16:(14.9,-1.5,13.4),21:(15.2,-1.5,14.2),26:(15.0,-1.5,15.0),27:(7.0,-1,4.6),28:(2.1,0,0),29:(2.05,0,0),30:(3.2,-.2,.6),31:(4.8,-1,1.7),32:(6.2,-2,3.8),34:(7.0,-2.4,5.8),38:(7.2,-2.4,6.6),39:(3.4,-.6,2.2),40:(2.05,0,0),42:(2.05,0,0),43:(1.9,-.3,.6),44:(1.7,-1.3,3.3),48:(1.8,-1.4,4.0),51:(1.8,-1.3,3.2),52:(2.05,0,0),54:(2.1,0,0),55:(2.6,-.3,1.4)}
KL={0:(-.25,1,0),2:(-.4,1,0),3:(-1,.35,0),9:(-1,.35,0),12:(-.4,1,0),29:(-.2,1,0),30:(.5,1,0),31:(.8,.8,-.4),32:(.9,.5,-.8),38:(.9,.5,-.8),39:(.6,1,0),40:(-.1,1,0),55:(-.2,1,0)};KR={0:(.25,1,0),2:(.4,1,0),3:(-.3,1,0),9:(-.3,1,0),12:(.4,1,0),29:(.2,1,0),30:(-.5,1,0),31:(-.8,.8,-.4),32:(-.9,.5,-.8),38:(-.9,.5,-.8),39:(-.6,1,0),40:(.1,1,0),42:(.3,1,0),43:(1,.4,0),51:(1,.4,0),52:(.3,1,0),55:(.2,1,0)}
SL={0:1,2:1,3:1.12,5:1.14,9:1.14,11:1.04,12:1,55:1};SR={0:1,2:1,3:1.03,9:1.04,12:1,14:1,15:1.06,16:1.04,26:1.04,28:1,42:1,44:1.1,51:1.1,52:1,55:1}                             # a little more leg, so that a knee can bend while she stands tall
def bodyB(rx,hz,ts,sq,tf,tw,hf,hr,ht,d2):
    """-> middle of the head and of the hips in the picture"""
    k=BIG['B'];w=1/math.sqrt(sq);T=rm('Y',ts)@rm('X',tf)@rm('Z',tw);H=T@rm('Z',ht)@rm('Y',hr-ts)@rm('X',hf-tf*.5);h=np.array([0,0,hz/sq])+T@np.array([0,0,12.])+H@np.array([0,0,4.4]);Fo,Di,Hi,Ho=CAM;D=Di+d2;f=lambda x,y,z:np.array([512+Fo*(rx+x*w*k)/(D+y*w*k),Ho-Fo*(z*sq*k-Hi)/(D+y*w*k)]);return f(*h),f(0,0,hz/sq)
def fit(x,y,dx,up,g,hd,tw,hf,hr,ht):
    """how she has to stand so that her head and hips are where they are in the clip"""
    Fo,Di,Hi,Ho=CAM;D=Fo*Hi/(g-Ho);d2=(D-Di)*(.5 if D<Di else 1.);near=(Di+d2)/D;q=math.hypot(dx,up)/97*D/Di*(1.12 if g>540 else 1);bend=min(1,(1-min(1,q))/.5);sq=1-.20*bend+.10*max(0,min(1,(up-92)/12))*(abs(dx)<20);tf=2+24*bend;h0=min(13.9,((g-y-45*up/97)/(Fo/D))*.655);l0=math.degrees(math.atan2(dx,max(up,70)))*.8
    g2=Ho+Fo*Hi/(Di+d2);X=np.array([(x-512)*(Di+d2)/Fo,h0,l0,sq]);goal=np.array([hd[0],hd[1]])                             # the floor under her feet moves with the distance, the head stays where it is
    def err(X):
        a,b=bodyB(X[0],X[1],X[2],X[3],tf,tw,hf,hr,ht,d2);return np.array([(a[0]-goal[0])/8,(a[1]-goal[1])/8,(b[0]-x)/22,(X[1]-h0)/1.2,(X[2]-l0)/7,(X[3]-sq)/.05,max(0,X[1]-14.3)*4,max(0,.74-X[3])*60])
    for _ in range(25):
        e=err(X);J=np.stack([(err(X+np.eye(4)[i]*1e-3)-e)/1e-3 for i in range(4)],1);X=X-np.linalg.solve(J.T@J+1e-6*np.eye(4),J.T@e)
    return X,tf,d2
def shotB(t):
    n=sorted(BODY);hz=[];sq=[];lean=[];front=[];root=[];k1=lambda D:track(D,n)[:,0]
    for f,tw,hf,hr,ht in zip(n,k1(TWIST),k1(NOD),k1(ROLL),k1(YAW)):
        X,tf,d2=fit(*BODY[f],HEAD[f],tw,hf,hr,ht);hz.append(X[1]);sq.append(X[3]);lean.append(X[2]);front.append(tf);root.append((X[0],d2))
    o=dict(sq=through(n,sq,t)[:,0]);o['hip']=np.c_[np.zeros(len(t)),np.zeros(len(t)),through(n,np.array(hz)/np.array(sq),t)];ts=through(n,lean,t)[:,0];o['torso']=np.c_[through(n,front,t)[:,0],ts,track(TWIST,t)[:,0]];o['head']=np.c_[track(NOD,t)[:,0],track(ROLL,t)[:,0]-ts,track(YAW,t)[:,0]];o['root']=through(n,root,t);o['stretch']=track(LONG,t)[:,0]
    for j,nm,g in((0,'la',-1),(6,'ra',1)):                                    # directions as angles from hanging down (0) over sideways (90) to up (180), so that they turn and never jump
        U=[];F=[]
        for f in sorted(ARMS):
            sx,sy,ex,ey,hx,hy=ARMS[f][j:j+6];u=math.degrees(math.atan2(g*(ex-sx),ey-sy));v=math.degrees(math.atan2(g*(hx-ex),hy-ey))
            if u<-90:u+=360
            while v-u>185:v-=360
            while v-u<-175:v+=360
            if F and abs(v+360-F[-1])<abs(v-F[-1]) and v+360-u<215:v+=360
            if g<0 and 43<=f<=51:u,v=118,176                                     # the head of a Minecraft player is wide: the hand goes up beside it
            U.append(u);F.append(v)
        a=np.radians(through(sorted(ARMS),U,t)[:,0]);b=np.radians(through(sorted(ARMS),F,t)[:,0]);p,q=math.radians(5),math.radians(14);o[nm]=np.stack([np.c_[np.sin(a)*math.cos(p),np.full(len(t),math.sin(p)),-np.cos(a)*math.cos(p)],np.c_[np.sin(b)*math.cos(q),np.full(len(t),math.sin(q)),-np.cos(b)*math.cos(q)]],1)
    for k,D in dict(fl=FL,fr=FR,kl=KL,kr=KR).items():o[k]=track(D,t)
    o['sl']=track(SL,t)[:,0];o['sr']=track(SR,t)[:,0];o['air']=np.zeros(len(t));return o
# ---------- shot A
CA=dict(loc=(.4,-22.6,16.4),f=575.,pitch=13.5)
HITS=[-12.2,.1,12.5,24.4,36.4,48.4,60.5]                                    # the moments when the body is lowest and a hand is up; odd ones: the hand on the left of the picture
EYE=[(-.5,245),(.2,252),(1.4,219),(2.8,187),(4.8,152),(6.8,137),(8.8,130),(9.6,132),(10.7,150),(11.8,245)]                                   # height of the glasses in the picture after a hit: she comes up slowly and falls in one picture
EYEX={0:524,1:519,2:507,3:506,5:502,7:499,9:496,11:497,12:504,13:510,14:512,17:520,20:531,23:533,24:514,25:511,27:505,31:500,35:497,36:504,38:511,41:520,44:531,47:533}
# hand on the right of the picture before and after its hit: place in the picture and distance from the camera; which way the elbow points (sideways, front, up); length of the arm
HAND=[(-12.4,(800,600,21)),(-10.8,(790,625,21)),(-9.3,(715,655,19)),(-8.3,(655,630,15)),(-7.3,(590,610,10.8)),(-5.3,(500,588,7.9)),(-3.3,(468,570,7.1)),(-2.3,(468,540,6.9)),(-1.3,(470,520,6.8)),(-.3,(446,500,7.0)),(.5,(500,515,7.8)),(1.5,(700,650,17)),(3.,(770,635,20.5)),(5.,(795,610,21)),(12.4,(800,600,21))]
ELB=[(-12.4,(.4,-.6,0)),(-9,(.5,0,-.4)),(-6,(.4,.2,-.8)),(-1.3,(.2,.1,-1)),(.5,(.2,.1,-1)),(2,(.4,-.4,-.2)),(12.4,(.4,-.6,0))]
REACH=[(-12.4,1),(-5.3,1.),(-2.3,1.04),(-1.2,1.12),(-.3,1.20),(.5,1.16),(1.6,1.0),(12.4,1)]
def to_world(px,py,d):
    p=math.radians(90+CA['pitch']);c,s=math.cos(p),math.sin(p);return np.array(CA['loc'])+np.array([[1,0,0],[0,c,-s],[0,s,c]])@np.array([(px-512)/CA['f']*d,(288-py)/CA['f']*d,-d])
def to_picture(q):
    p=math.radians(90+CA['pitch']);c,s=math.cos(p),math.sin(p);v=np.array([[1,0,0],[0,c,-s],[0,s,c]]).T@(np.asarray(q)-np.array(CA['loc']));return 512+CA['f']*v[0]/-v[2],288-CA['f']*v[1]/-v[2]
def bodyA(up,rx,tf,ts,tw,hf,hs,ht):
    """-> squash, hip, torso matrix, glasses, all without the root"""
    sq=.90+.11*up;w=1/math.sqrt(sq);hip=np.array([0,0,10.6+1.5*up]);T=rm('Y',ts)@rm('X',tf)@rm('Z',tw);H=T@rm('Z',ht)@rm('Y',hs)@rm('X',hf-tf*.5);g=hip+T@np.array([0,0,12.])+H@np.array([0,-4.8,2.1]);S=np.array([w,w,sq]);return sq,hip,T,g*S+np.array([rx,0,0]),S
def shotA(t):
    f=np.arange(-26,50,.25);R={k:[] for k in('hip','sq','torso','head','root')};G=[]
    hit=np.array(HITS);X=[];Y=[]
    for i,h in enumerate(HITS):
        for u,y in EYE:X.append(h+u);Y.append(y)
    k=np.argsort(X);X=np.array(X)[k];Y=np.array(Y,float)[k];keep=np.r_[True,np.diff(X)>.15];ey=through(X[keep],Y[keep],f)[:,0];ex=track(EYEX,np.where(f<0,f+24,np.clip(f,0,47)))[:,0]
    # which arm comes next (1: the one on the right of the picture), softly
    P_={}
    for i,h in enumerate(HITS):g=1 if i%2==1 else -1;P_[h+.3]=-1.05*g;P_[h+1.5]=-.1*g;P_[h+3]=.35*g;P_[h+6]=.85*g;P_[h+8.5]=g;P_[h+11.6]=1.05*g                    # after hit i the other arm gets ready
    side=track(dict(sorted(P_.items())),f)[:,0]
    lean=through([h+u for h in HITS for u in(.2,3,8,11.5)],[v for h in HITS for v in(11,8,2.5,3)],f)[:,0]
    for i in range(len(f)):
        g=side[i];tf=8.;tw=-41*g;ts=lean[i]-1.5*g;hs=(2.+7.*g)-ts;ht=-tw*.90;lo,hi=-.6,1.6;hf=0.
        for _ in range(26):
            up=(lo+hi)/2;hf=8*(1-min(1,max(0,up)))-1;q=bodyA(up,0,tf,ts,tw,hf,hs,ht)[3];y=to_picture(q)[1]
            if y>ey[i]:lo=up
            else:hi=up
        rx=0
        for _ in range(3):q=bodyA(up,rx,tf,ts,tw,hf,hs,ht)[3];rx+=(ex[i]-to_picture(q)[0])*np.linalg.norm(q-np.array(CA['loc']))/CA['f']
        sq,hip,T,_,S=bodyA(up,rx,tf,ts,tw,hf,hs,ht)
        for n,v in zip(('hip','sq','torso','head','root'),(hip,sq,(tf,ts,tw),(hf,hs,ht),(rx,0))):R[n].append(v)
        G.append((hip,T,S,rx))
    A={n:np.zeros((len(f),2,3)) for n in('la','ra')};st={n:np.ones(len(f)) for n in('la','ra')}
    for n,g,odd in(('la',1,0),('ra',-1,1)):
        T_=[h for i,h in enumerate(HITS) if i%2==odd]                          # la is the hand on the right of the picture
        for i,x in enumerate(f):
            h=min(T_,key=lambda q:abs(x-q));v=x-h;px,py,d=through([a for a,_ in HAND],[b for _,b in HAND],[v])[0];px=px if g>0 else 2*514-px;W=to_world(px,py,d);hip,T,S,rx=G[i];sh=(hip+T@np.array([g*5.5,0,10.]));W=(W-np.array([rx,0,0]))/S;e=through([a for a,_ in ELB],[b for _,b in ELB],[v])[0]*np.array([g,-1,1]);k=through([a for a,_ in REACH],[b for _,b in REACH],[v])[0,0]
            D=W-sh;L=np.linalg.norm(D);k=min(1.42 if d<13 else 1.03+.39*max(0,(15-d)/2),max(k,L/11.9));u=D/L;L=min(L,11.9*k);p=e-(e@u)*u;p/=np.linalg.norm(p);y=math.sqrt(max(0,(6*k)**2-(L/2)**2));el=u*L/2+p*y;U=el/np.linalg.norm(el);F=u*L-el;F/=np.linalg.norm(F);A[n][i]=[[U[0]*g,-U[1],U[2]],[F[0]*g,-F[1],F[2]]];st[n][i]=k
    R={k:np.array(v,float).reshape(len(f),-1) for k,v in R.items()};o={k:through(f,v,t) for k,v in R.items()};o['sq']=o['sq'][:,0]
    for n in('la','ra'):o[n]=through(f,A[n].reshape(len(f),6),t).reshape(-1,2,3);o['st'+n[0]]=through(f,st[n],t)[:,0]
    z=np.ones((len(t),1));o.update(stretch=z[:,0],air=z[:,0]*0,fl=z*np.array([[-2.,0,0]]),fr=z*np.array([[2.,0,0]]),kl=z*np.array([[-.3,1,0]]),kr=z*np.array([[.3,1,0]]));return o
_R={}
def run(shot):
    """-> all values of the shot, SUB steps for every picture, from a moment before it begins"""
    if shot in _R:return _R[shot]
    PRE=1.0 if shot=='A' else .5;dt=1/FPS/SUB;n=int(((NA if shot=='A' else NB)/FPS+PRE+.1)/dt);t=(-PRE+np.arange(n)*dt)*K;o=(shotA if shot=='A' else shotB)(t);o['t0']=-PRE;o['dt']=dt;_R[shot]=o;return o
def pose(shot,i,late=0.):
    """the pose of picture i of a shot (late: seconds earlier, for things that follow)"""
    R=run(shot);return at(R,(i/FPS-late-R['t0'])/R['dt'])
def at(R,x):
    n=len(R['sq']);x=min(max(x,0),n-1.001);a=int(x);q=x-a;return {k:v[a]*(1-q)+v[a+1]*q for k,v in R.items() if k not in('t0','dt')}
# ---------- the eyes
E=dict(lid=0.,low=0.,arc=0.,lx=0.,ly=0.,size=1.,wide=0.,shine=1.,brow=.1,slant=0.,red=0.);e=lambda **k:{**E,**k}
OPEN=e(lid=.14,brow=.25,slant=.30,wide=.2);JOY=e(lid=1.,arc=1.,brow=.55,slant=-.15)
def mix(a,b,q):q=smooth(min(1,max(0,q)));x={n:a[n]*(1-q)+b[n]*q for n in a};x['arc']=b['arc'] if b['lid']>.9 else a['arc'];return x
def eyes(shot,i):
    f=i/FPS*K;return mix(OPEN,JOY,(f-29)/2) if shot=='B' else mix(OPEN,JOY,(f-26.3)/2.2)
