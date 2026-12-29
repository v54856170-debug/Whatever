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
def ell(x,y,a,b,rot=0):t=np.linspace(0,2*math.pi,40,endpoint=False);c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot));X,Y=a*np.cos(t),b*np.sin(t);return path(np.stack([x+X*c-Y*s,y+X*s+Y*c],1))
class Art:
    def __init__(s):s.o=[]
    def group(s,L,line=8,ink=INK):
        """shapes that belong together: one ink line around all of them; L: (path, colour)"""
        for d,_ in L:s.o.append(f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="{line*2}" stroke-linejoin="round"/>')
        for d,c in L:s.o.append(f'<path d="{d}" fill="{c}"/>')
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
def body(A,arms,legs,sock,skin,shoe='#7a4b52',hand=None):
    """uniform: legs, skirt, blazer, shirt, ribbon.  arms: for each side the points from the shoulder to the hand, and if it lies in front of the head"""
    for (hx,kx,fx,fy) in legs:
        A.group([(tube([(hx,1000),(kx,1080),(fx,fy-30)],66,54),sock),(shape((fx-46,fy),(fx-34,fy-30),(fx,fy-38),(fx+34,fy-30),(fx+46,fy),(fx+38,fy+16),(fx,fy+20),(fx-38,fy+16)),shoe)]);A.fill(tube([(hx+18,1010),(kx+17,1080),(fx+15,fy-46)],20,14),INK,.10);A.line([(fx-30,fy-22),(fx,fy-12),(fx+30,fy-22)],4)
    h=[(362,1024,1),(396,1040),(420,1030,1),(452,1048),(478,1036,1),(512,1050),(540,1036,1),(572,1044),(596,1030,1),(622,1034),(640,1020,1)]
    A.group([(shape((420,880),(500,872),(580,880),(612,950),*h[::-1],(388,950)),SK)])
    for x,X in((436,420),(474,478),(526,540),(564,596)):A.fill(shape((x,905,1),(X-2,1032,1),(X+22 if X<500 else X-22,1034,1)),SD,.75);A.line([(x,905),((x+X)/2-2,968),(X,1030)],3.5)
    A.group([(shape((432,672),(500,660),(568,672),(590,720),(592,810),(602,905,1),(556,920),(500,912),(444,920),(398,905,1),(408,810),(410,720)),B)])
    A.fill(shape((566,690),(588,730),(590,810),(600,902,1),(560,915),(566,800)),BS,.6);A.fill(shape((452,668,1),(500,662),(548,668,1),(530,740),(500,800,1),(470,740)),W);A.fill(shape((474,742,1),(500,750),(526,742,1),(500,800,1)),VE)
    A.line([(452,668),(470,740),(500,802)],5);A.line([(548,668),(530,740),(500,802)],5);A.line([(500,802),(499,860),(500,912)],4)
    A.fill(ell(489,838,6,6),'#e8c66a');A.fill(ell(489,876,6,6),'#e8c66a');A.line([(420,850),(450,858)],3.5);A.line([(580,850),(550,858)],3.5)
    ribbon(A,500,704,.42,0,RED,RD,1.0,5)
    for P in arms:
        a,b=np.array(P[-2],float),np.array(P[-1],float);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);w=b-d*8
        A.group([(ell(b[0]+d[0]*20,b[1]+d[1]*20,27,25,math.degrees(math.atan2(d[1],d[0]))),hand or skin)]);A.group([(tube(P,72,60),B)]);A.fill(tube([np.array(p)+(9,8) for p in P[:-1]],22,18),BS,.45)
        A.group([(poly(w+n*33,w-n*33,w-n*31+d*22,w+n*31+d*22),W)],6)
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
    A=Art();H,D,L='#8a5260','#5f3745','#c48a86';SKIN='#ffdcc0'
    back=[lock([(430,290),(280,206),(160,310),(130,490),(190,700),(140,890),(56,960)],170,.45),lock([(420,290),(230,262),(120,410),(96,620),(120,790),(36,850)],120,.6),lock([(420,260),(260,290),(200,520),(262,740),(244,900),(300,1000)],140,.6),lock([(330,320),(170,420),(160,640),(226,860),(190,1010),(128,1066)],110,.6),
          lock([(680,420),(730,600),(738,760),(792,850)],100,.8),lock([(660,480),(700,660),(670,790),(704,880)],80,.8)]
    A.group([(d,H) for d in back]);A.fill(lock([(360,270),(220,340),(170,530),(220,720),(196,830),(172,890)],46),D,.45);A.line([(330,260),(180,380),(150,560),(204,730)],4);A.line([(350,320),(236,430),(212,600),(256,770)],4);shine(A,[(214,260),(150,370),(128,490)],L)
    body(A,[[(422,712),(336,794),(396,866)],[(576,712),(676,748),(786,716)]],[(466,462,452,1165),(534,540,552,1165)],'#3f3a49',SKIN)
    face(A,SKIN,'#eeb7a4','#f08c84');eye(A,398,532,-1,'#6d4c86','#33223f','#b592cf')
    cap=shape((286,560),(262,430),(290,300),(380,205),(500,172),(630,198),(716,300),(738,430),(716,560),(690,440),(600,330),(500,300),(400,340),(310,440))
    fr=[lock([(560,190),(470,260),(350,360),(300,440),(268,500)],150,.7),lock([(560,190),(480,300),(420,400),(330,462)],120,.7),lock([(570,190),(540,320),(520,430),(470,520)],110,.7),lock([(580,200),(610,330),(620,450),(590,580)],130,.7),lock([(590,200),(680,320),(700,460),(680,600)],120,.7),lock([(310,340),(262,480),(262,620),(224,720)],84,.7),lock([(290,470),(292,600),(320,690)],50,.8),lock([(700,340),(742,480),(738,620),(776,720)],84,.7)]
    A.group([(d,H) for d in [cap]+fr]);A.fill(lock([(520,205),(420,270),(330,360),(290,450)],44),L,.8);A.fill(lock([(560,205),(500,300),(460,390),(390,440)],34),L,.55)
    for P in([(560,196),(460,280),(380,370)],[(570,200),(530,320),(505,430)],[(585,205),(630,320),(650,440)],[(600,204),(700,330),(716,460)],[(300,390),(276,480),(272,580)]):A.line(P,4)
    A.group([(lock([(590,200),(640,130),(700,122),(722,146)],28,.8),H)],7)
    for a in((752,470,88,-14),(712,640,84,48),(560,440,64,190),(736,350,84,-44),(612,668,56,110)):leaf(A,*a)
    for f in((640,430,66,10,'#4b4f86'),(730,520,66,40,'#3a3c66'),(612,540,60,-10,'#5a5a98'),(688,618,50,20,'#4b4f86'),(730,384,54,0,'#5a5a98'),(620,630,38,30,'#3a3c66')):flower(A,*f[:3],f[4],'#23243f',f[3])
    brow(A,398,428,-1,8,-6,INK);ribbon(A,470,142,1.4,-6,W,'#cfc6da',1.05);return A
# ---------- octo: Sayori's red bow on the blue monster hood with teeth, a tail
def octo():
    A=Art();H,D,L='#66c3ff','#3f94dc','#b5e4ff';P_,PD='#f29dbd','#d8749b'
    A.group([(lock([(560,960),(700,1016),(810,1024),(880,950),(886,880),(944,828)],120,.8,2.0),H)]+[(poly(a,b,c),W) for a,b,c in(((676,958),(704,894),(738,962)),((762,964),(786,894),(820,948)),((838,924),(832,850),(878,878)))])
    A.fill(lock([(590,1000),(710,1046),(820,1046),(900,960),(900,890)],40),D,.5)
    A.group([(d,P_) for d in(lock([(330,500),(270,600),(262,670),(206,712)],96,.8),lock([(350,560),(320,650),(330,720),(296,752)],80,.8),lock([(670,500),(730,600),(738,670),(794,712)],96,.8),lock([(650,560),(680,650),(670,720),(704,752)],80,.8),lock([(300,480),(230,560),(196,612),(136,610)],70,.8),lock([(700,480),(770,560),(804,612),(864,610)],70,.8))])
    body(A,[[(424,712),(332,796),(214,806)],[(576,712),(668,796),(786,806)]],[(466,456,440,1165),(536,566,612,1130)],'#fbf7fb','#f29dbd')
    face(A,'#f6a9c6','#d97ea4','#e05585');closed(A,398,540);closed(A,602,540)
    fr=[lock([(500,300),(420,360),(370,420),(310,470)],110,.8),lock([(500,300),(470,380),(430,440),(400,480)],96,.8),lock([(510,300),(520,400),(500,460),(490,500)],90,.8),lock([(510,300),(580,380),(600,440),(610,482)],100,.8),lock([(520,300),(630,370),(680,420),(700,476)],100,.8),lock([(318,400),(296,520),(312,620),(280,690)],70,.8),lock([(682,400),(704,520),(688,620),(720,690)],70,.8)]
    A.group([(d,P_) for d in fr]);[A.line(P,4) for P in([(470,350),(420,410),(380,440)],[(515,360),(510,420),(500,460)],[(560,360),(600,410),(620,440)])]
    hood=shape((250,560),(218,430),(250,280),(350,170),(500,130),(650,170),(750,280),(782,430),(750,560),(716,600,1),(716,470),(650,380),(500,350),(350,380),(284,470),(284,600,1))
    A.group([(poly((452,150),(500,40),(548,150)),W),(poly((330,196),(338,100),(420,160)),W),(hood,H),(shape((262,300),(196,262),(176,190),(232,170),(300,210),(330,250)),H),(shape((738,300),(804,262),(824,190),(768,170),(700,210),(670,250)),H)])
    A.fill(shape((700,250),(756,330),(772,440),(748,550),(720,590),(722,470),(690,370)),D,.45);[A.fill(shape((210,240),(204,206),(236,198),(276,226),(270,254)),D,.6),A.fill(shape((790,240),(796,206),(764,198),(724,226),(730,254)),D,.6)]
    T=[(296,452),(352,384),(424,358),(500,350),(576,358),(648,384),(704,452)]
    for (x,y),(u,v) in zip(T,T[1:]):A.group([(poly((x+4,y-2),((x+u)/2+(500-(x+u)/2)*.05,(y+v)/2+58),(u-4,v-2)),W)],6)
    for x in(420,580):A.fill(ell(x,262,30,38),'#2348a8');A.fill(ell(x-9,248,10,12),'#fff')
    shine(A,[(280,330),(320,260),(380,214)],L,12,.8);ribbon(A,716,196,1.0,28,RED,RD,1.0);return A
# ---------- lumpain: Natsuki's two pigtails with red ribbons; the hair has the black and pink squares and covers the eyes
def lumpain():
    A=Art();H='url(#chk)';D='#7c1080'
    pt=[lock([(290,300),(190,300),(130,420),(140,540),(70,610)],130,.6),lock([(290,310),(210,360),(190,480),(214,590),(160,680)],110,.6),lock([(290,290),(170,240),(90,330),(80,430),(20,470)],96,.6),lock([(710,300),(810,300),(870,420),(860,540),(930,610)],130,.6),lock([(710,310),(790,360),(810,480),(786,590),(840,680)],110,.6),lock([(710,290),(830,240),(910,330),(920,430),(980,470)],96,.6)]
    A.group([(d,H) for d in pt])
    A.group([(d,H) for d in(lock([(320,460),(276,600),(290,700),(236,760)],100,.8),lock([(360,540),(330,680),(356,760),(320,810)],80,.8),lock([(680,460),(724,600),(710,700),(764,760)],100,.8),lock([(640,540),(670,680),(644,760),(680,810)],80,.8))])
    body(A,[[(424,712),(330,790),(404,862)],[(576,712),(670,790),(596,862)]],[(466,456,444,1165),(534,544,556,1165)],'#fbf7fb','#ec1fec',hand='#ec1fec')
    face(A,'#f7d9ec','#d9a8cc','#ec5fb8')
    cap=shape((286,560),(262,430),(290,300),(380,205),(500,172),(620,205),(710,300),(738,430),(714,560),(680,500),(600,470),(500,480),(400,470),(320,500))
    fr=[lock([(500,190),(380,270),(310,420),(306,560),(262,650)],140,.7),lock([(500,190),(410,330),(370,480),(372,612)],130,.7,3.4),lock([(500,190),(470,340),(450,500),(466,626)],130,.7,3.4),lock([(500,190),(530,340),(550,500),(546,622)],130,.7,3.4),lock([(500,190),(590,330),(630,480),(636,606)],130,.7,3.4),lock([(500,190),(620,270),(690,420),(694,560),(738,650)],140,.7)]
    A.group([(d,H) for d in [cap]+fr])
    for P in([(490,200),(400,320),(352,470),(344,570)],[(496,200),(440,340),(412,490),(420,590)],[(502,200),(500,340),(500,490),(508,600)],[(508,200),(570,330),(594,480),(592,590)],[(512,200),(610,310),(660,470),(664,560)]):A.line(P,5,'#0c0a0e')
    shine(A,[(330,350),(390,270),(470,236)],'#ffb5ff',10,.65);shine(A,[(600,250),(660,310),(690,380)],'#ffb5ff',8,.5);A.group([(lock([(500,184),(520,120),(580,96),(616,116)],26,.8),'#1b181d')],7)
    ribbon(A,284,268,.98,-38,RED,RD,1.0);ribbon(A,716,268,.98,38,RED,RD,1.0)
    A.group([(tube([(352,372),(420,340)],22,22),RED)],6);A.group([(tube([(374,336),(398,376)],20,20),'#ee6a78')],6);return A
# ---------- Alice: Yuri's long hair with the purple pins, her own pink headband
def alice():
    A=Art();H,D,L='#5b4038','#3b2823','#9a7364';SKIN='#ffe3d3';PK,PD='#ff4f7c','#c92a57'
    back=[shape((270,420),(300,260),(500,190),(700,260),(730,420),(748,640),(740,820),(650,860),(500,840),(350,860),(260,820),(252,640)),lock([(300,420),(240,620),(236,840),(250,1000),(196,1100)],120,.8,3),lock([(330,500),(300,740),(316,940),(300,1060),(326,1130)],110,.8,3),lock([(290,520),(210,700),(190,860),(204,960),(140,1010)],80,.8),lock([(700,420),(760,620),(764,840),(750,1000),(806,1100)],120,.8,3),lock([(670,500),(700,740),(684,940),(700,1060),(672,1130)],110,.8,3),lock([(710,520),(790,700),(810,860),(796,960),(862,1010)],80,.8),lock([(726,480),(776,600),(786,690),(838,730)],60,.8),lock([(274,480),(224,600),(214,690),(162,730)],60,.8),lock([(740,700),(806,820),(816,890),(872,916)],50,.8),lock([(260,700),(194,820),(184,890),(128,916)],50,.8)]
    A.group([(d,H) for d in back]);A.fill(shape((330,640),(500,660),(670,640),(690,800),(640,850),(500,836),(360,850),(310,800)),D,.8)
    for P in([(270,600),(248,800),(262,960)],[(318,680),(304,860),(310,1010)],[(730,600),(752,800),(738,960)],[(682,680),(696,860),(690,1010)]):A.line(P,4)
    shine(A,[(252,640),(240,760),(244,840)],L);shine(A,[(748,640),(760,760),(756,840)],L)
    body(A,[[(424,712),(372,800),(452,800)],[(576,712),(634,812),(548,790)]],[(468,470,474,1165),(532,540,520,1150)],'#3f3a49',SKIN)
    face(A,SKIN,'#f0bba9','#f39a94');eye(A,398,536,-1,'#8a7468','#3d2f2b','#cdb9a8');eye(A,602,536,1,'#8a7468','#3d2f2b','#cdb9a8')
    cap=shape((284,600),(258,430),(290,300),(380,205),(500,172),(620,205),(710,300),(742,430),(716,600),(688,440),(600,340),(500,320),(400,340),(312,440))
    fr=[lock([(470,200),(380,300),(330,400),(310,500)],110,.8),lock([(480,200),(420,330),(400,430),(372,488)],110,.8),lock([(490,200),(480,350),(470,440),(484,530)],100,.8),lock([(500,200),(540,340),(550,430),(540,500)],100,.8),lock([(510,200),(600,310),(630,410),(640,486)],110,.8),lock([(520,200),(650,290),(690,400),(696,500)],110,.8),lock([(306,380),(262,540),(270,700),(236,820)],84,.8,3),lock([(694,380),(738,540),(730,700),(764,820)],84,.8,3),lock([(300,500),(306,620),(330,700)],44,.8),lock([(700,500),(694,620),(670,700)],44,.8)]
    A.group([(d,H) for d in [cap]+fr])
    for P in([(400,330),(366,400),(348,450)],[(455,330),(436,400),(420,440)],[(515,330),(512,400),(510,440)],[(580,330),(594,400),(600,440)],[(640,340),(662,400),(672,450)],[(282,440),(270,560),(274,660)],[(718,440),(730,560),(726,660)]):A.line(P,4)
    band=shape((272,360,1),(304,262),(390,186),(500,158),(610,186),(696,262),(728,360,1),(694,366,1),(660,292),(590,240),(500,222),(410,240),(340,292),(306,366,1))
    A.group([(shape((330,240,1),(296,150),(310,70),(380,96),(446,180,1)),PK),(shape((670,240,1),(704,150),(690,70),(620,96),(554,180,1)),PK),(band,PK)]);A.fill(shape((348,212),(326,150),(334,104),(374,122),(414,180)),PD,.6);A.fill(shape((652,212),(674,150),(666,104),(626,122),(586,180)),PD,.6);shine(A,[(310,300),(390,214),(490,186)],'#ff9ab5',10,.8)
    for k in(0,1):A.group([(tube([(622,392+k*36),(708,376+k*36)],18,18),['#b48af0','#8f63d6'][k])],6)
    for g in(-1,1):brow(A,500+g*102,440,g,-12,14,INK)
    A.group([(lock([(500,158),(486,112),(440,92),(414,104)],24,.8),H)],7);return A
ALL=dict(lumpain=lumpain,octoxxxy=octo,minimummin9497=mini,ALICEGAMERPRO27=alice)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for k,f in ALL.items():open(f'{sys.argv[1]}/{k}.svg','w').write(f().svg())
