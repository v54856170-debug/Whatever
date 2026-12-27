"""Blender: put walk.glb on a grey baseplate, light it, render. python scene.py walk.glb out.blend outdir [frames e.g. 1,8 or 1-15] [w h samples]"""
import bpy,sys,os,math
from mathutils import Vector
glb,blend,out,frames=sys.argv[1:5];W,H,SPP=[int(v) for v in(sys.argv[5:8] or(1920,1080,48))];FPS=30
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=FPS
bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb))
objs=list(bpy.context.scene.objects);rig=bpy.data.objects.new('Character',None);sc.collection.objects.link(rig)
for o in objs:
    if o.parent is None:o.parent=rig
# loop the walk forever, whatever length is rendered
def curves(a):
    if hasattr(a,'fcurves') and len(getattr(a,'fcurves',[])):return list(a.fcurves)
    return[f for l in a.layers for st in l.strips for b in st.channelbags for f in b.fcurves]
off=min(a.frame_range[0] for a in bpy.data.actions)
for a in bpy.data.actions:
    for f in curves(a):
        for k in f.keyframe_points:k.co.x+=1-off;k.handle_left.x+=1-off;k.handle_right.x+=1-off
        f.modifiers.new('CYCLES')
# skin: crisp pixels, matte
for m in bpy.data.materials:
    if not m.use_nodes:continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE':n.interpolation='Closest'
        if n.type=='BSDF_PRINCIPLED':n.inputs['Roughness'].default_value=1;n.inputs['Specular IOR Level'].default_value=0;n.inputs['Metallic'].default_value=0
for m in list(bpy.data.materials):
    if not m.use_nodes:continue
    n=m.node_tree.nodes;l=m.node_tree.links;t=next((k for k in n if k.type=='TEX_IMAGE'),None);o=next(k for k in n if k.type=='OUTPUT_MATERIAL')
    if not t or not o.inputs['Surface'].links:continue
    src=o.inputs['Surface'].links[0].from_socket;ge=n.new('ShaderNodeNewGeometry');e=n.new('ShaderNodeEmission');e.inputs['Strength'].default_value=.3;x=n.new('ShaderNodeMixShader')
    l.new(t.outputs['Color'],e.inputs['Color']);l.new(ge.outputs['Backfacing'],x.inputs[0]);l.new(src,x.inputs[1]);l.new(e.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs['Surface'])
sc.frame_set(1);bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(c) for o in objs if o.type=='MESH' for c in o.bound_box];h=max(p.z for p in pts)-min(p.z for p in pts);print('height',round(h,3),'y range',round(min(p.y for p in pts),2),round(max(p.y for p in pts),2))
K=2.0/2.0;U=1/16      # model is 32 px = 2 units tall
# baseplate: tiles with thin grooves, sliding under the feet (exactly 2 tiles per stride)
stride=4*12*U*math.sin(math.radians(31));TILE=stride/2
bpy.ops.mesh.primitive_plane_add(size=240);fl=bpy.context.object;fl.name='Baseplate';mt=bpy.data.materials.new('Baseplate');mt.use_nodes=True;fl.data.materials.append(mt);nt=mt.node_tree;N=nt.nodes;L=nt.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.25
tc=N.new('ShaderNodeTexCoord');br=N.new('ShaderNodeTexBrick');br.offset=0;br.squash=1;L.new(tc.outputs['Object'],br.inputs['Vector'])
for k,v in{'Scale':1,'Mortar Size':.006,'Mortar Smooth':.3,'Brick Width':TILE,'Row Height':TILE,'Bias':0}.items():br.inputs[k].default_value=v
br.inputs['Color1'].default_value=br.inputs['Color2'].default_value=(.55,.555,.585,1);br.inputs['Mortar'].default_value=(.29,.31,.37,1)
ck=N.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=1/TILE;ck.inputs['Color1'].default_value=(1,1,1,1);ck.inputs['Color2'].default_value=(.93,.93,.94,1);L.new(tc.outputs['Object'],ck.inputs['Vector'])
mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=1;L.new(br.outputs['Color'],mx.inputs[6]);L.new(ck.outputs['Color'],mx.inputs[7]);
# distance haze so the plate melts into the sky
cd=N.new('ShaderNodeCameraData');mr=N.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs['From Min'].default_value=7;mr.inputs['From Max'].default_value=34;L.new(cd.outputs['View Distance'],mr.inputs['Value'])
HAZE=(.735,.855,.935,1);em=N.new('ShaderNodeEmission');em.inputs['Color'].default_value=HAZE;ms=N.new('ShaderNodeMixShader');L.new(mx.outputs[2],b.inputs['Base Color']);L.new(mr.outputs['Result'],ms.inputs[0]);L.new(b.outputs[0],ms.inputs[1]);L.new(em.outputs[0],ms.inputs[2]);om=next(n for n in N if n.type=='OUTPUT_MATERIAL');L.new(ms.outputs[0],om.inputs['Surface'])
fl.location.z=-.002;fl.location.y=0;fl.keyframe_insert('location',frame=1);fl.location.y=stride;fl.keyframe_insert('location',frame=1+FPS)
for f in curves(fl.animation_data.action):
    for k in f.keyframe_points:k.interpolation='LINEAR'
    f.extrapolation='LINEAR'
# sky gradient: seen by camera, softer light for everything else
w=bpy.data.worlds.new('Sky');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;n.clear();g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');rp=n.new('ShaderNodeValToRGB');bg=n.new('ShaderNodeBackground');wo=n.new('ShaderNodeOutputWorld');mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=-1
l.new(g.outputs['Incoming'],sp.inputs[0]);l.new(sp.outputs['Z'],mu.inputs[0]);l.new(mu.outputs[0],rp.inputs[0]);l.new(rp.outputs[0],bg.inputs[0]);lp=n.new('ShaderNodeLightPath');b2=n.new('ShaderNodeBackground');b2.inputs[0].default_value=(.80,.86,1,1);b2.inputs[1].default_value=.62;sx=n.new('ShaderNodeMixShader');l.new(lp.outputs['Is Camera Ray'],sx.inputs[0]);l.new(b2.outputs[0],sx.inputs[1]);l.new(bg.outputs[0],sx.inputs[2]);l.new(sx.outputs[0],wo.inputs[0]);rp.color_ramp.elements[0].color=HAZE;rp.color_ramp.elements[0].position=.0;rp.color_ramp.elements[1].color=(.24,.47,.90,1);rp.color_ramp.elements[1].position=.24;bg.inputs[1].default_value=1
sd=bpy.data.lights.new('Sun','SUN');sd.energy=3.1;sd.angle=math.radians(7);sd.color=(1,.95,.87);so=bpy.data.objects.new('Sun',sd);sc.collection.objects.link(so)
# which way does the character face?  Blockbench north (-z) becomes +y in Blender
face=1;so.rotation_euler=Vector((.62,-.74*face,-.86)).to_track_quat('-Z','Y').to_euler()
cd=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cd);sc.collection.objects.link(co);sc.camera=co;cd.lens=50;cd.sensor_width=36;co.location=(3.72,4.95*face,1.5);co.rotation_euler=(Vector((0,0,1.0))-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=SPP;c.use_denoising=True;c.max_bounces=4;c.diffuse_bounces=2;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;sc.render.use_persistent_data=True;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.2
sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='PNG'
if blend!='-':
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend))
os.makedirs(out,exist_ok=True)
fr=range(int(frames.split('-')[0]),int(frames.split('-')[1])+1) if '-' in frames else[int(v) for v in frames.split(',') if v]
import time
for f in fr:
    t=time.time();sc.frame_set(f);sc.render.filepath=os.path.join(os.path.abspath(out),f'{f:04d}.png');bpy.ops.render.render(write_still=True);print('frame',f,round(time.time()-t,1),'s',flush=True)
