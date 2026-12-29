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
    if n==2:                                                                    # a thick scarf with fringes
        for z,w,d,c,t in((11.9,9.6,8.0,RED,3),(10.5,10.2,8.4,DR,-2)):b.box((0,-.5,z),(w,d,1.5),c,(0,t,0));b.box((0,-.5,z-.32),(w+.12,d+.12,.36),CR,(0,t,0))
        b.box((2.5,-5.9,10.3),(2.9,4.2,.9),RED,(31,0,0))                                                      # its end hangs over the arm
        for j in range(5):b.box((2.5,-7.7-.16*j,8.9-j*.95),(2.7,.8,.97),[RED,RED,CR,RED,RED][j],(3,0,0))
        for k in range(4):b.box((1.6+k*.62,-8.4,4.2),(.36,.6,.8),CR)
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
    return(h.make('on head') if h.V else None),(b.make('on body') if b.V else None)
def cheeks():
    q=Box()
    for g in(-1,1):
        q.box((g*2.75,-4.01,1.15),(1.9,.04,.95),(247,98,140))
        for i in range(3):q.box((g*2.75+(i-1)*.56,-4.04,1.2),(.17,.04,.86),(206,34,78),(0,24,0))
    return q.make('cheeks')
out=sys.argv[1];a,b,st,W,H,sp=[int(v) for v in sys.argv[2:8]];LINES=len(sys.argv)>8;os.makedirs(out,exist_ok=True)
light('SUN',(.42,.80,-.55),1.75,(1,.98,.95),ang=.5);light('SUN',(-.8,.5,-.2),.5,(1,.90,.94),ang=1.);bg.inputs[0].default_value=(1,.98,.985,1);bg.inputs[1].default_value=.70;r.resolution_x,r.resolution_y=W,H;cy.samples=sp
HI=720/DA.S;DOWN={1:3.3,2:1.0,3:1.0,4:1.0,5:1.7,6:3.7,7:1.0,8:1.0}                                                    # height of the picture in pixels of the skin; hat and duck need room
if LINES:
    m=bpy.data.materials.new('id');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();oi=nt.nodes.new('ShaderNodeObjectInfo');em=nt.nodes.new('ShaderNodeEmission');mo=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(oi.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],mo.inputs[0]);sc.view_layers[0].material_override=m;cy.samples=sp;cy.use_denoising=False;cy.use_adaptive_sampling=False;cy.pixel_filter_type='BOX';sc.view_settings.view_transform='Raw'
COL={'head':(1,0,0),'body':(0,1,0),'ra':(0,0,1),'la':(1,1,0),'rl':(0,1,1),'ll':(0,1,1),'eyes':(1,0,0),'cheeks':(1,0,0),'hh':(1,0,1),'bb':(.5,.5,1)};now=None
for i in range(a,b+1,st):
    fp=f'{os.path.abspath(out)}/{i:04d}.png'
    if os.path.exists(fp):continue
    n=DA.shot(i)+1
    if n!=now:
        for o in list(bpy.data.objects):
            if o.type=='MESH':bpy.data.objects.remove(o)
        now=n;w=str(n);EYES.pop(w,None);O=build(w);hh,bb=things(n);X=dict(hh=hh,bb=bb,cheeks=cheeks())
        z=33.6+DOWN.get(n,0)-HI/2;aim((0,-78,z+3.0),(0,0,z),24*78/HI)
    p,(bx,by,br)=DA.pose(i);p['yaw_']=p['yaw'];place(O,p,yaw=p['yaw']);eyes(w,O,DA.eyes(i))
    G=Matrix.Translation((22/DA.S+bx/DA.S,0,18-by/DA.S))@Matrix.Rotation(D(br),4,'Y')@Matrix.Translation((-22/DA.S,0,-18))
    bpy.context.view_layer.update();hm,bm=O['head'].matrix_world.copy(),O['body'].matrix_world.copy()
    for o in O.values():o.matrix_world=G@o.matrix_world
    for k,o in X.items():
        if o:o.matrix_world=G@(bm if k=='bb' else hm)
    if LINES:
        for k,o in list(O.items())+list(X.items()):
            if o:o.color=(*COL[k],1)
    r.filepath=fp;bpy.ops.render.render(write_still=True)
