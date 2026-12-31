"""python draw.py WHAT OUTDIR first last step W H samples       WHAT: alice (close shot, see-through background), back (what is behind her there), hall (the whole second shot)"""
from place import *
WHAT=sys.argv[1] if __name__=='__main__' else ''
SUN,WARM=(1,.95,.86),(1,.66,.34)
def lamp(p,e,root=None,r_=4):d=bpy.data.lights.new('lamp','POINT');d.energy=e;d.color=WARM;d.shadow_soft_size=r_;o=bpy.data.objects.new('lamp',d);sc.collection.objects.link(o);o.location=p;o.parent=root;return o
def alice(out,pics,W,H,sp):
    O=player('ali');camera('A');wd.cycles.sampling_method='NONE'
    light('SUN',(.30,.86,-.58),2.5,(1,.97,.92),ang=.7);light('SUN',(-.9,-.35,-.22),2.0,(1,.70,.40),ang=.5);light('SUN',(.9,-.45,-.2),2.0,(1,.72,.44),ang=.5);bg.inputs[0].default_value=(.95,.90,.86,1);bg.inputs[1].default_value=.42
    def each(i):put(O,DA.pose('A',i),'ali',False,big=DA.BIG['A'])
    RR.go(out,pics,W,H,sp,each,RR.fast('A'))
SINK=np.polyfit(np.arange(0,48,4.),[-16,0,15,30,44,57,70,82,94,106,117,127],3);HALF=np.polyfit(np.arange(0,48,4.),[470,462,455,446,437,429,422,415,410,406,403,400],3)         # measured in the clip, see ../furina/film.py
def back(out,pics,W,H,sp):
    root,L=bar();camera('A');d=OY-BS+22.6
    for p in L:lamp(p,40000,root)
    light('AREA',(0,80,40),230000,(1,.96,.90),size=90,loc=(20,-120,70));bg.inputs[0].default_value=(1,.90,.80,1);bg.inputs[1].default_value=.30;quick()
    def each(i):
        f=i/DA.FPS*DA.K;s=np.polyval(HALF,0)/np.polyval(HALF,f);root.location=(0,d*(s-1),-(np.polyval(SINK,f)-np.polyval(SINK,0))/575*d*s)
    RR.go(out,pics,W,H,sp,each)
WHERE=dict(minimummin9497=dict(at=(-37.2,-1),yaw=18,big=1.),octoxxxy=dict(at=(-35.6,27),yaw=22,big=1.12),starsee36=dict(at=(26,34),yaw=-14,big=1.10),lumpain=dict(at=(42.5,12),yaw=-20,big=1.04))
_=((.16,.03,-1),(.10,.12,-1));ARMS_=dict(minimummin9497=(_,_),octoxxxy=(_,_),starsee36=(((.30,.18,-.95),(-.62,.72,.06)),((.30,.10,-.95),(-.62,.76,-.10))),lumpain=(_,_))
def friends(FR,f):
    """they stand and watch and breathe, one breath in a round, so the rounds join"""
    for i,(who,O) in enumerate(FR.items()):
        w=WHERE[who];b=math.sin(2*math.pi*(f/56*1.+i*.27));q=math.sin(2*math.pi*(f/56*1.+i*.27-.12));L,R_=ARMS_[who]
        P={n:np.array(v,float) for n,v in dict(hip=(.10*b,0,12+.05*b),sq=1+.006*b,torso=(1,.35*b,0),head=(3+.8*q,.5*q,0),la=L,ra=R_,stretch=1.,fl=(-2.05,0,0),fr=(2.05,0,0),kl=(-.3,1,0),kr=(.3,1,0),air=0.,root=(0,0)).items()};put(O,P,who,False,w['at'],w['yaw'],w['big'])
def quick():
    """soft shadows from the surroundings instead of light that jumps from wall to wall"""
    cy.max_bounces=12;cy.transparent_max_bounces=12;cy.diffuse_bounces=1;cy.glossy_bounces=1;cy.use_light_tree=False;cy.light_sampling_threshold=.05;wd.cycles.sampling_method='NONE';cy.use_adaptive_sampling=False;cy.use_fast_gi=True;cy.fast_gi_method='REPLACE';cy.ao_bounces_render=1;wd.light_settings.ao_factor=1.;wd.light_settings.distance=60
def hall(out,pics,W,H,sp):
    r.film_transparent=False;L=room();clouds,OUT=meadow();D_=[leaf(-1),leaf(1)];O=player('ali');FR={n:player(n) for n in WHERE};camera('B')
    for p in L:lamp(p,36000)
    a,b=[bpy.data.collections.new(n) for n in('outside','inside')]                 # two suns: a low one that falls in through the door, and one that lights the meadow from our side
    for o in sc.objects:
        if o.type=='MESH' and o.name not in('sky','clouds'):(a if o in OUT else b).objects.link(o)
    s=light('SUN',(-.16,-.86,-.40),8.5,(1,.86,.62),ang=.04);s.light_linking.receiver_collection=b;s.light_linking.blocker_collection=b;s=light('SUN',(.55,.62,-.62),4.4,(1,.93,.80),ang=.04);s.light_linking.receiver_collection=a;s.light_linking.blocker_collection=a
    light('AREA',(0,40,20),125000,(1,.95,.88),size=80,loc=(-50,-120,70));light('AREA',(0,40,0),60000,(.86,.93,1),size=36,loc=(OX,96,44));bg.inputs[0].default_value=(.93,.95,1,1);bg.inputs[1].default_value=.55;quick()
    def each(i):
        f=i/DA.FPS*DA.K;q=angle(f);D_[0].rotation_euler[2]=D(q);D_[1].rotation_euler[2]=D(-q);clouds.location=(f*.7,0,0);put(O,DA.pose('B',i),'ali',True,big=DA.BIG['B']);friends(FR,f)
    RR.go(out,pics,W,H,sp,each,RR.fast('B'))
if WHAT:n=[int(q) for q in sys.argv[3:9]];dict(alice=alice,back=back,hall=hall)[WHAT](sys.argv[2],list(range(n[0],n[1]+1,n[2])),*n[3:])
