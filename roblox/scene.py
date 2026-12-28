"""Blender: R6 rig (armature with Roblox's part names) + baseplate + camera, animated by motion.py.  python scene.py save FILE.blend | python scene.py render OUTDIR first last step w h samples"""
import bpy,sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import importlib,numpy as np;MO=importlib.import_module(os.environ.get('MOVE','motion'))
from mathutils import Matrix,Vector
mode,out=sys.argv[1:3];A=[int(x) for x in sys.argv[3:]];N=int(round(MO.DUR*MO.FPS));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=MO.FPS;sc.frame_start=1;sc.frame_end=N
B=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)));tob=lambda m:B@Matrix([list(r) for r in m])@B.inverted()   # Roblox space -> Blender space
def mat(name,col,rough=.55,spec=.35):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;return m,b
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5));grey,_=mat('Rig grey',lin('#b9babf'))
# ---------- rig: one bone per part, joints where R6 has them
arm=bpy.data.armatures.new('R6');rig=bpy.data.objects.new('R6 Rig',arm);sc.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
J={'HumanoidRootPart':((0,0,2),(0,0,2.6),None),'Torso':((0,0,2),(0,0,4),'HumanoidRootPart'),'Head':((0,0,4),(0,0,5.1),'Torso'),'Right Arm':((-1.5,0,3.5),(-1.5,0,2),'Torso'),'Left Arm':((1.5,0,3.5),(1.5,0,2),'Torso'),'Right Leg':((-.5,0,2),(-.5,0,0),'Torso'),'Left Leg':((.5,0,2),(.5,0,0),'Torso')}
for n,(h,t,p) in J.items():
    b=arm.edit_bones.new(n);b.head=h;b.tail=t
    if p:b.parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');CEN={'Torso':(0,0,3),'Head':(0,0,4.5),'Right Arm':(-1.5,0,3),'Left Arm':(1.5,0,3),'Right Leg':(-.5,0,1),'Left Leg':(.5,0,1)}
def face_img():
    s=512;im=bpy.data.images.new('face',s,s,alpha=True);y,x=np.mgrid[0:s,0:s];x=(x+.5)/s*2-1;y=(y+.5)/s*2-1;aa=lambda d,k=90:np.clip(.5-d*k,0,1);el=lambda cx,cy,rx,ry:(np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)-1)*min(rx,ry)
    r=np.hypot(x,(y-.10)*1.0);sm=np.maximum(np.abs(r-.46)-.032,(y+.13));d=np.minimum(np.minimum(el(-.27,.20,.075,.135),el(.27,.20,.075,.135)),sm)
    for s_ in(-1,1):d=np.minimum(d,np.hypot(x-s_*.398,y+.13)-.032)
    a=aa(d);p=np.zeros((s,s,4),np.float32);p[...,3]=a;p[...,:3]=.02;im.pixels.foreach_set(p.ravel());im.pack();return im
AV=None
if os.environ.get('AVATAR'):
    import avatar as AV
def tex(name,rough=.8,spec=.12):
    m,b=mat(name,(1,1,1),rough,spec);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{AV.HERE}/avatar/{name}.png');t.image.pack();t.extension='EXTEND';m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);return m
def dressed(n):
    # a block with the clothes going once round it: right side, front, left side, back; own pictures for top and bottom
    w,h,d=MO.SIZE[n];k='torso' if n=='Torso' else n.split()[1].lower();e={'torso':0,'arm':.008,'leg':.022}[k];x,y,z=w/2-min(e,.005),d/2-e,h/2-(0 if k=='torso' else .008);W=2*(w+d)
    F=[([(-x,y),(-x,-y)],0,d),([(-x,-y),(x,-y)],d,d+w),([(x,-y),(x,y)],d+w,2*d+w),([(x,y),(-x,y)],2*d+w,W)];vs=[(a,b,c) for c in(-z,z) for a,b in((-x,y),(-x,-y),(x,-y),(x,y))];fs=[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]+[(4,5,6,7),(3,2,1,0)]
    uv=[];[uv.extend([(a/W,0),(b/W,0),(b/W,1),(a/W,1)]) for _,a,b in F];uv+=[(0,1),(0,0),(1,0),(1,1)]+[(1,1),(1,0),(0,0),(0,1)]
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);l=me.uv_layers.new(name='UV')
    for i,q in enumerate(uv):l.data[i].uv=q
    o=bpy.data.objects.new(n,me)
    for q in(k,k+'_top',k+'_bottom'):o.data.materials.append(CL[q])
    for i,q in enumerate(me.polygons):q.use_smooth=True;q.material_index=max(0,i-3)
    bv=o.modifiers.new('Edge','BEVEL');bv.width=.035;bv.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def worn(name,rough,spec):
    # cap and glasses: Roblox's mesh, put where the attachment points say, on the head bone
    p,nn,uv=AV.mesh(name);M,k=AV.seat(name);p=p*k@M[:3,:3].T+M[:3,3];nn=nn@M[:3,:3].T;b=np.array(B.to_3x3());p=p@b.T;nn=nn@b.T;q,ix=np.unique(p.round(5),axis=0,return_inverse=True);ix=ix.reshape(-1,3)
    fn=np.cross(q[ix[:,1]]-q[ix[:,0]],q[ix[:,2]]-q[ix[:,0]]);fl=(fn*nn.reshape(-1,3,3).mean(1)).sum(1)<0;od=np.arange(len(p)).reshape(-1,3);od[fl]=od[fl][:,::-1];ok=np.linalg.norm(fn,axis=1)>1e-9;od=od[ok];ix=ix.ravel()[od]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in q],[],[tuple(int(a) for a in t) for t in ix]);l=me.uv_layers.new(name='UV');u=uv[od.ravel()];l.data.foreach_set('uv',np.stack([u[:,0],u[:,1]],1).astype(np.float32).ravel());me.shade_smooth();me.normals_split_custom_set([tuple(v) for v in nn[od.ravel()]]);o=bpy.data.objects.new(name,me);o.data.materials.append(tex(name,rough,spec));return o
if AV:CL={q:tex(q) for q in('torso','torso_top','torso_bottom','arm','arm_top','arm_bottom','leg','leg_top','leg_bottom')}
def part(n):
    if n=='Head':   # the classic head: a short cylinder with rounded edges
        r,h,c,S=.6,.6,.24,64;pr=[(0,-h)]+[(r-c+c*math.sin(a),-h+c-c*math.cos(a)) for a in np.linspace(0,math.pi/2,9)]+[(r-c+c*math.cos(a),h-c+c*math.sin(a)) for a in np.linspace(0,math.pi/2,9)]+[(0,h)]
        vs=[(p[0]*math.cos(2*math.pi*k/S),p[0]*math.sin(2*math.pi*k/S),p[1]) for p in pr for k in range(S)];fs=[(i*S+k,i*S+(k+1)%S,(i+1)*S+(k+1)%S,(i+1)*S+k) for i in range(len(pr)-1) for k in range(S)]
        SK=lin('#594233' if AV else '#b9babf');me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.validate();me.shade_smooth();o=bpy.data.objects.new(n,me);m,b=mat('Head',SK);nt=m.node_tree;L=nt.links;W=nt.nodes.new
        tc=W('ShaderNodeTexCoord');mp=W('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/1.2,1/1.2,1/1.2);mp.inputs['Location'].default_value=(.5,.5,.5);sx=W('ShaderNodeSeparateXYZ');cx=W('ShaderNodeCombineXYZ');im=W('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{AV.HERE}/avatar/face.png') if AV else face_img();im.image.pack();im.extension='CLIP';fr=W('ShaderNodeMath');fr.operation='LESS_THAN';fr.inputs[1].default_value=.5;mu=W('ShaderNodeMath');mu.operation='MULTIPLY';mx=W('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(*SK,1);mx.inputs[7].default_value=(.012,.012,.014,1)
        if AV:L.new(im.outputs['Color'],mx.inputs[7])
        L.new(tc.outputs['Object'],mp.inputs['Vector']);L.new(mp.outputs[0],sx.inputs[0]);L.new(sx.outputs[0],cx.inputs[0]);L.new(sx.outputs[2],cx.inputs[1]);L.new(cx.outputs[0],im.inputs[0]);L.new(sx.outputs[1],fr.inputs[0]);L.new(im.outputs['Alpha'],mu.inputs[0]);L.new(fr.outputs[0],mu.inputs[1]);L.new(mu.outputs[0],mx.inputs[0]);L.new(mx.outputs[2],b.inputs['Base Color'])
    elif AV:o=dressed(n);m=None
    else:
        x,z,y=[v/2-.012 for v in MO.SIZE[n]];me=bpy.data.meshes.new(n);me.from_pydata([(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.validate();o=bpy.data.objects.new(n,me);bv=o.modifiers.new('Edge','BEVEL');bv.width=.045;bv.segments=3;m=grey
        for p in me.polygons:p.use_smooth=True
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    if m:o.data.materials.append(m)
    return hang(o,n)
def hang(o,n):
    sc.collection.objects.link(o);o.parent=rig;o.parent_type='BONE';o.parent_bone=n;bn=arm.bones[n];o.matrix_parent_inverse=(bn.matrix_local@Matrix.Translation((0,bn.length,0))).inverted();o.matrix_basis=Matrix.Translation(CEN[n]);return o
OB={n:part(n) for n in MO.PARTS}
if AV:hang(worn('cap',.85,.1),'Head').name='Cap';hang(worn('glasses',.35,.4),'Head').name='Glasses'
# ---------- key every frame of the move on the bones
rest={n:arm.bones[n].matrix_local.copy() for n in J};last={}
FR=[MO.frame(i/MO.FPS) for i in range(N+1)]
for i,fr in enumerate(FR):
    PM={'HumanoidRootPart':rest['HumanoidRootPart']}
    for n in MO.PARTS:PM[n]=tob(fr[n])@Matrix.Translation(CEN[n]).inverted()@rest[n]
    for n in MO.PARTS:
        p=J[n][2];pb=rig.pose.bones[n];l=(rest[p].inverted()@rest[n]).inverted()@PM[p].inverted()@PM[n];q=l.to_quaternion();
        if n in last and last[n].dot(q)<0:q.negate()
        last[n]=q.copy();pb.rotation_mode='QUATERNION';pb.location=l.to_translation();pb.rotation_quaternion=q;pb.keyframe_insert('location',frame=i+1);pb.keyframe_insert('rotation_quaternion',frame=i+1)
rig.animation_data.action.name=getattr(MO,'NAME','R6 Combo')
# ---------- baseplate, sky, light
fm,b=mat('Baseplate',(.2,.2,.2),.75,.2);nt=fm.node_tree;L=nt.links;W=nt.nodes.new;bpy.ops.mesh.primitive_plane_add(size=600);bpy.context.object.name='Baseplate';bpy.context.object.data.materials.append(fm)
tc=W('ShaderNodeTexCoord');prev=None;colr=lin('#6d7686')
for size,wd,c in((1,.018,lin('#667080')),(4,.055,lin('#8b95a6'))):
    br=W('ShaderNodeTexBrick');br.offset=0
    for k,v in{'Scale':1,'Mortar Size':wd/2,'Mortar Smooth':.1,'Brick Width':size,'Row Height':size,'Bias':0}.items():br.inputs[k].default_value=v
    mp=W('ShaderNodeMapping');mp.inputs['Location'].default_value=(300.5,300.5,0);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],br.inputs['Vector']);mx=W('ShaderNodeMix');mx.data_type='RGBA'
    if prev:L.new(prev,mx.inputs[6])
    else:mx.inputs[6].default_value=(*colr,1)
    mx.inputs[7].default_value=(*c,1);L.new(br.outputs['Fac'],mx.inputs[0]);prev=mx.outputs[2]
# far away the plate fades into the sky
cd=W('ShaderNodeCameraData');mr=W('ShaderNodeMapRange');mr.inputs[1].default_value=18;mr.inputs[2].default_value=170;mr.interpolation_type='SMOOTHSTEP';L.new(cd.outputs['View Distance'],mr.inputs[0]);em=W('ShaderNodeEmission');em.inputs[0].default_value=(*lin('#cfe3f5'),1);ms=W('ShaderNodeMixShader');ou=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');L.new(prev,b.inputs['Base Color']);L.new(mr.outputs[0],ms.inputs[0]);L.new(b.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],ou.inputs[0])
wd=bpy.data.worlds.new('Sky');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;L=nt.links;W=nt.nodes.new;bg=next(n for n in nt.nodes if n.type=='BACKGROUND');tc=W('ShaderNodeTexCoord');sx=W('ShaderNodeSeparateXYZ');rp=W('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(*lin('#cfe3f5'),1);rp.color_ramp.elements[1].color=(*lin('#5e9fe6'),1);rp.color_ramp.elements[1].position=.42;L.new(tc.outputs['Generated'],sx.inputs[0]);L.new(sx.outputs[2],rp.inputs[0]);L.new(rp.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1;lp=W('ShaderNodeLightPath');ma=W('ShaderNodeMapRange');ma.inputs[3].default_value=.62;ma.inputs[4].default_value=1;L.new(lp.outputs['Is Camera Ray'],ma.inputs[0]);L.new(ma.outputs[0],bg.inputs[1])
sl=bpy.data.lights.new('Sun','SUN');sl.energy=3.7;sl.angle=.045;sl.color=(1,.955,.88);so=bpy.data.objects.new('Sun',sl);sc.collection.objects.link(so);so.rotation_euler=Vector((.55,.62,-1.0)).to_track_quat('-Z','Y').to_euler()
# ---------- camera: from the front, a little to the side; follows the hips softly
cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=50;cam.sensor_fit='VERTICAL';cam.sensor_height=36
hips=np.array([tob(f['Torso']).to_translation() for f in FR[:N]]);g=np.exp(-.5*(np.arange(-30,31)/11.)**2);g/=g.sum();smo=np.stack([np.convolve(np.concatenate([hips[-30:,k],hips[:,k],hips[:30,k]]),g,'valid') for k in range(3)],1)
for i in range(N):
    p=2*math.pi*i/N;s=smo[i];tg=Vector((s[0]*.5,s[1]*.5-.25,2.62+(s[2]-3)*.45));az=math.radians(-40+4*math.sin(p));el=math.radians(6);D=16.6-1.0*math.sin(p/2)**2;
    if hasattr(MO,'cam'):c,az,el,D=MO.cam(i/MO.FPS);tg=B.to_3x3()@Vector(c);az,el=math.radians(az),math.radians(el)
    co.location=tg+Vector((math.sin(az)*math.cos(el)*D,-math.cos(az)*math.cos(el)*D,math.sin(el)*D));q=(tg-co.location).to_track_quat('-Z','Y');co.rotation_mode='QUATERNION';co.rotation_quaternion=q;co.keyframe_insert('location',frame=i+1);co.keyframe_insert('rotation_quaternion',frame=i+1)
r=sc.render;r.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.cycles.denoising_quality='FAST';sc.cycles.denoising_prefilter='FAST';sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;r.use_persistent_data=True;r.use_motion_blur=not os.environ.get('SHARP');r.motion_blur_shutter=.4;sc.view_settings.view_transform='Standard';r.resolution_x,r.resolution_y=1080,1920;sc.cycles.samples=24;r.image_settings.file_format='PNG'
if mode=='save':sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True)
else:
    a,bb,st,w,h,sp=A;os.makedirs(out,exist_ok=True);r.resolution_x,r.resolution_y=w,h;sc.cycles.samples=sp
    if len(os.environ.get('TH',''))>0:r.threads_mode='FIXED';r.threads=int(os.environ['TH'])
    for f in range(a,bb+1,st):
        fp=f'{os.path.abspath(out)}/{f:04d}.png'
        if os.path.exists(fp):continue
        sc.frame_set(f);r.filepath=fp;bpy.ops.render.render(write_still=True)
