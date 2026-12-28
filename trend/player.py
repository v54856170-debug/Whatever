"""Blender: a Minecraft player with a skin, bending elbows and a 3D second layer, on a see-through background.
python player.py scene K OUTDIR first last step W H samples     (picture i is i/24 s of the video)
   env ROWS=.47: only the part of the picture above that height
python player.py heads  OUTDIR W H samples                      everybody's head for the text box"""
import bpy,sys,os,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,play as PL,skins as SK
from mathutils import Matrix,Vector,Euler
D=math.radians;SMALL=sys.argv[1]=='heads'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
PART={'head':((0,0),(32,0),8,8,8),'body':((16,16),(16,32),8,12,4),'ra':((40,16),(40,32),4,12,4),'la':((32,48),(48,48),4,12,4),'rl':((0,16),(0,32),4,12,4),'ll':((16,48),(0,48),4,12,4)}
PIV={'head':(0,0,24),'body':(0,0,12),'ra':(-5,0,22),'la':(5,0,22),'rl':(-1.95,0,12),'ll':(1.95,0,12)}   # x: the player's right is -x, faces -y
def sheet(who):
    a=SK.face(who)[0].astype(np.float32)/255;im=bpy.data.images.new(who,64,64,alpha=True);im.pixels.foreach_set(a[::-1].ravel());im.pack();return im
def material(who):
    im=sheet(who);m=bpy.data.materials.new(who);m.use_nodes=True;nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UV';nt.links.new(uv.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.18
    return m
REST={};EL=-4.                        # the elbow: this far below the shoulder (pixels)
def build(who,pf=''):
    px,slim=SK.skin(who);al=px[...,3]>127;m=material(who);O={}
    for k,((u,v),(ou,ov),w,h,d) in PART.items():
        if k in('ra','la') and slim:w=3
        V=[];Fc=[];UV=[];cx=PIV[k][0]*(1 if not(k in('ra','la') and slim) else 5.0/5);lo=0 if k in('head','body') else -10 if k in('ra','la') else -12;x0=-w/2+(0 if k not in('ra','la') else (.0));base=(x0,-d/2,lo)
        def quad(p,q):i=len(V);V.extend(p);Fc.append((i,i+1,i+2,i+3));UV.extend(q)
        # each side: start corner, step to the right, step down, outwards; where it is on the skin; size
        up=3 if k in('rl','ll') else 0;h-=up;X0,X1,Y0,Y1,Z0,Z1=x0,x0+w,-d/2,d/2,lo,lo+h                    # the legs start under the skirt
        S=[((X0,Y0,Z1),(1,0,0),(0,0,-1),(0,-1,0),d,d,w,h),((X0,Y1,Z1),(0,-1,0),(0,0,-1),(-1,0,0),0,d,d,h),((X1,Y0,Z1),(0,1,0),(0,0,-1),(1,0,0),d+w,d,d,h),((X1,Y1,Z1),(-1,0,0),(0,0,-1),(0,1,0),2*d+w,d,w,h),((X0,Y1,Z1),(1,0,0),(0,-1,0),(0,0,1),d,0,w,d),((X0,Y1,Z0),(1,0,0),(0,-1,0),(0,0,-1),d+w,0,w,d)]
        S=[(*q[:5],q[5]+(up if q[5]==d else 0),*q[6:]) for q in S]
        for (c,r,dn,o,su,sv,W_,H_) in S:
            c,r,dn,o=[np.array(q,float) for q in(c,r,dn,o)];t=lambda a,b:(a/64,1-b/64);cut=[0,H_] if k not in('ra','la') or H_!=12 else [0,3,4,4.5,5,5.5,6,6.5,7,7.5,8,9,12]     # the arms get rings around the elbow
            for j0,j1 in zip(cut,cut[1:]):p=[c+dn*j1,c+dn*j1+r*W_,c+dn*j0+r*W_,c+dn*j0];quad([tuple(q) for q in p],[t(u+su,v+sv+j1),t(u+su+W_,v+sv+j1),t(u+su+W_,v+sv+j0),t(u+su,v+sv+j0)])
        mid=np.array([(X0+X1)/2,(Y0+Y1)/2,(Z0+Z1)/2]);gr=(.5 if k=='head' else .36)*SK.CF[who].get('layer',1.);hf=np.array([w/2,d/2,h/2]);sc3=(hf+gr)/hf
        for (c,r,dn,o,su,sv,W_,H_) in S:
            c,r,dn,o=[np.array(q,float) for q in(c,r,dn,o)]
            for i in range(W_):
                for j in range(H_):
                    if not al[ov+sv+j,ou+su+i]:continue
                    p=[c+r*(i+a)+dn*(j+b) for a,b in((0,1),(1,1),(1,0),(0,0))];q=[mid+(z-mid)*sc3 for z in p];inn=[z-o*gr for z in q];cu=[((ou+su+i+.5)/64,1-(ov+sv+j+.5)/64)]*4;quad([tuple(z) for z in q],cu)
                    for a in range(4):   # the rim, only where the neighbour is empty
                        b=(a+1)%4;ni,nj=[(i,j+1),(i+1,j),(i,j-1),(i-1,j)][a]
                        if 0<=ni<W_ and 0<=nj<H_ and al[ov+sv+nj,ou+su+ni]:continue
                        e=[dn,r,-dn,-r][a]*(0 if 0<=ni<W_ and 0<=nj<H_ else -.012)      # at the edge of the box: a hair inwards, or it lies in the same plane as the next side
                        quad([tuple(z+e) for z in(inn[a],inn[b],q[b],q[a])],cu)
        me=bpy.data.meshes.new(k);me.from_pydata(V,[],Fc);me.uv_layers.new(name='UV').data.foreach_set('uv',np.array(UV,np.float32).ravel());me.materials.append(m);o=bpy.data.objects.new(pf+who+' '+k,me);sc.collection.objects.link(o);O[k]=o;REST[o.name]=np.array(V,np.float64)
    return O
def bend(o,th):
    """the elbow of Mine-imator (its "blocky" bend, model_shape_generate_block): the forearm turns around the middle of the arm, one pixel of it is the joint,
    and the ring in the middle of the joint is pushed out to a square corner"""
    v=REST[o.name];s=EL-v[:,2];w=np.clip(s+.5,0,1);d=math.degrees(th);d=d if d<=90 else 180-d;k=1+(np.minimum(w,1-w)*2*max(0,d)/90)**3/2.5;y,z=v[:,1]*k,s*k;q=w*th;c,n=np.cos(q),np.sin(q)
    o.data.vertices.foreach_set('co',np.stack([v[:,0]*(1+.006*w),y*c-z*n,EL-y*n-z*c],1).astype(np.float32).ravel());o.data.update()
PAL={};EYES={}
def paint(c):
    c=tuple(int(v) for v in c)
    if c not in PAL:
        m=bpy.data.materials.new('eye');m.use_nodes=True;b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');l=[((v/255+.055)/1.055)**2.4 if v>10 else v/255/12.92 for v in c];b.inputs['Base Color'].default_value=(*l,1);b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.18;PAL[c]=m
    return PAL[c]
def eyes(who,O,e):
    """the movable eyes and eyebrows, in steps like pixels.  A character's eye: mid, w, h, white, iris (colours from top to bottom), iw, ih, at (how far towards the nose), heart (light middle), lash, edge, brow, bz"""
    C=EYES.setdefault(who,SK.face(who)[1]);o=O.get('eyes')
    if o is None:
        o=bpy.data.objects.new(who+' eyes',bpy.data.meshes.new('eyes'));sc.collection.objects.link(o);O['eyes']=o
    V=[];F=[];M=[]
    def poly(p,y,c):i=len(V);V.extend((x,-4-y,z) for x,z in p);F.append(tuple(range(i,i+len(p))));M.append(tuple(int(v) for v in c))
    rc=lambda x0,x1,z0,z1,y,c:poly([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,c) if x1-x0>.01 and z1-z0>.01 else None
    def bar(x,z,w,h,ang,y,c,edge=None):
        """a small block that can be turned"""
        q=math.radians(ang);co_,si=math.cos(q),math.sin(q);P_=lambda w,h:[(x+a*w/2*co_-b*h/2*si,z+a*w/2*si+b*h/2*co_) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        if edge:poly(P_(w+.44,h+.44),y-.03,edge)
        p=P_(w,h);poly(p,y,c);i=len(V);V.extend([(a,-4-y,b) for a,b in p]+[(a,-4-y+.10,b) for a,b in p])
        for k in range(4):F.append((i+(k+1)%4,i+k,i+4+k,i+4+(k+1)%4));M.append(tuple(int(v) for v in c))
    RED=e['red']>.5
    for q in C:
        xm,zm=q['mid'];w=q['w']*(1+.06*e['wide']);out=q['out'];z0=zm-q['h']/2-.10*e['wide'];z1=zm+q['h']/2+.42*e['wide'];h=z1-z0;x0=xm-w/2;N=4;cw=w/N
        X=[x0+(i+.5)*cw for i in range(N)];u=[abs(i-(N-1)/2)/((N-1)/2) for i in range(N)];st=lambda v:round(v/.16)*.16                              # steps, not slopes
        shut=z0+h*(.36 if e['arc']>=0 else .30);bow=[e['arc']*(.46 if v<.5 else 0) for v in u];tilt=[st(e['slant']*.40*(x-xm)*out/(w/2)) for x in X]
        U=[];L_=[]
        for i in range(N):
            c_=shut+bow[i]*min(1,e['lid']*1.0);U.append(z1*(1-e['lid'])+c_*e['lid']+min(0,tilt[i])*(1-e['lid']));L_.append(z0*(1-e['lid'])+c_*e['lid']+e['low']*h*.5)
        iw,ih=q['iw']*e['size'],q['ih']*min(1.12,e['size']);ix=xm-out*q.get('at',0)+e['lx']*q.get('go',.36);iz=(z0+z1)/2+e['ly']*.4;ir=q['iris'] if e['size']>.6 else q['iris'][:1];n=len(ir)
        if e['size']<.6:iw=ih=min(iw,ih)*1.35 if q.get('white') else iw                                                                       # a tiny pupil is a square
        lash=q['lash'];T_=.48 if e['lid']>.6 else .28
        for i in range(N):
            a,b=x0+i*cw,x0+(i+1)*cw;lo,hi=L_[i],U[i];op=hi-lo>.05
            if op:
                cl=lambda p0,p1,r0,r1,y,c:rc(max(a,p0),min(b,p1),max(lo,r0),min(hi,r1),y,c)
                if q.get('white') or RED:cl(a,b,lo,hi,.030,(255,8,8) if RED else np.array(q['white'])*(1-.55*e['wide']*(max(q['white'])<246))+np.array([252,248,244])*.55*e['wide']*(max(q['white'])<246))
                if RED:cl(ix-.32,ix+.32,iz-.52,iz+.12,.040,(0,0,0));continue
                for k,c in enumerate(ir):cl(ix-iw/2,ix+iw/2,iz+ih/2-(k+1)*ih/n,iz+ih/2-k*ih/n,.040,c)
                if 'heart' in q:
                    hc,hw,hh=q['heart'];f=e['size'] if e['size']>.6 else 0;cl(ix-hw/2*f,ix+hw/2*f,iz-hh/2*f,iz+hh/2*f,.050,hc)
                if e['shine']>.02 and 'heart' not in q:
                    g=.62*e['shine'];sx=ix-iw/2+.10;cl(sx,sx+g,iz+ih/2-.22-g*1.1,iz+ih/2-.22,.052,(255,253,250));cl(ix+iw/2-.10-g*.55,ix+iw/2-.10,iz-ih/2+.22,iz-ih/2+.22+g*.55,.052,(255,240,246) if q.get('white') else (190,180,214))
            ex=.0;y=.064
            if q.get('edge'):rc(a-(.20 if i==0 else 0),b+(.20 if i==N-1 else 0),hi-T_-(.20 if e['lid']>.6 else 0),hi+.20,.020,q['edge'])
            if q.get('white') or e['lid']>.3 or q.get('edge'):rc(a-(.16 if i==0 else 0),b+(.16 if i==N-1 else 0),hi-T_*(.5 if e['lid']<.6 else 1),hi+T_*(.5 if e['lid']<.6 else 0),y,lash)
        if q.get('edge') and e['lid']<.6:rc(x0-.2,x0+w+.2,z0-.2,min(U),.018,q['edge']);rc(x0,x0+w,min(L_),min(U),.022,lash)
        if q.get('brow'):bar(xm+out*.10,zm+q['h']/2+q['bz']+e['brow']*.62-.10,q.get('bw',1.9),.42,e['slant']*17*out,q.get('by',.10)+(.5*SK.CF[who].get('layer',1.) if who!='lumpain' else 0),q['brow'],(8,6,12) if q.get('edge') else None)
    old=o.data;me=bpy.data.meshes.new('eyes');me.from_pydata(V,[],F);cs=[];ix_=[]
    for c in M:
        m=paint(c)
        if m not in cs:cs.append(m)
        ix_.append(cs.index(m))
    for m in cs:me.materials.append(m)
    if F:me.polygons.foreach_set('material_index',np.array(ix_,np.int32))
    o.data=me;bpy.data.meshes.remove(old);o.matrix_world=O['head'].matrix_world
# ---------- the skirt: blocky, four flat sides that get wider towards the hem, the pleats are stripes of pixels; short and flared like the ones of the game
NX,NY=12,6;LEVEL=[(14.02,4.14,2.14,1.),(12.9,4.54,2.54,.78),(11.8,4.94,2.94,.50),(10.7,5.36,3.36,.24),(9.6,5.78,3.78,.06),(8.6,6.16,4.16,0.)]      # height, half width, half depth, how much it follows the body instead of the hips
COL=[(0,i) for i in range(NX)]+[(1,i) for i in range(NY)]+[(2,i) for i in range(NX)]+[(3,i) for i in range(NY)]
def skirt(who):
    TONE=[(80,120,200),(62,98,178),(40,66,132)];ROW=[.93,1.0,1.03,1.0,.80];F=[];M=[]
    for c,(side,i) in enumerate(COL):
        for l in range(len(LEVEL)-1):a=c*2*len(LEVEL)+l*2;F.append((a+2,a+3,a+1,a));M.append(tuple(int(v*ROW[l]*(1+.03*((c*7+l*5)%3-1))) for v in TONE[(i+(side%2))%3]))
    me=bpy.data.meshes.new('skirt');me.from_pydata([(0,0,0)]*(len(COL)*2*len(LEVEL)),[],F);cs=[]
    for c in M:
        if paint(c) not in cs:cs.append(paint(c))
    for m in cs:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array([cs.index(paint(c)) for c in M],np.int32));o=bpy.data.objects.new(who+' skirt',me);sc.collection.objects.link(o);return o
def drape(o,T,H,sw):
    """T: the body, H: the hips, sw: how far the hem swings (sideways, to the front)"""
    T,H=np.array(T),np.array(H);V=[]
    for side,i in COL:
        n=NX if side%2==0 else NY
        for z,rx,ry,f in LEVEL:
            for e in(0,1):
                u=(i+e)/n*2-1;x,y=[(u*rx,-ry),(rx,u*ry),(-u*rx,ry),(-rx,-u*ry)][side];w=max(0,14-z)/5.4;P=np.array([x+sw[0]*w,y-sw[1]*w,z-12.,1]);V.append((f*(T@P)+(1-f)*(H@P))[:3])
    o.data.vertices.foreach_set('co',np.array(V,np.float32).ravel());o.data.update()
def bow(who):
    """the ribbon on the chest: two loops, the knot, two ends (in pixels of the body, x from the middle, z from the hips)"""
    V=[];F=[];M=[]
    def block(x,z,w,h,ang,y,d,c,taper=1.):
        q=math.radians(ang);p=[(x+a*w/2*math.cos(q)-b*h/2*(taper if a*x<0 else 1)*math.sin(q),z+a*w/2*math.sin(q)+b*h/2*(taper if a*x<0 else 1)*math.cos(q)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];i=len(V);V.extend([(a,-2-y-d,b) for a,b in p]+[(a,-2-y,b) for a,b in p]);F.append((i,i+1,i+2,i+3));M.append(c)
        for k in range(4):F.append((i+(k+1)%4,i+k,i+4+k,i+4+(k+1)%4));M.append(tuple(int(v*.8) for v in c))
    R,L,D_=(168,38,54),(196,60,74),(112,22,38)
    for g in(-1,1):
        block(g*.62,8.55,.46,2.5,g*15,.05,.14,R);block(g*1.18,9.95,1.75,1.15,g*13,.12,.22,L if g<0 else R,.45);block(g*1.42,10.0,.80,.42,g*13,.36,.01,D_,.6)
    block(0,9.85,.66,.72,0,.16,.32,R);me=bpy.data.meshes.new('bow');me.from_pydata(V,[],F);cs=[]
    for c in M:
        if paint(c) not in cs:cs.append(paint(c))
    for m in cs:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array([cs.index(paint(c)) for c in M],np.int32));o=bpy.data.objects.new(who+' bow',me);sc.collection.objects.link(o);return o
def extras(who):
    """what the girls of the game wear in their hair: lumpain is Natsuki, octoxxxy Sayori, minimummin9497 Monika, ALICEGAMERPRO27 Yuri (in pixels of the head: x to the right of the picture, y to the back, z up from the chin)"""
    V=[];F=[];M=[]
    def box(at,size,turn,c,thin=1.):
        """thin: how high the end at the knot is"""
        R=Euler([D(v) for v in turn],'XYZ').to_matrix();i=len(V)
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):V.append(tuple(Vector(at)+R@Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2*(thin if x<0 else 1)))))
        for q,k in(((0,1,3,2),.84),((4,6,7,5),.84),((0,4,5,1),1.),((2,3,7,6),.9),((1,5,7,3),1.06),((0,2,6,4),.74)):F.append(tuple(i+v for v in q));M.append(tuple(int(min(255,v*k)) for v in c))
    def ribbon(x,y,z,s,turn,c,d,tails=0,up=14):
        """a bow that faces the viewer: two loops, a knot and two ends"""
        a=D(turn)
        P_=lambda u,v,w=0:(x+u*math.cos(a)+v*math.sin(a),y+w,z-u*math.sin(a)+v*math.cos(a))
        for g in(-1,1):
            r=turn-g*up+(180 if g<0 else 0);box(P_(g*1.12*s,.26*s),(1.9*s,.62*s,1.5*s),(0,r,0),c,.42);box(P_(g*1.42*s,.30*s,-.30*s),(.86*s,.08*s,.52*s),(0,r,0),d,.6)
            if tails:box(P_(g*.62*s,-1.05*s,.1),(.52*s,.3*s,tails*s),(0,turn-g*20,0),c)
        box(P_(0,.04,-.12*s),(.72*s,.8*s,.84*s),(0,turn,0),tuple(int(v*.9) for v in c))
    girl=SK.CF[who].get('girl');RED,DR=(196,44,60),(122,20,38)
    if girl=='monika':
        W_,G=(246,243,248),(196,190,212);ribbon(0,2.4,8.5,1.55,0,W_,G)
        for g in(-1,1):box((g*4.75,4.6,5.3),(1.0,.4,6.2),(0,-g*16,0),W_)                    # the long ends hang behind the head
    if girl=='sayori':ribbon(3.75,-3.3,8.05,1.22,24,RED,DR,1.6)
    if girl=='natsuki':
        for g in(-1,1):ribbon(g*4.35,-1.2,7.55,.92,g*52,RED,DR,1.5)
        box((-2.35,-4.16,6.35),(1.9,.3,.46),(0,-24,0),RED);box((-2.35,-4.20,6.35),(.46,.3,1.2),(0,-24,0),(226,80,92))
    if girl=='yuri':
        for k in(0,1):box((3.35,-4.52,5.35-k*.86),(2.1,.32,.50),(0,10,0),[(168,128,226),(142,100,206)][k])
    if not V:return None
    me=bpy.data.meshes.new('extras');me.from_pydata(V,[],F);cs=[]
    for c in M:
        if paint(c) not in cs:cs.append(paint(c))
    for m in cs:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array([cs.index(paint(c)) for c in M],np.int32));me.validate();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(who+' extras',me);sc.collection.objects.link(o);return o
def place(O,p,at=(0,0,0),yaw=0,big=1.,legs=((0,0),(0,0)),sz=1.):
    """hips are the root: the body leans from there, head and arms ride on it"""
    M0=Matrix.Translation(at)@Matrix.Rotation(D(yaw),4,'Z')@Matrix.Scale(sz,4)
    tf,ts,tw=p['torso'];hf,hs,ht=p['head'];ox,oy,oz=p['off'];T=M0@Matrix.Translation((ox,-oy,12+oz))@Matrix.Rotation(D(tw),4,'Z')@Matrix.Rotation(D(ts),4,'Y')@Matrix.Rotation(D(tf),4,'X');O['body'].matrix_world=T
    O['head'].matrix_world=T@Matrix.Translation((0,0,12))@Matrix.Rotation(D(ht-tw*.6),4,'Z')@Matrix.Rotation(D(hs),4,'Y')@Matrix.Rotation(D(hf-tf*.4),4,'X')@Matrix.Scale(big,4)
    for k,g in(('ra',-1),('la',1)):
        U,F,mv=[np.array([v[0]*g,-v[1],v[2]],float) for v in p[k]];U/=np.linalg.norm(U);F/=np.linalg.norm(F);th=math.acos(float(np.clip(U@F,-1,1)));B=F-(F@U)*U+.04*(np.array([0,-1,0])-(-U[1])*U);B/=np.linalg.norm(B);Zv=-U;Y=-B;Xv=np.cross(Y,Zv)
        bend(O[k],th);R=Matrix(np.stack([Xv,Y,Zv],1).tolist()).to_4x4();O[k].matrix_world=T@Matrix.Translation((g*(6 if not SLIM[O[k].name.split()[-2]] else 5.5)+mv[0],mv[1],10+mv[2]))@R
    if 'bow' in O:O['bow'].matrix_world=T
    if 'acc' in O:O['acc'].matrix_world=O['head'].matrix_world
    if 'skirt' in O:drape(O['skirt'],T,M0@Matrix.Translation((ox*.55,-oy*.55,12+oz*.3)),p.get('skirt',(0,0)))
    for k,(f,s),g in(('rl',legs[0],-1),('ll',legs[1],1)):O[k].matrix_world=M0@Matrix.Translation((g*1.98+ox*.4,-oy*.4,12))@Matrix.Rotation(D(-g*s),4,'Y')@Matrix.Rotation(D(-f),4,'X')
SLIM={w:SK.skin(w)[1] for w in PL.CAST}
def light(kind,to,e,c,size=20,loc=None,ang=.2):
    d=bpy.data.lights.new(kind,kind);d.energy=e;d.color=c;L=bpy.data.objects.new(kind,d);sc.collection.objects.link(L);loc=loc or(0,0,0);L.location=loc;L.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':d.size=size
    else:d.angle=ang
    return L
wd=bpy.data.worlds.new('W');sc.world=wd;wd.use_nodes=True;bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
def lights(room):
    if room=='front':light('SUN',(.80,.50,-.62),3.6,(1,.88,.78),ang=.25);light('SUN',(.95,-.55,-.20),.9,(1,.86,.80),ang=.9);light('SUN',(-.55,.75,-.35),.95,(.94,.84,.94),ang=1.2);c,e=(.86,.76,.84),.66        # windows on the left
    elif room=='back':light('SUN',(-.80,.50,-.66),3.6,(1,.90,.80),ang=.25);light('SUN',(-.95,-.55,-.20),.9,(1,.88,.82),ang=.9);light('SUN',(.55,.75,-.35),.90,(.84,.82,1),ang=1.2);c,e=(.80,.76,.90),.64     # windows on the right
    else:light('SUN',(.45,.80,-.62),2.2,(1,.98,.95),ang=.8);c,e=(1,.97,.98),.92
    bg.inputs[0].default_value=(*c,1);bg.inputs[1].default_value=e
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.clip_end=1000
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoising_quality='FAST';cy.denoising_prefilter='FAST';cy.max_bounces=2;cy.diffuse_bounces=2;cy.glossy_bounces=1;cy.caustics_reflective=cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;r.film_transparent=True;r.use_persistent_data=True;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
if os.environ.get('TH'):r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
def aim(loc,to,lens):co.location=loc;co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
if not SMALL:
    K=int(sys.argv[2]);out=sys.argv[3];a,b,st,W,H,sp=[int(v) for v in sys.argv[4:10]];who=os.environ.get('WHO') or PL.CAST[PL.SC[K][0]];O=build(who);O['skirt']=skirt(who);O['bow']=bow(who);O['acc']=extras(who);lights(PL.SC[K][1]);r.resolution_x,r.resolution_y=W,H;cy.samples=sp;os.makedirs(out,exist_ok=True)
    r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=*{0:(.22,.79),1:(.22,.80),2:(.12,.86),3:(.22,.78),4:(.12,.86)}[K],float(os.environ.get('ROWS',0)),1
    PX=24.5;aim((0,-96,26.5),(0,0,26.5),24*PX*1.4876*96/1072);cam.shift_y=-.5+(32.5-26.5+44/PX)*PX/720      # one pixel of the skin is 24.5 pixels of the clip, the head begins 44 below the edge of the picture (room for bows)
    for i in range(a,b+1,st):
        fp=f'{os.path.abspath(out)}/{i:04d}.png'
        if os.path.exists(fp):continue
        t=i/PL.FPS;p=PL.pose(t);place(O,p,yaw=p['yaw']);eyes(who,O,PL.eyes(t,who));r.filepath=fp;bpy.ops.render.render(write_still=True)
else:
    out=sys.argv[2];W,H,sp=[int(v) for v in sys.argv[3:6]];os.makedirs(out,exist_ok=True);lights('small');r.resolution_x,r.resolution_y=W,H;cy.samples=sp;aim((0,-70,31),(0,0,28.6),84)
    for i,w in enumerate(PL.CAST):
        O=build(w);O['acc']=extras(w)
        for k,q in O.items():q.hide_render=k not in('head','acc')
        place(O,PL.P(head=(3,[-4,4,-3,5][i],0)),yaw=[13,-13,13,13][i]);eyes(w,O,PL.STICK[i]);r.filepath=f'{os.path.abspath(out)}/{w}.png';bpy.ops.render.render(write_still=True)
        for q in O.values():bpy.data.objects.remove(q)
