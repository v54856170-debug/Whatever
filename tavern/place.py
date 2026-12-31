"""The place: a Minecraft tavern whose door opens to a meadow with a path, trees and a village house.  Built from blocks on a grid with the textures of the game itself.
The textures are not in this repository (they belong to Mojang): take them from the npm package minecraft-assets (npm pack minecraft-assets@1.19.0) and set MC=.../minecraft-assets/data/1.21.11"""
from cast import *
MC=os.environ.get('MC') or HERE+'/mc'
BS=20.;PX=BS/16;OX,OY=-3.,100.                                                 # size of a block and of one of its pixels; block (0,0,0) begins at OX,OY,0; the back wall is row j=0, the room j<0, the meadow j>0
GRASS,LEAF,BIRCH=(145,189,89),(119,171,47),(128,167,85)
MT={}
def mat(n,tint=None,e=0.,rough=.9,spec=.12,folder='blocks'):
    k=(n,tint,e,folder)
    if k in MT:return MT[k]
    im=bpy.data.images.load(f'{MC}/{folder}/{n}.png',check_existing=True);im.alpha_mode='CHANNEL_PACKED';m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');t=N.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';c=t.outputs[0]
    if tint:x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(c,x.inputs[6]);x.inputs[7].default_value=(*[(v/255)**2.2 for v in tint],1);c=x.outputs[2]
    L.new(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    if e:L.new(c,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e
    if im.channels==4 and n!='grass_block_side_overlay' or n.endswith('overlay'):
        o=next(q for q in N if q.type=='OUTPUT_MATERIAL');s=N.new('ShaderNodeMixShader');tr=N.new('ShaderNodeBsdfTransparent');g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;L.new(t.outputs[1],g.inputs[0]);L.new(g.outputs[0],s.inputs[0]);L.new(tr.outputs[0],s.inputs[1]);L.new(b.outputs[0],s.inputs[2]);L.new(s.outputs[0],o.inputs[0])
    m['size']=list(im.size);MT[k]=m;return m
class Faces:
    """collects squares per material and makes one object of them"""
    def __init__(s):s.d={}
    def add(s,m,P,uv):s.d.setdefault(m,[]).append((P,uv))
    def make(s,name,root=None):
        V=[];F=[];U=[];I=[];ms=list(s.d)
        for k,m in enumerate(ms):
            w,h=m['size']
            for P,(u0,v0,u1,v1) in s.d[m]:i=len(V);V+=P;F.append((i,i+1,i+2,i+3));U+=[(u0/w,1-v1/h),(u1/w,1-v1/h),(u1/w,1-v0/h),(u0/w,1-v0/h)];I.append(k)
        me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);u=me.uv_layers.new();u.data.foreach_set('uv',np.array(U,np.float32).ravel())
        for m in ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(I,np.int32));me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.parent=root;return o
    def box(s,a,b,tx,uv={},skip=''):
        """a box from a to b; tx: material or one per side (n s e w u d; n looks to the camera, -y); uv: piece of the texture per side in its pixels, otherwise as large as the box is"""
        (x0,y0,z0),(x1,y1,z1)=a,b;g=lambda n:tx if not isinstance(tx,dict) else tx.get(n,tx.get('*'));P=dict(n=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],s=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],w=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],e=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],u=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],d=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)])
        for n,p in P.items():
            m=g(n)
            if n in skip or m is None:continue
            w,h=[np.linalg.norm(np.subtract(p[i],p[0]))/PX for i in(1,3)];s.add(m,p,uv.get(n,uv.get('*',(0,0,w,h))))
B_={}                                                                          # what a block looks like: side, top, bottom
def kind(n):
    if n in B_:return B_[n]
    f=lambda a,b=None,c=None,**k:(mat(a,**k),mat(b or a,**k),mat(c or b or a,**k))
    if n=='grass':q=(mat('grass_block_side'),mat('grass_block_top',GRASS),mat('dirt'))
    elif n=='path':q=(mat('dirt_path_side'),mat('dirt_path_top'),mat('dirt'))
    elif n.endswith('_log'):q=f(n,n+'_top')
    elif n=='barrel':q=f('barrel_side','barrel_top','barrel_bottom')
    elif n=='bookshelf':q=f(n,'oak_planks')
    elif n=='hay':q=f('hay_block_side','hay_block_top')
    elif n=='table':q=f('crafting_table_front','crafting_table_top','oak_planks')
    elif n=='leaves':q=f('oak_leaves',tint=LEAF)
    elif n=='birch_leaves':q=f('birch_leaves',tint=BIRCH)
    else:q=f(n)
    B_[n]=q;return q
SEE={'leaves','birch_leaves'}
class World:
    def __init__(s):s.c={}
    def set(s,i,j,k,n):s.c[i,j,k]=n
    def fill(s,I,J,K_,n):
        for i in range(I[0],I[1]+1):
            for j in range(J[0],J[1]+1):
                for k in range(K_[0],K_[1]+1):s.c[i,j,k]=n
    def cut(s,I,J,K_):
        for i in range(I[0],I[1]+1):
            for j in range(J[0],J[1]+1):
                for k in range(K_[0],K_[1]+1):s.c.pop((i,j,k),None)
    def make(s,name,axis={},front={}):
        """axis: logs that lie down (x or y); front: material on the side that looks into the room"""
        F=Faces()
        for (i,j,k),n in s.c.items():
            sd,tp,bt=kind(n);a=(OX+i*BS,OY+j*BS,k*BS);b=(a[0]+BS,a[1]+BS,a[2]+BS-(BS/16 if n=='path' else 0));op=lambda *q:q in s.c and s.c[q] not in SEE and not(s.c[q]=='path' and n!='path');sk=''.join(c for c,q in dict(n=(i,j-1,k),s=(i,j+1,k),w=(i-1,j,k),e=(i+1,j,k),u=(i,j,k+1),d=(i,j,k-1)).items() if op(*q))
            tx={'*':sd,'u':tp,'d':bt};uv={'*':(0,0,16,16)};ax=axis.get((i,j,k))
            if n=='path':uv.update({q:(0,1,16,16) for q in 'nsew'})
            if ax=='x':tx={'*':sd,'e':tp,'w':tp}
            if ax=='y':tx={'*':sd,'n':tp,'s':tp}
            if (i,j,k) in front:tx[front[i,j,k][0]]=front[i,j,k][1]
            if ax=='x':F.box(a,b,tx,uv,sk+'nsud');turned(F,a,b,sd,[q for q in 'nsud' if q not in sk])
            elif ax=='y':F.box(a,b,tx,uv,sk+'ew');turned(F,a,b,sd,[q for q in 'ew' if q not in sk])
            else:F.box(a,b,tx,uv,sk)
        return F.make(name)
def turned(F,a,b,m,sides):
    """bark that runs sideways: the picture is turned by a quarter"""
    (x0,y0,z0),(x1,y1,z1)=a,b;P=dict(n=[(x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1)],s=[(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),(x0,y1,z1)],u=[(x0,y1,z1),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1)],d=[(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)],w=[(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),(x0,y0,z0)],e=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)])
    for s in sides:
        p=P[s] if s!='e' else [(x1,y1,z1),(x1,y0,z1),(x1,y0,z0),(x1,y1,z0)];F.add(m,p,(0,0,16,16))
def plant(F,n,x,y,tint=None,z=0.):
    m=mat(n,tint);h=BS*.5*.9
    for a,b in(((-h,-h),(h,h)),((-h,h),(h,-h))):F.add(m,[(x+a[0],y+a[1],z),(x+b[0],y+b[1],z),(x+b[0],y+b[1],z+BS),(x+a[0],y+a[1],z+BS)],(0,0,16,16))
def lantern(F,x,y,z,chain=1):
    """hangs from z; returns where its light is"""
    m,c=mat('lantern',e=3.2),mat('iron_chain');p=PX;zt=z-chain*p
    for i in range(math.ceil(chain/16)):
        a=z-i*BS;b=max(zt,a-BS);n=(a-b)/p
        for d in((1,1),(1,-1)):h=1.5*p*.7;F.add(c,[(x-h*d[0],y-h*d[1],b),(x+h*d[0],y+h*d[1],b),(x+h*d[0],y+h*d[1],a),(x-h*d[0],y-h*d[1],a)],(0,0,3,n))
    F.box((x-2*p,y-2*p,zt-2*p),(x+2*p,y+2*p,zt),m,{'*':(1,0,5,2),'u':(1,10,5,14),'d':(1,10,5,14)});F.box((x-3*p,y-3*p,zt-9*p),(x+3*p,y+3*p,zt-2*p),m,{'*':(0,2,6,9),'u':(0,9,6,15),'d':(0,9,6,15)});return(x,y,zt-5.5*p)
def sprite(F,n,x,y,z,s=.5,yaw=0.,folder='items'):
    """an item: every pixel is a little block; stands at x,y,z, s: size in blocks"""
    m=mat(n,folder=folder,spec=.3);im=next(q.image for q in m.node_tree.nodes if q.type=='TEX_IMAGE');w,h=im.size;a=np.array(im.pixels[:]).reshape(h,w,4)[::-1][:16,:,3]>.4;p=BS*s/16;R=np.array([[math.cos(D(yaw)),-math.sin(D(yaw)),0],[math.sin(D(yaw)),math.cos(D(yaw)),0],[0,0,1]]);lo=16-np.argwhere(a)[:,0].max()-1;T=Faces()
    for j,i in np.argwhere(a):
        X=(i-8)*p;Z=(15-j-lo)*p;sk=''.join(c for c,(u,v) in dict(w=(j,i-1),e=(j,i+1),u=(j-1,i),d=(j+1,i)).items() if 0<=u<16 and 0<=v<16 and a[u,v]);T.box((X,-p/2,Z),(X+p,p/2,Z+p),m,{'*':(i+.1,j+.1,i+.9,j+.9)},sk)
    for m_,L in T.d.items():
        for P,uv in L:F.add(m_,[tuple(R@np.array(q)+np.array([x,y,z])) for q in P],uv)
def picture(F,n,x,y,z,w,h,face='n'):
    """a painting w x h blocks, x,y,z: its lower left corner on the wall"""
    m=mat(n,folder='painting');b=mat('oak_planks');t=PX
    if face=='n':F.box((x,y-t,z),(x+w*BS,y,z+h*BS),{'n':m,'*':b},{'n':(0,0,16*w,16*h)},'s')
    if face=='e':F.box((x,y,z),(x+t,y+w*BS,z+h*BS),{'e':m,'*':b},{'e':(0,0,16*w,16*h)},'w')
    if face=='w':F.box((x-t,y,z),(x,y+w*BS,z+h*BS),{'w':m,'*':b},{'w':(0,0,16*w,16*h)},'e')
def pane(F,x0,x1,y,z0,z1):F.box((x0,y-PX,z0),(x1,y+PX,z1),mat('glass',rough=.2,spec=.5),{'*':(0,0,16,16),'u':(0,0,16,1),'d':(0,0,16,1),'e':(0,0,1,16),'w':(0,0,1,16)})
OPEN_=[(-2,0),(3.5,0),(5,3),(8,11),(12,29),(18,43),(20,48),(24,56),(28,65),(32,71),(40,77),(55,82),(60,83)]        # how far the door is open, read off the clip
def angle(f):q=np.linspace(-1.6,1.6,33);w=np.exp(-q*q/1.2);return float((np.interp(f+q,[a for a,_ in OPEN_],[b for _,b in OPEN_])*w).sum()/w.sum())
def leaf(g):
    """one oak door; g=-1 the left one, 1 the right one"""
    root=bpy.data.objects.new('hinge',None);sc.collection.objects.link(root);root.location=(OX-g*0+(-BS if g<0 else BS),OY+3*PX,0);F=Faces();x0,x1=(0,BS) if g<0 else(-BS,0)
    for k,n in enumerate(('oak_door_bottom','oak_door_top')):
        m=mat(n);A,B=((0,0,16,16),(16,0,0,16)) if g<0 else((16,0,0,16),(0,0,16,16));F.box((x0,0,k*BS),(x1,3*PX,(k+1)*BS),m,{'n':A,'s':B,'e':(0,0,3,16),'w':(0,0,3,16),'u':(0,0,16,3),'d':(0,13,16,16)},'u' if k==0 else 'd')
    F.make('door',root);return root
def noise(i,j,s,r=np.random.default_rng(8).random((64,64))):
    x,y=i/s,j/s;a,b=math.floor(x),math.floor(y);u,v=x-a,y-b;u,v=u*u*(3-2*u),v*v*(3-2*v);g=lambda p,q:r[p%64,q%64];return(g(a,b)*(1-u)+g(a+1,b)*u)*(1-v)+(g(a,b+1)*(1-u)+g(a+1,b+1)*u)*v
def tree(w,i,j,k,h,n='oak_log',lf='leaves',r=np.random.default_rng(3)):
    for q in range(h):w.set(i,j,k+q,n)
    for dz,s in((h-2,2),(h-1,2),(h,1),(h+1,1)):
        for x in range(-s,s+1):
            for y in range(-s,s+1):
                if abs(x)==s and abs(y)==s and (dz>=h or r.random()<.5):continue
                if (i+x,j+y,k+dz) not in w.c:w.set(i+x,j+y,k+dz,lf)
def meadow():
    w=World();F=Faces();rn=np.random.default_rng(6);H={};mid=lambda j:round(-.5+1.8*math.sin(max(0,j-6)*.13)*1.6)
    for j in range(1,64):
        for i in range(-13-j//2,14+j//2):
            far=max(0,(j-30)/20)+max(0,(abs(i+.5)-9)/10)*min(1,j/12);h=int(round((noise(i,j,7)*2.2-.5)*min(1.3,far)+far*far*.25));H[i,j]=h;p=-1<=i-mid(j)<=(0 if j>1 else 0) and j<34 and h<2;w.set(i,j,h-1,'path' if p else 'grass')
            for q in range(1,3):w.set(i,j,h-1-q,'dirt')
            if not p and j<30:
                x,y=OX+(i+.5)*BS,OY+(j+.5)*BS;u=rn.random()
                if u<.20:plant(F,'short_grass',x,y,GRASS,h*BS)
                elif u<.30:plant(F,('poppy','dandelion','oxeye_daisy','cornflower')[int(rn.integers(4))],x,y,None,h*BS)
    for i,j,h,b in((-10,10,5,0),(9,11,5,0),(-6,20,5,1),(12,17,6,1),(-13,19,5,0),(9,29,5,0),(-11,30,5,0),(15,30,6,0),(-18,29,6,0),(-7,38,5,0),(4,43,5,1),(12,40,6,0),(19,38,6,0),(-15,42,6,1),(8,52,6,0),(-9,52,6,0),(16,54,6,0),(-22,49,6,0),(25,49,6,0),(0,58,5,0)):
        if (i,j) in H:tree(w,i,j,H[i,j],h,*(('birch_log','birch_leaves') if b else('oak_log','leaves')))
    # a small village house beside the path
    a,b=-4,27
    for i in range(a,a+5):
        for j in range(b,b+5):H[i,j]=0;w.cut((i,i),(j,j),(0,4));w.set(i,j,-1,'cobblestone')
    w.fill((a,a+4),(b,b+4),(0,0),'cobblestone');w.fill((a,a+4),(b,b+4),(1,2),'oak_planks')
    for i in(a,a+4):
        for j in(b,b+4):w.fill((i,i),(j,j),(0,2),'oak_log')
    for q in range(3):w.fill((a-1+q,a+5-q),(b-1,b+5),(3+q,3+q),'spruce_planks')
    w.cut((a+2,a+2),(b,b),(0,1));w.set(a+2,b+1,1,'dark_oak_planks');w.set(a+2,b+1,0,'dark_oak_planks');w.cut((a,a),(b+2,b+2),(1,1))
    OUT=[w.make('meadow'),F.make('flowers')]
    # sky and clouds
    n=256;im=bpy.data.images.new('sky',4,n);t=np.linspace(0,1,n)[:,None];c=np.array([206,226,255])*(1-t)**1.6+np.array([110,164,255])*(1-(1-t)**1.6);a_=np.ones((n,4,4),np.float32);a_[...,:3]=(c/255)[:,None];im.pixels.foreach_set(a_.ravel());im.pack();m=bpy.data.materials.new('sky');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b_=next(q for q in N if q.type=='BSDF_PRINCIPLED');N.remove(b_);e=N.new('ShaderNodeEmission');tx=N.new('ShaderNodeTexImage');tx.image=im;tx.extension='EXTEND';L.new(tx.outputs[0],e.inputs[0]);e.inputs[1].default_value=1.15;L.new(e.outputs[0],next(q for q in N if q.type=='OUTPUT_MATERIAL').inputs[0]);m['size']=[4,n]
    S_=Faces();S_.add(m,[(-1800,2000,-60),(1800,2000,-60),(1800,2000,1100),(-1800,2000,1100)],(0,0,4,n));o=S_.make('sky');o.visible_shadow=False;o.visible_diffuse=False
    C=Box();rc=np.random.default_rng(21)
    for _ in range(26):
        x,y,s=rc.uniform(-900,900),rc.uniform(1500,1900),36
        for q in range(int(rc.integers(3,8))):C.box((round(x/s+rc.integers(-3,4))*s,y,560+0*q),(s*int(rc.integers(2,5)),s*int(rc.integers(1,4)),14),(250,252,255),e=1.)
    c=C.make('clouds');c.visible_shadow=False;return c,OUT
W0,W1=-4,3                                                                     # first and last column of blocks inside the room
def room():
    """the tavern as the second shot sees it: back wall with the door, side walls, beams, lanterns"""
    w=World();ax={};fr={};F=Faces();T=4
    w.fill((W0-1,W1+1),(-10,0),(-1,-1),'oak_planks')
    w.fill((W0-1,W1+1),(0,0),(0,T-1),'spruce_planks');w.fill((W0-1,W0-1),(-10,-1),(0,T-1),'spruce_planks');w.fill((W1+1,W1+1),(-10,-1),(0,T-1),'spruce_planks')
    for i in(W0-1,W1+1):w.fill((i,i),(-10,-1),(0,0),'cobblestone')
    for i in range(W0,W1+1):w.set(i,0,0,'cobblestone')
    for i in(W0,-2,1,W1):w.fill((i,i),(0,0),(0,T-1),'oak_log')
    for i in range(W0,W1+1):w.set(i,0,3,'oak_log');ax[i,0,3]='x'
    w.fill((W0-1,W1+1),(-10,0),(T,T),'dark_oak_planks')
    for j in(-2,-5,-8):
        for i in range(W0,W1+1):w.set(i,j,T-1,'dark_oak_log');ax[i,j,T-1]='x'
        for i in(W0-1,W1+1):w.fill((i,i),(j,j),(0,T-1),'oak_log')
    w.cut((-1,0),(0,0),(0,2))                                                  # the door with a window above it, and a window on each side
    for i in(-1,0):pane(F,OX+i*BS,OX+(i+1)*BS,OY+BS/2,2*BS,3*BS)
    for i in(-3,2):
        w.cut((i,i),(0,0),(1,2))
        for k in(1,2):pane(F,OX+i*BS,OX+(i+1)*BS,OY+BS/2,k*BS,(k+1)*BS)
    # furniture along the walls
    w.set(W0,-1,0,'barrel');w.set(W0,-1,1,'barrel');fr[W0,-1,1]=('n',mat('barrel_top'));fr[W0,-1,0]=('n',mat('barrel_top'));w.set(W0,-2,0,'barrel')
    w.set(W1,-1,0,'bookshelf');w.set(W1,-1,1,'bookshelf');w.set(W1,-2,0,'bookshelf');w.set(W1,-2,1,'bookshelf');w.set(W1,-3,0,'table')
    w.make('room',ax,fr)
    L=[lantern(F,OX+(i+.5)*BS,OY+(j+.5)*BS,3*BS,c) for i,j,c in((-2,-2,1),(1,-2,1))]
    picture(F,'kebab',OX+W0*BS,OY-4*BS,1.3*BS,1,1,'e')
    # the edge of the bar in front, with a few bottles on it: where the clip has its table, and the bar of the original scene
    pl=mat('dark_oak_planks');F.box((-60,-60,3.4),(60,-35.2,5.0),pl);F.box((-60,-35.6,1.),(60,-35.2,3.4),pl)
    for k,x,y,q in(('honey_bottle',-10.4,-45,8),('potion',-7.9,-44,-10),('honey_bottle',-5.4,-45.5,4)):sprite(F,k,x,y,5.0,.20,q)
    F.make('things');return L
def bar():
    """what is behind Alice in the close shot: the other end of the tavern, with barrels, shelves full of bottles, books and lanterns; everything hangs on one root, because it sinks and moves away slowly like the wall in the clip"""
    root=bpy.data.objects.new('bar',None);sc.collection.objects.link(root);w=World();ax={};fr={};F=Faces();T=5;top=mat('barrel_top')
    w.fill((-8,7),(-1,-1),(-1,T-1),'spruce_planks');w.fill((-8,7),(-7,-2),(T,T),'dark_oak_planks');w.fill((-8,7),(-7,-2),(-1,-1),'oak_planks')
    for i in(-6,-2,1,5):w.fill((i,i),(-1,-1),(0,T-1),'oak_log')
    for j in(-2,-5):
        for i in range(-8,8):w.set(i,j,T-1,'dark_oak_log');ax[i,j,T-1]='x'
    for i in(-5,-4,-3,2,3,4):
        for k in(0,1):
            if (i,k) in((-3,1),(2,1)):continue
            w.set(i,-2,k,'barrel');fr[i,-2,k]=('n',top)
    for i in(-7,6):w.fill((i,i),(-2,-2),(0,3),'bookshelf')
    for i in(-3,2):w.set(i,-2,1,'bookshelf')
    pl=mat('oak_planks');tr=mat('spruce_planks');rn=np.random.default_rng(4)
    for a,b in((-5,-2),(2,5)):
        for z in(2.02*BS,2.95*BS):
            x0,x1=OX+a*BS,OX+b*BS;y0,y1=OY-1.6*BS,OY-BS
            if z>2.5*BS:F.box((x0,y0,z-2*PX),(x1,y1,z),pl,{'n':(0,0,48,2)})
            n=8
            for q in range(n):
                k='potion honey_bottle glass_bottle honey_bottle potion bowl bread honey_bottle'.split()[int(rn.integers(8))];x=x0+(q+.5)*(x1-x0)/n;sprite(F,k,x,y0+5+rn.random()*3,z,.42 if k!='bread' else .4,float(rn.uniform(-20,20)))
    picture(F,'match',OX-BS,OY-BS,2*BS,2,2)
    L=[lantern(F,OX+(i+.5)*BS,OY+(j+.5)*BS,4*BS,c) for i,j,c in((-4,-3,3),(3,-3,3))]
    for o in(w.make('bar',ax,fr),F.make('bar things')):o.parent=root
    return root,L
