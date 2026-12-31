"""Blender: the Minecraft players of this video.  Skins, blocky elbows and movable eyes come from ../trend/player.py; new here: knees, squash and stretch, two-bone legs that keep the feet on the floor,
the things Alice wears as Furina, and coat tails and a curl of hair that swing (small chains, calculated step by step)."""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));T_=os.path.realpath(HERE+'/../trend');sys.path[:0]=[HERE,T_]
_a,_f=sys.argv,__file__;sys.argv=['x','scene'];__file__=T_+'/player.py'
_s=open(__file__).read().split("def extras(who):")[0].replace("k not in('ra','la') or H_!=12","k in('head','body') or H_!=12");exec(compile(_s,__file__,'exec'));sys.argv,__file__=_a,_f          # the legs get rings around the knee, like the arms
import dance as DA
UF.LONG=-1
for n in('lumpain','octoxxxy','minimummin9497'):SK.CF[n]={**{k:v for k,v in SK.CF[n].items() if k not in('girl','hand','sock')},'file':f'skins/{n}.png'}
A_=SK.CF['ALICEGAMERPRO27']
def _eye(x,iris):q=dict(A_['eyes'][0]);q.update(mid=[x,2.1],iris=iris,out=-1 if x<0 else 1,w=2.0,h=2.3,ih=2.3,iw=1.35,white=[240,240,246],lash=[40,30,40]);return q
SK.CF['alice']=dict(file=HERE+'/skins/alice.png',slim=True,layer=.8,eyes=[_eye(-2.,[[40,70,140],[78,150,226],[150,214,250]]),_eye(2.,[[18,28,84],[34,58,176],[70,120,236]])],clear=A_['clear'])     # one light and one dark blue eye, like Furina
SK.CF['starsee36']=dict(file=HERE+'/skins/starsee36.png',slim=False,layer=1.,eyes=[dict(mid=[g*2.,3.4],w=1.9,h=1.9,out=g,white=[226,220,214],iris=[[22,16,16]],iw=1.0,ih=1.6,at=.1,lash=[20,14,14],brow=[26,17,14],bz=.55) for g in(-1,1)])
SLIM={}
# ---------- small blocks
GLOW={}
def shine(c,e):
    if (c,e) not in GLOW:
        m=paint(c).copy();b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value;b.inputs['Emission Strength'].default_value=e;GLOW[c,e]=m
    return GLOW[c,e]
class Box:
    """small blocks: at, size, colour, turn (degrades), glow"""
    def __init__(s):s.V=[];s.F=[];s.M=[]
    def box(s,at,size,c,turn=(0,0,0),e=0.,taper=1.):
        R=Euler([D(v) for v in turn],'XYZ').to_matrix();i=len(s.V)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):k=taper if z>0 else 1.;s.V.append(tuple(Vector(at)+R@Vector((x*size[0]/2*k,y*size[1]/2*k,z*size[2]/2))))
        for q,k in(((0,1,3,2),.90),((4,6,7,5),.90),((0,4,5,1),1.),((2,3,7,6),.94),((1,5,7,3),1.05),((0,2,6,4),.80)):s.F.append(tuple(i+v for v in q));s.M.append((tuple(int(min(255,v*k)) for v in c),e))
        return s
    def make(s,name):
        me=bpy.data.meshes.new(name);me.from_pydata(s.V,[],s.F);cs=[];ix=[]
        for c,e in s.M:
            m=shine(c,e) if e else paint(c)
            if m not in cs:cs.append(m)
            ix.append(cs.index(m))
        for m in cs:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(ix,np.int32));me.validate();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
NAVY,DEEP,BLUE,SKY,CYAN,SILV,DARK,GOLD=(34,56,140),(20,34,92),(58,98,216),(134,196,250),(110,232,255),(206,214,230),(40,42,66),(226,190,104)
HAT=[17,1.7]                                                                     # how crooked the hat of Alice sits
def wear(who):
    """-> things on the head, things on the body"""
    h,b=Box(),Box()
    if who=='alice':
        t=(4,HAT[0],0);R=Euler([D(v) for v in t],'XYZ').to_matrix();O_=Vector((HAT[1],.5,8.5));P=lambda x,y,z:tuple(O_+R@Vector((x,y,z)));B=lambda p,s,c,**k:h.box(P(*p),s,c,t,**k)      # the hat sits crooked
        B((0,0,0),(8.6,8.6,.55),NAVY);B((0,0,-.05),(9.0,9.0,.25),BLUE);B((0,0,1.9),(5.7,5.7,3.6),NAVY,taper=1.12);B((0,0,.8),(5.95,5.95,1.0),DEEP);B((0,0,1.38),(6.0,6.0,.22),SKY)
        for i in range(12):                                                      # the crown
            q=i/12*2*math.pi;r=3.35;x,y=max(-1,min(1,1.35*math.cos(q)))*r,max(-1,min(1,1.35*math.sin(q)))*r;z=3.9+(.75 if i%2 else .35);B((x,y,z),(.42,.42,1.5 if i%2 else .8),SILV)
            if i%2:B((x,y,z+.95),(.62,.62,.5),CYAN if i%4==1 else SILV,e=.8 if i%4==1 else 0)
        B((0,0,3.72),(6.7,6.7,.34),SILV)
        for g in(-1,1):B((3.3,-2.6+g*1.15,1.3),(.7,2.0,1.6),BLUE);B((3.45,-2.6+g*1.9,.1),(.4,.9,1.7),SKY)                                                               # the bow at the side
        B((3.6,-2.6,1.25),(.8,.8,.8),CYAN,e=1.2);B((2.9,-3.4,2.6),(.35,.35,2.2),SKY);B((3.5,-1.2,2.7),(.35,.35,1.8),BLUE)
        G_=(46,48,66)
        for g in(-1,1):                                                          # round glasses
            x=g*2.05
            for q,w in(((x,-4.80,3.62),(2.4,.24,.26)),((x,-4.80,.62),(2.2,.24,.26)),((x-1.42,-4.80,2.12),(.26,.24,2.4)),((x+1.42,-4.80,2.12),(.26,.24,2.4)),((x-1.22,-4.80,3.42),(.4,.24,.3)),((x+1.22,-4.80,3.42),(.4,.24,.3)),((x-1.2,-4.80,.82),(.4,.24,.3)),((x+1.2,-4.80,.82),(.4,.24,.3))):h.box(q,w,G_)
            h.box((g*4.1,-3.0,2.9),(.24,3.5,.26),G_)
        h.box((0,-4.80,2.5),(1.4,.24,.26),G_)
        for x,z,w,c in((-1.25,11.55,1.5,BLUE),(1.25,11.55,1.5,BLUE),(0,11.6,.9,SKY)):b.box((x,-2.5,z-.1),(w,.7,1.1),c)                                                    # the bow at the neck
        b.box((0,-2.9,11.4),(1.0,.5,1.0),CYAN,e=1.0);b.box((0,-2.62,9.9),(1.9,.5,1.5),DARK);b.box((0,-2.7,8.8),(1.2,.4,.9),DEEP)
        for g in(-1,1):b.box((g*2.2,-2.6,2.5),(2.4,.6,1.7),BLUE,(0,g*8,0));b.box((g*2.9,-2.55,.9),(1.0,.45,2.6),NAVY,(0,g*14,0))                                          # the bow and the glowing jewel at the belt
        b.box((0,-2.85,2.45),(2.1,.6,2.1),SILV);b.box((0,-3.1,2.45),(1.45,.4,1.45),(70,190,255),e=2.2)
        for g in(-1,1):b.box((g*2.0,2.5,2.6),(2.0,.6,1.5),BLUE,(0,-g*10,0))
        b.box((0,2.7,2.5),(1.1,.5,1.1),SILV)
    if who=='starsee36':
        q=(20,19,23);h.box((0,-5.6,6.1),(7.4,3.4,.5),(66,140,98),(7,0,0));h.box((0,-5.6,5.82),(7.3,3.3,.2),(40,92,64),(7,0,0));h.box((0,0,8.7),(1.0,1.0,.5),(125,187,147))
        for g in(-1,1):
            x=g*2.0
            for p,w in(((x,-4.7,4.75),(2.9,.3,.4)),((x,-4.7,2.0),(2.9,.3,.34)),((x-1.35,-4.7,3.4),(.4,.3,2.6)),((x+1.35,-4.7,3.4),(.4,.3,2.6))):h.box(p,w,q)
            h.box((g*4.15,-2.8,4.4),(.3,3.8,.4),q)
        h.box((0,-4.7,4.1),(1.3,.3,.4),q)
    return(h.make(who+' hat') if h.V else None),(b.make(who+' bow') if b.V else None)
# ---------- putting a player into a pose
def unit(v):v=np.asarray(v,float);return v/max(1e-9,np.linalg.norm(v))
def limb(o,at,U,F,el,to,k=1.,fat=1.):
    """a limb at `at`: upper half along U, lower half along F, it bends towards `to`"""
    U,F=unit(U),unit(F);th=math.acos(float(np.clip(U@F,-1,1)));B=unit(F-(F@U)*U+.04*(np.asarray(to)-(np.asarray(to)@U)*U));fw=el==-4.;Y=-B if fw else B;Zv=-U;Xv=np.cross(Y,Zv);global EL;EL=el;bend(o,th if fw else -th)
    return Matrix.Translation(tuple(at))@Matrix(np.stack([Xv,Y,Zv],1).tolist()).to_4x4()@Matrix.Diagonal((fat,fat,k,1))
def knee(h,f,pole,k0=1.):
    """hip, foot -> directions of thigh and shin (6 + 6 long, k0 times longer if the knee has to bend)"""
    d=f-h;L=np.linalg.norm(d);u=d/max(L,1e-6);k=max(k0,min(L,13.8)/11.97);L=min(L/k,11.97);p=pole-(pole@u)*u;p=unit(p);x=L/2;y=math.sqrt(max(0,36-x*x));K_=h+u*x+p*y;return unit(K_-h),unit(h+u*L-K_),k
def frame(P,away,at=(0,0),yaw=0.,big=1.):
    """all matrices of a pose.  away: seen from behind, so left and right in the picture change places on the body"""
    s=-1 if away else 1;sq=float(P['sq']);w=1/math.sqrt(max(.3,sq));rt=P['root'];M0=Matrix.Translation((at[0]+rt[0],at[1]+rt[1],float(P['air'])))@Matrix.Rotation(D(yaw+(180 if away else 0)),4,'Z')@Matrix.Diagonal((w,w,sq,1))@Matrix.Scale(big,4)
    hx,hy,hz=P['hip'];tf,ts,tw=P['torso'];hf,hs,ht=P['head'];Rx,Ry,Rz=[lambda a,k=k:Matrix.Rotation(D(a),4,k) for k in 'XYZ'];rot=lambda f,sd,t:Ry(sd)@Rx(f)@Rz(t)
    hip=np.array([s*hx,-hy,hz]);T=Matrix.Translation(tuple(hip))@rot(tf,s*ts,tw);Hd=T@Matrix.Translation((0,0,12))@Rz(ht)@Ry(s*hs)@Rx(hf-tf*.5);G={'body':M0@T,'head':M0@Hd,'_root':M0,'pelvis':M0@Matrix.Translation(tuple(hip))@rot(tf*.35,s*ts*.45,tw*.6)};pel=np.array((rot(tf*.2,s*ts*.35,tw*.5)).to_3x3())
    return M0,T,G,hip,pel,s
def put(O,P,who,away=False,at=(0,0),yaw=0.,big=1.):
    M0,T,G,hip,pel,s=frame(P,away,at,yaw,big);Tn=np.array(T);slim=SLIM[who]
    for n,g in(('la',1),('ra',-1)):                                            # la is always the arm on her left; seen from behind that is the left of the picture
        U,F=[np.array([v[0]*g,-v[1],v[2]]) for v in P[n]];sh=(Tn@np.array([g*(5.5 if slim else 6),0,10,1]))[:3];sh=sh+np.array([0,0,1.])*max(0,unit(U)[2])*1.3;k=float(P['st'+n[0]] if 'st'+n[0] in P else P['stretch']);G[n]=M0@limb(O[n],sh,U,F,-4.,(0,-1,0),k,1+max(0,k-1.2)*.8)                      # a hand that reaches for the camera grows a little
    for n,g,f,k,e_ in(('ll',1,'fl' if away else 'fr','kl' if away else 'kr','sl' if away else 'sr'),('rl',-1,'fr' if away else 'fl','kr' if away else 'kl','sr' if away else 'sl')):
        h=hip+pel@np.array([g*2.,0,0]);t=np.array([s*P[f][0],-P[f][1],max(0,P[f][2])]);p=np.array([s*P[k][0],-P[k][1],P[k][2]]);k0=float(P.get(e_,1.));U,F,k=knee(h,t,p,k0)
        for _ in(0,1):U,F,k=knee(h,t+np.array([0,0,1.7*math.hypot(F[0],F[1])*max(0,-F[2])]),p,k0)                       # the edge of a tilted shoe rests on the floor
        G[n]=M0@limb(O[n],h,U,F,-6.,(-p[0]*.2,1,0) if abs(p[0])<.7 else tuple(-p),k)
    for n,o in O.items():
        q=n if n in G else 'head' if n in('eyes','hat') else 'body' if n=='bow' else None
        if q and o:o.matrix_world=G[q]
    return G
def player(who):
    SLIM[who]=SK.skin(who)[1];O=build(who);O['hat'],O['bow']=wear(who);return {k:v for k,v in O.items() if v}
# ---------- coat tails and the curl: chains that hang on the body or the head
class Chain:
    """a strip of n blocks.  on: body or head; at: where it hangs; dir: how it would like to lie; stiff: how much it wants that; w, l, d: width, length, thickness of a block; cols; glow"""
    k=1.                                                                         # as large as the player who wears it
    def __init__(s,on,at,dr,n,w,l,d,col,stiff=60.,grav=70.,drag=3.2,wind=(0,0,0),e=0.,tip=1.,edge=None,curl=0.,fin=0,cloth=False):
        s.on,s.at,s.dr,s.n,s.w,s.l,s.d,s.stiff,s.grav,s.drag,s.wind,s.curl,s.tip=on,Vector(at),unit(dr),n,w,l,d,stiff,grav,drag,np.array(wind,float),curl,tip;s.O=[];s.cloth=cloth;s.u=s.uv=0.;s.z=None                      # cloth: a stiff plate of the skirt, it only swings out when she drops and back again
        for i in range(n):
            k=(1+(tip-1)*i/max(1,n-1) if not fin else (.5+.5*math.sin(math.pi*min(1,.12+i/n*1.25)))*(1-.55*(i/(n-1))**3));c=col[min(i,len(col)-1)];b=Box().box((0,0,-l/2),(w*k,d,l*1.12),c,e=e)
            if edge and not e:b.box((0,0,-l*.98),(w*k*1.04,d*1.25,l*.2),edge)
            s.O.append(b.make('tail'))
    def goal(s,G):
        """where the joints would lie without swinging"""
        M=np.array(G[s.on]);R=M[:3,:3];p=(M@np.array([*s.at,1]))[:3];Q=[p];d=s.dr.copy()
        if s.cloth:d=unit(d+np.array([d[0],d[1],0])*s.u)
        for i in range(s.n):
            Q.append(Q[-1]+R@d*s.l)
            if s.curl:c,n=math.cos(s.curl),math.sin(s.curl);d=np.array([d[0]*c-d[2]*n,d[1],d[0]*n+d[2]*c])
        return np.array(Q),unit(R[:,0])
    def start(s,G):s.x=s.goal(G)[0];s.v=np.zeros_like(s.x)
    def step(s,G,dt,body=None):
        if s.cloth:
            z=G[s.on].translation.z;v=0 if s.z is None else(z-s.z)/dt;s.z=z;s.uv+=((min(1.7,max(-.35,-v/28))-s.u)*560-s.uv*24)*dt;s.u+=s.uv*dt;s.x=s.goal(G)[0];return
        g,_=s.goal(G);x0=s.x.copy();k=(s.stiff*np.linspace(1.6,.45,s.n+1))[:,None];a=(g-s.x)*k-s.v*s.drag;a[:,2]-=s.grav;a+=s.wind;s.v+=a*dt;s.x=s.x+s.v*dt;s.x[0]=g[0]
        for _ in range(3):
            for i in range(s.n):
                d=s.x[i+1]-s.x[i];L=np.linalg.norm(d);f=(L-s.l*s.k)/max(L,1e-6)*d
                if i==0:s.x[1]-=f
                else:s.x[i]+=f/2;s.x[i+1]-=f/2
            s.x[0]=g[0]
        if body is not None:                                                     # not through the legs: stay behind the plane of the back
            n,p,m=body;q=(s.x-p)@n;s.x+=np.maximum(0,m-q)[:,None]*n*np.r_[0,np.ones(s.n)][:,None]
        if s.on=='pelvis':                                                       # cloth lifts, but it never points up
            for i in range(s.n):
                d=s.x[i+1]-s.x[i];h=np.hypot(d[0],d[1]);lim=-.06*s.l*s.k
                if d[2]>lim:q=math.sqrt(max(0,(s.l*s.k)**2-lim**2))/max(h,1e-6);dx=np.array([d[0]*q,d[1]*q,lim])-d;s.x[i+1:]+=dx
        s.x[:,2]=np.maximum(s.x[:,2],.4);s.v=(s.x-x0)/dt
    def show(s,G):
        side=unit(np.array(G[s.on])[:3,0])
        for i,o in enumerate(s.O):
            d=unit(s.x[i+1]-s.x[i]);Z=-d;X=unit(side-(side@Z)*Z);Y=np.cross(Z,X);M=Matrix((np.stack([X,Y,Z],1)*s.k).tolist()).to_4x4();M.translation=Vector(tuple(s.x[i]));o.matrix_world=M
def tails():
    """the coat of Furina from behind: a short skirt of plates, a long tail and glowing fins that always stream to the right of the picture, like in the clip; and a curl of hair on top"""
    L=[];N3=[NAVY,NAVY,DEEP];FIN=[(48,86,206),(60,118,232),(74,156,246),(86,190,252),(98,216,255),(110,232,255),(134,242,255),(170,248,255)]
    for x,w,dx in((3.0,2.7,.30),(1.0,2.5,.10),(-1.0,2.5,-.12),(-3.0,2.7,-.34)):L.append(Chain('pelvis',(x,2.3,.5),(dx,.40,-.86),2,w,2.2,.45,N3,edge=BLUE,tip=1.2,cloth=True))
    for g in(-1,1):L.append(Chain('pelvis',(g*4.2,0,.5),(g*.50,.05,-.86),2,.45,2.1,4.3,N3,edge=BLUE,tip=1.1,cloth=True))
    for y,d,n,w in((2.7,(-.78,.22,-.58),6,4.6),(2.3,(-.55,.20,-.80),5,4.0)):L.append(Chain('pelvis',(-2.2,y,-.2),d,n,w,2.5,.4,[NAVY,NAVY,(40,70,180),BLUE,(74,120,232),SKY],stiff=170,grav=45,drag=11,wind=(120,-4,14),edge=SKY,tip=.6))
    for x,y,d,n in((-1.7,3.1,(-.98,.24,.02),8),(-1.0,3.4,(-.90,.26,-.36),9),(.0,3.2,(-.55,.26,-.80),7)):L.append(Chain('pelvis',(x,y,1.7),d,n,2.7,1.5,.32,FIN,stiff=210,grav=30,drag=12,wind=(150 if n>7 else 90,-4,26 if n<9 else 6),e=.9,fin=1))
    return L
HAIR=(92,64,60)
def curl():return [Chain('head',(-1.6,-2.6,8.2),(-.45,-.15,.9),6,.55,.95,.5,[HAIR],stiff=420,grav=20,drag=9,curl=.46)]
def swing(C,shot,away,upto,at=(0,0),every=2,big=1.):
    """lets the chains run along with the dance and keeps their places for every picture -> [picture][chain] joints"""
    R=DA.run(shot);n=int(round(-R['t0']*DA.FPS*DA.SUB));dt=R['dt']*every;out=[];f=lambda x:{k:v[x] for k,v in R.items() if k not in('t0','dt')}
    first=frame(f(0),away,at,0.,big)[2]
    for c in C:c.k=big;c.start(first)
    for _ in range(300):
        for c in C:c.step(first,dt,back(first) if c.on=='pelvis' and away else None)
    for x in range(0,min(len(R['sq']),n+(upto+1)*DA.SUB+1),every):
        G=frame(f(x),away,at,0.,big)[2];b=back(G)
        for c in C:c.step(G,dt,b if c.on=='pelvis' and away else None)
        if x>=n and (x-n)%DA.SUB==0:out.append([c.x.copy() for c in C])
    return out
def back(G):M=np.array(G['pelvis']);n=unit(M[:3,1]);n=unit(np.array([n[0],n[1],n[2]*.4]));return n,(M@np.array([0,0,0,1]))[:3],2.3
# ---------- camera and renderer
wd=bpy.data.worlds.new('W');sc.world=wd;wd.use_nodes=True;bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
def light(kind,to,e,c,size=20,loc=None,ang=.2):
    d=bpy.data.lights.new(kind,kind);d.energy=e;d.color=c;L=bpy.data.objects.new(kind,d);sc.collection.objects.link(L);loc=loc or(0,0,0);L.location=loc;L.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':d.size=size
    else:d.angle=ang
    return L
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_width=36;cam.clip_start=.5;cam.clip_end=3000
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoising_quality='FAST';cy.denoising_prefilter='FAST';cy.max_bounces=2;cy.diffuse_bounces=2;cy.glossy_bounces=1;cy.caustics_reflective=cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;r.film_transparent=True;r.use_persistent_data=True;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=5
if os.environ.get('TH'):r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
CAMS={'A':dict(loc=(.4,-22.6,16.4),f=575,pitch=13.5),'B':dict(loc=(0,-81.5,13.7),f=913,pitch=0,shift=84)}                                                            # f and shift in pixels of the clip (1024 wide)
def camera(shot):c=CAMS[shot];co.location=c['loc'];co.rotation_euler=(D(90+c['pitch']),0,0);cam.lens=c['f']/1024*36;cam.shift_y=c.get('shift',0)/1024
def lights(shot,o=0.):
    """o: how far the doors are open (0..1)"""
    if shot=='A':light('SUN',(.35,.85,-.62),1.65,(.93,.96,1),ang=.9);light('SUN',(-.9,-.35,-.25),2.2,(.45,.75,1),ang=.5);light('SUN',(.9,-.45,-.2),1.8,(.42,.70,1),ang=.5);bg.inputs[0].default_value=(.50,.66,1,1);bg.inputs[1].default_value=.52
    else:light('SUN',(.30,.80,-.70),1.5,(.86,.93,1),ang=.8);S['door']=light('SUN',(-.05,-.9,-.42),.6,(.70,.92,1),ang=.7);light('SUN',(-.85,.1,-.35),.6,(.45,.70,1),ang=.8);bg.inputs[0].default_value=(.42,.60,1,1);bg.inputs[1].default_value=.55
S={}
