"""Blender: a Minecraft player with a skin, solid limbs and a 3D second layer, on a see-through background.
python player.py scene K OUTDIR first last step W H samples     (picture i is i/24 s of the video)
python player.py small  OUTDIR W H samples                      the little chibi of everybody (eyes open and shut) and the title poses"""
import bpy,sys,os,math,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import numpy as np,play as PL,skins as SK
from mathutils import Matrix,Vector,Euler
D=math.radians;SMALL=sys.argv[1]=='small'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
PART={'head':((0,0),(32,0),8,8,8),'body':((16,16),(16,32),8,12,4),'ra':((40,16),(40,32),4,12,4),'la':((32,48),(48,48),4,12,4),'rl':((0,16),(0,32),4,12,4),'ll':((16,48),(0,48),4,12,4)}
PIV={'head':(0,0,24),'body':(0,0,12),'ra':(-5,0,22),'la':(5,0,22),'rl':(-1.95,0,12),'ll':(1.95,0,12)}   # x: the player's right is -x, faces -y
def sheet(who):
    """all faces of one player side by side in one picture"""
    F=SK.faces(who);n=len(F);a=np.concatenate([f for f in F],1).astype(np.float32)/255;im=bpy.data.images.new(who,64*n,64,alpha=True);im.pixels.foreach_set(a[::-1].ravel());im.pack();return im,n
def material(who):
    im,n=sheet(who);m=bpy.data.materials.new(who);m.use_nodes=True;nt=m.node_tree;b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED');t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.interpolation='Closest';mp=nt.nodes.new('ShaderNodeMapping');uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='UV';nt.links.new(uv.outputs[0],mp.inputs[0]);mp.inputs['Scale'].default_value=(1/n,1,1);nt.links.new(mp.outputs[0],t.inputs[0]);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.85;b.inputs['Specular IOR Level'].default_value=.18
    b.inputs['Subsurface Weight'].default_value=0;return m,mp,n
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
            c,r,dn,o=[np.array(q,float) for q in(c,r,dn,o)];t=lambda a,b:(a/64,1-b/64);p=[c+dn*H_,c+dn*H_+r*W_,c+r*W_,c];quad([tuple(q) for q in p],[t(u+su,v+sv+H_),t(u+su+W_,v+sv+H_),t(u+su+W_,v+sv),t(u+su,v+sv)])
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
        me=bpy.data.meshes.new(k);me.from_pydata(V,[],Fc);me.uv_layers.new(name='UV').data.foreach_set('uv',np.array(UV,np.float32).ravel());me.materials.append(m);o=bpy.data.objects.new(pf+who+' '+k,me);sc.collection.objects.link(o);O[k]=o
    return O,mp,n
def place(O,p,at=(0,0,0),yaw=0,big=1.,legs=((0,0),(0,0)),sz=1.):
    """hips are the root: the body leans from there, head and arms ride on it"""
    M0=Matrix.Translation(at)@Matrix.Rotation(D(yaw),4,'Z')@Matrix.Scale(sz,4)
    tf,ts,tw=p['torso'];hf,hs,ht=p['head'];ox,oy,oz=p['off'];T=M0@Matrix.Translation((ox,-oy,12+oz))@Matrix.Rotation(D(tw),4,'Z')@Matrix.Rotation(D(ts),4,'Y')@Matrix.Rotation(D(tf),4,'X');O['body'].matrix_world=T
    O['head'].matrix_world=T@Matrix.Translation((0,0,12))@Matrix.Rotation(D(ht-tw*.6),4,'Z')@Matrix.Rotation(D(hs),4,'Y')@Matrix.Rotation(D(hf-tf*.4),4,'X')@Matrix.Scale(big,4)
    for k,g in(('ra',-1),('la',1)):
        f,s,t=p[k];O[k].matrix_world=T@Matrix.Translation((g*(6 if not SLIM[O[k].name.split()[-2]] else 5.5),0,10))@Matrix.Rotation(D(-g*s) if abs(f)<45 else 0,4,'Y')@Matrix.Rotation(D(g*s) if abs(f)>=45 else 0,4,'Z')@Matrix.Rotation(D(-f),4,'X')@Matrix.Rotation(D(t*g),4,'Z')
    for k,(f,s),g in(('rl',legs[0],-1),('ll',legs[1],1)):O[k].matrix_world=M0@Matrix.Translation((g*1.98+ox*.4,-oy*.4,12))@Matrix.Rotation(D(-g*s),4,'Y')@Matrix.Rotation(D(-f),4,'X')
SLIM={w:SK.skin(w)[1] for w in PL.CAST}
def light(kind,to,e,c,size=20,loc=None,ang=.2):
    d=bpy.data.lights.new(kind,kind);d.energy=e;d.color=c;L=bpy.data.objects.new(kind,d);sc.collection.objects.link(L);loc=loc or(0,0,0);L.location=loc;L.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':d.size=size
    else:d.angle=ang
    return L
wd=bpy.data.worlds.new('W');sc.world=wd;wd.use_nodes=True;bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
def lights(room):
    if room=='day':light('SUN',(.75,.62,-.62),2.9,(1,.93,.82));light('SUN',(-.8,.75,-.25),.75,(1,.90,.90),ang=1.);light('SUN',(.5,-.8,-.5),1.2,(1,.95,.85));c,e=(.92,.86,.86),.72
    elif room=='dusk':light('SUN',(.70,.66,-.62),1.75,(.84,.80,1));light('SUN',(-.85,.45,-.30),1.35,(1,.80,.66),ang=.7);light('SUN',(.5,-.8,-.5),1.1,(.80,.74,1));c,e=(.70,.64,.86),.74
    else:light('SUN',(.45,.80,-.62),2.2,(1,.98,.95),ang=.8);c,e=(1,.97,.98),.92
    bg.inputs[0].default_value=(*c,1);bg.inputs[1].default_value=e
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.sensor_height=24;cam.clip_end=1000
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.use_denoising=True;cy.denoising_quality='FAST';cy.denoising_prefilter='FAST';cy.max_bounces=2;cy.diffuse_bounces=2;cy.glossy_bounces=1;cy.caustics_reflective=cy.caustics_refractive=False;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;r.film_transparent=True;r.use_persistent_data=True;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
if os.environ.get('TH'):r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
FI={'open0':0,'open1':1,'blink0':2,'blink1':3,'happy0':4,'happy1':5,'wide0':6,'wide1':7}
def aim(loc,to,lens):co.location=loc;co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.lens=lens
if not SMALL:
    K=int(sys.argv[2]);out=sys.argv[3];a,b,st,W,H,sp=[int(v) for v in sys.argv[4:10]];who=PL.CAST[PL.SC[K][0]];O,mp,n=build(who);lights(PL.SC[K][1]);r.resolution_x,r.resolution_y=W,H;cy.samples=sp;os.makedirs(out,exist_ok=True)
    r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.10,.90,0,1
    aim((0,-96,26.5),(0,0,20.6),76)
    for i in range(a,b+1,st):
        fp=f'{os.path.abspath(out)}/{i:04d}.png'
        if os.path.exists(fp):continue
        t=i/PL.FPS;place(O,PL.pose(t),at=(0,0,0),yaw=PL.YAW[K] if hasattr(PL,'YAW') else 0);e,k=PL.face(t);mp.inputs['Location'].default_value=(FI[f'{e}{k}']/n,0,0);r.filepath=fp;bpy.ops.render.render(write_still=True)
else:
    out=sys.argv[2];W,H,sp=[int(v) for v in sys.argv[3:6]];os.makedirs(out,exist_ok=True);lights('small');r.resolution_x,r.resolution_y=W,H;cy.samples=sp;aim((0,-120,24),(0,0,16.6),56)
    CH=[(PL.P((0,0,-6),(2,-4,8),(6,8,0),(6,8,0)),((0,3),(0,3))),(PL.P((2,3,6),(4,8,-6),(18,28,0),(8,30,0)),((-6,4),(10,4))),(PL.P((0,-3,4),(0,-5,-4),(28,30,0),(10,10,0)),((0,4),(0,4))),(PL.P((3,-2,-4),(6,-8,6),(96,-30,0),(12,8,0)),((2,2),(-4,4)))]
    TI=[(PL.P((0,0,0),(0,0,0),(58,-46,0),(66,-44,0)),((0,4),(0,4))),(PL.P((0,6,0),(0,10,0),(12,62,0),(8,20,0)),((-10,6),(12,8))),(PL.P((0,-4,0),(0,-6,0),(30,96,0),(10,34,0)),((0,8),(0,8))),(PL.P((0,4,0),(0,-12,0),(6,14,0),(6,118,0)),((0,3),(4,10)))]
    for i,w in enumerate(PL.CAST):
        if len(sys.argv)>6 and str(i) not in sys.argv[6]:continue
        O,mp,n=build(w)
        for q in O.values():q.hide_render=False
        p,l=CH[i];SH=.74
        for nm,(p,l),f,yw in((f'chibi{i}_a',CH[i],'open0',10),(f'chibi{i}_b',CH[i],'happy1' if i!=3 else 'blink0',10),(f'title{i}',TI[i],'open0',0)):
            place(O,p,yaw=yw,big=1.62,legs=l);mp.inputs['Location'].default_value=(FI[f]/n,0,0);r.filepath=f'{os.path.abspath(out)}/{nm}.png';bpy.ops.render.render(write_still=True)
        for q in O.values():bpy.data.objects.remove(q)
