"""What happens, and when.  Only numbers, no Blender.  Time T runs in pictures of the clip (24 a second) through the whole film; strong beats of the song: 166.5, 179.3, 192.1, 205.1, 217.9, 230.6, 243.6.
    0..46     close: Alice comes hopping down the street towards us, the camera goes along in front of her                 46..102   the village street: she hops away dancing; everybody else is just walking, mini carries a chest full of honey bottles
    102..149  close again, the same way                         149..205  the street again: on the beat (179) she bumps into octo in the middle of a hop, and dances on as if nothing had happened; octo is spun around
    205..243  close: she still dances along.  Behind her octo comes up, draws a diamond sword (218), lifts it (231) and strikes; the film ends before the blade lands.  mini walks on with the honey
The dance is the one of ../furina/dance.py (unchanged).  Ground is at z=0 on the path; +y is away from us."""
import sys,os,math,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.realpath(HERE+'/../furina'));import dance as DA
END=608;LAST=512                                                                # pictures of the film (60 a second): length, first one of the last close shot
BUMP=179.3
def where(n):
    """picture of the film -> shot (A close, B street), picture of the dance, T"""
    s,i,_=DA.where(n);return s,i,n/2.5
through=DA.through
def keys(D,t):return through(list(D),[np.ravel(np.asarray(v,float)) for v in D.values()],[t])[0]
ease=lambda q:(lambda q:q*q*(3-2*q))(min(1,max(0,q)))
# ---------- the hops: between two deep drops of the dance (pictures 0, 14, 28, 41, 53) she pushes off, flies on in an arc and lands in the next drop
LOW=[0.,14.,28.,41.,53.,66.];OFF=[1.5,15.3,29.3,42.2,54.1];LAND=[12.7,26.7,39.5,51.7,64.7];HIGH=[4.,6.4,9.,8.6,8.6]
STOP=[(11.,-4.),(10.4,11.),(9.6,31.),(8.6,60.),(7.,90.),(5.,122.)]
def way(f):
    S=STOP
    for k in range(5):
        if OFF[k]<f<LAND[k]:
            u=(f-OFF[k])/(LAND[k]-OFF[k]);q=u+.045*math.sin(2*math.pi*u);return np.array(S[k])*(1-q)+np.array(S[k+1])*q,HIGH[k]*(1-abs(2*u-1)**1.9),u
    return np.array(S[min(range(6),key=lambda k:abs(LOW[k]-f))]),0.,-1.
def dance(f):
    P={k:(v.copy() if hasattr(v,'copy') else v) for k,v in DA.pose('B',f*2.5).items()};P['root'],up,u=way(f);k=min(range(6),key=lambda k:abs(LOW[k]-f));w=max(0,1-abs(f-LOW[k])/1.9);w=w*w*(3-2*w)
    s=float(P['sq']);P['sq']=(1-w)*(s+(.055*math.exp(-((u-.10)/.11)**2)+.05*math.exp(-((u-.95)/.10)**2) if u>=0 else 0))+w*min(s,.77);P['hip'][2]=(1-w)*min(P['hip'][2],14.2)+w*min(P['hip'][2],9.4)
    h=P['hip'][2];lo=min(max(q[2],h-13.75+.5*max(0,abs(q[0])-3)) for q in(P['fl'],P['fr']));P['air']=up-1.15*float(P['sq'])*max(0,lo)*float(np.interp(f,(28.5,30.5,38.,39.5),(1,0,0,1)));return P
RUN=1.6                                                                         # how fast she comes down the street in the close shots (units per picture of the clip)
def ahead(T):
    """close shots: she hops towards us and the camera goes back in front of her; how far she still is from the end of her way"""
    for a,b in((0,45.8),(102,148.6),(204.8,243.2)):
        if a-.01<=T<=b+.3:return RUN*(b-T)
    return 0.
def close(i,late=0.):
    """the dance of the close shots (i: 60 a second) as real hops: a push towards us after every landing, higher up, deeper down, and a little from side to side"""
    P=DA.pose('A',i,late);p=(i-60*late-1.5)/30;q=p%1;P=dict(P);u=math.sqrt(math.sin(math.pi*q)**2+.012)-.06
    P['root']=np.array(P['root'],float)+np.array([1.2*math.sin(math.pi*p+.4),-1.9*math.sin(2*math.pi*q-.25)]);P['air']=float(P.get('air',0.))+2.3*u-1.7;t=np.array(P['torso'],float);t[1]+=3.5*math.cos(math.pi*p+.4);P['torso']=t;return P
def alice(f,T):
    """the dance goes on all the time; the bump only knocks her a little to the side for a moment"""
    P=dance(f)
    if T>120:
        q=T-BUMP
        if q>-.4:k=ease((q+.4)/1.2)*math.exp(-max(0,q-.8)/3.2);P['root']=P['root']+np.array([-3.4*k,0]);t=np.array(P['torso'],float);h=np.array(P['head'],float);w=ease((q+.4)/1.)*math.exp(-max(0,q-.6)/2.2)*math.cos(max(0,q-.6)*.42);t[1]-=15*w;h[1]+=17*w;t[2]+=12*w;P['torso'],P['head']=t,h
    return P
CON=dict(kl=(-.35,1,0),kr=(.35,1,0),sl=1.,sr=1.,stretch=1.)
# ---------- walking: a foot that is down stays where it is, the other one swings
def steps(s,L,a,lift=2.4):
    """s: way so far, L: way of two steps, a: 0 stands .. 1 walks -> feet, hip, swing (-1..1)"""
    F=[];A=.275*L
    for g in(0,.5):
        p=(s/L+g)%1
        if p<.55:y,z=A*(1-2*p/.55),0.
        else:q=(p-.55)/.45;y,z=-A+2*A*(q*q*(3-2*q)),lift*math.sin(math.pi*q)**1.2
        F.append((y*a,z*a))
    c=2*math.pi*s/L;return F,11.75-.30*a-.32*a*math.cos(2*c+.5),math.cos(c-.5)*a
def walk(s,L,yaw,arms=1.,lean=2.5,air=0.,lift=2.4,a=1.):
    """somebody who just walks; s: way so far"""
    F,h,c=steps(s,L,a,lift);sw=lambda g:np.array(((.14,.42*g*arms,-1),(.06,.42*g*arms+.25,-1)));return dict(hip=(0,0,h),sq=1.,torso=(lean,1.2*math.sin(2*math.pi*s/L)*a,4*c),head=(1,0,-3*c),la=sw(-c),ra=sw(c),fl=(-2.1,*F[0]),fr=(2.1,*F[1]),air=air,root=(0,0),**CON)
def mini(T):
    """carries the chest with both hands in front and keeps on walking down the street towards us; -> pose, place, direction"""
    v=.89 if T<204.8 else 1.25;y=115.-v*T if T<45.9 else 193.-v*T if 101.9<T<148.7 else 175.-v*T if T<204.8 else 112.-v*(T-205);x=-41. if T<45.9 else -33.-.008*T if T<204.8 else -38.;s=v*T;F,h,c=steps(s,21.,1.,2.0);b=math.sin(2*math.pi*s/21.)
    return dict(hip=(.35*b,-.5,h-.1),sq=1+.008*math.sin(4*math.pi*s/21.),torso=(-5,1.8*b,2.5*c),head=(3+1.2*math.sin(T*.11),-1.*b,-2*c+9+5*math.sin(T*.05)),la=((.10,.12,-1),(-.10,.95,-.42)),ra=((.10,.12,-1),(-.10,.95,-.42)),fl=(-2.3,*F[0]),fr=(2.3,*F[1]),air=0.,root=(0,0),**CON),np.array([x,y]),7.
def lumpain(T):v=1.02;return walk(v*T,26.,180.,.9,2.,1.25),np.array([51.,8.+v*(T-46)]),180.
def starsee(T):
    """walks across the street further back"""
    v=1.05;x=92.-v*(T-46) if T<204.8 else 78.-v*(T-205);P=walk(v*T,25.,-90.,1.,1.5);P['head']=(2,0,P['head'][2]+float(np.interp(T,(60,85,110,150,165,190),(0,24,8,8,30,0))));return P,np.array([x,152. if T<204.8 else 124.]),-90.
# ---------- octo: walks towards us, gets bumped, is spun around, looks after her; in the last shot he comes up behind her
V=1.12;OX_=25.5
OB=dict(x={179.3:25.5,181:29,184:32.5,187:33.5,205:33.5},y={179.3:40.,181:39.5,184:38.5,188:38.,205:38.},yaw={179.3:0,181:-34,184:-88,187:-112,192:-126,197:-150,205:-156},
    torso={179.3:(2,0,0),180.4:(-6,11,-26),182.5:(6,8,-10),185:(10,-7,8),188:(4,2,0),192:(2,0,0),205:(3,0,0)},head={179.3:(1,0,0),180.4:(-8,-14,22),182.5:(6,-6,8),185:(8,6,-10),188:(2,0,-24),192:(0,0,-34),197:(0,0,-20),205:(2,0,-12)},
    la={179.3:((.14,.2,-1),(.06,.4,-1)),180.6:((.9,.3,-.1),(.6,.5,.4)),183:((1,.1,.1),(.8,.3,.5)),186:((.7,-.1,-.6),(.5,.3,-.6)),190:((.3,0,-1),(.2,.25,-1)),205:((.26,-.05,-1),(.2,.2,-1))},
    ra={179.3:((.14,-.2,-1),(.06,.1,-1)),180.6:((.7,-.6,-.2),(.5,-.2,.5)),183:((1,-.2,.2),(.8,.2,.6)),186:((.7,.1,-.6),(.5,.4,-.5)),190:((.3,0,-1),(.2,.25,-1)),205:((.26,-.05,-1),(.2,.2,-1))},
    fl={179.3:(-2.1,3,0),181:(-2.6,0,2.4),183:(-3.4,-2.5,0),186:(-3.2,-1,1.6),188:(-2.6,.4,0),205:(-2.6,.4,0)},fr={179.3:(2.1,-3,0),181:(2.6,-3,0),183:(3.2,2,2.6),185.5:(3.6,2.6,0),189:(2.8,1,1.2),191:(2.6,-.2,0),205:(2.6,-.2,0)},hip={179.3:(0,0,11.6),181:(.4,0,11.9),183.5:(0,0,10.4),186:(0,0,11.),190:(0,0,11.7),205:(0,0,11.7)})
OC={205:(31.,64.),214.5:(25.5,45.),218:(24.5,41.5),229:(23.5,38.),238.5:(23.5,38.),243.5:(18.5,26.),260:(17.,24.)}
OYAW={205:-10,214:-13,218:-16,230.6:-20,238:-23,243.5:-36,260:-36};LOOK={205:-22,214:-28,218:-32,260:-36}
OL=dict(torso={213.5:(0,0,4),216:(3,0,16),218:(5,0,-10),221:(3,0,-6),226:(-2,0,6),230.6:(-12,0,14),236:(-15,0,18),239:(-16,0,18),243.5:(20,0,-16),260:(26,0,-20)},
    head={205:(6,0),216:(3,0),222:(5,0),230.6:(10,0),239:(10,0),243.5:(-6,0),260:(-6,0)},
    la={205.1:((.2,.1,-1),(.1,.3,-1)),206.3:((.7,.1,-.7),(.5,.3,-.6)),209:((.3,0,-1),(.2,.25,-1)),212:((.16,0,-1),(.1,.2,-1)),214.6:((.25,-.75,-.75),(-.15,-.65,-.85)),218:((.22,.55,-.85),(.05,1,.12)),222:((.22,.48,-.88),(.05,1,.02)),226:((.3,.75,.2),(.1,.5,.85)),230.6:((.24,.0,1),(.05,-.45,.95)),236:((.24,-.1,1),(.05,-.58,.88)),239:((.24,-.14,1),(.05,-.62,.84)),241.5:((.15,.55,.9),(0,.35,1)),243.5:((.08,.95,.35),(0,1,.22)),260:((.05,.8,-.6),(0,1,-.4))},
    ra={205.1:((.2,-.1,-1),(.1,.2,-1)),206.3:((.8,0,-.6),(.6,.3,-.3)),209:((.3,0,-1),(.2,.2,-1)),213:((.16,0,-1),(.1,.15,-1)),218:((.3,-.15,-1),(.2,.25,-1)),226:((.35,.3,-.9),(.1,.8,-.3)),230.6:((.35,.75,-.5),(.1,1,.15)),239:((.35,.8,-.4),(.1,1,.2)),243.5:((.5,-.45,-.8),(.3,-.2,-.9)),260:((.5,-.5,-.8),(.3,-.2,-.9))},
    fr={212:(2.1,0,0),219:(2.6,-1.5,0),226:(2.6,-1.5,0),236:(2.8,-2.5,0),260:(2.8,-2.5,0)},fl={212:(-2.1,0,0),215:(-2.3,1.5,1.2),218:(-2.6,2.4,0),236:(-2.6,2.4,0),239.5:(-2.6,4,3.5),243:(-2.6,8.5,0),260:(-2.6,8.5,0)},hip={212:(0,0,11.7),218:(0,0,11.3),230.6:(0,-.8,11.5),239:(0,-1.2,11.3),243.5:(0,2.2,9.6),260:(0,3,9.)})
BLADE={214:-20,216:30,218:128,222:120,226:170,230.6:204,239:204,241.5:170,243.5:128,260:100}                   # the blade in the plane of the swing: 0 down, 90 forwards, 180 up, 270 back
def octo(T):
    """-> pose, place, direction, blade (angle, size 0..1)"""
    if T<BUMP:return walk(V*T,26.,0.),np.array([OX_,40.+V*(BUMP-T)]),0.,(0.,0.)
    if T<204.8:
        k=lambda n:keys(OB[n],T);w=ease((T-BUMP)/1.);W=walk(V*T,26.,0.);P={n:np.asarray(W[n],float)*(1-w)+k(n).reshape(np.shape(W[n]))*w for n in('torso','head','la','ra','fl','fr','hip')};return {**W,**P,'sq':1.},np.array([k('x')[0],k('y')[0]]),float(k('yaw')[0]),(0.,0.)
    G=lambda t:keys(OC,t)+np.array([0,ahead(t)]);X=G(T);yaw=keys(OYAW,T)[0];k=lambda n:keys(OL[n],T);R=np.array([G(t) for t in np.linspace(204.8,max(T,204.9),60)]);s=float(np.linalg.norm(np.diff(R,axis=0),axis=1).sum());w=ease((T-212.)/3.);l=ease((T-237.5)/2.5);W=walk(s,34.,0.,1.1,9.,0.,3.0)         # he comes after her with long, angry steps, sword raised, until he strikes
    hd=np.r_[k('head')[:2],0.];P={n:np.asarray(W[n],float)*(1-g)+(hd if n=='head' else k(n).reshape(np.shape(W[n])))*g for n,g in dict(torso=w*.85+.15*l,head=w,la=w,ra=w,fl=l,fr=l,hip=l).items()};P['head'][2]=keys(LOOK,T)[0]-yaw-P['torso'][2];return {**W,**P,'sq':1.},X,yaw,(keys(BLADE,T)[0],ease((T-214.2)/1.6))
def golem(T):return(-34.,395-.42*T),T*.42                                       # walks slowly towards us, far away
def villagers(T):
    """place, direction, way: the farmer stays at his wheat, the others walk about"""
    return[((-96.,246.),55.,0.),((118.-.62*T*.9,214.),-90.,.62*T),((-22.,470.-.55*T),0.,.55*T)]
if __name__=='__main__':
    for n in(0,114,115,254,255,371,372,LAST-1,LAST,END-1):print(n,where(n))
    for T in(150,170,178,180,182,185,190,200,206,212,218,231,243):o=octo(T);print(T,'octo',np.round(o[1],1),round(float(o[2])),[round(float(v),1) for v in o[3]],'mini',mini(T)[1].round(1))
