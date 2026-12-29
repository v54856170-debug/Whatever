"""Drawn chibis of the four players in the style of the little stickers of the game (huge head, tiny body, coloured lines, one shiny band in the hair), as SVG: python chibi_art.py OUTDIR   -> lumpain.svg, octoxxxy.svg, minimummin9497.svg, ALICEGAMERPRO27.svg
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
        s.n+=1;s.o.append('</g>' if d is None else f'<clipPath id="c{s.n}">'+''.join(f'<path d="{q}"/>' for q in([d] if isinstance(d,str) else d))+f'</clipPath><g clip-path="url(#c{s.n})">')
    def group(s,L,line=8,ink=INK):
        """shapes that belong together: one ink line around all of them; L: (path, colour)"""
        for d,_ in L:s.o.append(f'<path d="{d}" fill="{ink}" stroke="{ink}" stroke-width="{line*2}" stroke-linejoin="round"/>')
        for d,c in L:s.o.append(f'<path d="{d}" fill="{c}"/>')
    def tilt(s,a=None):s.o.append('</g>' if a is None else f'<g transform="rotate({a} 500 660)">')          # everything of the head between tilt(angle) and tilt()
    def fill(s,d,c,op=1):s.o.append(f'<path d="{d}" fill="{c}" opacity="{op}"/>')
    def line(s,P,w=4,c=INK,op=1):s.o.append(f'<path d="{path(spline(P),False)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>')
    def svg(s):return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1250" width="1000" height="1250"><defs><pattern id="chk" width="150" height="150" patternUnits="userSpaceOnUse" patternTransform="translate(500 250) rotate(-5)"><rect width="150" height="150" fill="#1b181d"/><rect width="75" height="75" fill="#ec1fec"/><rect x="75" y="75" width="75" height="75" fill="#ec1fec"/></pattern><pattern id="chs" width="60" height="60" patternUnits="userSpaceOnUse" patternTransform="rotate(-5)"><rect width="60" height="60" fill="#1b181d"/><rect width="30" height="30" fill="#ec1fec"/><rect x="30" y="30" width="30" height="30" fill="#ec1fec"/></pattern></defs>'+''.join(s.o)+'</svg>'
B,BS,BL,W,RED,RD,RL,SK,SD,SL='#ad9a98','#8d7977','#5d4449','#fdfbfd','#e8404a','#b02437','#7d1626','#4a6cb8','#2f4a8c','#26345f'
SKL='#a4584a'                                                                  # the line around skin
def ribbon(A,x,y,s,rot,c,d,ink,tails=1.,line=5):
    """a bow like in the game: two pointed loops, a knot, two short pointed ends"""
    q=math.radians(rot);T=lambda u,v:(x+s*(u*math.cos(q)-v*math.sin(q)),y+s*(u*math.sin(q)+v*math.cos(q)));f=lambda *P:shape(*[(*T(p[0],p[1]),*p[2:]) for p in P])
    if tails:A.group([(f((g*4,6,1),(g*22,30*tails),(g*50,64*tails,1),(g*40,104*tails,1),(g*10,60*tails)),d) for g in(-1,1)],line,ink)
    A.group([(f((g*8,-10),(g*58,-50),(g*124,-74,1),(g*132,-14),(g*116,46,1),(g*58,26),(g*8,14)),c) for g in(-1,1)],line,ink)
    for g in(-1,1):A.fill(f((g*14,-4),(g*52,-16),(g*84,-20,1),(g*60,8),(g*46,16)),d,.9)
    A.group([(f((-17,-18),(0,-22),(17,-18),(20,2),(16,20),(0,24),(-16,20),(-20,2)),c)],line,ink)
def body(A,arms,feet,sock,skin,skl=SKL,hand=None,lean=0,point=False,sockl='#241d26'):
    """a tiny body: jacket, skirt, legs that run out into a rounded point.  arms: left and right, elbow and hand; feet: left and right, knee and tip"""
    hand=hand or skin;x=500+lean;L=[]
    for g,(k,f) in zip((-1,1),feet):A.group([(limb([(x+g*26,820),k,f],[50,44,25]),sock),(ell(*f,12.5,12.5),sock)],5,sockl)
    n=5;hem=lambda t:(x-92+184*t+lean*.2,850+13*math.sin(math.pi*t));P=[(x-46,760,1),(x+46,760,1)]
    for k in range(n,0,-1):a,b=hem(k/n),hem((k-1)/n);P+=[(a[0],a[1]+(0 if k in(n,) else 6),1),(a[0]*.38+b[0]*.62,(a[1]+b[1])/2-7,1)]
    P.append((*hem(0),1));sk=poly(*[p[:2] for p in P]);A.group([(sk,SK)],5,SL);A.clip(sk)
    for k in range(n):a,b=hem(k/n),hem((k+1)/n);u=x-46+92*(k+.62)/n;A.fill(poly((u,755),(a[0]*.38+b[0]*.62,865),(b[0],870),(x-46+92*(k+1)/n,755)),SD,.75)
    A.fill(shape((x-60,750),(x+60,750),(x+76,784),(x,792),(x-76,784)),SL,.35);A.clip()
    A.group([(limb([(500,600),(500,646)],[36,40]),skin)],4,skl)
    CO=shape((464,630),(500,626),(536,630),(554,648),(558+lean*.4,690),(x+48,728),(x+62,776,1),(x+30,782),(x,770,1),(x-30,782),(x-62,776,1),(x-48,728),(442+lean*.4,690),(446,648));A.group([(CO,B)],5,BL);A.clip(CO);A.fill(poly((x+14,700),(x+90,700),(x+90,800),(x+22,800)),BS,.55);A.fill(shape((440,620),(560,620),(556,646),(500,656),(444,646)),BL,.35);A.clip()
    A.fill(poly((476,630),(524,630),(500,694)),W);A.line([(474,630),(480,664),(500,700)],4,BL);A.line([(526,630),(520,664),(500,700)],4,BL);A.line([(500,700),((500+x)/2,736),(x,770)],4,BL)
    for g in(-1,1):A.line([(x+g*46,752),(x+g*26,755)],3.5,BL)
    for g,(e,h) in zip((-1,1),arms):
        sh=(500+g*42,658);h=np.array(h,float);R=[sh,e,tuple(h)];C=spline(R);d=C[-1]-C[-4];d/=np.linalg.norm(d);q=lambda u,v=0:tuple(h+d*u+np.array([-d[1],d[0]])*v);F=[(ell(*q(12),17,16),hand)]
        if point and g>0:F.append((tube([q(14),q(30),q(44)],13,11),hand))
        A.group(F,4.5,skl);A.group([(limb(R,[33,34,36]),B),(ell(*sh,16.5,16.5),B)],5,BL);A.clip(CO);A.fill(ell(*sh,23,23),B);A.clip();A.group([(poly(q(-3,20),q(7,19),q(7,-19),q(-3,-20)),W)],3.5,BL)
    ribbon(A,500,650,.27,0,RED,RD,RL,1.0,3.5)
def face(A,skin,blush,line=SKL):
    """wide and nearly flat at the bottom, round spots on the cheeks"""
    A.group([(shape((252,400),(256,500),(290,578),(370,620),(500,632),(630,620),(710,578),(744,500),(748,400),(660,280),(500,240),(340,280)),skin)],5,line)
    for x in(322,678):A.fill(ell(x,566,35,30),blush,.75)
def eye(A,x,y,g,dark,light,lash,w=39,h=47):
    """small and square, dark above, light below, a white spot in the middle.  g: -1 left, 1 right (the outer side)"""
    E=shape((x-w,y-h*.75),(x,y-h),(x+w,y-h*.75),(x+w*.97,y+h*.55),(x+w*.55,y+h),(x-w*.55,y+h),(x-w*.97,y+h*.55));A.fill(E,dark);A.clip(E);A.fill(shape((x-w-8,y+4),(x,y+15),(x+w+8,y+4),(x+w+8,y+h+9),(x-w-8,y+h+9)),light);A.clip()
    A.fill(ell(x,y+6,13,15),'#fff');A.group([(shape((x-g*w*1.10,y-h*.58,1),(x-g*w*.5,y-h*1.04),(x+g*w*.4,y-h*1.10),(x+g*w*1.36,y-h*.74,1),(x+g*w*1.12,y-h*.30,1),(x+g*w*.4,y-h*.74),(x-g*w*.5,y-h*.74)),lash)],2,lash)
def brow(A,x,y,g,u,v,c):A.line([(x-g*28,y+u),(x+g*4,y-7+(u+v)/2),(x+g*34,y+v)],5.5,c)
def band(A,clip,c,y=318,op=.9,cut=((-150,14),(-128,8),(118,12),(196,16),(176,7))):
    """the shine: one band across the hair, with a few gaps"""
    A.clip(clip);A.fill(shape((225,y+62),(340,y+14),(500,y),(660,y+14),(775,y+62),(775,y+118),(660,y+66),(500,y+48),(340,y+66),(225,y+118)),c,op);return lambda col:([A.fill(poly((500+k,y-30),(500+k+w,y-30),(500+k*1.05+w,y+130),(500+k*1.05,y+130)),col) for k,w in cut],A.clip())
def flower(A,x,y,r,c,ink,rot=0):
    A.group([(ell(x+r*.60*math.cos(math.radians(rot+k*72)),y+r*.60*math.sin(math.radians(rot+k*72)),r*.50,r*.43,rot+k*72),c) for k in range(5)],4.5,ink)
    for k in range(5):q=math.radians(rot+k*72);A.line([(x+r*.25*math.cos(q),y+r*.25*math.sin(q)),(x+r*.62*math.cos(q),y+r*.62*math.sin(q))],3,ink,.7)
    A.fill(ell(x,y,r*.24,r*.24),'#f4d58c')
def leaf(A,x,y,l,rot,c='#5d8a74',ink='#2f5145'):q=math.radians(rot);T=lambda u,v:(x+u*math.cos(q)-v*math.sin(q),y+u*math.sin(q)+v*math.cos(q));A.group([(shape((*T(0,0),1),T(l*.45,-l*.26),(*T(l,0),1),T(l*.45,l*.26)),c)],4.5,ink);A.line([T(6,0),T(l*.75,0)],3,ink)
def cap(*tips):
    """the top of the head with a fringe: the points of its lower edge from right to left (a third value = a tip)"""
    return shape((236,470),(236,330),(320,172),(500,112),(680,172),(764,330),(764,470),*tips)
# ---------- mini: Monika's ponytail and white bow, the flowers over one eye
def mini():
    A=Art();H,D,L,I='#9c6470','#7c4755','#d9a49a','#4f2632';SKIN='#ffeedd'
    A.group([(lock([(430,215),(270,165),(160,290),(146,480),(204,660),(176,806),(46,830)],186,.45,3.0,.5),D),(lock([(640,470),(724,600),(716,700),(760,768)],78,.8,2.6),D),(lock([(250,500),(236,620),(262,700),(232,770)],70,.8,2.6),D)],5.5,I)
    A.fill(lock([(350,205),(226,214),(152,330),(146,490),(206,664),(186,770)],70,.6),H,.9);A.line([(262,250),(204,380),(200,540),(240,660)],4.5,I)
    body(A,[((410,704),(446,744)),((588,722),(652,726))],[((484,900),(474,980)),((548,900),(558,976))],'#3a3038',SKIN,lean=8,point=True)
    face(A,SKIN,'#f9b9a4');eye(A,362,494,-1,'#4a3264','#a884d8','#33202e')
    c=cap((738,560,1),(700,480),(668,392,1),(610,450),(520,500,1),(500,430),(476,372,1),(420,420),(330,436),(284,470),(262,570,1))
    fr=[c,lock([(262,400),(238,520),(246,640),(284,720)],72,.8,2.6),lock([(738,400),(764,520),(752,640),(716,716)],72,.8,2.6)]
    A.group([(d,H) for d in fr],5.5,I);band(A,fr[0],L)(H)
    for P in([(560,122),(500,210),(478,360)],[(576,124),(650,230),(668,380)],[(276,440),(262,520),(266,600)],[(724,440),(738,520),(734,590)]):A.line(P,4.5,I)
    brow(A,362,408,-1,4,-4,I)
    for a in((748,420,84,-24),(738,640,80,40),(560,470,60,196),(736,330,76,-62)):leaf(A,*a)
    for f in((640,420,72,10,'#6a70b4'),(730,496,72,40,'#4c5192'),(620,548,66,-10,'#7a80c6'),(714,616,60,20,'#6a70b4'),(738,372,56,0,'#7a80c6')):flower(A,*f[:3],f[4],'#2a2c56',f[3])
    ribbon(A,404,142,1.30,-14,W,'#c3c8f2','#7f86cf',1.0,5.5);return A
# ---------- octo: Sayori's red bow on the blue monster hood with teeth, a tail
def octo():
    A=Art();H,D,L,I='#74cbff','#46a2e6','#c4ecff','#1f5d9c';P_,PD,PI='#f7a8c6','#e07ba4','#a13f69';SKIN='#ffc4d8'
    T=[(520,800),(610,856),(710,874),(800,842),(852,782),(926,752)];C=spline(T,n=16);G=[]
    for t in(.34,.55,.74):k=int(t*len(C));d=C[k+2]-C[k-2];d/=np.linalg.norm(d);n=np.array([d[1],-d[0]]);w=42*(1-max(0,(t-.35)/.65)**2);G.append((poly(C[k]-d*22+n*(w-9),C[k]+n*(w+40*(1.2-t)),C[k]+d*22+n*(w-12)),W))
    A.group(G+[(lock(T,84,.8,2.2),H)],5.5,I);A.fill(lock([(550,840),(620,880),(716,894),(812,856),(862,800)],26),D,.8)
    A.group([(lock([(290,440),(230,560),(226,640),(150,676)],96,.8,2.6),P_),(lock([(710,440),(770,560),(774,640),(850,676)],96,.8,2.6),P_),(lock([(300,500),(276,600),(290,660),(252,706)],70,.8,2.6),P_),(lock([(700,500),(724,600),(710,660),(748,706)],70,.8,2.6),P_)],5.5,PI)
    body(A,[((410,706),(364,752)),((590,706),(636,752))],[((462,900),(452,980)),((544,884),(592,944))],'#fbf7fb',SKIN,PI,lean=-6,sockl='#a58fa8')
    face(A,SKIN,'#f77fa8',PI)
    for x in(362,638):A.line([(x-40,514),(x-22,486),(x,478),(x+22,486),(x+40,514)],9,'#7d2c50')
    fr=[lock([(500,250),(400,320),(330,400),(290,470)],120,.8),lock([(500,250),(460,340),(420,420),(380,452)],110,.8),lock([(510,250),(530,350),(510,430),(486,474)],100,.8),lock([(520,250),(600,340),(620,410),(626,456)],110,.8),lock([(520,250),(640,320),(700,400),(716,470)],120,.8)]
    A.group([(d,P_) for d in fr],5,PI)
    hood=shape((226,560),(206,400),(250,230),(360,130),(500,96),(640,130),(750,230),(794,400),(774,560),(738,612,1),(728,480),(664,376),(500,338),(336,376),(272,480),(262,612,1))
    ear=[shape((500+g*250,300),(500+g*330,250),(500+g*344,168),(500+g*270,146),(500+g*196,190),(500+g*170,240)) for g in(-1,1)]
    A.group([(poly((444,122),(500,10),(556,122)),W),(poly((300,176),(300,70),(400,130)),W)]+[(e,H) for e in ear]+[(hood,H)],5.5,I);A.clip(hood);A.fill(shape((720,200),(774,320),(780,460),(760,590),(740,600),(744,470),(724,340)),D,.8);A.clip()
    for g in(-1,1):A.fill(shape((500+g*286,262),(500+g*312,226),(500+g*308,184),(500+g*266,180),(500+g*230,210)),D,.8)
    band(A,hood,L,176,.85,((-170,14),(-144,7),(150,13)))(H)
    T=[(276,470),(336,382),(414,350),(500,340),(586,350),(664,382),(724,470)]
    for (x,y),(u,v) in zip(T,T[1:]):A.group([(poly((x+5,y-3),((x+u)/2+(500-(x+u)/2)*.05,(y+v)/2+60),(u-5,v-3)),W)],4.5,I)
    for x in(410,590):A.fill(ell(x,268,25,32),'#24509c');A.fill(ell(x,262,9,11),'#fff')
    ribbon(A,726,168,1.05,24,RED,RD,RL,1.0,5.5);return A
# ---------- lumpain: Natsuki's bob with two short tails, red ribbons and the red clip; the hair has the black and pink squares and covers the eyes
def lumpain():
    A=Art();H='url(#chk)';I='#4a0c4e';SKIN='#fdeaf4'
    A.group([(lock([(330,210),(190,130),(96,240),(120,370),(66,450)],150,.55,2.8,.5),H),(lock([(670,210),(810,130),(904,240),(880,370),(934,450)],150,.55,2.8,.5),H)],5.5,I)
    A.group([(d,H) for d in(shape((240,440),(226,560),(250,660),(330,690),(500,680),(670,690),(750,660),(774,560),(760,440),(500,300)),lock([(270,560),(250,650),(286,704),(250,744)],80,.9),lock([(730,560),(750,650),(714,704),(750,744)],80,.9))],5.5,I)
    A.fill(shape((300,560),(700,560),(716,676),(500,668),(284,676)),'#2a0a2c',.45)
    body(A,[((408,702),(446,744)),((592,702),(554,744))],[((464,900),(454,980)),((536,900),(546,980))],'#fbf7fb',SKIN,hand='#f23af2',lean=0,sockl='#a58fa8')
    face(A,SKIN,'#ff9adf','#b0588c')
    c=cap((752,560,1),(730,490),(700,462),(650,500,1),(640,470),(600,486),(540,560,1),(536,500),(510,500),(462,580,1),(452,510),(410,484),(352,520,1),(348,474),(300,462),(270,490),(248,560,1))
    A.group([(c,H),(lock([(258,470),(238,580),(262,660),(300,700)],66,.8,2.6),H),(lock([(742,470),(762,580),(738,660),(700,700)],66,.8,2.6),H)],5.5,I)
    A.clip(c);A.fill(shape((225,372),(340,324),(500,310),(660,324),(775,372),(775,424),(660,376),(500,358),(340,376),(225,424)),'#ffd0ff',.42);A.clip()
    for P in([(490,120),(410,250),(376,380),(356,500)],[(500,120),(480,270),(474,430),(464,560)],[(508,120),(560,260),(560,430),(544,540)],[(516,120),(630,240),(664,380),(654,484)]):A.line(P,4.5,I)
    A.group([(lock([(496,130),(500,70),(546,42),(588,58)],19,.9),'#1b181d')],4.5,I)
    for g in(-1,1):ribbon(A,500+g*196,190,.86,g*34,RED,RD,RL,1.15,5.5)
    for a,b in(((318,372),(392,424)),((390,366),(322,430))):A.group([(tube([a,b],19,19),RED)],4.5,RL)
    return A
# ---------- Alice: Yuri's long hair with the purple pins, her own pink headband
def alice():
    A=Art();H,D,L,I='#6e5047','#51382f','#b58d78','#2f1d18';SKIN='#ffeee4';PK,PD,PI='#ff5f88','#d9386a','#8c1c40'
    A.group([(d,D) for d in(shape((236,400),(220,600),(230,740),(320,770),(500,750),(680,770),(770,740),(780,600),(764,400),(500,300)),lock([(280,560),(206,720),(226,860),(150,960)],130,.9,3),lock([(330,620),(300,780),(320,880),(280,972)],100,.9,3),lock([(720,560),(794,720),(774,860),(850,960)],130,.9,3),lock([(670,620),(700,780),(680,880),(720,972)],100,.9,3))],5.5,I)
    body(A,[((414,712),(474,722)),((586,712),(526,716))],[((478,900),(478,980)),((524,900),(518,974))],'#3a3038',SKIN,lean=-4)
    face(A,SKIN,'#fbb9a8')
    for g in(-1,1):eye(A,500+g*138,500,g,'#5e463c','#cdb29c','#2a1a18')
    c=cap((744,570,1),(716,470),(690,398,1),(640,404),(590,436,1),(570,406),(546,392,1),(524,440),(498,486,1),(474,430),(452,392,1),(430,406),(404,436,1),(360,404),(310,398,1),(284,470),(256,570,1))
    fr=[c,lock([(262,420),(226,580),(240,740),(200,850)],88,.8,3),lock([(738,420),(774,580),(760,740),(800,850)],88,.8,3)]
    A.group([(d,H) for d in fr],5.5,I);band(A,c,L,336,.85)(H)
    for P in([(440,290),(410,350),(420,430)],[(520,290),(520,360),(536,404)],[(630,300),(664,360),(676,412)],[(250,520),(238,620),(250,720)],[(750,520),(762,620),(750,720)]):A.line(P,4.5,I)
    for g in(-1,1):brow(A,500+g*138,414,g,-7,8,I)
    hb=shape((232,360,1),(258,250),(350,146),(500,102),(650,146),(742,250),(768,360,1),(716,346,1),(690,276),(620,206),(500,172),(380,206),(310,276),(284,346,1))
    A.group([(shape((500+g*230,220,1),(500+g*262,110),(500+g*240,20),(500+g*150,50),(500+g*70,130,1)),PK) for g in(-1,1)]+[(hb,PK)],5.5,PI)
    for g in(-1,1):A.fill(shape((500+g*204,176),(500+g*226,110),(500+g*214,58),(500+g*162,80),(500+g*116,128)),PD,.8)
    A.clip(hb);A.fill(shape((290,236),(370,150),(480,124),(480,142),(384,170),(312,246)),'#ffb3c8',.9);A.clip()
    for k in(0,1):A.group([(tube([(630,396+k*34),(716,380+k*34)],17,17),['#c3a0f8','#9a72e0'][k])],4.5,'#50327e')
    return A
ALL=dict(lumpain=lumpain,octoxxxy=octo,minimummin9497=mini,ALICEGAMERPRO27=alice)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for k,f in ALL.items():open(f'{sys.argv[1]}/{k}.svg','w').write(f().svg())
