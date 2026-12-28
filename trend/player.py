"""Blender: a Minecraft player with a skin, bending elbows and a 3D second layer, on a see-through background.
python player.py scene K OUTDIR first last step W H samples     (picture i is i/24 s of the video)
python player.py heads  OUTDIR W H samples                      everybody's head for the text box, once per face"""
import bpy,sys,os,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,play as PL,skins as SK
from mathutils import Matrix,Vector,Euler
D=math.radians;SMALL=sys.argv[1]=='heads'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
PART={'head':((0,0),(32,0),8,8,8),'body':((16,16),(16,32),8,12,4),'ra':((40,16),(40,32),4,12,4),'la':((32,48),(48,48),4,12,4),'rl':((0,16),(0,32),4,12,4),'ll':((16,48),(0,48),4,12,4)}
PIV={'head':(0,0,24),'body':(0,0,12),'ra':(-5,0,22),'la':(5,0,22),'rl':(-1.95,0,12),'ll':(1.95,0,12)}   # x: the player's right is -x, faces -y
def sheet(who):
    """all faces of one player side by side in one picture"""
    F=SK.faces(who);n=len(F);a=np.concatenate([f for f in F],1).astype(np.float32)/255;im=bpy.data.images.new(who,64*n,64,alpha=True);im.pixels.foreach_set(a[::-1].ravel());im.pack();return im,n
def material(who):
    im,n=sheet(who);m=bpy.data.materials.new(who);m.use_nodes=True;nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';mp=nt.nodes.new('ShaderNodeMapping');uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UV';nt.links.new(uv.outputs[0],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/n,1,1);nt.links.new(mp.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.18
    b.inputs['Subsurface Weight'].default_value=0;return m,mp,n
REST={};EL=-4.                        # the elbow: this far below the shoulder (pixels)
def build(who,pf=''):
    px,slim=SK.skin(who);al=px[...,3]>127;m,mp,n=material(who);O={}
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
        mid=np.array([(X0+X1)/2,(Y0+Y1)/2,(Z0+Z1)/2]);gr=.5 if k=='head' else .36;hf=np.array([w/2,d/2,h/2]);sc3=(hf+gr)/hf
        for (c,r,dn,o,su,sv,W_,H_) in S:
            c,r,dn,o=[np.array(q,float) for q in(c,r,dn,o)]
            for i in range(W_):
                for j in range(H_):
                    if not al[ov+sv+j,ou+su+i]:continue
                    p=[c+r*(i+a)+dn*(j+b) for a,b in((0,1),(1,1),(1,0),(0,0))];q=[mid+(z-mid)*sc3 for z in p];inn=[z-o*gr for z in q];cu=[((ou+su+i+.5)/64,1-(ov+sv+j+.5)/64)]*4;quad([tuple(z) for z in q],cu)
                    for a in range(4):   # the rim, only where the neighbour is empty
                        b=(a+1)%4;ni,nj=[(i,j+1),(i+1,j),(i,j-1),(i-1,j)][a]
                        if 0<=ni<W_ and 0<=nj<H_ and al[ov+sv+nj,ou+su+ni]:continue
                        quad([tuple(inn[a]),tuple(inn[b]),tuple(q[b]),tuple(q[a])],cu)
        me=bpy.data.meshes.new(k);me.from_pydata(V,[],Fc);me.uv_layers.new(name='UV').data.foreach_set('uv',np.array(UV,np.float32).ravel());me.materials.append(m);o=bpy.data.objects.new(pf+who+' '+k,me);sc.collection.objects.link(o);O[k]=o;REST[o.name]=np.array(V,np.float64)
    return O,mp,n
def bend(o,th):
    """the forearm turns to the front of the arm by th: a clean fold inside, a slightly cut block corner outside"""
    v=REST[o.name];y,s=v[:,1],EL-v[:,2];T=math.tan(th/2);ex=np.maximum(y,0)*min(T,1.05)*.60;up=np.where(y<0,np.minimum(s,y*T),s+ex*np.clip((s+2)/2,0,1));lo=np.where(y<0,np.maximum(s,-y*T),s-ex*np.clip((2-s)/2,0,1));c,n=math.cos(th),math.sin(th)
    A=np.stack([y,EL-up],1);B=np.stack([y*c-lo*n,EL-y*n-lo*c],1);k=np.where(np.abs(s)<1e-6,.5,(s>0)*1.)[:,None];q=A*(1-k)+B*k;o.data.vertices.foreach_set('co',np.stack([v[:,0],q[:,0],q[:,1]],1).astype(np.float32).ravel());o.data.update()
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
FI={'open0':0,'open1':1,'blink0':2,'blink1':3,'happy0':4,'happy1':5,'wide0':6,'wide1':7}
def aim(loc,to,lens):co.location=loc;co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
if not SMALL:
    K=int(sys.argv[2]);out=sys.argv[3];a,b,st,W,H,sp=[int(v) for v in sys.argv[4:10]];who=os.environ.get('WHO') or PL.CAST[PL.SC[K][0]];O,mp,n=build(who);lights(PL.SC[K][1]);r.resolution_x,r.resolution_y=W,H;cy.samples=sp;os.makedirs(out,exist_ok=True)
    r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.10,.90,0,1
    aim((0,-96,26.5),(0,0,20.6),76)
    for i in range(a,b+1,st):
        fp=f'{os.path.abspath(out)}/{i:04d}.png'
        if os.path.exists(fp):continue
        t=i/PL.FPS;place(O,PL.pose(t),at=(0,0,0),yaw=PL.YAW[K] if hasattr(PL,'YAW') else 0);e,k=PL.face(t);mp.inputs['Location'].default_value=(FI[f'{e}{k}']/n,0,0);r.filepath=fp;bpy.ops.render.render(write_still=True)
else:
    out=sys.argv[2];W,H,sp=[int(v) for v in sys.argv[3:6]];os.makedirs(out,exist_ok=True);lights('small');r.resolution_x,r.resolution_y=W,H;cy.samples=sp;aim((0,-70,31),(0,0,28.0),100)
    for i,w in enumerate(PL.CAST):
        O,mp,n=build(w)
        for k,q in O.items():q.hide_render=k!='head'
        place(O,PL.P((0,0,0),(3,[-4,4,-3,5][i],0)),yaw=[13,-13,13,13][i])
        for f in FI:mp.inputs['Location'].default_value=(FI[f]/n,0,0);r.filepath=f'{os.path.abspath(out)}/head{i}_{f}.png';bpy.ops.render.render(write_still=True)
        for q in O.values():bpy.data.objects.remove(q)
