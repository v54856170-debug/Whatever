"""Blender: octo in one of the outfits, on a see-through background.  python render.py OUTDIR first last step W H samples [lines]
lines: instead of the picture, every part in its own flat colour (film.py makes the ink lines from it)"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));T=os.path.realpath(HERE+'/../trend');sys.path[:0]=[HERE,T]
import dance as DA
_f=__file__;__file__=T+'/player.py';exec(compile(open(__file__).read().split("SLIM={w:")[0],__file__,'exec'));exec(compile('SLIM={}\n'+open(__file__).read().split("for w in PL.CAST}\n")[1].split('if not SMALL:')[0],__file__,'exec'));__file__=_f
UF.LONG=-1                                                                     # nobody wears a skirt here
O8=SK.CF['octoxxxy'];RED,DR,CR=(204,46,60),(150,26,44),(246,232,214)
for n in range(1,9):SK.CF[str(n)]=dict(file=f'{HERE}/skins/{n}.png',slim=False,eyes=O8['eyes'],clear=O8['clear'],layer=O8.get('layer',1.));SLIM[str(n)]=False
class Box:
    """small blocks: at, size, turn (degrees), colour"""
    def __init__(s):s.V=[];s.F=[];s.M=[]
    def box(s,at,size,c,turn=(0,0,0)):
        R=Euler([D(v) for v in turn],'XYZ').to_matrix();i=len(s.V)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):s.V.append(tuple(Vector(at)+R@Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2))))
        for q,k in(((0,1,3,2),.88),((4,6,7,5),.88),((0,4,5,1),1.),((2,3,7,6),.9),((1,5,7,3),1.05),((0,2,6,4),.78)):s.F.append(tuple(i+v for v in q));s.M.append(tuple(int(min(255,v*k)) for v in c))
    def make(s,name):
        me=bpy.data.meshes.new(name);me.from_pydata(s.V,[],s.F);cs=[]
        for c in s.M:
            if paint(c) not in cs:cs.append(paint(c))
        for m in cs:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array([cs.index(paint(c)) for c in s.M],np.int32));me.validate();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);return o
def things(n):
    """-> what sits on the head, what sits on the body"""
    h,b=Box(),Box();K=(38,35,46);G=(232,190,92)
    if n==1:                                                                    # a little top hat
        t=(0,14,0);at=lambda z:(2.0+math.sin(D(14))*z,-.6,8.7+math.cos(D(14))*z);h.box(at(0),(4.4,4.4,.45),K,t);h.box(at(1.3),(2.9,2.9,2.3),K,t);h.box(at(.56),(3.02,3.02,.7),RED,t)
    if n in(3,4):                                                               # a cross on a chain
        y,z,M_=-2.62,(7.7 if n==3 else 8.5),(74,78,96)
        for g in(-1,1):b.box((g*1.05,y,z+2.2),(.22,.2,3.1),M_,(0,g*38,0))
        b.box((0,y-.05,z-.1),(.42,.26,2.3),M_);b.box((0,y-.05,z+.25),(1.5,.26,.42),M_)
    if n==4:                                                                    # glasses
        for g in(-1,1):
            x=g*2.35
            for q,w in(((x,-4.72,4.45),(3.0,.26,.32)),((x,-4.72,1.45),(3.0,.26,.32)),((x-1.5,-4.72,2.95),(.32,.26,2.9)),((x+1.5,-4.72,2.95),(.32,.26,2.9))):h.box(q,w,(60,44,52))
            h.box((g*4.2,-3.0,3.4),(.28,3.4,.3),(60,44,52))
        h.box((0,-4.72,3.3),(1.7,.26,.32),(60,44,52))
    if n==5:                                                                    # headphones
        for g in(-1,1):h.box((g*5.0,-.2,3.6),(1.1,3.4,3.8),(246,240,252));h.box((g*5.7,-.2,3.6),(.6,2.4,2.8),(240,120,170));h.box((g*4.95,-.2,6.9),(.7,1.2,3.4),(246,240,252));h.box((g*3.7,-.2,8.75),(2.9,1.2,.7),(246,240,252),(0,g*14,0))
        h.box((0,-.2,9.05),(5.2,1.2,.75),(246,240,252));h.box((0,-.2,9.5),(4.0,1.3,.3),(240,120,170))
    if n==6:                                                                    # a rubber duck
        y,a=(255,214,64),(0,0,-28);h.box((-1.6,-.6,9.3),(2.7,3.0,1.7),y,a);h.box((-1.75,-1.35,10.75),(1.7,1.7,1.5),y,a);h.box((-2.25,-2.4,10.55),(1.0,.7,.42),(240,130,40),a)
        for g in(-1,1):h.box((-2.12+g*.42*.88,-2.12-g*.42*.47,11.0),(.3,.2,.36),(40,34,44),a)
        h.box((-.75,.95,9.95),(1.1,.7,.8),y,a)
    if n==7:                                                                    # sunglasses for the hood
        for g in(-1,1):h.box((g*1.75,-4.86,6.7),(2.7,.4,1.7),K);h.box((g*1.75-.55,-5.08,6.95),(.5,.06,.7),(150,160,190),(0,24,0));h.box((g*4.3,-2.6,7.0),(.3,4.6,.34),K)
        h.box((0,-4.86,7.2),(1.0,.36,.4),K)
    if n!=2:b.box((0,0,12.4),(4.6,3.0,1.6),(236,140,170))                       # the neck
    return(h.make('on head') if h.V else None),(b.make('on body') if b.V else None)
WOOL=[(206,46,60),(194,38,52),(218,60,72),(180,31,46)],[(246,232,214),(234,217,196),(252,242,228),(224,205,184)]
def scarf():
    """a scarf like Minecraft mods build it (looked at: Artifacts by ochotonida): block collars and one flat strip, every pixel its own shade of wool, every second pixel of the last row missing.
    -> collar under the chin (turns with the head), collar on the shoulders, strip, the point where the strip hangs"""
    rng=np.random.default_rng(3)
    def wool(cream,k=1.):return tuple(int(v*k) for v in WOOL[cream][rng.choice(4,p=(.40,.27,.18,.15))])
    def pix(q,p,u,v,nu,nv,col):
        """a face of nu x nv pixels from the corner p"""
        p,u,v=[np.array(a,float) for a in(p,u,v)]
        for a in range(nu):
            for b in range(nv):i=len(q.V);q.V+=[tuple(p+u*x+v*y) for x,y in((a,b),(a+1,b),(a+1,b+1),(a,b+1))];q.F.append((i,i+1,i+2,i+3));q.M.append(col(a,b))
    def collar(w,d,h,z,stripe,k):
        q=Box();X,Y=w/2,d/2
        for p,u,n,o in(((-X,-Y,z+h),(1,0,0),w,0),((X,-Y,z+h),(0,1,0),d,w),((X,Y,z+h),(-1,0,0),w,w+d),((-X,Y,z+h),(0,-1,0),d,2*w+d)):pix(q,p,u,(0,0,-1),n,h,lambda a,b,o=o:wool((o+a)%stripe[0] in stripe[1],k*(1. if b<h-1 else .88)))
        pix(q,(-X,-Y,z+h),(1,0,0),(0,1,0),w,d,lambda a,b:wool(0,k*1.05));pix(q,(-X,-Y,z),(1,0,0),(0,1,0),w,d,lambda a,b:wool(0,k*.7));return q
    up=collar(10,10,3,-1.5,(11,(1,2)),1.).make('scarf');lo=collar(10,8,2,9.4,(13,(6,)),.86).make('scarf below')
    n1,n2,w,at=1,10,5,(1.0,-2.9,11.);t=D(4);d1,d2=np.array([0,-math.sin(t),-math.cos(t)]),np.array([0,0,-1.]);J=[np.zeros(3)]
    for j in range(n1+n2):J.append(J[-1]+(d1 if j<n1 else d2))
    m=lambda j:(lambda n:n/(n@(d1n if j<n1 else d2n)))((d1n if j<n1 else d2n) if j!=n1 else (d1n+d2n)/np.linalg.norm(d1n+d2n));d1n,d2n=np.array([0,-math.cos(t),math.sin(t)]),np.array([0,-1.,0]);q=Box()
    for j in range(n1+n2):
        a,b=J[j],J[j+1];na,nb=m(j)*.5,m(j+1)*.5;last=n1+n2-1-j;cream=last in(2,4);ex=lambda x:np.array([x-w/2,0,0])
        for x in range(w):
            if last<1 and x%2:continue                                      # the fringe
            c=wool(cream);f=lambda A,k:(lambda i:(q.V.extend(tuple(v) for v in A),q.F.append((i,i+1,i+2,i+3)),q.M.append(tuple(int(min(255,v*k)) for v in c))))(len(q.V))
            f((a+na+ex(x),a+na+ex(x+1),b+nb+ex(x+1),b+nb+ex(x)),1.);f((a-na+ex(x),a-na+ex(x+1),b-nb+ex(x+1),b-nb+ex(x)),.8)
            if x==0 or last<1:f((a-na+ex(x),a+na+ex(x),b+nb+ex(x),b-nb+ex(x)),.88)
            if x==w-1 or last<1:f((a-na+ex(x+1),a+na+ex(x+1),b+nb+ex(x+1),b-nb+ex(x+1)),.88)
            if j==0:f((a-na+ex(x),a+na+ex(x),a+na+ex(x+1),a-na+ex(x+1)),1.05)
            if last<2:f((b-nb+ex(x),b+nb+ex(x),b+nb+ex(x+1),b-nb+ex(x+1)),.72)
    return up,lo,q.make('scarf end'),Vector(at)
def cheeks(up=0):
    q=Box()
    for g in(-1,1):
        q.box((g*2.75,-4.01,1.15+up),(1.9,.04,.95),(247,98,140))
        for i in range(3):q.box((g*2.75+(i-1)*.56,-4.04,1.2+up),(.17,.04,.86),(206,34,78),(0,24,0))
    return q.make('cheeks')
out=sys.argv[1];a,b,st,W,H,sp=[int(v) for v in sys.argv[2:8]];LINES=len(sys.argv)>8;os.makedirs(out,exist_ok=True)
light('SUN',(.42,.80,-.55),1.75,(1,.98,.95),ang=.5);light('SUN',(-.8,.5,-.2),.5,(1,.90,.94),ang=1.);bg.inputs[0].default_value=(1,.98,.985,1);bg.inputs[1].default_value=.70;r.resolution_x,r.resolution_y=W,H;cy.samples=sp
LIFT=.7;HI=720/DA.S;DOWN={1:3.9,2:1.6,3:1.6,4:1.6,5:2.3,6:4.3,7:1.6,8:1.6}                                                    # height of the picture in pixels of the skin; hat and duck need room
if LINES:
    m=bpy.data.materials.new('id');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();oi=nt.nodes.new('ShaderNodeObjectInfo');em=nt.nodes.new('ShaderNodeEmission');mo=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(oi.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],mo.inputs[0]);sc.view_layers[0].material_override=m;cy.samples=sp;cy.use_denoising=False;cy.use_adaptive_sampling=False;cy.pixel_filter_type='BOX';sc.view_settings.view_transform='Raw'
COL={'head':(1,0,0),'body':(0,1,0),'ra':(0,0,1),'la':(1,1,0),'rl':(0,1,1),'ll':(0,1,1),'eyes':(1,0,0),'cheeks':(1,0,0),'hh':(1,0,1),'bb':(.5,.5,1),'end':(.5,0,.5),'wrap':(0,.5,.5)};now=None
for i in range(a,b+1,st):
    fp=f'{os.path.abspath(out)}/{i:04d}.png'
    if os.path.exists(fp):continue
    n=DA.shot(i)+1
    if n!=now:
        for o in list(bpy.data.objects):
            if o.type=='MESH':bpy.data.objects.remove(o)
        now=n;w=str(n);EYES.pop(w,None);O=build(w);hh,bb=things(n);X=dict(hh=hh,bb=bb,cheeks=cheeks(.55 if n==2 else 0))
        if n==2:X['wrap'],X['bb'],X['end'],AT=scarf()
        z=33.6+DOWN.get(n,0)-HI/2;aim((0,-78,z+3.0),(0,0,z),24*78/HI)
    p,(bx,by,br)=DA.pose(i);p['yaw_']=p['yaw'];place(O,p,yaw=p['yaw']);bpy.context.view_layer.update();up=O['body'].matrix_world.col[2].xyz*LIFT;O['head'].matrix_world=Matrix.Translation(up)@O['head'].matrix_world;eyes(w,O,DA.eyes(i))      # the head sits a little higher, so that no shoulder and no hand cuts into the face
    G=Matrix.Translation(((22+bx+DA.SIDE[(n-1)%4])/DA.S,0,18-by/DA.S))@Matrix.Rotation(D(br),4,'Y')@Matrix.Translation((-22/DA.S,0,-18))
    bpy.context.view_layer.update();hm,bm=O['head'].matrix_world.copy(),O['body'].matrix_world.copy()
    for o in O.values():o.matrix_world=G@o.matrix_world
    for k,o in X.items():
        if k=='wrap':                                                          # the collar under the chin turns with the head but stays level on the shoulders
            y=(bm.inverted()@hm).to_euler('ZYX');o.matrix_world=G@bm@Matrix.Translation((0,-.1,12.6))@Matrix.Rotation(y.z*.85,4,'Z')@Matrix.Rotation(y.y*.35,4,'Y')
        elif k=='end':                                                           # the end of the scarf swings a little behind the body
            u,v=DA.move(i),DA.move(i,3.);o.matrix_world=G@bm@Matrix.Translation(AT)@Matrix.Rotation(D(np.clip((u[3]-v[3])*.45,-5,5)-br*.6),4,'Y')
        elif o:o.matrix_world=G@(bm if k=='bb' else hm)
    if LINES:
        for k,o in list(O.items())+list(X.items()):
            if o:o.color=(*COL[k],1)
    r.filepath=fp;bpy.ops.render.render(write_still=True)
