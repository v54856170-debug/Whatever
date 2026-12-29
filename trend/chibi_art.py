"""Drawn chibis of the four players (ink lines and flat colours), as SVG: python chibi_art.py OUTDIR   -> lumpain.svg, octoxxxy.svg, minimummin9497.svg, ALICEGAMERPRO27.svg
The title screen only uses their outline.  Canvas 1000 x 1250; everything is built from smooth curves through points and from hair locks (a middle line with a width that runs out into a tip)."""
import sys,os,math
import numpy as np
INK='#2b2230'
def spline(P,closed=False,n=14):
    """a smooth curve through the points; a point with a third value is a corner"""
    P=[tuple(p) for p in P];cor=[len(p)>2 for p in P];Q=np.array([p[:2] for p in P],float);N=len(Q);out=[]
    for i in range(N if closed else N-1):
        a,b=Q[i],Q[(i+1)%N];p=Q[i-1] if (i>0 or closed) else a;q=Q[(i+2)%N] if (i+2<N or closed) else b
        ta=(b-a)*.6 if cor[i] else (b-p)/2;tb=(b-a)*.6 if cor[(i+1)%N] else (q-a)/2
        if not closed and i==0:ta=(b-a)
        L=np.linalg.norm(b-a)
        for t_ in(ta,tb):
            m=np.linalg.norm(t_)
            if m>1.3*L:t_*=1.3*L/m
        for t in np.linspace(0,1,n,endpoint=False):h=t*t*(3-2*t);out.append((2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*ta+h*b+(t**3-t*t)*tb)
    if not closed:out.append(Q[-1])
    return np.array(out)
def path(P,closed=True):return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)+('Z' if closed else '')
def shape(*P):return path(spline(P,True))
def poly(*P):return path(np.array(P,float))
def lock(P,w,start=.75,p=2.4,at=.35):
    """a lock of hair along the points, w wide, ends in a tip"""
    C=spline(P,n=16);d=np.gradient(C,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];n=np.stack([-d[:,1],d[:,0]],1);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];s/=s[-1]
    r=np.where(s<at,start+(1-start)*np.sin(s/at*math.pi/2),1-np.clip((s-at)/(1-at),0,1)**p)*w/2;return path(np.r_[C+n*r[:,None],(C-n*r[:,None])[::-1]])
def tube(P,w0,w1):
    C=spline(P,n=12);d=np.gradient(C,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];n=np.stack([-d[:,1],d[:,0]],1);r=np.linspace(w0/2,w1/2,len(C))[:,None]
    e=[C[-1]+r[-1]*(math.cos(a)*n[-1]+math.sin(a)*d[-1]) for a in np.linspace(0,math.pi,9)];b=[C[0]+r[0]*(-math.cos(a)*n[0]-math.sin(a)*d[0]) for a in np.linspace(0,math.pi,9)];return path(np.r_[C+n*r,e,(C-n*r)[::-1],b])
def limb(P,W_):
    """like a tube, with a width for every point"""
    C=spline(P,n=14);d=np.gradient(C,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];n=np.stack([-d[:,1],d[:,0]],1);r=np.interp(np.linspace(0,len(P)-1,len(C)),range(len(P)),W_)[:,None]/2;return path(np.r_[C+n*r,(C-n*r)[::-1]])
def ell(x,y,a,b,rot=0):t=np.linspace(0,2*math.pi,40,endpoint=False);c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));X,Y=a*np.cos(t),b*np.sin(t);return path(np.stack([x+X*c-Y*s,y+X*s+Y*c],1))
class Art:
    def __init__(s):s.o=[];s.n=0
    def clip(s,d=None):
        """everything between clip(shape) and clip() only shows inside the shape"""
        s.n+=1;s.o.append('</g>' if d is None else f'<clipPath id="c{s.n}"><path d="{d}"/></clipPath><g clip-path="url(#c{s.n})">')
    def group(s,L,line=8,ink=INK):
        """shapes that belong together: one ink line around all of them; L: (path, colour)"""
        for d,_ in L:s.o.append(f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="{line*2}" stroke-linejoin="round"/>')
        for d,c in L:s.o.append(f'<path d="{d}" fill="{c}"/>')
    def tilt(s,a=None):s.o.append('</g>' if a is None else f'<g transform="rotate({a} 500 660)">')          # everything of the head between tilt(angle) and tilt()
    def fill(s,d,c,op=1):s.o.append(f'<path d="{d}" fill="{c}" opacity="{op}"/>')
    def line(s,P,w=4,c=INK,op=1):s.o.append(f'<path d="{path(spline(P),False)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>')
    def svg(s):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1250" width="1000" height="1250"><defs><pattern id="chk" width="150" height="150" patternUnits="userSpaceOnUse" patternTransform="translate(500 250) rotate(-5)"><rect width="150" height="150" fill="#1b181d"/><rect width="75" height="75" fill="#ec1fec"/><rect x="75" y="75" width="75" height="75" fill="#ec1fec"/></pattern><pattern id="chs" width="60" height="60" patternUnits="userSpaceOnUse" patternTransform="rotate(-5)"><rect width="60" height="60" fill="#1b181d"/><rect width="30" height="30" fill="#ec1fec"/><rect x="30" y="30" width="30" height="30" fill="#ec1fec"/></pattern></defs>'+''.join(s.o)+'</svg>'
B,BS,W,WS,RED,RD,SK,SD,VE='#a89590','#8b7873','#fbf8fa','#ddd5e2','#d23a4c','#8f1f34','#4a70c4','#34539b','#b8743f'
def ribbon(A,x,y,s,rot,c,d,tails=1.,line=8):
    """a big bow of cloth: two loops with folds, a knot, two ends"""
    q=math.radians(rot);T=lambda u,v:(x+s*(u*math.cos(q)-v*math.sin(q)),y+s*(u*math.sin(q)+v*math.cos(q)));f=lambda *P:shape(*[(*T(p[0],p[1]),*p[2:]) for p in P]);L=[]
    if tails:
        for g in(-1,1):L.append((f((g*6,8),(g*30,50*tails),(g*62,112*tails,1),(g*34,104*tails),(g*20,122*tails,1),(g*2,60*tails)),c))
    for g in(-1,1):L.append((f((g*8,-10),(g*55,-52),(g*108,-62),(g*122,-20),(g*112,28),(g*60,26),(g*8,12)),c))
    A.group(L,line)
    for g in(-1,1):A.fill(f((g*16,-4),(g*60,-20),(g*96,-22),(g*84,6),(g*50,8)),d,.55);A.line([T(g*20,-12),T(g*48,-30),T(g*74,-38)],3.5,d)
    A.group([(f((-20,-18),(0,-24),(20,-18),(24,2),(18,22),(0,26),(-18,22),(-24,2)),c)],line*.8)
def body(A,arms,feet,sock,skin,hand=None,lean=0,shoe='#7a4b52',point=False):
    """the uniform.  arms: left and right, elbow and hand; feet: left and right, knee and foot; lean: how far the hips are pushed to the side; point: the right hand points"""
    X=lambda P:[(p[0]+lean*min(max((p[1]-700)/150,0),1),*p[1:]) for p in P];hand=hand or skin;SL,SLS='#dcd3e4','#6b5a58'
    # legs, socks, shoes
    for g,(k,f) in zip((-1,1),feet):
        hx=500+lean+g*32;fx,fy=f;A.group([(limb([(hx,890),k,(fx,fy-22)],[64,52,36]),sock)],7);A.fill(limb([(hx+g*0+14,900),(k[0]+13,k[1]),(fx+9,fy-26)],[22,16,10]),INK,.10)
        q=lambda *P:shape(*[(fx+g*a,fy+b,*c) for a,b,*c in P]);A.group([(q((-26,-6),(-22,-30),(-2,-38),(20,-32),(44,-12),(48,4),(30,14),(-10,14),(-26,8)),shoe)],7);A.fill(q((-24,4,1),(10,6),(47,2,1),(30,13),(-10,13)),'#4c2c34',.9);A.line([(fx-g*18,fy-16),(fx+g*2,fy-10),(fx+g*24,fy-20)],5,'#4c2c34');A.line([(fx+g*22,fy-6),(fx+g*34,fy-2)],4,'#c99aa0')
    # skirt: pleats that open towards the hem
    N=7;top=lambda t:(446+108*t+lean,832);hem=lambda t:(386+228*t+lean*1.15,934+22*math.sin(math.pi*t));P=[(*top(0),1),(*top(1),1)]
    for k in range(N,0,-1):a,b=hem(k/N),hem((k-1)/N);P+=[(*a,1),((a[0]*.45+b[0]*.55),(a[1]+b[1])/2+7)]
    P.append((*hem(0),1));A.group([(shape(*P),SK)],7);A.clip(shape(*P))
    for k in range(1,N):
        a,b,c=top(k/N),hem(k/N),hem((k+.42)/N);A.fill(poly(a,(b[0],b[1]-1),(c[0],c[1]+3)),SD,.75);A.line([a,((a[0]+b[0])/2,(a[1]+b[1])/2+2),b],3.5)
    A.fill(shape((*top(0),1),(500+lean,850),(*top(1),1),(hem(1)[0]-16,888),(500+lean,884),(hem(0)[0]+16,888)),INK,.16);A.clip()
    # neck and blazer
    A.group([(limb([(500,630),(500,700)],[46,50]),skin)],6);A.fill(limb([(500,640),(500,692)],[46,46]),'#b0685c',.35)
    CO=shape(*X([(462,688),(500,684),(538,688),(568,702),(578,742),(566,792),(586,846,1),(550,862),(508,852),(500,838,1),(492,852),(450,862),(414,846,1),(434,792),(422,742),(432,702)]))
    A.group([(CO,B)],7);A.clip(CO);A.fill(shape(*X([(560,752),(590,752),(590,880),(530,880),(541,800)])),BS,.65);A.fill(shape((452,690),(500,712),(548,690),(540,670),(460,670)),INK,.18);A.clip()
    A.line(X([(500,782),(500,812),(500,840)]),4)
    for y in(800,824):A.fill(ell(X([(489,y)])[0][0],y,6,6),'#e8c66a')
    for g in(-1,1):A.line(X([(500+g*62,820),(500+g*36,824)]),4)
    def front():
        A.fill(shape(*X([(464,686,1),(500,682),(536,686,1),(524,736),(500,778,1),(476,736)])),W);A.fill(shape(*X([(481,744,1),(500,752),(519,744,1),(500,778,1)])),VE);A.fill(shape((468,684,1),(500,690),(532,684,1),(518,706),(500,710),(482,706)),SL)
        for g in(-1,1):
            A.group([(shape(*X([(500+g*37,684,1),(500+g*47,712),(500+g*37,732,1),(500+g*41,742,1),(500+g*2,782,1),(500+g*22,730)])),BS if g>0 else '#b7a49f')],3);A.group([(shape((500+g*33,682,1),(500+g*6,694,1),(500+g*25,718,1),(500+g*38,696)),W)],3)
        ribbon(A,500,708,.33,0,RED,RD,1.15,4.5)
    front()
    # arms: slim sleeves, white cuffs, small hands with a thumb
    for g,(e,h) in zip((-1,1),arms):
        sh=(500+g*50,728);R=[sh,e,h];C=spline(R);d=C[-1]-C[-4];d/=np.linalg.norm(d);n=np.array([-d[1],d[0]]);h=np.array(h,float);up=-1 if n[1]>0 else 1;q=lambda u,v:tuple(h+d*u+n*v*up);r=math.degrees(math.atan2(d[1],d[0]))
        L=[(ell(*q(28,0),21,18,r),hand),(tube([q(18,8),q(25,20),q(31,27)],15,13),hand)]
        if point and g>0:L.append((tube([q(30,3),q(48,5),q(66,6)],15,12),hand))
        A.group(L,6);A.group([(limb(R,[42,45,49]),B),(ell(*sh,21,21),B)],7);A.clip(CO);A.fill(ell(sh[0],sh[1],31,31),B);A.clip()
        A.fill(limb([(e[0]-(e[0]-sh[0])*.45+g*1,e[1]-(e[1]-sh[1])*.45+13),(e[0]-g*3,e[1]+11),tuple(h+(0,11))],[8,17,18]),BS,.6);A.line([(e[0]-g*14,e[1]-4),(e[0]+g*3,e[1]-9)],3.5,SLS)
        A.group([(poly(q(-6,28),q(12,27),q(12,-27),q(-6,-28)),W)],5)
    A.clip(poly((430,660),(570,660),(570,765),(430,765)));front();A.clip()                        # over the shoulders, but under the hands
def face(A,skin,shade,blush):
    A.group([(shape((292,430),(300,530),(350,615),(430,660),(500,668),(570,660),(650,615),(700,530),(708,430),(640,300),(500,250),(360,300)),skin)]);A.fill(shape((300,440),(330,480),(420,470),(500,490),(580,470),(670,480),(700,440),(640,320),(500,280),(360,320)),shade,.55)
    for x in(352,648):A.fill(ell(x,592,34,17),blush,.55);[A.line([(x-16+k*14,600),(x-8+k*14,584)],3,blush) for k in range(3)]
def eye(A,x,y,g,iris,dark,light,w=50,h=64,look=0):
    """g: -1 left, 1 right (the outer side)"""
    A.fill(shape((x-w,y),(x-w*.7,y-h*.8),(x,y-h),(x+w*.7,y-h*.8),(x+w,y),(x+w*.66,y+h*.8),(x,y+h),(x-w*.66,y+h*.8)),'#fffdfd');A.fill(ell(x+look,y+4,w*.72,h*.86),dark);A.fill(ell(x+look,y+18,w*.60,h*.62),iris);A.fill(ell(x+look,y+32,w*.44,h*.34),light,.9);A.fill(ell(x+look,y+2,w*.26,h*.36),dark)
    A.fill(ell(x-16+look,y-24,16,19),'#fff');A.fill(ell(x+18+look,y+26,8,9),'#fff')
    A.group([(shape((x-g*w*1.02,y-h*.30,1),(x-g*w*.5,y-h*.98),(x+g*w*.25,y-h*1.06),(x+g*w*.95,y-h*.50),(x+g*w*1.42,y-h*.42,1),(x+g*w*1.06,y-h*.12,1),(x+g*w*.80,y-h*.52),(x,y-h*.84),(x-g*w*.62,y-h*.62)),INK)],1.5)
    A.line([(x+g*w*.86,y+h*.42),(x+g*w*.3,y+h*.96),(x-g*w*.3,y+h*.98)],4)
def brow(A,x,y,g,u,v,c):A.line([(x-g*30,y+u),(x+g*6,y-9+(u+v)/2),(x+g*42,y+v)],9,c)
def closed(A,x,y,c=INK,w=44):A.line([(x-w,y+14),(x-w*.5,y-14),(x,y-22),(x+w*.5,y-14),(x+w,y+14)],10,c)
def flower(A,x,y,r,c,d,rot=0):
    L=[(ell(x+r*.62*math.cos(math.radians(rot+k*72)),y+r*.62*math.sin(math.radians(rot+k*72)),r*.52,r*.42,rot+k*72),c) for k in range(5)];A.group(L,5)
    for k in range(5):q=math.radians(rot+k*72);A.line([(x+r*.2*math.cos(q),y+r*.2*math.sin(q)),(x+r*.72*math.cos(q),y+r*.72*math.sin(q))],3,d)
    A.fill(ell(x,y,r*.22,r*.22),'#e9c987')
def leaf(A,x,y,l,rot,c='#4d7364'):q=math.radians(rot);T=lambda u,v:(x+u*math.cos(q)-v*math.sin(q),y+u*math.sin(q)+v*math.cos(q));A.group([(shape((*T(0,0),1),T(l*.45,-l*.24),(*T(l,0),1),T(l*.45,l*.24)),c)],5);A.line([T(6,0),T(l*.8,0)],3)
def shine(A,P,c,w=9,op=.55):A.line(P,w,c,op)
# ---------- mini: Monika's ponytail and white bow, the flowers over one eye
def mini():
    A=Art();A.tilt(-4);H,D,L='#8a5260','#5f3745','#c48a86';SKIN='#ffdcc0'
    back=[lock([(430,290),(280,206),(160,310),(130,490),(190,700),(140,890),(56,960)],170,.45),lock([(420,290),(230,262),(120,410),(96,620),(120,790),(36,850)],120,.6),lock([(420,260),(260,290),(200,520),(262,740),(244,900),(300,1000)],140,.6),lock([(330,320),(170,420),(160,640),(226,860),(190,1010),(128,1066)],110,.6),
          lock([(680,420),(730,600),(738,760),(792,850)],100,.8),lock([(660,480),(700,660),(670,790),(704,880)],80,.8)]
    A.group([(d,H) for d in back]);A.fill(lock([(360,270),(220,340),(170,530),(220,720),(196,830),(172,890)],46),D,.45);A.line([(330,260),(180,380),(150,560),(204,730)],4);A.line([(350,320),(236,430),(212,600),(256,770)],4);shine(A,[(214,260),(150,370),(128,490)],L)
    A.tilt();body(A,[((358,784),(414,836)),((640,792),(738,786))],[((474,1000),(470,1112)),((548,1000),(560,1110))],'#3f3a49',SKIN,lean=10,point=True);A.tilt(-4)
    face(A,SKIN,'#eeb7a4','#f08c84');eye(A,398,532,-1,'#6d4c86','#33223f','#b592cf')
    cap=shape((286,560),(262,430),(290,300),(380,205),(500,172),(630,198),(716,300),(738,430),(716,560),(690,440),(600,330),(500,300),(400,340),(310,440))
    fr=[lock([(560,190),(470,260),(350,360),(300,440),(268,500)],150,.7),lock([(560,190),(480,300),(420,400),(330,462)],120,.7),lock([(570,190),(540,320),(520,430),(470,520)],110,.7),lock([(580,200),(610,330),(620,450),(590,580)],130,.7),lock([(590,200),(680,320),(700,460),(680,600)],120,.7),lock([(310,340),(262,480),(262,620),(224,720)],84,.7),lock([(290,470),(292,600),(320,690)],50,.8),lock([(700,340),(742,480),(738,620),(776,720)],84,.7)]
    A.group([(d,H) for d in [cap]+fr]);A.fill(lock([(520,205),(420,270),(330,360),(290,450)],44),L,.8);A.fill(lock([(560,205),(500,300),(460,390),(390,440)],34),L,.55)
    for P in([(560,196),(460,280),(380,370)],[(570,200),(530,320),(505,430)],[(585,205),(630,320),(650,440)],[(600,204),(700,330),(716,460)],[(300,390),(276,480),(272,580)]):A.line(P,4)
    A.group([(lock([(590,200),(626,136),(676,116),(712,136)],20,.9),H)],7)
    for a in((752,470,88,-14),(712,640,84,48),(560,440,64,190),(736,350,84,-44),(612,668,56,110)):leaf(A,*a)
    for f in((640,430,66,10,'#4b4f86'),(730,520,66,40,'#3a3c66'),(612,540,60,-10,'#5a5a98'),(688,618,50,20,'#4b4f86'),(730,384,54,0,'#5a5a98'),(620,630,38,30,'#3a3c66')):flower(A,*f[:3],f[4],'#23243f',f[3])
    brow(A,398,428,-1,8,-6,INK);ribbon(A,470,142,1.4,-6,W,'#cfc6da',1.05);A.tilt();return A
# ---------- octo: Sayori's red bow on the blue monster hood with teeth, a tail
def octo():
    A=Art();H,D,L='#66c3ff','#3f94dc','#b5e4ff';P_,PD='#f29dbd','#d8749b'
    T=[(530,890),(650,950),(772,966),(862,900),(874,822),(940,768)];C=spline(T,n=16);G=[]
    for t in(.30,.46,.61,.74):
        k=int(t*len(C));d=C[k+2]-C[k-2];d/=np.linalg.norm(d);n=np.array([d[1],-d[0]]);w=54*(1-max(0,(t-.35)/.65)**2);G.append((poly(C[k]-d*24+n*(w-10),C[k]+n*(w+44*(1.25-t)),C[k]+d*24+n*(w-14)),W))
    A.group(G+[(lock(T,108,.8,2.0),H)]);A.fill(lock([(560,930),(660,980),(780,994),(872,920),(884,850)],34),D,.5);A.tilt(5)
    A.group([(d,P_) for d in(lock([(330,500),(270,600),(262,656),(208,690)],96,.8),lock([(350,560),(320,650),(330,720),(296,752)],80,.8),lock([(670,500),(730,600),(738,656),(792,690)],96,.8),lock([(650,560),(680,650),(670,720),(704,752)],80,.8),lock([(300,480),(230,560),(196,612),(136,610)],70,.8),lock([(700,480),(770,560),(804,612),(864,610)],70,.8))])
    A.tilt();body(A,[((366,796),(262,782)),((634,796),(738,782))],[((462,1000),(448,1112)),((556,990),(604,1070))],'#fbf7fb','#f29dbd',lean=-8);A.tilt(5)
    face(A,'#f6a9c6','#d97ea4','#e05585');closed(A,398,540);closed(A,602,540)
    fr=[lock([(500,300),(420,360),(370,420),(310,470)],110,.8),lock([(500,300),(470,380),(430,440),(400,480)],96,.8),lock([(510,300),(520,400),(500,460),(490,500)],90,.8),lock([(510,300),(580,380),(600,440),(610,482)],100,.8),lock([(520,300),(630,370),(680,420),(700,476)],100,.8),lock([(318,400),(296,520),(312,620),(280,690)],70,.8),lock([(682,400),(704,520),(688,620),(720,690)],70,.8)]
    A.group([(d,P_) for d in fr]);[A.line(P,4) for P in([(470,350),(420,410),(380,440)],[(515,360),(510,420),(500,460)],[(560,360),(600,410),(620,440)])]
    hood=shape((250,560),(218,430),(250,280),(350,170),(500,130),(650,170),(750,280),(782,430),(750,560),(716,600,1),(716,470),(650,380),(500,350),(350,380),(284,470),(284,600,1))
    A.group([(poly((452,150),(500,40),(548,150)),W),(poly((330,196),(338,100),(420,160)),W),(hood,H),(shape((262,300),(196,262),(176,190),(232,170),(300,210),(330,250)),H),(shape((738,300),(804,262),(824,190),(768,170),(700,210),(670,250)),H)])
    A.fill(shape((700,250),(756,330),(772,440),(748,550),(720,590),(722,470),(690,370)),D,.45);[A.fill(shape((210,240),(204,206),(236,198),(276,226),(270,254)),D,.6),A.fill(shape((790,240),(796,206),(764,198),(724,226),(730,254)),D,.6)]
    T=[(296,452),(352,384),(424,358),(500,350),(576,358),(648,384),(704,452)]
    for (x,y),(u,v) in zip(T,T[1:]):A.group([(poly((x+4,y-2),((x+u)/2+(500-(x+u)/2)*.05,(y+v)/2+58),(u-4,v-2)),W)],6)
    for x in(420,580):A.fill(ell(x,262,30,38),'#2348a8');A.fill(ell(x-9,248,10,12),'#fff')
    shine(A,[(280,330),(320,260),(380,214)],L,12,.8);ribbon(A,716,196,1.0,28,RED,RD,1.0);A.tilt();return A
# ---------- lumpain: Natsuki's two pigtails with red ribbons; the hair has the black and pink squares and covers the eyes
def lumpain():
    A=Art();A.tilt(3);H='url(#chk)';D='#7c1080'
    pt=[lock([(290,300),(190,300),(130,420),(140,540),(70,610)],130,.6),lock([(290,310),(210,360),(190,480),(214,590),(160,680)],110,.6),lock([(290,290),(170,240),(90,330),(80,430),(20,470)],96,.6),lock([(710,300),(810,300),(870,420),(860,540),(930,610)],130,.6),lock([(710,310),(790,360),(810,480),(786,590),(840,680)],110,.6),lock([(710,290),(830,240),(910,330),(920,430),(980,470)],96,.6)]
    A.group([(d,H) for d in pt])
    A.group([(d,H) for d in(lock([(320,460),(276,600),(290,700),(236,760)],100,.8),lock([(360,540),(330,680),(356,760),(320,810)],80,.8),lock([(680,460),(724,600),(710,700),(764,760)],100,.8),lock([(640,540),(670,680),(644,760),(680,810)],80,.8))])
    A.tilt();body(A,[((354,782),(412,838)),((646,782),(588,838))],[((462,1000),(446,1112)),((538,1000),(554,1112))],'#fbf7fb','#f7d9ec',hand='#ec1fec');A.tilt(3)
    face(A,'#f7d9ec','#d9a8cc','#ec5fb8')
    cap=shape((286,560),(262,430),(290,300),(380,205),(500,172),(620,205),(710,300),(738,430),(714,560),(680,500),(600,470),(500,480),(400,470),(320,500))
    fr=[lock([(500,190),(380,270),(310,420),(306,560),(262,650)],140,.7),lock([(500,190),(410,330),(370,480),(372,612)],130,.7,3.4),lock([(500,190),(470,340),(450,500),(466,626)],130,.7,3.4),lock([(500,190),(530,340),(550,500),(546,622)],130,.7,3.4),lock([(500,190),(590,330),(630,480),(636,606)],130,.7,3.4),lock([(500,190),(620,270),(690,420),(694,560),(738,650)],140,.7)]
    A.group([(d,H) for d in [cap]+fr])
    for P in([(490,200),(400,320),(352,470),(344,570)],[(496,200),(440,340),(412,490),(420,590)],[(502,200),(500,340),(500,490),(508,600)],[(508,200),(570,330),(594,480),(592,590)],[(512,200),(610,310),(660,470),(664,560)]):A.line(P,5,'#0c0a0e')
    shine(A,[(330,350),(390,270),(470,236)],'#ffb5ff',10,.65);shine(A,[(600,250),(660,310),(690,380)],'#ffb5ff',8,.5);A.group([(lock([(496,190),(508,128),(556,100),(596,116)],20,.9),'#1b181d'),(lock([(506,190),(486,136),(448,116),(420,128)],16,.9),'#1b181d')],7)
    ribbon(A,284,268,.98,-38,RED,RD,1.0);ribbon(A,716,268,.98,38,RED,RD,1.0)
    A.group([(tube([(352,372),(420,340)],22,22),RED)],6);A.group([(tube([(374,336),(398,376)],20,20),'#ee6a78')],6);A.tilt();return A
# ---------- Alice: Yuri's long hair with the purple pins, her own pink headband
def alice():
    A=Art();A.tilt(-5);H,D,L='#5b4038','#3b2823','#9a7364';SKIN='#ffe3d3';PK,PD='#ff4f7c','#c92a57'
    back=[shape((270,420),(300,260),(500,190),(700,260),(730,420),(748,640),(740,780),(640,800),(500,800),(360,800),(260,780),(252,640)),lock([(400,640),(396,780),(410,850),(388,896)],80,.9,3),lock([(600,640),(604,780),(590,850),(612,896)],80,.9,3),lock([(300,420),(240,620),(236,840),(250,970),(200,1060)],120,.8,3),lock([(320,500),(286,740),(296,940),(284,1020),(306,1080)],96,.8,3),lock([(290,520),(210,700),(190,860),(204,960),(140,1010)],80,.8),lock([(700,420),(760,620),(764,840),(750,970),(800,1060)],120,.8,3),lock([(680,500),(714,740),(704,940),(716,1020),(694,1080)],96,.8,3),lock([(710,520),(790,700),(810,860),(796,960),(862,1010)],80,.8),lock([(726,480),(776,600),(786,690),(838,730)],60,.8),lock([(274,480),(224,600),(214,690),(162,730)],60,.8),lock([(740,700),(806,820),(816,890),(872,916)],50,.8),lock([(260,700),(194,820),(184,890),(128,916)],50,.8)]
    A.group([(d,H) for d in back]);A.fill(shape((330,640),(500,660),(670,640),(680,760),(620,790),(500,790),(380,790),(320,760)),D,.8)
    for P in([(270,600),(248,800),(262,960)],[(318,680),(304,860),(310,1010)],[(730,600),(752,800),(738,960)],[(682,680),(696,860),(690,1010)]):A.line(P,4)
    pass
    A.tilt();body(A,[((394,802),(464,812)),((606,804),(536,802))],[((478,1000),(478,1112)),((528,1000),(534,1104))],'#3f3a49',SKIN,lean=-6);A.tilt(-5)
    face(A,SKIN,'#f0bba9','#f39a94');eye(A,398,536,-1,'#8a7468','#3d2f2b','#cdb9a8');eye(A,602,536,1,'#8a7468','#3d2f2b','#cdb9a8')
    cap=shape((284,600),(258,430),(290,300),(380,205),(500,172),(620,205),(710,300),(742,430),(716,600),(688,440),(600,340),(500,320),(400,340),(312,440))
    fr=[lock([(470,200),(380,300),(330,400),(310,500)],110,.8),lock([(480,200),(420,330),(400,430),(372,488)],110,.8),lock([(490,200),(480,350),(470,440),(484,530)],100,.8),lock([(500,200),(540,340),(550,430),(540,500)],100,.8),lock([(510,200),(600,310),(630,410),(640,486)],110,.8),lock([(520,200),(650,290),(690,400),(696,500)],110,.8),lock([(306,380),(262,540),(270,700),(236,820)],84,.8,3),lock([(694,380),(738,540),(730,700),(764,820)],84,.8,3),lock([(300,500),(306,620),(330,700)],44,.8),lock([(700,500),(694,620),(670,700)],44,.8)]
    A.group([(d,H) for d in [cap]+fr])
    for P in([(400,330),(366,400),(348,450)],[(455,330),(436,400),(420,440)],[(515,330),(512,400),(510,440)],[(580,330),(594,400),(600,440)],[(640,340),(662,400),(672,450)],[(282,440),(270,560),(274,660)],[(718,440),(730,560),(726,660)]):A.line(P,4)
    band=shape((272,360,1),(304,262),(390,186),(500,158),(610,186),(696,262),(728,360,1),(694,366,1),(660,292),(590,240),(500,222),(410,240),(340,292),(306,366,1))
    A.group([(shape((330,240,1),(296,150),(310,70),(380,96),(446,180,1)),PK),(shape((670,240,1),(704,150),(690,70),(620,96),(554,180,1)),PK),(band,PK)]);A.fill(shape((348,212),(326,150),(334,104),(374,122),(414,180)),PD,.6);A.fill(shape((652,212),(674,150),(666,104),(626,122),(586,180)),PD,.6);shine(A,[(310,300),(390,214),(490,186)],'#ff9ab5',10,.8)
    for k in(0,1):A.group([(tube([(622,392+k*36),(708,376+k*36)],18,18),['#b48af0','#8f63d6'][k])],6)
    for g in(-1,1):brow(A,500+g*102,440,g,-12,14,INK)
    A.tilt();return A
ALL=dict(lumpain=lumpain,octoxxxy=octo,minimummin9497=mini,ALICEGAMERPRO27=alice)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for k,f in ALL.items():open(f'{sys.argv[1]}/{k}.svg','w').write(f().svg())
