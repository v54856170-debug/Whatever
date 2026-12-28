"""The Minecraft classroom, built from 1 m blocks with own 16-pixel textures.  python room.py front|back OUT.png W H samples"""
import bpy,sys,math,os,numpy as np
from mathutils import Vector
which,out,W,H,SP=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:6]];BACK=which=='back'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;rnd=np.random.default_rng(5)
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);TX={}
def px(name,a,alpha=None,rough=.9,em=0,emc=None):
    """a: rows from the top, colour per pixel (sRGB)"""
    a=np.clip(a,0,1);h,w=a.shape[:2];im=bpy.data.images.new(name,w,h,alpha=True);q=np.ones((h,w,4),np.float32);q[...,:3]=a
    if alpha is not None:q[...,3]=alpha
    im.pixels.foreach_set(q[::-1].ravel());im.pack();m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.15
    if em:nt.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
    if alpha is not None:nt.links.new(t.outputs[1],b.inputs['Alpha'])
    TX[name]=(m,w/16,h/16);return m
def noise(c,s,n=16,m=16,seed=None):r=np.random.default_rng(seed) if seed is not None else rnd;return hx(c)[None,None]*(1+s*(r.random((m,n,1))-.5)*2)
def planks(c,seed,s=.07):
    a=noise(c,s,seed=seed);r=np.random.default_rng(seed+99)
    for y in(3,7,11,15):a[y]*=.70
    for y,x in((0,5),(4,12),(8,3),(12,9)):a[y:y+3,x]*=.74
    for _ in range(9):y=r.integers(0,16);x=r.integers(0,12);a[y,x:x+r.integers(2,5)]*=.93
    return a
def parquet(c,seed,s=.07):
    """squares of four planks, every other square turned"""
    r=np.random.default_rng(seed);a=noise(c,.035,32,32,seed)
    for qy in range(4):
        for qx in range(4):
            q=a[qy*8:qy*8+8,qx*8:qx*8+8]
            for k in range(4):
                f=1+s*(r.random()-.5)*2
                if (qx+qy)%2:q[:,k*2:k*2+2]*=f;q[:,k*2]*=.88
                else:q[k*2:k*2+2]*=f;q[k*2]*=.88
            q[0]*=.86;q[:,0]*=.86
    return a
def wood(c,seed,s=.03):
    """calm varnished wood: long soft grain"""
    r=np.random.default_rng(seed);a=noise(c,s*.6,seed=seed);y=0
    while y<16:h=int(r.integers(1,4));a[y:y+h]*=1+s*(r.random()-.5)*2.2;y+=h
    return a
px('floor',parquet('#80554a',1),rough=.36);px('oak',wood('#b98660' if not BACK else '#9c6750',2,.045),rough=.42);px('birch',wood('#b57c58' if not BACK else '#a56b50',3,.045),rough=.36);px('edge',wood('#8a5236',21),rough=.45);px('dark',noise('#4c4757',.05,seed=4),rough=.5);px('spruce',wood('#8a6248',5));px('shelf',wood('#5b4238',22))
w=noise('#eadfd6',.014,seed=6);px('wall',w);px('skirt',noise('#b9aaa4',.02,seed=7));px('soffit',noise('#efe5dc',.008,seed=23));c=noise('#e9deda',.010,32,32,seed=8);c[0]*=.86;c[:,0]*=.92;px('ceil',c)
b=noise('#3d7a56',.035,seed=9);px('board',b,rough=.55);b=noise('#7a9650',.04,seed=10);px('pin',b);px('frame',noise('#9aa3a4',.03,seed=11),rough=.4);px('iron',noise('#f0dcd6',.02,seed=12),rough=.4);px('metal',noise('#41435a',.05,seed=13),rough=.34);px('black',noise('#34323f',.07,seed=24),rough=.4);px('lock',noise('#6d7690',.03,seed=25),rough=.4)
cu=noise('#b4595e',.03,seed=14);cu[:,::4]*=.82;cu[:,1::4]*=1.05;px('curtain',cu)
px('sky',noise('#fff4ec',.0),em=5.5);px('frost',noise('#cfc6c0',.02,seed=26),em=.16);px('lamp',noise('#efe6e4',.02,seed=15),em=.22)
def paper(seed,c='#f4f0ea',kind=0):
    r=np.random.default_rng(seed);a=noise(c,.012,12,16,seed)
    if kind==0:
        for y in range(2,15,2):a[y,1:int(r.integers(6,11))]*=.80
    elif kind==1:a[1:8,1:11]=hx('#8fc0dc');a[5:8,1:11]=hx('#8fb878');a[2:4,7:9]=hx('#fff2b8');a[10,1:9]*=.8;a[12,1:7]*=.8
    elif kind==2:
        a[1:9,2:10]=hx('#93c67c');a[3:5,3:5]=a[3:5,7:9]=hx('#33402c');a[5:8,5:7]=hx('#33402c');a[6:9,4]=a[6:9,7]=hx('#33402c');a[11,2:10]=a[13,3:9]=hx('#c86a62')
    else:                                      # a newspaper page
        a[1:3,1:9]*=.55
        for y in range(4,15,2):a[y,1:5]*=.80;a[y,7:11]*=.80
        a[5:9,6:11]=hx('#e8b8a0') if seed%2 else hx('#a8cfd8')
    return a
for i in range(3):px(f'paper{i}',paper(20+i,['#f6f2ee','#eef3f6','#f8f0dc'][i],i))
px('paper3',paper(31,'#f7f3ee',3));px('paper4',paper(32,'#f7f3ee',3));px('note',noise('#e2ddc0',.01,seed=27));px('note2',noise('#cfe0dc',.01,seed=28))
# ---------- blocks: a box whose sides carry the texture at 16 pixels a metre
V=[];FC=[];UV=[];MI=[];ML=[];SKY=[]
def box(x,y,z,sx,sy,sz,t,st=None,rz=0,at=None):
    """corner and size in metres; st: whole picture on every side"""
    m,tw,th=TX[t]
    if t not in ML:ML.append(t)
    c,s=math.cos(rz),math.sin(rz);ox,oy=at or(x+sx/2,y+sy/2);R=lambda p:(ox+(p[0]-ox)*c-(p[1]-oy)*s,oy+(p[0]-ox)*s+(p[1]-oy)*c,p[2]);X,Y,Z=x+sx,y+sy,z+sz
    F=[([(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],(x,z,X,Z)),([(X,Y,z),(x,Y,z),(x,Y,Z),(X,Y,Z)],(-X,z,-x,Z)),([(x,Y,z),(x,y,z),(x,y,Z),(x,Y,Z)],(-Y,z,-y,Z)),([(X,y,z),(X,Y,z),(X,Y,Z),(X,y,Z)],(y,z,Y,Z)),([(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],(x,y,X,Y)),([(x,Y,z),(X,Y,z),(X,y,z),(x,y,z)],(x,-Y,X,-y))]
    for v,(a,b_,c_,d) in F:
        i=len(V);V.extend(R(p) for p in v);FC.append((i,i+1,i+2,i+3));MI.append(ML.index(t));a,c_=a/tw,c_/tw;b_,d=b_/th,d/th
        if st:a,b_,c_,d=0,0,1,1
        UV.extend([(a,b_),(c_,b_),(c_,d),(a,d)])
def desk(x,y,rz=0):
    at=(x,y);g=lambda dx,dy,z,sx,sy,sz,t:box(x+dx,y+dy,z,sx,sy,sz,t,rz=rz,at=at);g(-.62,-.39,.735,1.24,.78,.035,'birch');g(-.625,-.395,.70,1.25,.79,.036,'edge');g(-.55,-.32,.55,1.10,.62,.15,'metal')
    for a in(-.57,.50):
        for b in(-.33,.26):g(a,b,0,.07,.07,.70,'metal')
        g(a+.005,-.32,.12,.06,.62,.055,'metal')
    g(-.55,.27,.125,1.1,.05,.045,'metal')
def chair(x,y,rz=0):
    at=(x,y);g=lambda dx,dy,z,sx,sy,sz,t:box(x+dx,y+dy,z,sx,sy,sz,t,rz=rz,at=at);g(-.27,-.27,.43,.54,.52,.05,'oak');g(-.27,.21,.60,.54,.05,.40,'oak');g(-.235,.21,.56,.47,.05,.04,'oak');g(-.235,.21,1.0,.47,.05,.035,'oak')
    for a in(-.25,.20):
        g(a,-.24,0,.05,.05,.43,'metal');g(a,.255,0,.05,.05,.90,'metal');g(a+.005,-.235,.17,.04,.52,.04,'metal')
RX,RY,RH=9,11,4                      # the room: x 0..9, y 0..11, 4 high
box(-1,-3,-1,RX+2,RY+5,1,'floor');box(-1,-3,RH,RX+2,RY+5,1,'ceil')
# the lower edge of the ceiling all around, a beam across, the dark strip under it
SO=RH-.30;box(0,-3,SO,.95,RY+3,.3,'soffit');box(RX-.95,-3,SO,.95,RY+3,.3,'soffit');box(.95,RY-.8,SO,RX-1.9,.8,.3,'soffit')
for by in(2.2,6.6):box(.95,by,RH-.17,RX-1.9,.55,.2,'soffit')
box(0,-3,SO-.13,.07,RY+3,.13,'dark');box(RX-.07,-3,SO-.13,.07,RY+3,.13,'dark');box(0,RY-.07,SO-.13,RX,.07,.13,'dark')
def lamp(lx,ly):
    box(lx,ly,RH-.03,1.5,.75,.05,'lamp')
    for q in((lx-.05,ly-.05,1.6,.05),(lx-.05,ly+.75,1.6,.05),(lx-.05,ly,.05,.75),(lx+1.5,ly,.05,.75)):box(q[0],q[1],RH-.06,q[2],q[3],.08,'dark')
TH_=.36                              # how thick the window walls are
def windows(x0,sg,ys):
    # wall with windows along x=x0; sg +1: the outside is towards -x
    a=x0-TH_ if sg>0 else x0;ye=-3;TOP=3.36
    for y0,y1 in ys:
        box(a,ye,0,TH_,y0-ye,RH,'wall');box(a,y0,0,TH_,y1-y0,.95,'wall');box(a,y0,TOP,TH_,y1-y0,RH-TOP,'wall');ye=y1;fx=x0-.26 if sg>0 else x0+.16
        for k,q in enumerate((y0,(y0+y1)/2,y1)):box(fx,q-.06+(.06 if k==0 else -.06 if k==2 else 0),.95,.10,.12,TOP-.95,'iron')
        for z in(.95,2.62,TOP-.11):box(fx-.01,y0,z,.12,y1-y0,.11,'iron')
        box(a if sg>0 else x0-.07,y0-.05,.90,TH_+.07,y1-y0+.1,.06,'iron');SKY.append((x0-.9 if sg>0 else x0+.8,y0-1.6,-.5,.1,y1-y0+3.2,6))
        cx=x0+.03 if sg>0 else x0-.15
        for yy in(y0-.42,y1-.22):
            for j in range(6):box(cx+(.035 if j%2 else 0),yy+j*.11,.60,.12,.11,2.84,'curtain')
        box(x0 if sg>0 else x0-.2,y0-.55,3.44,.2,y1-y0+1.1,.05,'dark')
    box(a,ye,0,TH_,RY+3-ye,RH,'wall')
if not BACK:
    windows(0,1,[(.2,2.4),(4.0,6.2),(7.7,9.7)]);box(RX,-3,0,1,RY+5,RH,'wall');lamp(4.9,3.4);lamp(4.9,5.2);lamp(4.9,8.2)
    box(-1,RY,0,RX+2,1,RH,'wall');box(0,RY-.05,0,RX,.05,.16,'skirt');box(RX-.05,-3,0,.05,RY+3,.16,'skirt');box(0,-3,0,.05,RY+3,.16,'skirt')
    for z in(3.02,3.22,3.42):box(0,RY-.03,z,RX,.03,.025,'skirt')
    # the board, two pin boards, the speaker, chalk tray, teacher's platform and desk
    box(2.30,RY-.10,1.10,4.4,.12,1.76,'frame');box(2.40,RY-.13,1.20,4.2,.08,1.56,'board');box(2.30,RY-.26,1.08,4.4,.18,.06,'frame');box(5.3,RY-.24,1.14,.26,.09,.07,'note');box(3.0,RY-.22,1.14,.14,.05,.03,'iron');box(3.3,RY-.22,1.14,.14,.05,.03,'iron')
    for bx,n in((.62,0),(7.0,1)):
        box(bx,RY-.09,1.22,1.42,.10,1.52,'frame');box(bx+.07,RY-.11,1.29,1.28,.06,1.38,'pin')
        for k,(px_,pz,sz) in enumerate(((.16,.80,1.),(.50,.46,1.),(.80,.55,1.),(.66,.16,.9)) if n==0 else ((.74,.82,1.),(.40,.50,1.),(.12,.62,1.),(.20,.14,.9),(.80,.10,.9))):box(bx+.07+px_,RY-.125-k*.004,1.29+pz,.32*sz,.02,.42*sz,'paper0' if (k+n)%3 else 'paper2',st=1)
    box(4.36,RY-.18,3.02,.34,.18,.34,'black');box(4.43,RY-.20,3.09,.20,.03,.20,'metal')
    box(1.9,RY-1.9,0,5.2,1.9,.16,'spruce');box(4.35,RY-1.55,.16,1.25,.62,1.02,'frame');box(4.27,RY-1.62,1.18,1.41,.76,.06,'iron')
    box(.35,RY-1.75,.70,1.5,.78,.06,'black');box(.42,RY-1.68,0,.08,.62,.70,'metal');box(1.70,RY-1.68,0,.08,.62,.70,'metal');box(.55,RY-1.42,.90,.72,.07,.50,'black');box(.84,RY-1.38,.76,.14,.10,.16,'black');box(1.36,RY-1.60,.76,.34,.26,.05,'paper0')
    box(1.95,RY-1.75,.46,.50,.50,.09,'black');box(2.38,RY-1.75,.62,.08,.50,.60,'black');box(2.16,RY-1.54,.10,.08,.08,.38,'metal');box(1.98,RY-1.53,.04,.44,.06,.06,'metal');box(2.17,RY-1.72,.04,.06,.44,.06,'metal')
    # right wall: high frosted windows, a door with panes, notes
    for y0 in(.4,3.2,8.6):
        box(RX-.08,y0,2.62,.1,2.2,.92,'dark')
        for k in range(2):box(RX-.12,y0+.09+k*1.05,2.71,.1,.97,.74,'frost')
    box(RX-.09,2.9,1.06,.1,2.6,1.36,'frame');box(RX-.12,2.98,1.14,.1,2.44,1.20,'wall')
    for k in range(4):box(RX-.135,3.2+k*.56,1.36+(k%2)*.16,.03,.42,.56,f'paper{[0,3,1,4][k]}',st=1)
    box(RX-.10,6.3,0,.12,1.7,3.45,'dark')
    for k in range(2):
        box(RX-.14,6.40+k*.77,0,.1,.73,2.40,'spruce');box(RX-.17,6.52+k*.77,1.20,.1,.49,.96,'frost');box(RX-.14,6.40+k*.77,2.62,.1,.73,.72,'frost')
    for i in range(3):
        for j in range(5):x=1.75+i*2.7;y=.75+j*1.68;desk(x,y);chair(x+.05*((i*3+j)%3-1),y-.70,math.pi+.10*((i*5+j*3)%3-1))
else:
    # the other end of the room: notice board and high windows on the left, lockers, open shelves and a cabinet at the back
    box(-1,RY,0,RX+2,1,RH,'wall');windows(RX,-1,[(-.2,1.6),(3.2,5.4),(7.4,9.4)]);lamp(4.4,3.3);lamp(4.4,5.1);lamp(4.4,8.4)
    box(-1,-3,0,1,RY+6,RH,'wall');box(0,-3,0,.05,RY+3,.16,'skirt');box(0,RY-.05,0,RX,.05,.16,'skirt');box(0,-3,2.56,.16,10.3,.16,'dark')
    for y0,y1 in((-1.0,1.1),(1.1,3.2),(3.2,5.3),(5.3,7.3)):
        box(0,y0,2.66,.09,y1-y0,.94,'dark')
        box(.03,y0+.07,2.76,.09,y1-y0-.14,.74,'frost')
    box(0,-.6,.90,.09,5.6,1.62,'frame');box(.02,-.5,.99,.10,5.4,1.44,'pin')
    box(0,5.05,.90,.09,2.2,1.62,'frame');box(.02,5.13,.99,.10,2.04,1.44,'wall')
    for n,(y,z,w_,h_,t) in enumerate(((1.0,.62,.70,.74,'paper3'),(1.05,.08,.42,.46,'paper4'),(1.85,.66,.56,.40,'paper1'),(2.0,.12,.60,.32,'note'),(3.0,.34,.86,.98,'paper0'),(3.98,.22,.34,.44,'note2'),(4.3,.86,.36,.46,'note'),(6.0,.40,.40,.62,'paper1'),(5.4,.62,.34,.30,'note'))):box(.115+n*.003,y,.99+z,.02,w_,h_,t,st=1)
    box(0,7.9,0,.12,1.75,3.45,'dark')
    for k in range(2):
        box(.03,8.0+k*.80,0,.13,.75,2.40,'spruce');box(.07,8.12+k*.80,1.20,.13,.51,.96,'frost');box(.03,8.0+k*.80,2.62,.13,.75,.72,'frost')
    box(.12,RY-.75,0,.95,.72,2.05,'lock')
    for k in range(2):box(.17+k*.45,RY-.77,.08,.40,.03,1.9,'lock');box(.50 if k==0 else .66,RY-.80,.95,.03,.03,.18,'black')
    for n,(x,z,w_,h_,t) in enumerate(((1.25,1.35,.52,.72,'paper3'),(1.85,1.52,.98,.72,'paper0'),(2.75,1.40,.32,.40,'paper1'),(3.45,1.56,.66,.70,'paper4'),(4.12,1.50,1.0,.76,'paper3'),(3.42,1.26,.44,.26,'note'),(3.98,1.24,.30,.24,'note2'))):box(x,RY-.03-n*.004,z,w_,.03,h_,t,st=1)
    # open shelves: dark inside, boards every half metre
    box(1.15,RY-.10,0,4.2,.10,1.05,'shelf');box(1.05,RY-.56,1.05,4.4,.58,.06,'spruce');box(1.15,RY-.5,.50,4.2,.45,.05,'spruce');box(1.15,RY-.5,.02,4.2,.45,.06,'spruce')
    for k in range(9):box(1.12+k*.525,RY-.52,0,.05,.50,1.05,'spruce')
    for k,(cx,cz,cw,ch,t) in enumerate(((1.25,.56,.30,.34,'curtain'),(2.32,.56,.36,.28,'note'),(2.82,.08,.32,.34,'lock'),(3.92,.56,.34,.36,'oak'),(4.95,.08,.30,.30,'note2'),(1.80,.08,.34,.30,'oak'))):box(cx,RY-.40,cz,cw,.26,ch,t)
    # the cabinet stands open
    box(6.05,RY-.10,0,1.30,.10,2.30,'black');box(5.97,RY-.55,0,.09,.55,2.38,'frame');box(7.33,RY-.55,0,.09,.55,2.38,'frame');box(5.96,RY-.56,2.305,1.47,.55,.09,'frame')
    for z in(.35,.85,1.35,1.85):box(6.06,RY-.46,z,1.27,.40,.04,'metal')
    for k,(x,z,t) in enumerate(((6.12,.89,'lock'),(6.30,.89,'curtain'),(6.42,.89,'note'),(6.95,.89,'spruce'),(6.15,1.39,'spruce'),(6.3,1.39,'lock'),(6.8,1.39,'note2'),(6.95,1.39,'note'),(6.2,.39,'curtain'),(6.9,.39,'lock'),(6.5,1.89,'note'))):box(x,RY-.36,z,.13,.24,.32+.05*(k%3),t)
    for i in range(3):
        for j in range(5):x=1.75+i*2.65;y=.55+j*1.68;desk(x,y);chair(x+.05*((i+j)%3-1),y+.72,.10*((i*5+j*3)%3-1))
def mesh(nm):
    me=bpy.data.meshes.new(nm);me.from_pydata(V,[],FC);l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',np.array(UV,np.float32).ravel())
    for t in ML:me.materials.append(TX[t][0])
    me.polygons.foreach_set('material_index',np.array(MI,np.int32));o=bpy.data.objects.new(nm,me);sc.collection.objects.link(o);[q.clear() for q in(V,FC,UV,MI,ML)];return o
mesh('Room')
for q in SKY:box(*q,'sky')
sk=mesh('Sky');sk.visible_shadow=False;sk.visible_diffuse=False      # the bright outside: seen and mirrored, the sun shines through it
# ---------- light: a low warm sun through the windows, soft sky light, violet shade
def light(kind,loc,to,e,c,size=1,sy=None,ang=.012):
    d=bpy.data.lights.new(kind,kind);d.energy=e;d.color=c;L=bpy.data.objects.new(kind,d);sc.collection.objects.link(L);L.location=loc;L.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':d.shape='RECTANGLE';d.size=size;d.size_y=sy or size
    else:d.angle=ang
    L.visible_camera=False;return L
wd=bpy.data.worlds.new('W');sc.world=wd;wd.use_nodes=True;bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
if not BACK:
    light('SUN',(0,0,0),(1.0,.62,-.44),11,(1,.86,.72))
    for y in(1.3,5.1,8.7):light('AREA',(-.1,y,2.2),(5,y+.4,1.0),88,(1,.90,.86),2.0,2.2)
    light('AREA',(5.5,-2.4,3.0),(4.5,8,1.6),120,(.96,.86,.90),7,2);bg.inputs[0].default_value=(.80,.70,.80,1);bg.inputs[1].default_value=.30
else:
    light('SUN',(0,0,0),(-1.0,.40,-.62),11,(1,.88,.76))
    for y in(.7,4.3,8.4):light('AREA',(9.1,y,2.2),(4,y+.4,1.0),92,(1,.92,.86),2.0,2.2)
    light('AREA',(4.5,-2.4,3.0),(4.0,8,1.5),120,(.92,.88,.98),7,2);bg.inputs[0].default_value=(.72,.70,.86,1);bg.inputs[1].default_value=.32
if os.environ.get('MIST'):                                             # only for the light shafts: thin haze in the room
    m=bpy.data.materials.new('Haze');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o_=nt.nodes.new('ShaderNodeOutputMaterial');v=nt.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=float(os.environ['MIST']);v.inputs['Anisotropy'].default_value=.35;nt.links.new(v.outputs[0],o_.inputs['Volume']);bpy.ops.mesh.primitive_cube_add(size=1,location=(RX/2,RY/2-1.5,RH/2));q=bpy.context.object;q.scale=(RX-.02,RY+2.9,RH-.02);q.data.materials.append(m)
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=24
co.location=(5.4,-1.6,1.62) if not BACK else(6.4,-1.3,1.66);to=Vector((4.75,11,1.72)) if not BACK else Vector((3.55,11,1.86));co.rotation_euler=(to-co.location).to_track_quat('-Z','Y').to_euler()
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SP;cy.use_denoising=True;cy.max_bounces=6;cy.diffuse_bounces=4;cy.glossy_bounces=2;cy.volume_bounces=0;cy.transparent_max_bounces=6;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=float(os.environ.get('EX','.30'));r.resolution_x,r.resolution_y=W,H;r.image_settings.file_format='PNG'
if os.environ.get('TH'):r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
r.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
