"""python draw.py WHAT OUTDIR first last step W H samples      WHAT: alice (close shot, see-through background; pictures of the dance), back (the village behind her there), street (both street shots, and what happens behind Alice in the last close shot), plate (the village without people: 0 the street, 1 behind the last close shot); pictures of the film.
The village stands still, so street only draws the part of the picture in which somebody or a shadow moves (the corners of that part are written next to the picture, NNNN.box); cut.py puts it into the plate"""
from village import *
import story as ST
WHAT=sys.argv[1] if __name__=='__main__' else '';SUNDIR=(-.62,.42,-.70)
def view(loc,to=None,f=913,pitch=0.,yaw=0.,shift=0.):
    """yaw: 0 looks along +y, 90 along -x"""
    if to is not None:d=np.subtract(to,loc);yaw=math.degrees(math.atan2(-d[0],d[1]));pitch=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
    co.location=loc;co.rotation_euler=(D(90+pitch),0,D(yaw));cam.lens=f/1024*36;cam.shift_y=shift/1024
def quick():
    cy.max_bounces=2;cy.transparent_max_bounces=24;cy.diffuse_bounces=1;cy.glossy_bounces=1;cy.use_light_tree=False;cy.light_sampling_threshold=.05;wd.cycles.sampling_method='NONE';cy.use_adaptive_sampling=False;cy.use_fast_gi=True;cy.fast_gi_method='REPLACE';cy.ao_bounces_render=1;wd.light_settings.ao_factor=1.;wd.light_settings.distance=70
def day():light('SUN',SUNDIR,3.5,(1,.94,.84),ang=.018);bg.inputs[0].default_value=(.66,.80,1,1);bg.inputs[1].default_value=.92
def alice(out,pics,W,H,sp):
    """the same daylight as in the village, a little softer"""
    O=player('ali');camera('A');wd.cycles.sampling_method='NONE';light('SUN',SUNDIR,2.4,(1,.94,.84),ang=.10);light('SUN',(.8,.5,-.2),.8,(.80,.90,1),ang=.8);light('SUN',(.75,-.55,-.35),1.3,(1,.90,.72),ang=.3);bg.inputs[0].default_value=(.74,.84,1,1);bg.inputs[1].default_value=.72
    RR.go(out,pics,W,H,sp,lambda i:put(O,ST.close(i),'ali',False,big=DA.BIG['A']),fast_a())
class Cast:
    def __init__(s):s.P={n:player(n) for n in('ali','octoxxxy','minimummin9497','lumpain','starsee36')};s.chest=chest();s.sword=sword();s.g=iron_golem();s.v=[villager('farmer'),villager('librarian'),villager('shepherd')]
    def moving(s):
        L=[o for P in s.P.values() for o in P.values() if o and not o.hide_render]+[s.sword]*(not s.sword.hide_render)
        for a in[s.chest,s.g.root]+[m.root for m in s.v]:L+=[o for o in[a]+list(a.children_recursive) if o.type=='MESH']
        return L
    def show(s,shot,f,T):
        P=s.P
        if shot!='A':put(P['ali'],ST.alice(f,T),'ali',True,big=DA.BIG['B'])
        for o in P['ali'].values():
            if o:o.hide_render=shot=='A'
        Q,X,yaw,(a,z)=ST.octo(T);put(P['octoxxxy'],Q,'octoxxxy',False,tuple(X),yaw,1.06);M0,Tm,G,hip,pel,_=frame(Q,False,tuple(X),yaw,1.06);U,Fo=[unit(np.array([v[0],-v[1],v[2]])) for v in Q['la']];sh=(np.array(Tm)@np.array([6,0,10,1]))[:3];sh=sh+np.array([0,0,1.])*max(0,U[2])*1.3
        h=sh+U*6+Fo*5.2;a=D(a);d=unit(np.array([0,-math.sin(a),-math.cos(a)])+np.array([Fo[0]*.5,0,0]));x=unit(np.array([1,0,0])-d*d[0])
        if shot=='A':c=np.array(M0.inverted().to_3x3()@Vector((-.25,-1,.1)));c=unit(c);x=unit(x*.35+unit(c-d*(d@c))*(1 if (c-d*(d@c))@x>-.2 else -1));x=unit(x-d*(d@x))          # turned so that we see the flat side of the blade
        y=np.cross(d,x);s.sword.matrix_world=M0@Matrix(np.block([[np.stack([x,y,d],1)*max(z,1e-3),h[:,None]],[np.zeros((1,3)),np.ones((1,1))]]).tolist());s.sword.hide_render=z<.02
        Q,X,yaw=ST.mini(T);G=put(P['minimummin9497'],Q,'minimummin9497',False,tuple(X),yaw,1.06);s.chest.matrix_world=G['_root']@Matrix.Translation((Q['hip'][0]*.6,-11.0,7.8+.8*(Q['hip'][2]-11.5)))@Matrix.Rotation(D(-3),4,'X')
        for n,g in(('lumpain',ST.lumpain),('starsee36',ST.starsee)):q,X,yaw=g(T);put(P[n],q,n,False,tuple(X),yaw,1.07)
        (x,y),w=ST.golem(T);s.g.root.location=(x,y,0);c=math.sin(w*.16)*24
        for n,k in(('ll',1),('rl',-1),('la',-.8),('ra',.8)):s.g.p[n].rotation_euler[0]=D(c*k)
        for i,(m,((x,y),yaw,w)) in enumerate(zip(s.v,ST.villagers(T))):
            m.root.location=(x,y,UP);m.root.rotation_euler[2]=D(yaw);m.p['head'].rotation_euler[2]=D((14 if i==0 else 6)*math.sin(T*.045+i*2));m.p['head'].rotation_euler[0]=D(8 if i==0 else 0);c=26*math.sin(w*.30);m.p['ll'].rotation_euler[0]=D(c);m.p['rl'].rotation_euler[0]=D(-c)
def box(C,m=.016):
    """the part of the picture that holds everybody and their shadows: left, bottom, right, top (0..1, from below)"""
    from bpy_extras.object_utils import world_to_camera_view as see
    bpy.context.view_layer.update();X=[];d=Vector(SUNDIR)
    for o in C.moving():
        Y=X;X=[]
        for c in o.bound_box:
            p=o.matrix_world@Vector(c)
            for q in(p,p-d*(p.z/d.z) if p.z>0 else p):
                v=see(sc,co,q)
                if v.z>1:X.append((v.x,v.y))
        if X and max(q[0] for q in X)>0 and min(q[0] for q in X)<1 and max(q[1] for q in X)>0 and min(q[1] for q in X)<1:Y+=X            # only who is in the picture
        X=Y
    X=np.array(X);lo,hi=X.min(0)-m,X.max(0)+m*1.4;return max(0,lo[0]),max(0,lo[1]),min(1,hi[0]),min(1,hi[1])
def plate(out,pics,W,H,sp):
    r.film_transparent=False;village();sky();day();quick();cy.samples=sp;r.resolution_x,r.resolution_y=W,H;os.makedirs(out,exist_ok=True)
    for n in pics:
        if n==0:view((0,-81.5,13.7),f=913,shift=84)
        else:camera('A')
        r.filepath=f'{os.path.abspath(out)}/{"BA"[n]}.png';bpy.ops.render.render(write_still=True)
def shots(out,pics,W,H,sp,close):
    r.film_transparent=False;village();sky();day();quick();C=Cast()
    def each(n):
        a=int(min(n,ST.END-1));s,i,T=ST.where(a);q=n-a;f=(i+q)*.4;T=T+q*.4;s='A' if close else s
        if s=='A':camera('A');co.location.y+=ST.ahead(T)
        else:view((0,-81.5,13.7),f=913,shift=84)
        if os.environ.get('WHOLE') or close:C.show(s,f,T);return
        if s=='A':
            with open(f'{out}/{a:04d}.box','w') as h:h.write('0 0 1 1')                    # the camera moves: the whole picture
            C.show(s,f,T);return
        if a not in BX:
            T0=a*.4;C.show(s,(i+.62)*.4,T0+.62*.4);b=box(C);C.show(s,i*.4,T0);e=box(C);BX[a]=(min(b[0],e[0]),min(b[1],e[1]),max(b[2],e[2]),max(b[3],e[3]))
            with open(f'{out}/{a:04d}.box','w') as h:h.write(' '.join('%.5f'%v for v in BX[a]))
        C.show(s,f,T);r.use_border=True;r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=BX[a]
    BX={};os.makedirs(out,exist_ok=True)
    def quickest():
        """extra moments for pictures in which Alice, the arm or the blade move fast"""
        o={}
        if os.environ.get('NOFAST') or close:return o
        for n in pics:
            s,i,T=ST.where(n)
            if s=='B':o[n]=min(1,FB.get(i,0))
            else:o[n]=2 if 238<T or 212.5<T<217.8 else 1 if 224<T<229.5 else 0
        return o
    FB={} if close or os.environ.get('NOFAST') else {i:v for i,v in fast_b().items()}
    RR.go(out,pics,W,H,sp,each,quickest())
def fast_a():
    p=DA.pose;ON=[]
    def d(s,i,late=0.):
        if ON:return p(s,i,late)
        ON.append(1)
        try:return ST.close(i,late)
        finally:ON.clear()
    DA.pose=d;o=RR.fast('A');DA.pose=p;return o
def fast_b():
    p=DA.pose;ON=[0]
    def d(s,i,late=0.):
        if s!='B' or ON[0]:return p(s,i,late)
        ON[0]=1
        try:return ST.dance(min(i,140.)*.4)
        finally:ON[0]=0
    DA.pose=d;o=RR.fast('B');DA.pose=p;return o
if WHAT:
    n=[int(q) for q in sys.argv[3:9]];L=list(range(n[0],n[1]+1,n[2]))
    if WHAT=='alice':alice(sys.argv[2],L,*n[3:])
    elif WHAT=='plate':plate(sys.argv[2],L,*n[3:])
    else:shots(sys.argv[2],L,*n[3:],WHAT=='back')
