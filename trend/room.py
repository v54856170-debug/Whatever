"""The Minecraft classroom, built from 1 m blocks with own 16-pixel textures.  python room.py day|dusk OUT.png W H samples"""
import bpy,sys,math,os,numpy as np
from mathutils import Vector
which,out,W,H,SP=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:6]];DUSK=which=='dusk'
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
px('floor',planks('#9a6a40',1));px('oak',planks('#b98e55',2));px('birch',planks('#d8c08a',3));px('dark',planks('#5a3a20',4));px('spruce',planks('#7a5530',5))
w=noise('#efe6da' if not DUSK else '#e4dcea',.018,seed=6);px('wall',w);q=w.copy();q[0]*=.86;q[:,0]*=.92;q[15]*=.93;px('skirt',noise('#c9b7a4',.03,seed=7));c=noise('#f3efe9',.012,seed=8);c[0]*=.85;c[:,0]*=.85;px('ceil',c)
b=noise('#2f6b4a',.05,seed=9);px('board',b);b=noise('#3a7d4c',.05,seed=10);px('pin',b);px('frame',planks('#6d4a2b',11));px('iron',noise('#d9dbe0',.04,seed=12),rough=.4);px('black',noise('#26282d',.10,seed=13),rough=.4)
cu=noise('#c85a62',.06,seed=14);cu[:,::4]*=.80;cu[:,1::4]*=1.06;px('curtain',cu)
g=noise('#fff6e4' if not DUSK else '#cfd2ff',.0);px('sky',g,em=5.0 if not DUSK else 2.4)
px('warm',noise('#ffdcae',.0),em=3.2);gl=np.ones((16,16,3))*.97;al=np.zeros((16,16));al[0]=al[15]=1;al[:,0]=al[:,15]=1;px('pane',gl,al)
px('pane2',noise('#f3f7ff',.0),em=2.2);la=noise('#fff4dc',.05,seed=15);la[0]*=.8;la[:,0]*=.8;px('lamp',la,em=1.5 if not DUSK else .55)
bk=planks('#a47a47',16);r=np.random.default_rng(3)
for y0 in(1,9):
    bk[y0:y0+6]=hx('#3b2817');x=0
    while x<16:n=int(r.integers(1,3));bk[y0+int(r.integers(0,2)):y0+6,x:x+n]=hx(['#a03b3b','#3b5fa0','#4b8a4b','#c9a24a','#7a4b9a','#c97a3b','#d8cfc0'][int(r.integers(0,7))])*(.85+.3*r.random());x+=n
px('books',bk)
def paper(seed,c='#f4f0e4',kind=0):
    r=np.random.default_rng(seed);a=noise(c,.02,12,16,seed)
    if kind==0:
        for y in range(2,15,2):a[y,1:int(r.integers(6,11))]=hx('#8f8a86')
    elif kind==1:a[1:8,1:11]=hx('#7fb4e0');a[5:8,1:11]=hx('#6aa85a');a[2:4,7:9]=hx('#fff2a0');a[10,1:9]=a[12,1:7]=hx('#8f8a86')
    else:
        a[1:9,2:10]=hx('#8bcf6b');a[3:5,3:5]=a[3:5,7:9]=hx('#26331f');a[5:8,5:7]=hx('#26331f');a[6:9,4]=a[6:9,7]=hx('#26331f');a[11,2:10]=a[13,3:9]=hx('#c04848')
    return a
for i in range(3):px(f'paper{i}',paper(20+i,['#f4f0e4','#e9f2fa','#f8efc8'][i],i))
# ---------- blocks: a box whose sides carry the texture at 16 pixels a metre
V=[];FC=[];UV=[];MI=[];ML=[]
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
    at=(x,y);g=lambda dx,dy,z,sx,sy,sz,t:box(x+dx,y+dy,z,sx,sy,sz,t,rz=rz,at=at);g(-.62,-.38,.70,1.24,.76,.075,'birch')
    for a in(-.56,.48):
        for b in(-.32,.24):g(a,b,0,.08,.08,.70,'black')
    g(-.5,-.3,.55,1.0,.6,.05,'black')
def chair(x,y,rz=0):
    at=(x,y);g=lambda dx,dy,z,sx,sy,sz,t:box(x+dx,y+dy,z,sx,sy,sz,t,rz=rz,at=at);g(-.25,-.25,.42,.5,.5,.075,'oak');g(-.25,.19,.62,.5,.07,.36,'oak')
    for a in(-.23,.17):
        for b in(-.23,.18):g(a,b,0,.06,.06,.42 if b<0 else .66,'black')
RX,RY,RH=9,11,4                      # the room: x 0..9, y 0..11 (the board is at y=11), 4 high
box(-1,-3,-1,RX+2,RY+5,1,'floor');box(-1,-3,RH,RX+2,RY+5,1,'ceil')
for lx in(2,6):
    for ly in(1,4,7,9.4):box(lx,ly,RH-.03,1.6,.6,.05,'lamp');box(lx-.06,ly-.06,RH-.05,1.72,.06,.06,'iron');box(lx-.06,ly+.6,RH-.05,1.72,.06,.06,'iron')
def windows(x0,sg,ys):
    # wall with windows along x=x0; sg +1: the outside is towards -x
    a=x0-1 if sg>0 else x0;ye=-3
    for y0,y1 in ys:
        box(a,ye,0,1,y0-ye,RH,'wall');box(a,y0,0,1,y1-y0,.95,'wall');box(a,y0,3.35,1,y1-y0,.65,'wall');ye=y1;fx=x0-.30 if sg>0 else x0+.22;n=2
        for k in range(n+1):box(fx,y0+(y1-y0)*k/n-.045,.95,.08,.09,2.4,'iron')
        for z in(.95,2.35,3.27):box(fx,y0,z,.08,y1-y0,.08,'iron')
        box(a-.0,y0,.93,1.06 if sg>0 else 1,y1-y0,.05,'iron');box(x0-1.4 if sg>0 else x0+1.3,y0-1.5,0,.1,y1-y0+3,5,'warm' if DUSK else 'sky')
        cx=x0+.02 if sg>0 else x0-.14
        for yy in(y0-.42,y1-.30):
            for j in range(6):box(cx+(.03 if j%2 else 0),yy+j*.12,.62,.12,.12,2.86,'curtain')
        box(x0+.0 if sg>0 else x0-.2,y0-.55,3.46,.2,y1-y0+1.1,.07,'dark')
    box(a,ye,0,1,RY+3-ye,RH,'wall')
if not DUSK:
    windows(0,1,[(.4,2.6),(4.0,6.2),(7.6,9.8)]);box(RX,-3,0,1,RY+5,RH,'wall')
    box(-1,RY,0,RX+2,1,RH,'wall');box(0,RY-.06,0,RX,.06,.18,'skirt');box(RX-.06,-3,0,.06,RY+3,.18,'skirt');box(0,-3,0,.06,RY+3,.18,'skirt')
    # the board, two pin boards, clock, chalk tray, teacher's desk
    box(2.35,RY-.10,1.10,4.3,.12,1.72,'frame');box(2.45,RY-.13,1.20,4.1,.08,1.52,'board');box(2.45,RY-.26,1.10,4.1,.18,.06,'frame');box(5.3,RY-.24,1.16,.24,.09,.07,'curtain');box(3.0,RY-.22,1.16,.14,.05,.03,'iron');box(3.3,RY-.22,1.16,.14,.05,.03,'iron')
    for bx,n in((.55,0),(7.05,1)):
        box(bx,RY-.09,1.25,1.45,.10,1.45,'frame');box(bx+.07,RY-.11,1.32,1.31,.06,1.31,'pin')
        for k,(px_,pz) in enumerate(((.14,.72),(.52,.80),(.90,.62),(.24,.14),(.70,.12))):box(bx+.07+px_,RY-.125,1.32+pz,.33,.02,.44,f'paper{(k+n)%3}',st=1)
    box(4.12,RY-.12,3.16,.56,.10,.56,'frame');box(4.18,RY-.14,3.22,.44,.05,.44,'iron');box(4.385,RY-.16,3.42,.03,.03,.17,'black');box(4.385,RY-.16,3.42,.12,.03,.03,'black')
    box(3.75,RY-1.75,0,1.5,.62,1.0,'spruce');box(3.65,RY-1.82,1.0,1.7,.76,.07,'oak');box(3.95,RY-1.62,1.07,.42,.30,.05,'curtain');box(3.97,RY-1.60,1.12,.38,.27,.05,'pin')
    box(.25,RY-1.2,0,.9,.7,.72,'dark');box(.42,RY-.95,.72,.55,.08,.42,'black');box(.62,RY-.92,.70,.15,.12,.08,'black')
    # right wall: door, high windows, posters
    for y0 in(3.6,8.9):box(RX-.06,y0,2.72,.1,1.7,.86,'frame');box(RX-.10,y0+.08,2.79,.1,1.54,.72,'pane2')
    box(RX-.07,4.0,1.15,.1,2.3,1.2,'frame');box(RX-.10,4.07,1.22,.1,2.16,1.06,'pin')
    for k in range(4):box(RX-.12,4.18+k*.53,1.42+(k%2)*.14,.03,.40,.52,f'paper{k%3}',st=1)
    box(RX-.08,7.1,0,.1,1.1,2.25,'frame');box(RX-.12,7.2,0,.1,.9,2.12,'spruce');box(RX-.16,7.35,1.25,.1,.6,.6,'iron')
    for i in range(3):
        for j in range(4):x=1.75+i*2.7;y=1.1+j*1.95;desk(x,y);chair(x+.05*((i*3+j)%3-1),y-.72,math.pi+.12*((i*5+j*3)%3-1))
else:
    # the other end of the room at dusk: notice board and high windows on the left, papers and shelves at the back
    box(-1,RY,0,RX+2,1,RH,'wall');windows(RX,-1,[(1.6,3.8),(5.0,7.2),(8.2,10.2)])
    ye=-3
    for y0,y1 in((-1.0,1.6),(2.0,4.6),(5.0,7.6),(8.0,10.6)):
        box(-1,ye,0,1,y0-ye,RH,'wall');box(-1,y0,0,1,y1-y0,2.75,'wall');box(-1,y0,3.62,1,y1-y0,.38,'wall');ye=y1
        for k in range(3):box(-.2,y0+(y1-y0)*k/2-.04,2.75,.09,.08,.87,'dark')
        for z in(2.72,3.58):box(-.2,y0,z,.09,y1-y0,.08,'dark')
        box(-1.3,y0-1,1.5,.1,y1-y0+2,3.5,'sky')
    box(-1,ye,0,1,RY+3-ye,RH,'wall');box(0,-3,2.52,.10,RY+3,.10,'dark');box(0,-3,0,.06,RY+3,.18,'dark');box(0,RY-.06,0,RX,.06,.18,'dark')
    box(0,.6,.92,.09,6.6,1.5,'frame');box(.02,.7,1.0,.10,6.4,1.34,'board')
    for k,(y,z) in enumerate(((1.1,.55),(1.6,.12),(2.3,.62),(2.95,.30),(3.6,.70),(3.9,.10),(4.6,.45),(5.3,.68),(5.5,.10),(6.2,.40))):box(.115,y,1.0+z,.02,.42,.54,f'paper{k%3}',st=1)
    box(.0,8.1,0,.12,1.15,2.3,'dark');box(.03,8.2,0,.13,.95,2.18,'spruce');box(.07,8.35,1.25,.13,.62,.62,'iron')
    for k,(x,z) in enumerate(((1.0,1.75),(1.55,1.55),(2.5,1.80),(3.15,1.62),(3.8,1.80),(4.45,1.60),(5.1,1.78),(5.75,1.62))):box(x,RY-.03,z,.46,.03,.62,f'paper{(k*2)%3}',st=1)
    box(1.1,RY-.5,0,5.6,.5,1.0,'books');box(1.0,RY-.55,1.0,5.8,.57,.07,'dark');box(7.0,RY-.55,0,1.4,.55,2.6,'books');box(6.92,RY-.6,2.6,1.56,.62,.07,'dark');box(6.92,RY-.57,0,.09,.58,2.6,'dark');box(8.4,RY-.57,0,.09,.58,2.6,'dark')
    box(2.0,RY-.42,1.07,.36,.30,.30,'spruce');box(4.2,RY-.44,1.07,.5,.34,.12,'curtain')
    for i in range(3):
        for j in range(4):x=2.0+i*2.5;y=.9+j*2.0;desk(x,y);chair(x+.05*((i+j)%3-1),y+.72,.12*((i*5+j*3)%3-1))
me=bpy.data.meshes.new('Room');me.from_pydata(V,[],FC);l=me.uv_layers.new(name='UV');l.data.foreach_set('uv',np.array(UV,np.float32).ravel())
for t in ML:me.materials.append(TX[t][0])
me.polygons.foreach_set('material_index',np.array(MI,np.int32));o=bpy.data.objects.new('Room',me);sc.collection.objects.link(o)
# ---------- light
def light(kind,loc,to,e,c,size=1,sy=None):
    d=bpy.data.lights.new(kind,kind);d.energy=e;d.color=c;L=bpy.data.objects.new(kind,d);sc.collection.objects.link(L);L.location=loc;L.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':d.shape='RECTANGLE';d.size=size;d.size_y=sy or size
    else:d.angle=.02
    L.visible_camera=False;return L
wd=bpy.data.worlds.new('W');sc.world=wd;wd.use_nodes=True;bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
if not DUSK:
    light('SUN',(0,0,0),(1.0,.35,-.62),5.2,(1,.90,.74))
    for y in(1.5,5.1,8.7):light('AREA',(-.15,y,2.1),(5,y,1.2),62,(1,.94,.86),2.2,2.2)
    light('AREA',(4.5,-2.4,2.8),(4.5,8,1.6),95,(1,.95,.90),7,2);bg.inputs[0].default_value=(.8,.75,.72,1);bg.inputs[1].default_value=.35
else:
    light('SUN',(0,0,0),(1.0,.30,-.42),1.0,(.74,.70,1.0))
    for y in(.3,3.3,6.3,9.3):light('AREA',(-.1,y,3.15),(4.5,y,.6),30,(.72,.70,1),2.4,.8)
    light('AREA',(9-.1,7.4,2.3),(3,8,1.2),42,(1,.80,.66),2.2,2.2);light('AREA',(4.5,-2.4,3.0),(4.5,8,1.4),62,(.80,.72,1),7,2);bg.inputs[0].default_value=(.42,.36,.62,1);bg.inputs[1].default_value=.45
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.lens=24
co.location=(5.4,-1.6,1.62) if not DUSK else(6.4,-1.3,1.66);to=Vector((4.75,11,1.72)) if not DUSK else Vector((3.55,11,1.86));co.rotation_euler=(to-co.location).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True;cam.dof.focus_distance=8.5;cam.dof.aperture_fstop=5.6
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=SP;cy.use_denoising=True;cy.max_bounces=5;cy.diffuse_bounces=4;cy.glossy_bounces=1;cy.transparent_max_bounces=6;cy.caustics_reflective=cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;sc.view_settings.view_transform='Standard';sc.view_settings.exposure=float(os.environ.get('EX','.32' if not DUSK else '.12'));r.resolution_x,r.resolution_y=W,H;r.image_settings.file_format='PNG'
if os.environ.get('TH'):r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
r.filepath=os.path.abspath(out);bpy.ops.render.render(write_still=True)
