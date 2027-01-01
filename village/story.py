"""What happens, and when.  Only numbers, no Blender.  Time T runs in pictures of the clip (24 a second) through the whole film; the strong beats of the song are at 192.1, 205.1, 217.9, 230.6 and 243.6.
    0..46     close: Alice dances                                  46..102   the village street: she hops away, mini comes along with a chest full of honey bottles
    102..149  close again                                          149..192  she hops away once more, octo comes out of a house and walks across
    192..243  from the side: on the beat (205) she hops right into octo, octo looks at her, draws a diamond sword (218), lifts it (231), strikes; the film ends before the blade lands (243.4)
The dance itself is the one of ../furina/dance.py (unchanged).  Ground is at z=0 on the path; +y is away from us."""
import sys,os,math,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.realpath(HERE+'/../furina'));import dance as DA
END=608;CUT=481;B2=373                                                         # pictures of the film (60 a second): length, cut to the side view, picture before the second street shot
BUMP=205.1;OCTO=(8.,107.)                                                       # when and where
def where(n):
    """picture of the film -> shot (A close, B street, C from the side), picture of the dance, T"""
    if n>B2:return('C' if n>=CUT else 'B'),n-B2-1,n/2.5
    s,i,_=DA.where(n);return s,i,n/2.5
through=DA.through
def keys(D,t):return through(list(D),[np.ravel(np.asarray(v,float)) for v in D.values()],[t])[0]
ease=lambda q:(lambda q:q*q*(3-2*q))(min(1,max(0,q)))
# ---------- the hops: between two deep drops of the dance (pictures 0, 14, 28, 41, 53) she pushes off, flies on in an arc and lands in the next drop
LOW=[0.,14.,28.,41.,53.,66.];OFF=[1.5,15.3,29.3,42.2,54.1];LAND=[12.7,26.7,39.5,51.7,64.7];HIGH=[4.,6.4,9.,8.6,8.6]
STOP={1:[(11.,-4.),(10.4,11.),(9.6,31.),(8.6,60.),(7.,90.),(5.,122.)],2:[(11.,-4.),(10.4,11.),(9.6,31.),(8.8,57.),(8.,83.),(8.,141.)]}
def way(f,r):
    S=STOP[r]
    for k in range(5):
        if OFF[k]<f<LAND[k]:
            u=(f-OFF[k])/(LAND[k]-OFF[k]);q=u+.045*math.sin(2*math.pi*u);return np.array(S[k])*(1-q)+np.array(S[k+1])*q,HIGH[k]*(1-abs(2*u-1)**1.9),u
    return np.array(S[min(range(6),key=lambda k:abs(LOW[k]-f))]),0.,-1.
def dance(f,r):
    P={k:(v.copy() if hasattr(v,'copy') else v) for k,v in DA.pose('B',f*2.5).items()};P['root'],up,u=way(f,r);k=min(range(6),key=lambda k:abs(LOW[k]-f));w=max(0,1-abs(f-LOW[k])/1.9);w=w*w*(3-2*w)
    s=float(P['sq']);P['sq']=(1-w)*(s+(.055*math.exp(-((u-.10)/.11)**2)+.05*math.exp(-((u-.95)/.10)**2) if u>=0 else 0))+w*min(s,.77);P['hip'][2]=(1-w)*min(P['hip'][2],14.2)+w*min(P['hip'][2],9.4)
    h=P['hip'][2];lo=min(max(q[2],h-13.75+.5*max(0,abs(q[0])-3)) for q in(P['fl'],P['fr']));P['air']=up-1.15*float(P['sq'])*max(0,lo)*float(np.interp(f,(28.5,30.5,38.,39.5),(1,0,0,1)));return P
# ---------- Alice after the bump.  Arms: upper arm, forearm as (outwards, forwards, up).  Values hold on until the next moment
T0=56.;AL=dict(
    y={56:92.5,57.2:90,59:84.5,61:80.5,62.5:79.5,66:78.5,79:78.5,82:76.5,88:76,94.5:74},x={56:8,61:7.5,94.5:7},
    air={56:5.2,57.5:5.6,59.5:3.2,61:0,94.5:0},turn={56:0,58:4,62:15,67:24,94.5:26},sq={56:.93,57:1.03,59.5:1.02,61.2:.86,63:1.01,65:.985,80:1,83:.96,90:.95,94.5:.90},
    hip={56:(0,0,13),58:(0,-.6,12.6),61.2:(0,-1.4,9.6),64:(0,-.6,11.6),67:(0,-.3,11.8),79:(0,-.3,11.8),83:(0,-1.0,11.0),90:(0,-1.3,10.6),94.5:(0,-2.2,9.0)},
    torso={56:(10,4,0),57.3:(-10,2,0),59.5:(-24,-3,4),61.5:(-14,-2,3),64:(3,0,0),67:(-1,0,0),69:(-1,0,0),72:(-8,0,2),79:(-6,0,2),83:(-15,0,4),90:(-16,0,4),94.5:(-22,0,6)},
    head={56:(-16,-4,0),57.3:(14,3,0),59.5:(8,6,-6),62:(-8,2,-4),65:(-6,0,0),69:(-4,0,0),72:(0,2,0),79:(-6,3,0),83:(-12,3,0),90:(-14,3,0),94.5:(8,8,-8)},
    la={56:((.7,.3,.5),(.3,.5,.8)),57.5:((.8,.5,.1),(.4,.8,.4)),59.5:((.9,.5,.5),(.5,.7,.6)),62:((.9,.1,-.1),(.7,.3,.5)),65:((.45,.1,-.9),(.3,.5,-.7)),69:((.3,0,-1),(.15,.35,-.9)),72:((.45,.5,-.75),(.05,.75,.65)),79:((.40,.5,-.75),(.0,.7,.7)),83:((.35,.85,-.1),(-.15,.5,.85)),90:((.35,.9,.05),(-.25,.4,.9)),94.5:((.30,.8,.6),(-.6,.1,.75))},
    ra={56:((.7,.2,-.3),(.3,.6,.5)),57.5:((.8,.5,.2),(.5,.8,.3)),59.5:((1,.4,.3),(.6,.6,.7)),62:((1,0,0),(.8,.2,.5)),65:((.5,0,-.9),(.3,.5,-.7)),69:((.3,0,-1),(.15,.3,-.95)),72:((.45,.45,-.8),(.1,.8,.5)),79:((.4,.5,-.8),(.05,.75,.6)),83:((.35,.8,-.2),(-.1,.6,.8)),90:((.35,.85,-.05),(-.2,.5,.85)),94.5:((.30,.8,.5),(-.5,.2,.8))},
    fl={56:(-2.1,0,0),57.5:(-2.4,2,.5),59.5:(-3,5,2.5),61:(-3.2,3.4,0),79:(-3.2,1.8,0),81:(-3.2,-.5,1.3),83:(-3.2,-2.6,0),94.5:(-3.2,-2.2,0)},
    fr={56:(2.1,0,0),57.5:(2.4,1,.3),59.5:(3,3,1.5),61:(3.2,1.5,0),62.5:(3.2,-1,1.4),64:(3.2,-2.4,0),79:(3.2,-2.4,0),83:(3.2,-.8,0),94.5:(3.2,0,0)})
CON=dict(kl=(-.35,1,0),kr=(.35,1,0),sl=1.,sr=1.,stretch=1.)
def stay(D,c,t):
    """a foot that stands stays on its place in the world while the body moves"""
    return keys(D,t)
def alice(f,r):
    """-> pose, turn (degrees, towards the side view).  f: picture of the dance, r: 1 first, 2 second time"""
    if r==1 or f<=T0-1.:return dance(f,r),0.
    k=lambda n:keys(AL[n],f);P={n:k(n) for n in('hip','torso','head','fl','fr')};P.update(la=k('la').reshape(2,3),ra=k('ra').reshape(2,3),sq=float(k('sq')[0]),air=float(k('air')[0]),root=np.array([k('x')[0],k('y')[0]]),**{n:(np.array(v,float) if isinstance(v,tuple) else v) for n,v in CON.items()})
    w=ease(f-(T0-1.))
    if w<1:
        Q=dance(min(f,T0),r)
        for n in P:P[n]=np.asarray(Q.get(n,P[n]))*(1-w)+np.asarray(P[n])*w
    return P,float(k('turn')[0])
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
def line(W,T,n=40):
    """a way through places and times -> place, direction (degrees, 0 looks to the street camera), way so far, speed"""
    t=list(W);p=lambda q:through(t,[W[k] for k in t],[q])[0];X=p(T);d=p(T+1.5)-p(T-1.5);v=np.linalg.norm(d)/3;q=np.linspace(t[0],T,max(2,int((T-t[0])*2)));R=through(t,[W[k] for k in t],q);return X,math.degrees(math.atan2(d[0],-d[1])) if v>1e-3 else None,float(np.linalg.norm(np.diff(R,axis=0),axis=1).sum()),v
MINI={0:(-122.,76.),46:(-90.,63.),76:(-67.,48.),102:(-51.,35.),122:(-46.,30.),260:(-46.,30.)}
MY={0:70,50:66,84:62,102:62,149:56,190:62,192.3:62,192.5:96,206:96,211:104,260:104}   # which way mini looks: along the way, and at the end to the noise
def mini(T):
    """carries the chest with both hands in front; -> pose, place, direction"""
    X,_,s,v=line(MINI,T);a=ease(v/.35);F,h,c=steps(s,21.,a,1.9);yaw=keys(MY,T)[0];fl=keys({0:0,238:0,241:1,260:1},T)[0]
    P=dict(hip=(.5*c*0+.35*math.sin(2*math.pi*s/21.)*a,-.5-.6*fl,h-.1),sq=1+.006*math.sin(T*.25),torso=(-5-4*fl,1.6*math.sin(2*math.pi*s/21.)*a,2.5*c),head=(4-6*fl+math.sin(T*.13),0,-2.*c+keys({0:0,40:0,52:-16,70:10,100:42,110:30,149:-10,163:16,177:38,190:54,192.3:54,192.5:6,204:30,212:22,260:22},T)[0]),la=((.10,.12,-1),(-.10,.95,-.42)),ra=((.10,.12,-1),(-.10,.95,-.42)),fl=(-2.3,F[0][0],F[0][1]),fr=(2.3,F[1][0],F[1][1]),air=1.25*ease((-X[0]-39)/3),root=(0,0),**CON);return P,X,yaw
OC={120:(-98.,107.),150:(-56.,107.),203:(7.,107.),205.1:(9.,107.),207:(10.5,112.),209.5:(11.,114.5),212:(11.,114.5),222:(11.,114.5),229:(11.,113.),237:(11.,113.5),243.5:(10.,101.),260:(10.,98.)}
OY_={120:90,205.1:90,207:97,210:95,213:92,218:30,225:24,260:22}
LOOK={120:90,205.1:90,206.3:72,208.5:92,210.8:90,214:26,218:20,230:14,260:10}        # where octo looks
OL=dict(torso={205.1:(2,0,0),206.3:(0,13,10),208.5:(3,-5,2),211:(1,0,0),213.5:(0,0,4),216:(3,0,16),218:(5,0,-10),221:(3,0,-6),226:(-2,0,6),230.6:(-12,0,14),236:(-15,0,18),239:(-16,0,18),243.5:(20,0,-16),260:(26,0,-20)},
    head={205.1:(2,0),206.3:(4,-16),208.5:(2,4),210.5:(2,0),216:(3,0),222:(5,0),230.6:(10,0),239:(10,0),243.5:(-6,0),260:(-6,0)},
    la={205.1:((.2,.1,-1),(.1,.3,-1)),206.3:((.7,.1,-.7),(.5,.3,-.6)),209:((.3,0,-1),(.2,.25,-1)),212:((.16,0,-1),(.1,.2,-1)),214.6:((.25,-.75,-.75),(-.15,-.65,-.85)),218:((.22,.55,-.85),(.05,1,.12)),222:((.22,.48,-.88),(.05,1,.02)),226:((.3,.75,.2),(.1,.5,.85)),230.6:((.24,.0,1),(.05,-.45,.95)),236:((.24,-.1,1),(.05,-.58,.88)),239:((.24,-.14,1),(.05,-.62,.84)),241.5:((.15,.55,.9),(0,.35,1)),243.5:((.08,.95,.35),(0,1,.22)),260:((.05,.8,-.6),(0,1,-.4))},
    ra={205.1:((.2,-.1,-1),(.1,.2,-1)),206.3:((.8,0,-.6),(.6,.3,-.3)),209:((.3,0,-1),(.2,.2,-1)),213:((.16,0,-1),(.1,.15,-1)),218:((.3,-.15,-1),(.2,.25,-1)),226:((.35,.3,-.9),(.1,.8,-.3)),230.6:((.35,.75,-.5),(.1,1,.15)),239:((.35,.8,-.4),(.1,1,.2)),243.5:((.5,-.45,-.8),(.3,-.2,-.9)),260:((.5,-.5,-.8),(.3,-.2,-.9))},
    fr={212:(2.1,0,0),219:(2.6,-1.5,0),226:(2.6,-1.5,0),236:(2.8,-2.5,0),260:(2.8,-2.5,0)},fl={212:(-2.1,0,0),215:(-2.3,1.5,1.2),218:(-2.6,2.4,0),236:(-2.6,2.4,0),239.5:(-2.6,4,3.5),243:(-2.6,8.5,0),260:(-2.6,8.5,0)},hip={212:(0,0,11.7),218:(0,0,11.3),230.6:(0,-.8,11.5),239:(0,-1.2,11.3),243.5:(0,2.2,9.6),260:(0,3,9.)})
BLADE={214:-20,216:30,218:128,222:120,226:170,230.6:226,239:238,241.5:170,243.5:96,260:60}                   # the blade in the plane of the swing: 0 down, 90 forwards, 180 up, 270 back
def octo(T):
    """-> pose, place, direction, blade (angle, size 0..1)"""
    X=line(OC,T)[0];yaw=keys(OY_,T)[0];_,_,s,v=line(OC,min(T,205.1));a=1. if T<205.1 else ease(1-(T-205.1)/3.5);F,h,c=steps(s,26.,a);k=lambda n:keys(OL[n],T)
    w=ease((T-204.)/1.6);tor=np.array([2.5,1.2*math.sin(2*math.pi*s/26.)*a,4*c])*(1-w)+k('torso')*w;hd=np.r_[np.array([1,0])*(1-w)+k('head')*w,0];hd[2]=keys(LOOK,T)[0]-yaw-tor[2]*(1 if T>204 else .3);sw=lambda g:np.array(((.14,.42*g,-1),(.06,.42*g+.25,-1)))
    la=sw(-c if 0 else c*-1)*(1-w)+k('la').reshape(2,3)*w;ra=sw(c)*(1-w)+k('ra').reshape(2,3)*w;q=ease((T-209.5)/2.5);fl=np.array((-2.1,*F[0]))*(1-q)+k('fl')*q;fr=np.array((2.1,*F[1]))*(1-q)+k('fr')*q;hp=np.array((0,0,h))*(1-q)+k('hip')*q
    if 205.1<T<212:fr=fr+np.array([0,0,1.6*math.sin(math.pi*min(1,(T-205.1)/3.2))]) if T<208.3 else fr
    return dict(hip=hp,sq=1.,torso=tor,head=hd,la=la,ra=ra,fl=fl,fr=fr,air=0.,root=(0,0),**CON),X,yaw,(keys(BLADE,T)[0],ease((T-214.2)/1.6))
# ---------- lumpain and starsee36 stand at the well and watch
WHO=dict(starsee36=dict(at=(42,150),yaw=-24,big=1.08,arms=(((.13,-.03,-1),(.08,.10,-1)),((.13,.05,-1),(.06,.20,-1))),head=.9,ph=.6),lumpain=dict(at=(50,42),yaw=-44,big=1.06,arms=(((.14,.02,-1),(.06,.12,-1)),((.14,.02,-1),(.06,.12,-1))),head=.8,ph=.82))
def watcher(who,T,at):
    """at(T): where Alice is"""
    w=WHO[who];a=2*math.pi*(T/56+w['ph']);b,c=math.sin(a),math.sin(a-.6);x,y=np.mean([at(T-q) for q in(1,2.5,4,5.5,7)],0);t=math.degrees(math.atan2(x-w['at'][0],w['at'][1]-y))-w['yaw'];t=(t+180)%360-180;t=max(-80,min(80,t))*w['head'];br=math.sin(2*a+1)
    return {n:np.array(v,float) for n,v in dict(hip=(.28*b,0,12-.03*abs(b)+.03*br),sq=1+.004*br,torso=(1.,-1.1*b,t*.22),head=(2+.7*br,1.6*c,t*.78),la=w['arms'][0],ra=w['arms'][1],stretch=1.,fl=(-2.1,0,0),fr=(2.1,-.4,0),kl=(-.3,1,0),kr=(.3,1,0),air=0.,root=(0,0)).items()},w['at'],w['yaw'],w['big']
def golem(T):return(-34+.0*T,395-.42*T),T*.42                                  # walks slowly towards us, far away
if __name__=='__main__':
    for n in(0,B2,B2+1,CUT-1,CUT,END-1):print(n,where(n))
    y=[alice((n-B2-1)/2.5,2)[0]['root'][1]+0 for n in range(B2+1,END)];print('Alice y',[round(v,1) for v in y[::8]]);print('biggest step',round(float(np.abs(np.diff(y)).max()),2))
    for T in range(150,244,8):o=octo(T);print(T,'octo',o[1].round(1),round(o[2]),[round(float(v),1) for v in o[3]],'mini',mini(T)[1].round(1),round(mini(T)[2]))
