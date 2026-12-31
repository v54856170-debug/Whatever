"""The hall of the second shot: walls, pillars, floor, the gate that opens, sea and sky behind it, plants, the table, the figure with the robe in front; and the friends who watch.
python hall.py OUTDIR first last step W H samples       everything of shot B in one picture (Alice too)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from rig import *;import render as RR
TEX=HERE+'/tex/';MATS={}
def pic(n,e=0.,rough=.75,glow=None,ge=1.,spec=.25):
    k=(n,e,rough,glow)
    if k in MATS:return MATS[k]
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');im=bpy.data.images.load(TEX+n+'.png',check_existing=True);t=N.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    L.new(t.outputs[0],b.inputs['Base Color'])
    if e:L.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e
    if glow:g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(TEX+glow+'.png',check_existing=True);g.interpolation='Closest';L.new(g.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=ge
    m['size']=list(im.size);MATS[k]=m;return m
def quad(P,m,uv=None,name='q'):
    """four corners (lower left, lower right, upper right, upper left); without uv the picture repeats, 1 pixel = 1 unit"""
    P=[Vector(p) for p in P];w,h=(P[1]-P[0]).length,(P[3]-P[0]).length;S_=m['size'];uv=uv or((0,0),(w/S_[0],0),(w/S_[0],h/S_[1]),(0,h/S_[1]));me=bpy.data.meshes.new(name);me.from_pydata(P,[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i in range(4):u.data[i].uv=uv[i]
    me.materials.append(m);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def block(x0,x1,y0,y1,z0,z1,m,top=None):
    """a box, open at the back"""
    return[quad(((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)),m),quad(((x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)),m),quad(((x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)),m),quad(((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)),top or m)]
def plain(c,e=0.):return shine(c,e) if e else paint(c)
DX,DW,DH,DY=-3,64,168,297                                                     # the gate: middle, width of a leaf, height, place
def leaf(g):
    """a leaf of the gate, hung at x=0; g=-1 left, 1 right"""
    root=bpy.data.objects.new('hinge',None);sc.collection.objects.link(root);root.location=(DX+g*DW,DY,0);m=pic('door',glow='door_glow',ge=1.05,rough=.5);u=((0,0),(1,0),(1,1),(0,1)) if g<0 else((1,0),(0,0),(0,1),(1,1));a,b=(0,DW) if g<0 else(-DW,0)
    P=[quad(((a,0,0),(b,0,0),(b,0,DH),(a,0,DH)),m,u),quad(((b,5,0),(a,5,0),(a,5,DH),(b,5,DH)),m,(u[1],u[0],u[3],u[2]))];e=paint((40,72,86))
    f=-g*DW
    P.append(quad(((f,0,0),(f,5,0),(f,5,DH),(f,0,DH)),pic('relief')))
    for o in P:o.parent=root
    return root
OPEN_=[(-2,0),(3.5,0),(5,3),(8,11),(12,29),(18,43),(20,48),(24,56),(28,65),(32,71),(40,77),(55,82),(60,83)]
def angle(f):q=np.linspace(-1.6,1.6,33);w=np.exp(-q*q/1.2);return float((np.interp(f+q,[a for a,_ in OPEN_],[b for _,b in OPEN_])*w).sum()/w.sum())
def build_hall():
    W,DK,PI,RE,QZ,FL=pic('wall'),pic('dark'),pic('pillar',rough=.5),pic('relief',rough=.5),pic('quartz',rough=.5),pic('floor',rough=.30,spec=.5)
    quad(((-240,-100,0),(240,-100,0),(240,300,0),(-240,300,0)),FL,((0,0),(1,0),(1,1),(0,1)))
    L_,R_=DX-DW,DX+DW;y=DY;H=420
    for a,b in((-240,L_-5),(R_+5,240)):quad(((a,y,0),(b,y,0),(b,y,H),(a,y,H)),W)
    quad(((L_-5,y,DH),(R_+5,y,DH),(R_+5,y,H),(L_-5,y,H)),W);quad(((-240,-100,0),(-240,y,0),(-240,y,H),(-240,-100,H)),W);quad(((240,y,0),(240,-100,0),(240,-100,H),(240,y,H)),W);quad(((-240,y,H),(240,y,H),(240,-100,H),(-240,-100,H)),DK)
    for g,x in((-1,L_),(1,R_)):
        block(min(x,x+g*7),max(x,x+g*7),y-5,y+7,0,DH+8,RE);block(min(x+g*9,x+g*36),max(x+g*9,x+g*36),y-15,y,0,10,QZ);block(min(x+g*11,x+g*34),max(x+g*11,x+g*34),y-12,y,10,74,RE);block(min(x+g*9,x+g*36),max(x+g*9,x+g*36),y-15,y,74,80,QZ);block(min(x+g*13,x+g*32),max(x+g*13,x+g*32),y-10,y,80,H,PI)
        for k in(100,170):block(min(x+g*k,x+g*(k+24)),max(x+g*k,x+g*(k+24)),y-12,y,0,H,PI);block(min(x+g*(k-3),x+g*(k+27)),max(x+g*(k-3),x+g*(k+27)),y-15,y,0,12,QZ)
        a,b=sorted((x+g*36,x+g*100));block(a,b,y-3,y,0,5,DK);block(a,b,y-3,y,62,65,QZ)
    m=pic('sky',e=1.25);quad(((-190,y+150,-46),(190,y+150,-46),(190,y+150,207),(-190,y+150,207)),m,((0,0),(1,0),(1,1),(0,1)));quad(((-190,y+150,207),(190,y+150,207),(190,y+150,420),(-190,y+150,420)),m,((0,.99),(1,.99),(1,.995),(0,.995)));quad(((L_-60,y+3,-.4),(R_+60,y+3,-.4),(R_+60,y+150,-.4),(L_-60,y+150,-.4)),pic('quartz',e=.55,rough=.5))
    # two pots with blue flowers behind the friends
    b=Box();r_=np.random.default_rng(5)
    for x,yy in((-78,150),(-104,120),(76,150)):
        b.box((x,yy,5),(12,12,10),(150,176,204));b.box((x,yy,10.4),(13.4,13.4,1.6),(196,220,240))
        for i in range(17):
            q=r_.random()*6.28;h=16+r_.random()*26;d=2+r_.random()*8;b.box((x+math.cos(q)*d,yy+math.sin(q)*d,h),(6,.7,5.),(30,82,84) if i%2 else(44,108,104),(r_.random()*50-25,r_.random()*50-25,q*57));b.box((x+math.cos(q)*d*.6,yy+math.sin(q)*d*.6,h-7),(1,1,14),(28,70,70))
        for i in range(7):
            q=r_.random()*6.28;h=30+r_.random()*18;d=2+r_.random()*7;p=(x+math.cos(q)*d,yy+math.sin(q)*d-1,h);b.box(p,(5,1.2,1.8),(110,170,250));b.box(p,(1.8,1.2,5),(140,196,255));b.box((p[0],p[1]-.4,p[2]),(1.7,1.4,1.7),(236,246,255))
    b.make('plants')
    # the table in front, with the two small red things that lie on it in the clip
    block(-3.4,14.2,-47,-33.3,3.9,5.7,QZ);block(-1.5,12.5,-46,-35,0,3.9,pic('quartz'));c=Box()
    for x in(6.75,8.15):c.box((x,-42,5.95),(.75,.5,.3),(176,44,40));c.box((x+.1,-42,6.15),(.35,.4,.2),(214,120,60))
    c.make('table');robe()
    return[leaf(-1),leaf(1)]
def robe():
    """the big figure that stands in front on the right with the back to us: hair, bow, sleeve and a long striped robe, out of blocks"""
    B=Box();D_=51.5;P=913/D_;rn=np.random.default_rng(3)
    def bx(x0,x1,y0,y1,near,c,e=0.,x2=None,x3=None,cell=1.6):
        """a plate given in pixels of the clip; x2, x3: its lower edge, if that is somewhere else; made of rows, so the slant looks like steps"""
        x2,x3=[v if v is None else v+16 for v in(x2,x3)];x0+=16;x1+=16;n=max(1,round((y1-y0)/P/cell));x2=x0 if x2 is None else x2;x3=x1 if x3 is None else x3
        for i in range(n):
            q=(i+.5)/n;a,b=x0+(x2-x0)*q,x1+(x3-x1)*q;ya,yb=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;m=max(1,round((b-a)/P/cell)) if not e else 1
            for j in range(m):
                u,v=a+(b-a)*j/m,a+(b-a)*(j+1)/m;k=1+.035*int(rn.integers(-1,2)) if not e else 1;B.box(((u+v)/2/P-512/P,-30-near,13.7-((ya+yb)/2-372)/P),((v-u)/P+.01,1.2,(yb-ya)/P+.01),tuple(int(min(255,w*k)) for w in c),e=e)
    HA,SK_,NA_,LI,LA,ED=(92,134,200),(150,158,206),(34,54,128),(170,214,242),(146,166,238),(196,232,255)
    bx(836,1000,96,285,0,SK_);bx(858,1030,-40,98,.6,HA);bx(848,866,-40,118,.9,(74,112,182));bx(884,900,60,120,1.0,(74,112,182))                      # back and hair
    for x0,x1,x2,x3,c in((818,846,760,826,LI),(846,872,826,868,(76,134,204)),(872,900,868,906,(58,112,190)),(900,926,906,948,LA),(926,960,948,992,(22,36,70)),(960,1000,992,1050,(120,146,226))):bx(x0,x1,285,620,.3,c,0.,x2,x3)          # the robe in stripes
    for x0,x2 in((846,826),(872,868),(900,906),(926,948),(960,992)):bx(x0-1.6,x0+1.6,285,620,.8,ED,.35,x2-2.2,x2+2.2,cell=2.4)
    bx(806,868,134,190,1.6,(176,204,238));bx(812,860,126,136,1.4,(196,220,246));bx(800,872,188,214,1.5,(48,92,192));bx(794,880,212,246,1.5,(38,78,176));bx(806,888,244,280,1.4,(30,64,156))                        # the sleeve with fur
    bx(918,1012,150,232,1.4,LA,0.,936,996);bx(914,954,66,172,2.0,NA_,0.,926,964);bx(966,1000,66,178,2.0,NA_,0.,976,1022);bx(940,962,230,330,1.6,(24,40,84));bx(976,1002,226,300,1.6,(70,110,206))                       # ribbons
    bx(896,950,-20,58,2.4,NA_);bx(970,1024,-20,66,2.4,NA_);bx(892,898,-20,62,2.8,ED,.5);bx(1020,1026,-20,70,2.8,ED,.5);bx(896,950,56,60,2.8,ED,.5);bx(970,1024,64,68,2.8,ED,.5);bx(944,976,14,50,3.0,(40,64,140));bx(953,967,22,42,3.4,ED,.8)          # the bow
    B.make('robe')
# ---------- the friends: they stand and watch, like the others in the clip; they only breathe and blink
WHERE=dict(minimummin9497=dict(at=(-38.6,-3),yaw=18,big=1.),octoxxxy=dict(at=(-38.9,26),yaw=22,big=1.12),starsee36=dict(at=(23.6,28),yaw=-14,big=1.12),lumpain=dict(at=(37.2,41),yaw=-22,big=1.14))
ARMS_=dict(minimummin9497=(((.16,.03,-1),(.10,.12,-1)),((.16,.03,-1),(.10,.12,-1))),octoxxxy=(((.20,-.04,-1),(.10,.14,-1)),((.20,-.04,-1),(.10,.14,-1))),starsee36=(((.30,.18,-.95),(-.62,.72,.06)),((.30,.10,-.95),(-.62,.76,-.10))),lumpain=(((.18,.02,-1),(.12,.10,-1)),((.18,.02,-1),(.12,.10,-1))))
BLINK=dict(minimummin9497=28,octoxxxy=9,starsee36=44)
def friends(FR,f):
    for i,(who,O) in enumerate(FR.items()):
        w=WHERE[who];b=math.sin(2*math.pi*(f/56*1.+i*.27));q=math.sin(2*math.pi*(f/56*1.+i*.27-.12));L,R_=ARMS_[who]                        # one breath in a round, so the rounds join
        P={n:np.array(v,float) for n,v in dict(hip=(.10*b,0,12+.05*b),sq=1+.006*b,torso=(1,.35*b,0),head=(3+.8*q,.5*q,0),la=L,ra=R_,stretch=1.,fl=(-2.05,0,0),fr=(2.05,0,0),kl=(-.3,1,0),kr=(.3,1,0),air=0.,root=(0,0)).items()};put(O,P,who,False,w['at'],w['yaw'],w['big'])
        if who!='lumpain':
            calm=DA.e(lid=.34 if who=='starsee36' else .12,brow=.05);k=max(0,1-abs(f-BLINK[who])/1.7);k=min(1,k*1.6);eyes(who,O,{**calm,'lid':calm['lid']+(1-calm['lid'])*k})
def scene(pics):
    """everything of shot B -> function that sets picture i"""
    doors=build_hall();HAT[:]=(7,.8);O=player('alice');C=tails()+curl();FR={n:player(n) for n in WHERE};camera('B');X=swing(C,'B',True,max(pics)+1,big=DA.BIG['B'])
    sun=light('SUN',(.10,-.86,-.50),3.6,(.80,.95,1),ang=.10);light('AREA',(0,60,0),190000,(.66,.86,1),size=150,loc=(-60,-10,260));light('AREA',(0,10,16),60000,(.72,.88,1),size=70,loc=(-60,-120,75));light('AREA',(0,285,60),60000,(.55,.80,1),size=120,loc=(0,150,300));bg.inputs[0].default_value=(.40,.62,1,1);bg.inputs[1].default_value=.55;S['sun']=sun
    def each(i):
        f=i/DA.FPS*DA.K;q=angle(f);doors[0].rotation_euler[2]=D(q);doors[1].rotation_euler[2]=D(-q);P=DA.pose('B',i);eyes('alice',O,DA.eyes('B',i));G=put(O,P,'alice',True,big=DA.BIG['B'])
        for c,x in zip(C,RR.joints(X,i)):c.x=x;c.show(G)
        friends(FR,f)
    return each
def quick():
    """light that is fast to calculate: soft shadows from the surroundings instead of light that jumps from wall to wall"""
    cy.max_bounces=2;cy.diffuse_bounces=1;cy.glossy_bounces=1;bg.inputs[1].default_value*=1.5;cy.use_light_tree=False;cy.light_sampling_threshold=.05;wd.cycles.sampling_method='NONE';cy.use_adaptive_sampling=False;cy.use_fast_gi=True;cy.fast_gi_method='REPLACE';cy.ao_bounces_render=1;wd.light_settings.ao_factor=1.;wd.light_settings.distance=60
if __name__=='__main__':
    n=[int(q) for q in sys.argv[2:8]];pics=list(range(n[0],n[1]+1,n[2]));r.film_transparent=False;f=scene(pics);quick();RR.go(sys.argv[1],pics,*n[3:],f,RR.fast('B'))
