"""Marlo: original explorer character. Writes design.json (cubes, bones, UVs) and two 128x128 textures.
1 unit = 1 pixel everywhere, so every texel is square. Front is -z (north), as Blockbench expects."""
import json,random
from PIL import Image
N=128
hx=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))+(255,)
BONES={'body':(None,[0,11,0]),'head':('body',[0,22,0]),'tuft':('head',[0,31,0]),'pack':('body',[0,20,2.5]),'arm_right':('body',[6.5,21,0]),'arm_left':('body',[-6.5,21,0]),'leg_right':(None,[2.5,11,0]),'leg_left':(None,[-2.5,11,0])}
C=[] # name,bone,from,to,material,rotation,origin
def c(n,b,f,t,m,r=None,o=None):C.append(dict(name=n,bone=b,f=f,t=t,m=m,r=r or[0,0,0],o=o or BONES[b][1]))
c('face','head',[-4.5,22,-4],[4.5,30,4],'skin')
c('hair_cap','head',[-5,28,-4.5],[5,31,4.5],'hair');c('hair_back','head',[-5,22,1.5],[5,28,4.5],'hair')
for s,n in((1,'r'),(-1,'l')):
    X=lambda a,b:(a,b) if s>0 else(-b,-a)
    a,b=X(4,5);c('lock_front_'+n,'head',[a,24,-4.5],[b,28,-2.5],'hair');c('lock_side_'+n,'head',[a,25,-2.5],[b,28,1.5],'hair')
    a,b=X(5,7);c('ear_cup_'+n,'head',[a,23,-2],[b,27,2],'phones');a,b=X(5,6);c('band_side_'+n,'head',[a,27,-1],[b,31,1],'phones')
c('band_top','head',[-6,31,-1],[6,32,1],'phones')
c('fringe_a','head',[1,27,-5],[5,30,-4],'hair');c('fringe_b','head',[-2,28,-5],[1,31,-4],'hair');c('fringe_c','head',[-5,26,-5],[-2,30,-4],'hair')
c('tuft_a','tuft',[-2,30,-4],[1,33,-1],'hair',[0,0,18],[0,31,-2]);c('tuft_b','tuft',[0,30,2],[3,32,4],'hair',[-14,0,-16],[1,31,3])
c('coat','body',[-4.5,11,-2.5],[4.5,22,2.5],'coat');c('collar','body',[-4,20,-3],[4,23,3],'scarf');c('hem','body',[-5,10,-3],[5,13,3],'coat')
c('scarf_tail','body',[1,15,-3.4],[3,21,-2.4],'scarf',[-4,0,0],[2,21,-2.5])
c('pocket','body',[-4,14,-3.2],[-1,17,-2.2],'coat')
c('backpack','pack',[-3.5,12,2.5],[3.5,20,5.5],'canvas');c('bedroll','pack',[-4.5,20,2.5],[4.5,23,5.5],'scarf')
for s,n in((1,'right'),(-1,'left')):
    X=lambda a,b:(a,b) if s>0 else(-b,-a)
    a,b=X(4.5,8.5);c('sleeve_'+n,'arm_'+n,[a,13,-2],[b,22,2],'coat');a,b=X(4,9);c('cuff_'+n,'arm_'+n,[a,12,-2.5],[b,14,2.5],'cream');a,b=X(5,8);c('hand_'+n,'arm_'+n,[a,9,-1.5],[b,12,1.5],'skin')
    a,b=X(.4,4.4);c('trouser_'+n,'leg_'+n,[a,3,-2],[b,11,2],'trouser');a,b=X(0,5);c('boot_'+n,'leg_'+n,[a,0,-3.5],[b,4,2.5],'boot')
# shelf-pack box UVs
x=y=row=0
for k in sorted(C,key=lambda k:-(k['t'][1]-k['f'][1]+k['t'][2]-k['f'][2])):
    w,h,d=[round(k['t'][i]-k['f'][i]) for i in range(3)];k['s']=(w,h,d);W,H=2*(w+d),h+d
    if x+W>N:x=0;y+=row;row=0
    k['uv']=[x,y];x+=W;row=max(row,H);assert y+H<=N,(k['name'],y+H)
RAMP={'skin':['#7d452c','#965a39','#ad7048','#c28658','#d39a6b'],'hair':['#0f2430','#17353f','#1f4a54','#2b626a','#3f7f82'],'coat':['#8b5410','#ab6d16','#c98a22','#e0a635','#f0c258'],'scarf':['#5c2340','#7a2f4f','#993f60','#b45775','#cb7790'],
 'trouser':['#1c242e','#26313d','#32404d','#40515e','#526572'],'boot':['#5e2313','#7e3219','#a14522','#c15c31','#d87b4a'],'cream':['#b3a588','#cbbfa3','#ddd3ba','#ebe3cf','#f6f1e2'],'canvas':['#3c4a34','#4d5e41','#617450','#768a62','#8ea079'],'phones':['#8a2a1c','#ad3a26','#cc5034','#e26b49','#f08e6b']}
BL={m:['#c4c6cf','#d4d6dd','#e3e4e9','#f0f1f4','#fcfcfd'] for m in RAMP}
for m in('phones','scarf','cream'):BL[m]=['#a2a5b2','#b3b6c1','#c4c7d0','#d4d6dd','#e2e4e9']
def paint(R,blank):
    im=Image.new('RGBA',(N,N),(0,0,0,0));p=im.load();r=random.Random(4)
    def F(k,f):
        w,h,d=k['s'];u,v=k['uv'];return{'east':(u,v+d,d,h),'north':(u+d,v+d,w,h),'west':(u+d+w,v+d,d,h),'south':(u+2*d+w,v+d,w,h),'up':(u+d,v,w,d),'down':(u+d+w,v,w,d)}[f]
    for k in C:
        ramp=R[k['m']]
        for f in('east','north','west','south','up','down'):
            a,b,w,h=F(k,f);hairy=k['m']=='hair'
            for i in range(w):
                st=r.choice((-1,0,0,1)) if hairy else 0
                for j in range(h):
                    t=3.4 if f=='up' else .6 if f=='down' else 3.1-1.7*j/max(1,h-1)
                    if w>2 and i in(0,w-1):t-=.6
                    if f=='south':t-=.3
                    t+=st*.7+(.55 if(i*3+j*5+len(k['name']))%7<2 else 0)-(.55 if(i*5+j*3)%11<2 else 0)
                    p[a+i,b+j]=hx(ramp[max(0,min(4,int(t+.5)))])
    K={k['name']:k for k in C}
    def dot(n,f,pts,col):
        a,b,w,h=F(K[n],f)
        for i,j in pts:
            if i<w and j<h:p[a+i,b+j]=hx(col)
    q=lambda a,b,c,d:[(i,j) for i in range(a,c) for j in range(b,d)]
    sk,ha,co,sc,cr,bo,tr,ph,ca=[R[m] for m in('skin','hair','coat','scarf','cream','boot','trouser','phones','canvas')]
    for f in('up','south'):a,b,w,h=F(K['face'],f);dot('face',f,q(0,0,w,h),ha[1])
    if blank:
        dot('face','north',[(2,4),(2,5),(6,4),(6,5)],'#2a2735')
    else:
        dot('face','north',[(1,3),(2,3),(6,3),(7,3)],ha[0]);dot('face','north',[(1,4),(1,5),(7,4),(7,5)],'#f2ece0');dot('face','north',[(2,4),(6,4)],'#23413a');dot('face','north',[(2,5),(6,5)],'#4d9b77')
        dot('face','north',[(1,6),(7,6)],'#c4724f');dot('face','north',[(4,6),(5,6)],sk[0]);dot('face','north',[(4,5)],sk[1])
    dot('coat','north',q(4,0,5,11),co[0]);dot('coat','north',[(5,3),(5,6)],cr[4]);dot('coat','north',q(5,0,6,2),co[4])
    for f in('north','south','east','west'):
        w=F(K['hem'],f)[2];dot('hem',f,q(0,0,w,1),cr[3]);dot('hem',f,q(0,2,w,3),co[1])
    dot('hem','north',q(5,0,6,3),co[0]);dot('pocket','north',q(0,0,3,1),co[4]);dot('pocket','north',[(1,1)],cr[4])
    for s,f in(('right','east'),('left','west')):
        dot('sleeve_'+s,f,q(1,2,3,5),sc[2]);dot('sleeve_'+s,f,[(1,2),(2,3)],cr[4])
        for g in('north','south','east','west'):
            w=F(K['boot_'+s],g)[2];dot('boot_'+s,g,q(0,3,w,4),cr[2]);dot('boot_'+s,g,q(0,0,w,1),bo[4])
        dot('boot_'+s,'up',q(0,0,5,1),bo[2]);dot('boot_'+s,'up',[(1,0),(3,0),(2,1)],cr[4]);dot('boot_'+s,'north',[(1,1),(3,1),(2,2)],cr[4]);dot('boot_'+s,'down',q(0,0,5,6),bo[0]);dot('boot_'+s,'down',q(0,1,5,2)+q(0,4,5,5),bo[1])
    dot('trouser_right','north',q(1,3,3,6),co[2]);dot('trouser_right','north',[(1,3),(2,5)],co[4]);dot('trouser_left','west',q(1,2,3,5),tr[4])
    for s,f in(('r','east'),('l','west')):dot('ear_cup_'+s,f,q(1,1,3,3),cr[4])
    dot('scarf_tail','north',q(0,1,2,2)+q(0,3,2,4),sc[4]);dot('scarf_tail','north',q(0,5,2,6),cr[3])
    dot('backpack','south',q(1,3,6,7),ca[4]);dot('backpack','south',q(1,3,6,4),ca[0]);dot('backpack','south',[(3,4)],cr[4]);
    for f in('north','south','up'):h=F(K['bedroll'],f)[3];dot('bedroll',f,q(2,0,3,h)+q(6,0,7,h),cr[2])
    return im
paint(RAMP,0).save('marlo.png');paint(BL,1).save('blank.png')
json.dump({'cubes':C,'bones':[dict(name=k,parent=v[0],o=v[1]) for k,v in BONES.items()],'size':N},open('design.json','w'));print(len(C),'cubes, atlas height',y+row)
