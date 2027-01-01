"""The village: a street of dirt path with houses, a well, a wheat field and a church tower, built on the block grid with the textures of the game; the villagers, the iron golem, the chest with honey bottles and the diamond sword.
The textures are not in this repository (they belong to Mojang): npm pack minecraft-assets@1.19.0, then MC=.../minecraft-assets/data/1.21.11 (or a link `mc` in this folder)"""
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('MC',HERE+'/mc');sys.path[:0]=[HERE,os.path.realpath(HERE+'/../tavern')]
import place as TP
from place import *
HERE=os.path.dirname(os.path.abspath(__file__));TP.OX=TP.OY=0.;UP=PX                # block (0,0,0) begins at 0,0; the whole village is lifted by one pixel, so the path is at z=0 and the grass a little higher
cam.clip_end=9000
def image_mat(key,a):
    """a material from a picture in memory (rows from the top, RGBA 0..255)"""
    k=('img',key)
    if k not in MT:
        h,w=a.shape[:2];im=bpy.data.images.new(key,w,h,alpha=True);im.pixels.foreach_set((a[::-1].astype(np.float32)/255).ravel());im.pack();im.alpha_mode='CHANNEL_PACKED';m=bpy.data.materials.new(key);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');t=N.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';L.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;b.inputs['Specular IOR Level'].default_value=.12
        if (a[...,3]<128).any():
            o=next(q for q in N if q.type=='OUTPUT_MATERIAL');s=N.new('ShaderNodeMixShader');tr=N.new('ShaderNodeBsdfTransparent');g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;L.new(t.outputs[1],g.inputs[0]);L.new(g.outputs[0],s.inputs[0]);L.new(tr.outputs[0],s.inputs[1]);L.new(b.outputs[0],s.inputs[2]);L.new(s.outputs[0],o.inputs[0])
        m['size']=[w,h];MT[k]=m
    return MT[k]
def rd(p):
    im=bpy.data.images.load(f'{MC}/{p}.png',check_existing=True);w,h=im.size;return (np.array(im.pixels[:]).reshape(h,w,-1)[::-1]*255).round()
def skin_box(F,m,at,size,uv,grow=0.,flip=False,k=1.):
    """a box of an entity: at = corner nearest to (left, front, bottom), size (w,h,d), uv = where its texture begins; flip: textures of chests are upside down"""
    w,h,d=size;u,v=uv;q=dict(u=(u+d,v,u+d+w,v+d),d=(u+d+w,v,u+2*w+d,v+d),w=(u,v+d,u+d,v+d+h),n=(u+d,v+d,u+d+w,v+d+h),e=(u+d+w,v+d,u+2*d+w,v+d+h),s=(u+2*d+w,v+d,u+2*d+2*w,v+d+h))
    if flip:                                                                     # columns of a chest: left, inside/top, outside ... its front is the last one
        q=dict(u=(u+d+w,v,u+2*w+d,v+d),d=(u+d,v,u+d+w,v+d),w=(u,v+d+h,u+d,v+d),s=(u+d,v+d+h,u+d+w,v+d),e=(u+d+w,v+d+h,u+2*d+w,v+d),n=(u+2*d+w,v+d+h,u+2*d+2*w,v+d))
    a=[(c-grow)*k for c in at];b=[(c+s+grow)*k for c,s in zip(at,(w,d,h))];F.box(a,b,m,q)
class Mob:
    """parts that turn around a point; name -> object"""
    def __init__(s,mt):s.m=mt;s.root=bpy.data.objects.new('mob',None);sc.collection.objects.link(s.root);s.p={}
    def part(s,n,piv,B):
        F=Faces()
        for at,size,uv,g in B:skin_box(F,s.m[0] if len(s.m)==1 else s.m[uv[2]] if len(uv)>2 else s.m[0],at,size,uv[:2],g)
        o=F.make(n,s.root);o.location=piv;s.p[n]=o
def villager(job):
    a=rd('entity/villager/villager').astype(float)
    for p in('type/plains','profession/'+job):
        b=rd('entity/villager/'+p).astype(float);k=b[...,3:]/255;a=np.dstack([a[...,:3]*(1-k)+b[...,:3]*k,np.maximum(a[...,3],b[...,3])])
    M=Mob([image_mat('villager '+job,a)]);M.part('body',(0,0,12),[((-4,-3,0),(8,12,6),(16,20),0),((-4,-3,-8),(8,20,6),(0,38),.5)]);H_=[((-4,-4,0),(8,10,8),(0,0),0),((-1,-6,-1),(2,4,2),(24,0),0),((-4,-4,0),(8,10,8),(32,0),.51)]
    M.part('head',(0,0,24),H_)
    if job=='farmer':
        F=Faces();m=M.m[0];F.add(m,[(-8,-8,5.2),(8,-8,5.2),(8,8,5.2),(-8,8,5.2)],(31,48,47,64));F.add(m,[(-8,8,4.9),(8,8,4.9),(8,-8,4.9),(-8,-8,4.9)],(48,48,64,64));o=F.make('rim',M.p['head'])
    M.part('arms',(0,-1,21),[((-8,-2,-6),(4,8,4),(44,22),0),((4,-2,-6),(4,8,4),(44,22),0),((-4,-2,-6),(8,4,4),(40,38),0)]);M.p['arms'].rotation_euler[0]=D(-43);M.part('ll',(2,0,12),[((-2,-2,-12),(4,12,4),(0,22),0)]);M.part('rl',(-2,0,12),[((-2,-2,-12),(4,12,4),(0,22),0)]);return M
def iron_golem():
    M=Mob([image_mat('golem',rd('entity/iron_golem/iron_golem'))]);M.part('body',(0,0,31),[((-9,-6,-10),(18,12,11),(0,40),0),((-4.5,-3,-15),(9,5,6),(0,70),.5)]);M.part('head',(0,-2,31),[((-4,-5.5,2),(8,10,8),(0,0),0),((-1,-7.5,1),(2,4,2),(24,0),0)]);M.part('ra',(0,0,31),[((-13,-3,-27.5),(4,30,6),(60,21),0)]);M.part('la',(0,0,31),[((9,-3,-27.5),(4,30,6),(60,58),0)]);M.part('rl',(-4,0,13),[((-3.5,-3,-13),(6,16,5),(37,0),0)]);M.part('ll',(5,0,13),[((-3.5,-3,-13),(6,16,5),(60,0),0)]);return M
# ---------- the chest full of honey bottles, and the sword
def chest(k=.9):
    """open, as it is carried: its front looks to the right-hand side of who carries it, the lid stands up on the other side.  The origin is the middle of its floor"""
    root=bpy.data.objects.new('chest',None);sc.collection.objects.link(root);t=rd('entity/chest/normal');m=image_mat('chest',t);F=Faces();skin_box(F,m,(-7,-7,0),(14,10,14),(0,19),0,True,k);o=F.make('box',root);o.rotation_euler[2]=D(-90)
    F=Faces();skin_box(F,m,(-7,-14,0),(14,5,14),(0,0),0,True,k);F.box([v*k for v in(-1,-15,-2)],[v*k for v in(1,-14,2)],m,{'n':(1,1,3,5),'s':(1,1,3,5),'w':(0,1,1,5),'e':(3,1,4,5),'u':(1,0,3,1),'d':(3,0,5,1)});h=bpy.data.objects.new('hinge',None);sc.collection.objects.link(h);h.parent=root;h.rotation_euler[2]=D(-90);h.location=(7*k,0,9.6*k);l=F.make('lid',h);l.rotation_euler[0]=D(-104)
    F=Faces();rn=np.random.default_rng(4);p=.50
    for a in range(3):
        for b in range(4):
            x,y=(a-1)*3.7+rn.uniform(-.3,.3),(b-1.5)*3.1+rn.uniform(-.25,.25);thing(F,'honey_bottle',(x*k,y*k,(9.4+rn.uniform(-1.8,.5)+(.9 if b==2 else 0))*k),p,rn.uniform(-28,28),rn.uniform(-7,7))
    F.make('bottles',root);return root
def thing(F,n,at,p,yaw=0.,roll=0.,e=0.):
    """an item made of little blocks (p: size of a pixel), stands on `at`, seen from the front and the back"""
    m=mat(n,folder='items',spec=.35,rough=.45,e=e);im=next(q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE');w,h=im.size;a=np.array(im.pixels[:]).reshape(h,w,4)[::-1][:16,:,3]>.4;lo=np.argwhere(a)[:,0].max();T=Faces();mid=(np.argwhere(a)[:,1].min()+np.argwhere(a)[:,1].max()+1)/2;c,s=math.cos(D(yaw)),math.sin(D(yaw));u,v=math.cos(D(roll)),math.sin(D(roll));R=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[u,0,v],[0,1,0],[-v,0,u]])
    for j,i in np.argwhere(a):
        X,Z=(i-mid)*p,(lo-j)*p;sk=''.join(q for q,(y,x) in dict(w=(j,i-1),e=(j,i+1),u=(j-1,i),d=(j+1,i)).items() if 0<=y<16 and 0<=x<16 and a[y,x]);T.box((X,-p*.6,Z),(X+p,p*.6,Z+p),m,{'*':(i+.1,j+.1,i+.9,j+.9)},sk)
    for k_,L in T.d.items():
        for P,uv in L:F.add(k_,[tuple(R@np.array(q)+np.array(at)) for q in P],uv)
def sword(p=1.06):
    """the origin is where the hand holds it, the blade points to +z, its flat side looks along x"""
    m=mat('diamond_sword',folder='items',spec=.12,rough=.7,e=.10);im=next(q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE');a=np.array(im.pixels[:]).reshape(16,16,4)[::-1][...,3]>.4;F=Faces();T=Faces();r=math.sqrt(.5)
    for j,i in np.argwhere(a):
        sk=''.join(q for q,(y,x) in dict(w=(j,i-1),e=(j,i+1),u=(j-1,i),d=(j+1,i)).items() if 0<=y<16 and 0<=x<16 and a[y,x]);T.box(((i-3)*p,-p*.55,(12-j)*p),((i-2)*p,p*.55,(13-j)*p),m,{'*':(i+.1,j+.1,i+.9,j+.9)},sk)
    for k_,L in T.d.items():
        for P,uv in L:F.add(k_,[(y,(x-z)*r,(x+z)*r) for x,y,z in P],uv)
    return F.make('sword')
# ---------- building
def stair(F,i,j,k,to,m):
    """a stair block that rises towards `to` (e w s n)"""
    x,y,z=i*BS,j*BS,k*BS;h=BS/2;F.box((x,y,z),(x+BS,y+BS,z+h),m,{'*':(0,8,16,16),'u':(0,0,16,16),'d':(0,0,16,16)});a,b=dict(e=((x+h,y),(x+BS,y+BS)),w=((x,y),(x+h,y+BS)),s=((x,y+h),(x+BS,y+BS)),n=((x,y),(x+BS,y+h)))[to];F.box((*a,z+h),(*b,z+BS),m,skip='d')
def wpane(F,i,j,k,ax,n=1):
    """a window: glass in the middle of the wall; ax: the wall runs along x or y"""
    m=mat('glass',rough=.15,spec=.6);g={'*':(0,0,16,16),'u':(0,0,16,1),'d':(0,0,16,1)};c=BS/2
    if ax=='x':F.box((i*BS,(j)*BS+c-PX,k*BS),((i+1)*BS,j*BS+c+PX,(k+n)*BS),m,{**g,'e':(0,0,1,16),'w':(0,0,1,16)})
    else:F.box((i*BS+c-PX,j*BS,k*BS),(i*BS+c+PX,(j+1)*BS,(k+n)*BS),m,{**g,'n':(0,0,1,16),'s':(0,0,1,16)})
def door(F,x,y,z,ax,turn=0.):
    """two halves, hinge at x,y"""
    G=Faces();T=3*PX
    for k,n in((0,'oak_door_bottom'),(1,'oak_door_top')):
        m=mat(n);G.box((0,0,k*BS),(BS,T,(k+1)*BS),m,{'n':(0,0,16,16),'s':(0,0,16,16),'e':(0,0,3,16),'w':(0,0,3,16),'u':(0,0,16,3),'d':(0,0,16,3)})
    a=D(turn+(90 if ax=='y' else 0));c,s=math.cos(a),math.sin(a)
    for m,L in G.d.items():
        for P,uv in L:F.add(m,[(x+p*c-q*s,y+p*s+q*c,z+r_) for p,q,r_ in P],uv)
def fence(F,i,j,z,sides='',n='oak_planks'):
    x,y=(i+.5)*BS,(j+.5)*BS;m=mat(n);F.box((x-2*PX,y-2*PX,z),(x+2*PX,y+2*PX,z+BS),m)
    for s in sides:
        for a in(6,12):
            q=dict(e=((x+2*PX,y-PX),(x+BS/2,y+PX)),w=((x-BS/2,y-PX),(x-2*PX,y+PX)),s=((x-PX,y+2*PX),(x+PX,y+BS/2)),n=((x-PX,y-BS/2),(x+PX,y-2*PX)))[s];F.box((*q[0],z+a*PX),(*q[1],z+(a+3)*PX),m)
def torch(F,x,y,z):
    m=mat('torch',e=1.6);F.box((x-PX,y-PX,z),(x+PX,y+PX,z+10*PX),m,{'*':(7,6,9,16),'u':(7,6,9,8),'d':(7,14,9,16)})
def lamp_post(F,x,y):
    i,j=int(x//BS),int(y//BS)
    for k in range(3):fence(F,i,j,k*BS)
    X,Y=(i+.5)*BS,(j+.5)*BS;F.box((X-BS/2,Y-BS/2,3*BS),(X+BS/2,Y+BS/2,4*BS),mat('black_wool'),{'*':(0,0,16,16)});[torch(F,X+a*(BS/2+PX*1.2),Y+b*(BS/2+PX*1.2),3*BS+3*PX) for a,b in((1,0),(-1,0),(0,-1))]
def box_of_flowers(F,x0,x1,y0,y1,z):
    """a flower box under a window: trapdoors around soil"""
    t=mat('oak_trapdoor');F.box((x0,y0,z+7*PX),(x1,y1,z+14*PX),t,{'*':(0,0,16,3),'u':(0,0,16,16)},'');F.box((x0+PX,y0+PX,z+14*PX),(x1-PX,y1-PX,z+14.4*PX),mat('dirt'))
    for q in range(2):plant(F,('poppy','oxeye_daisy','dandelion')[(int(x0+y0)//10+q)%3],x0+(x1-x0)*(.3+.4*q) if x1-x0>y1-y0 else (x0+x1)/2,y0+(y1-y0)*(.3+.4*q) if y1-y0>=x1-x0 else (y0+y1)/2,None,z+14*PX)
def cottage(w,F,a,b,nx,ny,ridge,wall='oak_planks',post='oak_log',roof='oak_planks',high=4):
    """walls, corner posts, a roof of stairs; ridge: the roof runs along x or y.  Doors and windows are cut afterwards"""
    w.fill((a,a+nx-1),(b,b+ny-1),(-1,-1),'cobblestone');w.fill((a,a+nx-1),(b,b+ny-1),(0,0),'cobblestone');w.fill((a,a+nx-1),(b,b+ny-1),(1,high-1),wall);w.cut((a+1,a+nx-2),(b+1,b+ny-2),(0,high-1))
    for i in(a,a+nx-1):
        for j in(b,b+ny-1):w.fill((i,i),(j,j),(0,high-1),post)
    m=mat(roof);n=(nx if ridge=='y' else ny)+2
    for q in range((n+1)//2):
        k=high-1+q
        for t in range(-1,(ny if ridge=='y' else nx)+1):
            if n%2 and q==n//2:
                i,j=(a-1+q,b+t) if ridge=='y' else(a+t,b-1+q);F.box((i*BS,j*BS,k*BS),((i+1)*BS,(j+1)*BS,(k+.5)*BS),m,{'*':(0,8,16,16),'u':(0,0,16,16),'d':(0,0,16,16)});continue
            if ridge=='y':stair(F,a-1+q,b+t,k,'e',m);stair(F,a+nx-q,b+t,k,'w',m)
            else:stair(F,a+t,b-1+q,k,'s',m);stair(F,a+t,b+ny-q,k,'n',m)
        if q:                                                                    # the gables
            for t in(0,(ny if ridge=='y' else nx)-1):
                for c in range(q+1,n-q-1):
                    i,j=(a-1+c,b+t) if ridge=='y' else(a+t,b-1+c)
                    w.set(i,j,k,wall)
def village():
    """-> clouds"""
    w=World();F=Faces();rn=np.random.default_rng(11);H={};PATH=set();NO=set()
    for j in range(-14,42):
        o=round(1.1*math.sin(j*.23)) if j>12 else 0
        for i in range(-2+o,2+o):PATH.add((i,j))
        if rn.random()<.35 and j not in(4,5,6):PATH.add(((-3 if rn.random()<.5 else 2)+o,j))
    for i in range(-4,-1):PATH|={(i,5),(i,4)} if i>-4 else {(i,5)}                   # to the door of the first house
    for i in range(2,6):PATH|={(i,q) for q in range(1,7)}                            # the place at the well
    for i in range(2,6):PATH|={(i,8),(i,7)} if i>2 else {(i,7)}                    # to the second house
    for j in range(20,27):
        for i in range(-6,6):
            if rn.random()<.93:PATH.add((i,j))                                       # the square with the bell
    for i in range(-62,46):
        for j in range(-26,92):
            d=max(0,(math.hypot(i*.9,max(0,j-22)*.72+max(0,-j-8)*1.2)-24)/16);h=int(round(min(1.,d)*(noise(i,j,6)*2.6-.4)+max(0,d-.8)**1.5*(4+5*noise(i+9,j,11))));h=max(0,h);H[i,j]=h;p=(i,j) in PATH;t='path' if p else ('hill' if d>.35 and h else 'grass') if h<17 else 'stone' if h<23 else 'snow';w.set(i,j,h-1,t)
            for q in range(2,4 if h else 2):w.set(i,j,h-q,'dirt' if h<17 else 'stone')
    # the first house on the left: the door looks to the street
    cottage(w,F,-9,4,5,6,'y');w.cut((-5,-5),(5,5),(0,1));door(F,-4*BS-PX,5*BS+2*PX,0,'y',-78);F.box((-4*BS,5*BS,0),(-3.5*BS,6*BS,BS/2),mat('cobblestone'))if 0 else None
    for j in(7,8):w.cut((-5,-5),(j,j),(1,2));[wpane(F,-5,j,k,'y') for k in(1,2)]
    box_of_flowers(F,-4*BS,-3.62*BS,7*BS,8*BS,0.);box_of_flowers(F,-4*BS,-3.62*BS,8*BS,9*BS,0.);torch(F,-4*BS+2*PX,6.5*BS,1.75*BS);w.cut((-7,-7),(4,4),(1,2));[wpane(F,-7,4,k,'x') for k in(1,2)];w.set(-4,4,0,'barrel');w.fill((-8,-6),(6,8),(0,0),'hay')
    # the second house on the right: white walls, stripped wood
    cottage(w,F,3,9,7,5,'x','white_terracotta','stripped_oak_log',high=4);w.cut((5,5),(9,9),(0,1));door(F,5*BS,9*BS+PX,0,'x');w.fill((3,9),(9,9),(3,3),'stripped_oak_log')
    for i in(4,7,8):w.cut((i,i),(9,9),(1,2) if i!=4 else(1,1));[wpane(F,i,9,k,'x') for k in((1,2) if i!=4 else(1,))]
    box_of_flowers(F,7*BS,8*BS,8.62*BS,9*BS,0.);box_of_flowers(F,8*BS,9*BS,8.62*BS,9*BS,0.);torch(F,6.5*BS,9*BS-2*PX,1.9*BS);w.set(3,8,0,'composter')
    for i in(4,6):fence(F,i,8,0)                                                 # a small roof over the door
    for i in(4,5,6):F.box((i*BS,8*BS,BS*2.5),((i+1)*BS,9*BS,BS*3),mat('oak_planks'),{'*':(0,8,16,16),'u':(0,0,16,16),'d':(0,0,16,16)})
    for i in(4,6):fence(F,i,8,BS);F.box(((i+.5)*BS-2*PX,8.5*BS-2*PX,2*BS),((i+.5)*BS+2*PX,8.5*BS+2*PX,2.5*BS),mat('oak_planks'))
    # the wheat field on the left behind the first house
    for i in range(-10,-3):
        for j in range(12,19):
            e=i in(-10,-4) or j in(12,18);w.set(i,j,-1,'oak_log' if e else 'farm');NO.add((i,j))
            if e:continue
            if i==-7:w.set(i,j,-1,'water')
            else:
                m=mat('wheat_stage7');x,y=i*BS,j*BS
                for c in(4,12):F.add(m,[(x+c*PX,y,0),(x+c*PX,y+BS,0),(x+c*PX,y+BS,BS),(x+c*PX,y,BS)],(0,0,16,16));F.add(m,[(x,y+c*PX,0),(x+BS,y+c*PX,0),(x+BS,y+c*PX,BS),(x,y+c*PX,BS)],(0,0,16,16))
    for i,j,a in((-6,19,0),(-5,19,0),(-5,19,1)):w.set(i,j,a,'hay')
    # a third and a fourth house further away, and the church with its tower
    cottage(w,F,-12,23,6,5,'x','oak_planks');w.cut((-9,-9),(23,23),(0,1));door(F,-9*BS,23*BS+PX,0,'x');[(w.cut((i,i),(23,23),(1,2)),[wpane(F,i,23,k,'x') for k in(1,2)]) for i in(-11,-7)]
    cottage(w,F,7,19,5,5,'y','cobblestone','oak_log');w.cut((9,9),(19,19),(0,1));door(F,9*BS,19*BS+PX,0,'x');w.cut((7,7),(21,21),(1,2));[wpane(F,7,21,k,'y') for k in(1,2)];[(w.cut((i,i),(19,19),(1,2)),[wpane(F,i,19,k,'x') for k in(1,2)]) for i in(8,10)]
    a,b=-3,29;w.fill((a,a+4),(b,b+4),(-1,9),'cobblestone');w.cut((a+1,a+3),(b+1,b+3),(0,8));w.cut((a+2,a+2),(b,b),(0,1));door(F,(a+2)*BS,b*BS+PX,0,'x')
    for k in(3,4,7,8):w.cut((a+2,a+2),(b,b),(k,k));wpane(F,a+2,b,k,'x')
    for i in range(5):
        for j in range(5):
            if (i in(0,4) or j in(0,4)) and (i+j)%2==0:w.set(a+i,b+j,10,'cobblestone')
    cottage(w,F,a+5,b,5,7,'y','cobblestone','oak_log','oak_planks',4);w.cut((a+7,a+7),(b,b),(1,2));[wpane(F,a+7,b,k,'x') for k in(1,2)]
    # the well, on the right (the side view is taken from there)
    a,b=6,4;w.fill((a,a+3),(b,b+3),(-1,0),'cobblestone');w.cut((a+1,a+2),(b+1,b+2),(0,0));w.fill((a+1,a+2),(b+1,b+2),(-1,-1),'water');F.add(mat('water_still',(63,118,228),rough=.1,spec=.5),[((a+1)*BS,(b+1)*BS,.7*BS),((a+3)*BS,(b+1)*BS,.7*BS),((a+3)*BS,(b+3)*BS,.7*BS),((a+1)*BS,(b+3)*BS,.7*BS)],(0,0,16,16))
    for i in(a,a+3):
        for j in(b,b+3):[fence(F,i,j,k*BS) for k in(1,2)]
    w.fill((a,a+3),(b,b+3),(3,3),'cobblestone')
    # lamps, the bell, hay, a fence
    for x,y in((-50,250),(50,330),(-70,520)):lamp_post(F,x,y)
    for i in(0,3):w.fill((i,i),(23,23),(0,1),'stone_bricks')
    F.box((20,23.4*BS,1.8*BS),(60,23.6*BS,2*BS),mat('dark_oak_planks'));g=mat('bell_side');F.box((40-4*PX,23.5*BS-4*PX,1.0*BS),(40+4*PX,23.5*BS+4*PX,1.45*BS),g,{'*':(1,0,7,7),'u':(1,0,7,6),'d':(1,0,7,6)});F.box((40-5*PX,23.5*BS-5*PX,.9*BS),(40+5*PX,23.5*BS+5*PX,1.02*BS),g,{'*':(0,7,8,9),'u':(1,0,7,6),'d':(1,0,7,6)})
    w.set(10,8,0,'pumpkin');w.set(11,8,0,'hay');w.set(11,8,1,'hay')
    for i,j,h,t in((-13,1,5,0),(-12,13,5,0),(-14,20,6,1),(12,13,5,1),(13,5,5,0),(15,18,6,0),(5,25,5,0),(-19,8,6,0),(-20,-1,5,1),(-17,15,5,0),(-11,-4,5,0),(-24,5,6,0),(-23,12,5,0),(-28,2,6,0),(-27,18,6,1),(-16,29,6,0),(-9,33,5,0),(10,33,6,0),(15,28,6,1),(20,24,6,0),(21,10,5,0),(-21,26,6,0),(-4,40,6,0),(3,44,6,0),(12,42,6,0),(-13,40,6,1),(24,36,6,0),(-26,36,6,0),(-34,8,6,0),(-35,-4,6,0),(-33,17,6,0),(-40,3,6,1),(-41,12,6,0),(18,47,6,0),(-20,48,6,0),(0,52,6,0),(8,54,6,0),(-9,52,6,0),(-14,58,6,0),(28,52,6,0)):
        k=H[i,j]
        if all((i+x,j+y) not in PATH for x in(0,) for y in(0,)):tree(w,i,j,k,h,*(('birch_log','birch_leaves') if t else('oak_log','leaves')))
    for (i,j),h in H.items():
        if (i,j,h) in w.c or (i,j) in PATH or (i,j) in NO or w.c.get((i,j,h-1)) not in('grass','hill') or math.hypot(i,j)>34 or (2<=i<=5 and 2<=j<=7):continue
        u=rn.random();x,y=(i+.5)*BS,(j+.5)*BS
        if u<.26:plant(F,'short_grass',x,y,GRASS,h*BS)
        elif u<.33:plant(F,('poppy','dandelion','oxeye_daisy','cornflower','azure_bluet')[int(rn.integers(5))],x,y,None,h*BS)
    for o in(w.make('village'),F.make('things')):o.location=(0,0,UP)
    for m in list(MT.values()):                                                      # the air outside is blue, not warm as in the hall
        if m.use_nodes:
            for q in m.node_tree.nodes:
                if q.type=='VALTORGB':q.color_ramp.elements[0].color=(.66,.82,1,1);q.color_ramp.elements[1].color=(.66,.82,1,1)
                if q.type=='MAP_RANGE':q.inputs[1].default_value=350;q.inputs[2].default_value=2200;q.inputs[4].default_value=.55
    # clouds: flat white boxes high above, as in the game
    rc=np.random.default_rng(5);C=Box();s=150.
    for i in range(-26,24):
        for j in range(-8,34):
            if noise(i+40,j+40,3.2)>.60 and abs(i)+abs(j)>4:C.box((i*s,j*s,1150),(s,s,42),(252,253,255),e=.95)
    c=C.make('clouds');c.visible_shadow=False;c.visible_diffuse=False;return c
B_.update(hill=(mat('grass_block_top',GRASS),)*3,farm=(mat('dirt'),mat('farmland_moist'),mat('dirt')),water=(mat('water_still',(63,118,228),rough=.1,spec=.5),)*3,pumpkin=(mat('pumpkin_side'),mat('pumpkin_top'),mat('pumpkin_top')),composter=(mat('composter_side'),mat('composter_ready'),mat('composter_bottom')))
def sky():
    """blue above, paler at the horizon; what shines on the village is a separate, even light"""
    N=wd.node_tree.nodes;L=wd.node_tree.links;o=next(q for q in N if q.type=='OUTPUT_WORLD');g=N.new('ShaderNodeNewGeometry');x=N.new('ShaderNodeSeparateXYZ');c=N.new('ShaderNodeValToRGB');b=N.new('ShaderNodeBackground');p=N.new('ShaderNodeLightPath');m=N.new('ShaderNodeMixShader');n=N.new('ShaderNodeMath');n.operation='MULTIPLY';n.inputs[1].default_value=-1
    L.new(g.outputs['Incoming'],x.inputs[0]);L.new(x.outputs[2],n.inputs[0]);L.new(n.outputs[0],c.inputs[0]);e=c.color_ramp.elements;f=lambda q:(*[(v/255)**2.2 for v in q],1);e[0].position=0.;e[0].color=f((192,216,255));e[1].position=.42;e[1].color=f((112,160,255));L.new(c.outputs[0],b.inputs[0]);b.inputs[1].default_value=1.05;L.new(p.outputs[0],m.inputs[0]);L.new(bg.outputs[0],m.inputs[1]);L.new(b.outputs[0],m.inputs[2]);L.new(m.outputs[0],o.inputs[0])
