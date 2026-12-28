"""Writes the move as a file for Roblox Studio: a plain R6 rig with the animation inside. python studio.py OUT.rbxmx   MOVE=run AVATAR=1 python studio.py OUT.rbxmx   (the file is read back and compared with the original move)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import importlib,numpy as np,xml.etree.ElementTree as ET;MO=importlib.import_module(os.environ.get('MOVE','motion'));AV=os.environ.get('AVATAR')
out=sys.argv[1];NAME=getattr(MO,'NAME','R6 Combo')
# the animations in the file: name, pictures, loops, pose at picture i. A run stays on the spot (the game moves the character)
SEQ=getattr(MO,'SEQ',[(NAME,round(MO.DUR*MO.FPS),True,lambda i:MO.frame(i/MO.FPS))]);MAIN=SEQ[0][0]
C=lambda x,y,z,*r:np.block([[np.array(r,float).reshape(3,3),np.array([[x],[y],[z]],float)],[np.zeros((1,3)),np.ones((1,1))]]);a=(-1,0,0,0,0,1,0,1,0);r=(0,0,1,0,1,0,-1,0,0);l=(0,0,-1,0,1,0,1,0,0)
# the joints every R6 character has: name, from, to, C0, C1
J=[('RootJoint','HumanoidRootPart','Torso',C(0,0,0,*a),C(0,0,0,*a)),('Neck','Torso','Head',C(0,1,0,*a),C(0,-.5,0,*a)),('Right Shoulder','Torso','Right Arm',C(1,.5,0,*r),C(-.5,.5,0,*r)),('Left Shoulder','Torso','Left Arm',C(-1,.5,0,*l),C(.5,.5,0,*l)),('Right Hip','Torso','Right Leg',C(1,-1,0,*r),C(.5,1,0,*r)),('Left Hip','Torso','Left Leg',C(-1,-1,0,*l),C(-.5,1,0,*l))]
POS={'HumanoidRootPart':(0,3,0),'Torso':(0,3,0),'Head':(0,4.5,0),'Right Arm':(1.5,3,0),'Left Arm':(-1.5,3,0),'Right Leg':(.5,1,0),'Left Leg':(-.5,1,0)};SIZE={**MO.SIZE,'HumanoidRootPart':(2,2,1)};inv=np.linalg.inv
root=ET.Element('roblox',{'version':'4'});ids=iter(range(10**6))
def item(p,cls,**pr):
    e=ET.SubElement(p,'Item',{'class':cls,'referent':f'RBX{next(ids):06d}'});q=ET.SubElement(e,'Properties')
    for k,(t,v) in pr.items():
        n=ET.SubElement(q,t,{'name':k})
        if t=='CoordinateFrame':
            for g,x in zip(['X','Y','Z']+[f'R{i}{j}' for i in range(3) for j in range(3)],[*v[:3,3],*v[:3,:3].ravel()]):ET.SubElement(n,g).text=f'{x+0.:.6g}'
        elif t=='Vector3':
            for g,x in zip('XYZ',v):ET.SubElement(n,g).text=f'{x:g}'
        elif t=='Content':ET.SubElement(n,'url').text=v
        else:n.text=str(v).lower() if isinstance(v,bool) else str(v)
    return e
S=lambda v:('string',v)
m=item(root,'Model',Name=S(NAME+' Rig'));P={}
for n,p in POS.items():
    P[n]=item(m,'Part',Name=S(n),Anchored=('bool',n=='HumanoidRootPart'),CanCollide=('bool',n in('Torso','Head')),CFrame=('CoordinateFrame',C(*p,1,0,0,0,1,0,0,0,1)),size=('Vector3',SIZE[n]),Color3uint8=('Color3uint8',0xFF594233 if AV else 0xFFA3A2A5),TopSurface=('token',0),BottomSurface=('token',0),Transparency=('float',1 if n=='HumanoidRootPart' else 0))
ET.SubElement(m.find('Properties'),'Ref',{'name':'PrimaryPart'}).text=P['HumanoidRootPart'].get('referent')
item(P['Head'],'SpecialMesh',Name=S('Mesh'),MeshType=('token',0),Scale=('Vector3',(1.25,1.25,1.25)));item(P['Head'],'Decal',Name=S('face'),Face=('token',5),Texture=('Content','rbxasset://textures/face.png'))
if AV:   # the avatar's own cap and glasses; the script swaps in the full avatar (shirt, trousers, face) when you press Play
    import avatar
    for n,mid,tid,sz,sc in(('Cap',101090158,101090196,(1.42,.95,1.8),1),('Glasses',304115907,304115997,(1.33,1,1.7),.5)):
        M=avatar.seat(n.lower())[0];ac=item(m,'Accessory',Name=S(n));hd=item(ac,'Part',Name=S('Handle'),CanCollide=('bool',False),Massless=('bool',True),CFrame=('CoordinateFrame',C(*POS['Head'],1,0,0,0,1,0,0,0,1)@M),size=('Vector3',sz));item(hd,'SpecialMesh',Name=S('Mesh'),MeshType=('token',5),MeshId=('Content',f'rbxassetid://{mid}'),TextureId=('Content',f'rbxassetid://{tid}'),Scale=('Vector3',(sc,)*3));item(hd,'Weld',Name=S('AccessoryWeld'),C0=('CoordinateFrame',np.eye(4)),C1=('CoordinateFrame',M),Part0=('Ref',hd.get('referent')),Part1=('Ref',P['Head'].get('referent')))
for n,p0,p1,c0,c1 in J:item(P[p0],'Motor6D',Name=S(n),C0=('CoordinateFrame',c0),C1=('CoordinateFrame',c1),Part0=('Ref',P[p0].get('referent')),Part1=('Ref',P[p1].get('referent')),MaxVelocity=('float',.1))
h=item(m,'Humanoid',Name=S('Humanoid'),RigType=('token',0));item(h,'Animator',Name=S('Animator'))
sv=item(m,'Model',Name=S('AnimSaves'));W0=C(0,3,0,1,0,0,0,1,0,0,0,1)
for nam,N,lp,fn in SEQ:
    ks=item(sv,'KeyframeSequence',Name=S(nam),Loop=('bool',lp),Priority=('token',2))
    for i in range(N+1):
        f={'HumanoidRootPart':W0,**fn(i)};k=item(ks,'Keyframe',Name=S('Keyframe'),Time=('float',f'{i/MO.FPS:.6g}'));pose=lambda p,n,c,w:item(p,'Pose',Name=S(n),CFrame=('CoordinateFrame',c),EasingDirection=('token',0),EasingStyle=('token',0),Weight=('float',w));Q={'HumanoidRootPart':pose(k,'HumanoidRootPart',np.eye(4),0)}
        # a joint puts Part1 at Part0 * C0 * pose * C1^-1
        for n,p0,p1,c0,c1 in J:Q[p1]=pose(Q[p0],p1,inv(c0)@inv(f[p0])@f[p1]@c1,1)
item(m,'Script',Name=S('PlayAnimation'),Source=('ProtectedString','''-- Plays the animation when you press Play in Studio. Delete this script once you have published the animation.
local rig = script.Parent
'''+('''-- Dress the rig like the avatar (needs internet; without it the rig keeps its plain body, cap and glasses)
local ok, look = pcall(function()
	return game:GetService("Players"):GetHumanoidDescriptionFromUserId(%d)
end)
if ok and look then
	for _, item in rig:GetChildren() do
		if item:IsA("Accessory") then item:Destroy() end
	end
	pcall(function() rig.Humanoid:ApplyDescription(look) end)
end
'''%int(AV) if AV and int(AV)>1 else '')+'''local sequence = rig:WaitForChild("AnimSaves"):WaitForChild("'''+MAIN+'''")
local animation = Instance.new("Animation")
animation.AnimationId = game:GetService("KeyframeSequenceProvider"):RegisterKeyframeSequence(sequence)
local track = rig:WaitForChild("Humanoid"):WaitForChild("Animator"):LoadAnimation(animation)
track.Looped = true
track:Play()
'''))
ET.ElementTree(root).write(out,encoding='utf-8')
# ---------- read it back like Roblox does and compare
g=lambda e:C(*[float(e.find(k).text) for k in['X','Y','Z']+[f'R{i}{j}' for i in range(3) for j in range(3)]]);t=ET.parse(out).getroot();nm=lambda e:e.find("Properties/string[@name='Name']").text;cf=lambda e,k:g(e.find(f"Properties/CoordinateFrame[@name='{k}']"))
MT={nm(e):(cf(e,'C0'),cf(e,'C1')) for e in t.iter('Item') if e.get('class')=='Motor6D'};JN={p1:n for n,_,p1,_,_ in J};FN={q[0]:q[3] for q in SEQ}
def walk(e,w,par,F):
    n=nm(e);d=0
    if par is not None:c0,c1=MT[JN[n]];w=w@c0@cf(e,'CFrame')@inv(c1);d=np.abs(w-F[n]).max()
    return max([d]+[walk(c,w,n,F) for c in e.findall('Item')])
for e in t.iter('Item'):
    if e.get('class')=='KeyframeSequence':ks=[k for k in e if k.get('class')=='Keyframe'];print(nm(e),'| keyframes',len(ks),'| biggest difference to the Blender move',round(max(walk(k.find('Item'),W0,None,FN[nm(e)](round(float(k.find('Properties/float').text)*MO.FPS))) for k in ks),5),'studs')
print(os.path.getsize(out)//1024,'KB')
