"""python draw.py WHAT OUTDIR first last step W H samples       WHAT: alice (close shot, see-through background), back (what is behind her there), hall (the whole second shot)"""
from place import *
WHAT=sys.argv[1] if __name__=='__main__' else ''
SUN,WARM=(1,.95,.86),(1,.66,.34)
# ---------- how she leaves: the poses are those of the dance, but between two deep drops of the clip (pictures 0, 14, 28, 41, 53) she really hops: she pushes off, flies on in an arc and lands in the next drop.  All the way is made in the air, so no foot slides
LOW=[0.,14.,28.,41.,53.,66.];OFF=[1.5,15.3,29.3,42.2,54.1];LAND=[12.7,26.7,39.5,51.7,64.7]     # lowest moment, push-off, landing
STOP=[(11.,-4.),(10.4,11.),(9.6,31.),(8.6,60.),(7.,90.),(5.,122.)];HIGH=[4.,6.4,9.,8.6,8.6]    # where she stands in each drop (sideways, away from us) and how high she flies: every hop is longer than the one before
def way(f):
    """-> place, height above the floor, part of the flight (0..1, or -1 on the floor)"""
    for k in range(5):
        if OFF[k]<f<LAND[k]:
            u=(f-OFF[k])/(LAND[k]-OFF[k]);q=u+.045*math.sin(2*math.pi*u);return np.array(STOP[k])*(1-q)+np.array(STOP[k+1])*q,HIGH[k]*(1-abs(2*u-1)**1.9),u           # quick at the start, she hangs at the top, then falls
    return np.array(STOP[min(range(6),key=lambda k:abs(LOW[k]-f))]),0.,-1.
_pose=DA.pose
def pose(shot,i,late=0.):
    P=_pose(shot,i,late)
    if shot=='B':
        f=i/DA.FPS*DA.K;P['root'],up,u=way(f);k=min(range(6),key=lambda k:abs(LOW[k]-f));w=max(0,1-abs(f-LOW[k])/1.9);w=w*w*(3-2*w)                                         # w: how deep she is in the drop
        s_=float(P['sq']);P['sq']=(1-w)*(s_+(.055*math.exp(-((u-.10)/.11)**2)+.05*math.exp(-((u-.95)/.10)**2) if u>=0 else 0))+w*min(s_,.77);P['hip']=P['hip'].copy();P['hip'][2]=(1-w)*min(P['hip'][2],14.2)+w*min(P['hip'][2],9.4)   # pressed together on the floor, stretched when she shoots up and before she lands
        h=P['hip'][2];lo=min(max(q[2],h-13.75+.5*max(0,abs(q[0])-3)) for q in(P['fl'],P['fr']));P['air']=up-DA.BIG['B']*float(P['sq'])*max(0,lo)*float(np.interp(f,(28.5,30.5,38.,39.5),(1,0,0,1)))
    return P
DA.pose=pose
def lamp(p,e,root=None,r_=4):d=bpy.data.lights.new('lamp','POINT');d.energy=e;d.color=WARM;d.shadow_soft_size=r_;o=bpy.data.objects.new('lamp',d);sc.collection.objects.link(o);o.location=p;o.parent=root;return o
def alice(out,pics,W,H,sp):
    O=player('ali');camera('A');wd.cycles.sampling_method='NONE'
    light('SUN',(.30,.86,-.58),2.5,(1,.97,.92),ang=.7);light('SUN',(-.9,-.35,-.22),2.0,(1,.70,.40),ang=.5);light('SUN',(.9,-.45,-.2),2.0,(1,.72,.44),ang=.5);bg.inputs[0].default_value=(.95,.90,.86,1);bg.inputs[1].default_value=.42
    def each(i):put(O,DA.pose('A',i),'ali',False,big=DA.BIG['A'])
    RR.go(out,pics,W,H,sp,each,RR.fast('A'))
SINK=np.polyfit(np.arange(0,48,4.),[-16,0,15,30,44,57,70,82,94,106,117,127],3);HALF=np.polyfit(np.arange(0,48,4.),[470,462,455,446,437,429,422,415,410,406,403,400],3)         # measured in the clip, see ../furina/film.py
def back(out,pics,W,H,sp):
    root,L=bar();camera('A');d=OY-9*BS+22.6
    for p in L:lamp(p,20000,root)
    light('AREA',(0,92,36),420000,(1,.95,.86),size=80,loc=(30,-130,120));bg.inputs[0].default_value=(1,.92,.84,1);bg.inputs[1].default_value=.42;quick()
    def each(i):
        f=i/DA.FPS*DA.K;s=np.polyval(HALF,0)/np.polyval(HALF,f);root.location=(0,d*(s-1),-(np.polyval(SINK,f)-np.polyval(SINK,0))/575*d*s)
    RR.go(out,pics,W,H,sp,each)
# where they stand, which way the body looks (towards her), size; upper arm and forearm of both arms (outwards, forwards, up); how strongly the head follows her
WHO=dict(minimummin9497=dict(at=(-45,20),yaw=42,big=1.06,arms=(((.12,.02,-1),(.05,.10,-1)),((.12,.06,-1),(.02,.22,-1))),head=.8,ph=.0),octoxxxy=dict(at=(-47,60),yaw=30,big=1.06,arms=(((.24,-.02,-1),(.10,.10,-1)),((.24,-.02,-1),(.10,.10,-1))),head=.9,ph=.35),
    starsee36=dict(at=(45,64),yaw=-34,big=1.10,arms=(((.13,-.03,-1),(.08,.10,-1)),((.13,.05,-1),(.06,.20,-1))),head=.9,ph=.6),lumpain=dict(at=(50,24),yaw=-46,big=1.06,arms=(((.14,.02,-1),(.06,.12,-1)),((.14,.02,-1),(.06,.12,-1))),head=.8,ph=.82))
def friends(FR,f):
    """they watch her leave: turned towards her, the head follows her a moment later, the weight goes slowly from one leg to the other; everything fits into one round"""
    at=lambda g:way(min(56,max(0,g)))[0]
    for who,O in FR.items():
        w=WHO[who];a=2*math.pi*(f/56+w['ph']);b,c=math.sin(a),math.sin(a-.6);x,y=np.mean([at(f-q) for q in(1,2.5,4,5.5,7)],0);t=math.degrees(math.atan2(x-w['at'][0],w['at'][1]-y))-w['yaw'];t=max(-80,min(80,t))*w['head'];br=math.sin(2*a+1)
        P={n:np.array(v,float) for n,v in dict(hip=(.28*b,0,12-.03*abs(b)+.03*br),sq=1+.004*br,torso=(1.,-1.1*b,t*.22),head=(2+.7*br,1.6*c,t*.78),la=w['arms'][0],ra=w['arms'][1],stretch=1.,fl=(-2.1,0,0),fr=(2.1,-.4,0),kl=(-.3,1,0),kr=(.3,1,0),air=0.,root=(0,0)).items()};put(O,P,who,False,w['at'],w['yaw'],w['big'])
def quick():
    """soft shadows from the surroundings instead of light that jumps from wall to wall"""
    cy.max_bounces=2;cy.transparent_max_bounces=24;cy.diffuse_bounces=1;cy.glossy_bounces=1;cy.use_light_tree=False;cy.light_sampling_threshold=.05;wd.cycles.sampling_method='NONE';cy.use_adaptive_sampling=False;cy.use_fast_gi=True;cy.fast_gi_method='REPLACE';cy.ao_bounces_render=1;wd.light_settings.ao_factor=1.;wd.light_settings.distance=60
def hall(out,pics,W,H,sp):
    r.film_transparent=False;L=room();clouds,OUT=meadow();D_=[leaf(-1),leaf(1)];O=player('ali');FR={n:player(n) for n in WHO};camera('B')
    for p in L:lamp(p,26000)
    a,b=[bpy.data.collections.new(n) for n in('outside','inside')]                 # two suns: a low one that falls in through the gate, and one that lights the village from our side
    for o in sc.objects:
        if o.type=='MESH' and o.name not in('sky','clouds'):(a if o in OUT else b).objects.link(o)
    s=light('SUN',(-.10,-.88,-.40),4.6,(1,.90,.73),ang=.03);s.light_linking.receiver_collection=b;s.light_linking.blocker_collection=b;s=light('SUN',(.50,.62,-.62),4.6,(1,.95,.86),ang=.04);s.light_linking.receiver_collection=a;s.light_linking.blocker_collection=a
    light('AREA',(0,60,16),420000,(1,.96,.90),size=130,loc=(-40,-150,130));light('AREA',(0,OY,60),300000,(1,.95,.88),size=120,loc=(0,OY-150,190));bg.inputs[0].default_value=(.96,.95,.97,1);bg.inputs[1].default_value=.60;quick()
    def each(i):
        f=i/DA.FPS*DA.K;q=angle(f);D_[0].rotation_euler[2]=D(q);D_[1].rotation_euler[2]=D(-q);clouds.location=(f*.7,0,0);put(O,DA.pose('B',i),'ali',True,big=DA.BIG['B']);friends(FR,f)
    RR.go(out,pics,W,H,sp,each,RR.fast('B'))
if WHAT:n=[int(q) for q in sys.argv[3:9]];dict(alice=alice,back=back,hall=hall)[WHAT](sys.argv[2],list(range(n[0],n[1]+1,n[2])),*n[3:])
