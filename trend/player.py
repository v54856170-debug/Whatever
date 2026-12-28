"""Blender: a Minecraft player with a skin, bending elbows and a 3D second layer, on a see-through background.
python player.py scene K OUTDIR first last step W H samples     (picture i is i/24 s of the video)
   env ROWS=.47: only the part of the picture above that height
python player.py heads  OUTDIR W H samples [part/parts]         everybody's head for the text box, once per expression"""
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
        X0,X1,Y0,Y1,Z0,Z1=x0,x0+w,-d/2,d/2,lo,lo+h
        S=[((X0,Y0,Z1),(1,0,0),(0,0,-1),(0,-1,0),d,d,w,h),((X0,Y1,Z1),(0,-1,0),(0,0,-1),(-1,0,0),0,d,d,h),((X1,Y0,Z1),(0,1,0),(0,0,-1),(1,0,0),d+w,d,d,h),((X1,Y1,Z1),(-1,0,0),(0,0,-1),(0,1,0),2*d+w,d,w,h),((X0,Y1,Z1),(1,0,0),(0,-1,0),(0,0,1),d,0,w,d),((X0,Y1,Z0),(1,0,0),(0,-1,0),(0,0,-1),d+w,0,w,d)]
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
    """e: lid (0 open, 1 shut), low (lower lid), arc (smile), slant (minus: sad), lx, ly (where they look), size of the iris, wide (0..1), red"""
    C=EYES.setdefault(who,SK.face(who)[1]);o=O.get('eyes')
    if o is None:
        o=bpy.data.objects.new(who+' eyes',bpy.data.meshes.new('eyes'));sc.collection.objects.link(o);O['eyes']=o
    V=[];F=[];M=[]
    def poly(p,y,c):i=len(V);V.extend((x,-4-y,z) for x,z in p);F.append(tuple(range(i,i+len(p))));M.append(c)
    rc=lambda x0,x1,z0,z1,y,c:poly([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y,c) if x1-x0>.01 and z1-z0>.01 else None
    e0=e
    for q in C:
        x,y,w,h=q['at'];x0,x1,zt,zb=x-12.,x-12.+w,16.-y,16.-y-h;xc=(x0+x1)/2;side=1 if xc>0 else -1;k=e0['wink'] if side>0 else 0;e={n:v*(1-k)+PL.HAPPY[n]*k for n,v in e0.items()} if k else e0;up=.34*e['wide'];H=zt+up-zb
        for i,row in enumerate(q['white']):          # the white, row by row like on the skin
            rc(x0,x1,zt-i-1,zt-i+(up if i==0 else 0),.012,tuple(np.array(row)+(np.array([246,240,240])-row)*(.75*e['wide'] if q.get('bright',1) else 0)))
        ov=q.get('over',0);ix,iw=q['iris']-12.,1.;ir=q['colour'];n=len(ir);t0=zt;k=e['size'];cx,cz=ix+iw/2+e['lx']*q.get('go',1.),t0-n/2+e['ly']+up*.4
        for i,c in enumerate(ir):
            z1,z0=cz+n/2*k-i*k,cz+n/2*k-(i+1)*k;c=(205,20,40) if e['red']>.5 else c;rc(max(x0-ov,cx-iw/2*k),min(x1+ov,cx+iw/2*k),max(zb-ov,z0),min(zt+up+ov*.3,z1),.024,tuple(c))
        if e['size']>1.02 or e['shine']>.02:g=.30*max(e['shine'],.6);rc(cx-iw/2*k+.12,cx-iw/2*k+.12+g,cz+n/2*k-.14-g,cz+n/2*k-.14,.036,(255,250,246))
        if e['lid']>.015 or e['low']>.015:
            g=ov*(1 if e['arc']>.1 else .35)+.03;X=np.array([x0-g,x0-g+(x1-x0+2*g)/3,x1+g-(x1-x0+2*g)/3,x1+g]);tri=np.array([0,1,1,0.]);sl=e['slant']*side*(X-xc)*.5;zU=zt+up-e['lid']*H+sl+e['arc']*tri;zL=zb+e['low']*H+e['arc']*tri;T_=q.get('line',.30);shut=zU-zL<T_;zU=np.where(shut,zL+T_,zU);zU=np.clip(zU,zb+.02,zt+up+.02);zL=np.clip(zL,zb-.02,zt+up);lid,lash=q['lid'],q['lash']
            for a_ in range(3):
                b_=a_+1;top=zt+up+.03
                if e['lid']>.015:
                    poly([(X[a_],zU[a_]),(X[b_],zU[b_]),(X[b_],top),(X[a_],top)],.052,tuple(lid[0]))
                    t_=T_;poly([(X[a_],zU[a_]-t_),(X[b_],zU[b_]-t_),(X[b_],zU[b_]),(X[a_],zU[a_])],.062,tuple(lash))
                if e['low']>.015:poly([(X[a_],zb-.02),(X[b_],zb-.02),(X[b_],zL[b_]),(X[a_],zL[a_])],.042,tuple(lid[1]))
    old=o.data;me=bpy.data.meshes.new('eyes');me.from_pydata(V,[],F);cs=[];ix_=[]
    for c in M:
        m=paint(c)
        if m not in cs:cs.append(m)
        ix_.append(cs.index(m))
    for m in cs:me.materials.append(m)
    if F:me.polygons.foreach_set('material_index',np.array(ix_,np.int32))
    o.data=me;bpy.data.meshes.remove(old);o.matrix_world=O['head'].matrix_world
def place(O,p,at=(0,0,0),yaw=0,big=1.,legs=((0,0),(0,0)),sz=1.):
    """hips are the root: the body leans from there, head and arms ride on it"""
    M0=Matrix.Translation(at)@Matrix.Rotation(D(yaw),4,'Z')@Matrix.Scale(sz,4)
    tf,ts,tw=p['torso'];hf,hs,ht=p['head'];ox,oy,oz=p['off'];T=M0@Matrix.Translation((ox,-oy,12+oz))@Matrix.Rotation(D(tw),4,'Z')@Matrix.Rotation(D(ts),4,'Y')@Matrix.Rotation(D(tf),4,'X');O['body'].matrix_world=T
    O['head'].matrix_world=T@Matrix.Translation((0,0,12))@Matrix.Rotation(D(ht-tw*.6),4,'Z')@Matrix.Rotation(D(hs),4,'Y')@Matrix.Rotation(D(hf-tf*.4),4,'X')@Matrix.Scale(big,4)
    for k,g in(('ra',-1),('la',1)):
        U,F,mv=[np.array([v[0]*g,-v[1],v[2]],float) for v in p[k]];U/=np.linalg.norm(U);F/=np.linalg.norm(F);th=math.acos(float(np.clip(U@F,-1,1)));B=F-(F@U)*U+.04*(np.array([0,-1,0])-(-U[1])*U);B/=np.linalg.norm(B);Zv=-U;Y=-B;Xv=np.cross(Y,Zv)
        bend(O[k],th);R=Matrix(np.stack([Xv,Y,Zv],1).tolist()).to_4x4();O[k].matrix_world=T@Matrix.Translation((g*(6 if not SLIM[O[k].name.split()[-2]] else 5.5)+mv[0],mv[1],10+mv[2]))@R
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
    K=int(sys.argv[2]);out=sys.argv[3];a,b,st,W,H,sp=[int(v) for v in sys.argv[4:10]];who=os.environ.get('WHO') or PL.CAST[PL.SC[K][0]];O=build(who);lights(PL.SC[K][1]);r.resolution_x,r.resolution_y=W,H;cy.samples=sp;os.makedirs(out,exist_ok=True)
    r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.10,.90,float(os.environ.get('ROWS',0)),1
    aim((0,-96,26.5),(0,0,20.6),76)
    for i in range(a,b+1,st):
        fp=f'{os.path.abspath(out)}/{i:04d}.png'
        if os.path.exists(fp):continue
        t=i/PL.FPS;place(O,PL.pose(t),at=(0,0,0),yaw=PL.YAW[K] if hasattr(PL,'YAW') else 0);eyes(who,O,PL.eyes(t,who));r.filepath=fp;bpy.ops.render.render(write_still=True)
else:
    out=sys.argv[2];W,H,sp=[int(v) for v in sys.argv[3:6]];os.makedirs(out,exist_ok=True);lights('small');r.resolution_x,r.resolution_y=W,H;cy.samples=sp;aim((0,-70,31),(0,0,28.0),100)
    part=[int(v) for v in(sys.argv[6].split('/') if len(sys.argv)>6 else(0,1))]
    for i,w in enumerate(PL.CAST):
        O=build(w)
        for k,q in O.items():q.hide_render=k!='head'
        place(O,PL.P((0,0,0),(3,[-4,4,-3,5][i],0)),yaw=[13,-13,13,13][i])
        for j,(nm,e) in enumerate(sorted(PL.head_pictures(i).items())):
            fp=f'{os.path.abspath(out)}/{nm}.png'
            if j%part[1]!=part[0] or os.path.exists(fp):continue
            eyes(w,O,e);r.filepath=fp;bpy.ops.render.render(write_still=True)
        for q in O.values():bpy.data.objects.remove(q)
