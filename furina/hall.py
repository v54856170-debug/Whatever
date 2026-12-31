"""The hall of the second shot: walls, pillars, floor, the gate that opens, sea and sky behind it, plants, the table with a cake, the curtain; and the friends who watch and move with the music.
python hall.py OUTDIR 0|1 first last step W H samples       everything of shot B in one picture (Alice too), two ways for the friends to dance
python hall.py OUTDIR NAME first last step W H samples      one friend for the close shot"""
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
    # the table in front with a cake
    block(-3.4,14.2,-47,-33.3,3.9,5.7,QZ);block(-1.5,12.5,-46,-35,0,3.9,pic('quartz'));c=Box();x,yy,z=9.6,-37.4,5.7
    c.box((x,yy,z+.1),(3.5,3.5,.2),(230,238,250));c.box((x,yy,z+.75),(2.8,2.8,1.1),(176,112,66));c.box((x,yy,z+1.45),(2.9,2.9,.45),(250,250,252))
    for i,(dx,dy) in enumerate(((-.9,-.9),(.1,-1.),(1.0,-.8),(-.4,.1),(.7,.3),(-1.,.8),(.3,1.))):c.box((x+dx,yy+dy,z+1.75),(.46,.46,.34),(206,42,54))
    for i in range(4):c.box((x-1.05+i*.7,yy-1.46,z+1.15-(i%2)*.12),(.42,.12,.45),(250,250,252))
    c.make('cake')
    # the curtain in front, in folds
    n=26;x0,x1,yy=20.2,31.4,-30.
    m=pic('cloth',rough=.9)
    for i in range(n):
        a,b_=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;f=lambda k:yy+.55*math.sin(k*1.15);quad(((a,f(i),-3),(b_,f(i+1),-3),(b_,f(i+1),41),(a,f(i),41)),m,((i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)))
    return[leaf(-1),leaf(1)]
# ---------- the friends
BEAT=12.84
def pose_of(kind,b,seed):
    """a pose that goes with the beat; b counts beats (a whole number = on the beat, there the body is lowest)"""
    c=.5+.5*math.cos(2*math.pi*b);c=c**1.5;s=math.cos(math.pi*b);late=lambda d:(.5+.5*math.cos(2*math.pi*(b-d)))**1.5;sl=math.cos(math.pi*(b-.16));P=dict(hip=(.9*s,0,12.5-.8*c),sq=1.03-.06*c,torso=(3+4*c,4.5*sl,5*s),head=(2+6*late(.12),6*math.cos(math.pi*(b-.28)),-3*s),la=((.20,.02,-1),(.14,.16,-1)),ra=((.20,.02,-1),(.14,.16,-1)),stretch=1.,fl=(-2.2,0,0),fr=(2.2,0,0),kl=(-.5,1,0),kr=(.5,1,0),air=0.,root=(0,0))
    k=.5-.5*math.cos(2*math.pi*(b-.06))                                        # 0 on the beat, 1 between
    if kind=='sway':P['la']=((.26+.05*sl,-.10,-.97),(.10,-.02+.10*sl,-1));P['ra']=((.26-.05*sl,-.10,-.97),(.10,-.02-.10*sl,-1));P['torso']=(2+3*c,5.5*sl,7*s);P['head']=(1+5*late(.12),7*math.cos(math.pi*(b-.3)),-4*s)
    if kind=='clap':
        for n in('la','ra'):P[n]=((.18+.22*k,.62,-.72),(-.52+.44*k,.78,.36+.06*k))
    if kind=='arms':                                                         # both arms up, they swing like a wave
        for n,g in(('la',1),('ra',-1)):q=.24*math.cos(math.pi*(b-.10))*g;P[n]=((.55+q,.10,.80),(.12+1.1*q,.06,1))
    if kind=='hips':P['la']=P['ra']=((.80,-.22,-.55),(-.62,.30,-.72));P['head']=(3+10*late(.08),4*sl,-6*s)
    if kind=='wave':q=.42*math.sin(2*math.pi*(b-.1));P['ra']=((.62,.16,.72),(.02+q*.8,.12,1));P['la']=((.24,-.05,-.97),(.16,.10,-1))
    if kind=='pump':
        P['la']=((.45,.30+.12*k,.55+.45*k),(.05,.18,1));P['ra']=((.55,.0,-.75),(.10,.60,.2));P['air']=1.6*math.sin(math.pi*min(1,max(0,((b+.0)%1-.18)/.64)));P['fl']=(-2.2,0,0);P['fr']=(2.2,0,0)
    return{n:np.array(v,float) for n,v in P.items()}
WHERE=dict(minimummin9497=dict(at=(-33.4,-3),yaw=10),octoxxxy=dict(at=(-28.8,39),yaw=22),starsee36=dict(at=(29.4,42),yaw=-20),lumpain=dict(at=(44.6,60),yaw=-28))
DOES=[dict(minimummin9497='sway',octoxxxy='clap',lumpain='arms',starsee36='hips'),dict(minimummin9497='wave',octoxxxy='pump',lumpain='clap',starsee36='clap')]
CALM=DA.e(lid=.10,brow=.25);GLAD=DA.e(lid=1.,arc=1.,brow=.7,slant=-.2);WOW=DA.e(lid=0.,brow=.9,wide=.4,size=1.08)
def face_of(who,f,v):
    a,b=dict(minimummin9497=(23,44),octoxxxy=(30,56),starsee36=(12,34))[who];a+=5*v;calm=DA.e(lid=.36,brow=-.1) if who=='starsee36' else CALM;x=DA.mix(calm,WOW if who!='starsee36' else DA.e(lid=.15,brow=.4),(f-3)/3);x=DA.mix(x,GLAD,(f-a)/2);return DA.mix(x,calm,(f-b)/2)
def friends(FR,f,v,fu=None):
    for i,(who,O) in enumerate(FR.items()):
        w=WHERE[who];b=(f-1.5)/BEAT-.03*i+(1 if i%2 else 0)*(1);P=pose_of(DOES[v][who],b,i);put(O,P,who,False,w['at'],w['yaw'])
        if who!='lumpain':eyes(who,O,face_of(who,f,v))
def scene(v,pics):
    """everything of shot B -> function that sets picture i"""
    doors=build_hall();O=player('alice');C=tails()+curl();FR={n:player(n) for n in WHERE};camera('B');X=swing(C,'B',True,max(pics)+1)
    sun=light('SUN',(.10,-.86,-.50),3.6,(.80,.95,1),ang=.10);light('AREA',(0,60,0),190000,(.66,.86,1),size=150,loc=(-60,-10,260));light('AREA',(0,10,16),60000,(.72,.88,1),size=70,loc=(-60,-120,75));light('AREA',(0,285,60),60000,(.55,.80,1),size=120,loc=(0,150,300));bg.inputs[0].default_value=(.40,.62,1,1);bg.inputs[1].default_value=.55;S['sun']=sun
    def each(i):
        f=i/DA.FPS*DA.K;q=angle(f);doors[0].rotation_euler[2]=D(q);doors[1].rotation_euler[2]=D(-q);P=DA.pose('B',i);eyes('alice',O,DA.eyes('B',i));G=put(O,P,'alice',True)
        for c,x in zip(C,RR.joints(X,i)):c.x=x;c.show(G)
        friends(FR,f,v)
    return each
def quick():
    """light that is fast to calculate: soft shadows from the surroundings instead of light that jumps from wall to wall"""
    cy.max_bounces=2;cy.diffuse_bounces=1;cy.glossy_bounces=1;bg.inputs[1].default_value*=1.5;cy.use_light_tree=False;cy.light_sampling_threshold=.05;wd.cycles.sampling_method='NONE';cy.use_adaptive_sampling=False;cy.use_fast_gi=True;cy.fast_gi_method='REPLACE';cy.ao_bounces_render=1;wd.light_settings.ao_factor=1.;wd.light_settings.distance=60
# behind Alice in the close shot: who, where, which way, what they do
BEHIND=dict(minimummin9497=((-15.5,24),12,'sway'),octoxxxy=((16.5,25),-12,'clap'),lumpain=((-31,36),22,'arms'),starsee36=((32,37),-22,'pump'))
def close(who,pics):
    """one friend in the close shot, on a see-through background"""
    x0,x1=dict(minimummin9497=(.10,.52),lumpain=(.03,.44),octoxxxy=(.48,.90),starsee36=(.56,1.))[who];r.use_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,0,.95
    at,yaw,kind=BEHIND[who];O=player(who);camera('A');RR.lights('A');wd.cycles.sampling_method='NONE'
    def each(i):
        f=i/DA.FPS*DA.K;b=(f-.6)/12.03+list(BEHIND).index(who);put(O,pose_of(kind,b,0),who,False,at,yaw)
        if who!='lumpain':x=DA.e(lid=.36 if who=='starsee36' else .1,brow=.2);x=DA.mix(x,GLAD,(f-26.5)/2);eyes(who,O,x)
    return each
if __name__=='__main__':
    k=sys.argv[2];n=[int(q) for q in sys.argv[3:9]];pics=list(range(n[0],n[1]+1,n[2]))
    if k in'01':r.film_transparent=False;f=scene(int(k),pics);quick()
    else:f=close(k,pics)
    RR.go(sys.argv[1],pics,*n[3:],f,RR.fast('B') if k in'01' else None)
