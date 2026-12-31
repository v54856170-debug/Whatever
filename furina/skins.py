"""Paints two Minecraft skins:  alice.png, Alice in the clothes of Furina (her own face and hair stay), and starsee36.png, the Roblox avatar as a Minecraft skin.
python skins.py      Rows go from top to bottom, left of the picture first; '.' leaves a pixel empty."""
import os,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def put(a,C,rows,x,y,rng,k=.03):
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c!='.':a[y+j,x+i]=[*np.clip(C[c]*(1+k*(rng.random()-.5)*2),0,255),255]
def limb(a,C,u,v,w,rows,rng,top,end,d=4):
    """the four sides of an arm or a leg from one letter per row; the edges a little darker"""
    x=u
    for f,W_ in enumerate((d,w,d,w)):
        for j,c in enumerate(rows):
            for i in range(W_):
                if c!='.':a[v+4+j,x+i]=[*np.clip(C[c]*(1+.05*(rng.random()-.5))*(.92 if f%2==0 else 1),0,255),255]
        x+=W_
    if top:put(a,C,[top*w]*d,u+4,v,rng)
    if end:put(a,C,[end*w]*d,u+4+w,v,rng)
def alice():
    im=np.asarray(Image.open(HERE+'/../trend/skins/ALICEGAMERPRO27.png').convert('RGBA')).astype(float);a=im.copy();a[16:]=0;rng=np.random.default_rng(4)
    C=dict(N='#22388c',n='#182766',d='#101a45',B='#3a62d8',b='#2c4db4',L='#86c4fa',C='#8df0ff',W='#f2f6ff',w='#cfd9ee',S='#c6cddc',s='#8b93a8',G='#9b929c',g='#6f6875',K='#1a1c34',k='#2a2d4c',T='#f3e8ea',t='#dccfd8',P='#c6d3ec',p='#9bafda',Y='#e8c36a')
    C={k:hx(v) for k,v in C.items()}
    # the coat: open at the bottom, two rows of silver buttons, frills at the neck, the jewel at the belt
    front=['BNdKKdNB','NLdKKdLN','NBdKKdBN','NNBddBNN','NNBddBNN','NNSddSNN','NNNddNNN','NNSddSNN','nNNddNNn','BBLCCLBB','nNBWWBNn','nnBwwBnn']
    back=['BBBLLBBB','NBNNNNBN','NNBNNBNN','NNNBBNNN','NNNddNNN','NNNddNNN','NNNddNNN','nNNddNNn','nNNddNNn','BBLSSLBB','nNNddNNn','nnNddNnn']
    side=['BNNB','NNNN','NNNN','NNNN','NNNN','NNNN','nNNn','nNNn','nNNn','BBBB','nNNn','nnnn']
    put(a,C,side,16,20,rng);put(a,C,front,20,20,rng);put(a,C,side,28,20,rng);put(a,C,back,32,20,rng);put(a,C,['NNBBBBNN','NBKKKKBN','NBKKKKBN','NBKKKKBN'],20,16,rng);put(a,C,['nnnnnnnn']*4,28,16,rng)
    put(a,C,['B......B','.B.LL.B.','.BdKKdB.','..dKKd..','...dd...'],20,36,rng);put(a,C,['BB....BB','.B....B.','..B..B..'],32,36,rng)          # collar and frills, raised
    sleeve='BNNNNNNGGB'
    for (u,v),(ou,ov),h in(((40,16),(40,32),'Kk'),((32,48),(48,48),'Pp')):                                                               # right hand black, left hand white
        limb(a,C,u,v,3,sleeve+h[0]+h[0],rng,'B',h[0]);limb(a,C,ou,ov,3,'B......Gg...',rng,'B',None)
        for f in(4,11):a[ov+4,ou+f:ou+f+3]=[[*C[q],255] for q in 'LBL']
        for f in range(0,14,2):a[ov+4+9,ou+f]=[*C['B'],255]                                                                                # the frill under the cuff
        for f in(5,12):a[ov+4+7,ou+f]=[*C['S'],255]
        for x in range(14):                                                    # the glove: the fingers are three stripes, one a bit darker
            if (x-4)%7 in(1,4+1):a[v+4+11,u+x]=[*C[h[1]],255]
        for y in range(4):a[v+y,u+8]=[*C[h[1]],255]
        if h=='Kk':a[v+4+10:v+4+12,u:u+14,:3]*=1.25;a[v:v+4,u+7:u+10,:3]*=1.25
    for (u,v),(ou,ov) in(((0,16),(0,32)),((16,48),(0,48))):
        limb(a,C,u,v,4,'WWwTTTTTTBKK',rng,'n','K');limb(a,C,ou,ov,4,'.........W..',rng,None,None)
        for i in range(1,16,2):a[ov+4+9,ou+i]=[*C['L'],255]
    # a light blue strand in the hair
    for x,y in((12,8),(12,9),(13,9),(13,10),(14,10),(14,11)):a[y,x]=[*(hx('#bfe4ff')*(1-.05*(y-8))),255]
    a[:16,32:64]=0;Image.fromarray(a.clip(0,255).round().astype(np.uint8),'RGBA').save(HERE+'/skins/alice.png')
def starsee():
    R=HERE+'/../roblox/avatar/';av=lambda n:np.asarray(Image.open(R+n).convert('RGB').resize((8,8),Image.BOX)).astype(float).reshape(-1,3).mean(0)
    H=av('arm_bottom.png');C=dict(H=H,h=H*.86,Y=av('torso_top.png'),y=av('torso_top.png')*.84,w=av('torso_top.png')*1.12,K=hx('#1c1b1f'),k=hx('#0f0e12'),P=av('leg_top.png'),p=av('leg_top.png')*.84,R=hx('#a2472f'),r=hx('#7c3322'),G=hx('#4f9a6c'),g=hx('#3a7c54'),q=hx('#7dbb93'),m=hx('#8a4a3c'))
    a=np.zeros((64,64,4));rng=np.random.default_rng(2)
    put(a,C,['HHHHHHHH']*8,8,0,rng);put(a,C,['hhhhhhhh']*8,16,0,rng)
    for x in(0,8,16,24):put(a,C,['HHHHHHHH']*8,x,8,rng)
    plaid=lambda n,j0=0:[''.join('qmGgG'[(i*2+0)%5] if (j+j0)%3==1 else 'GqGgm'[i%5] for i in range(n)) for j in range(8)]                  # the green chequered cap: top and the upper three rows
    put(a,C,plaid(8),40,0,rng)
    for x in(32,40,48,56):put(a,C,plaid(8,1)[:3],x,8,rng)
    front=['wYwKKwYw','YwYKKYwY','YYYKKYYY','YyYKKYyY','YYYKKYYY','YYyKKYYY','YYYKKYyY','YyYKKYYY','YYYYYYYY','yYYyyYYy','RRrRRrRR','PPPppPPP'];back=['wwwwwwww']+['YYYyyYYY','YyYYYYyY']*4+['yYYyyYYy','RRrRRrRR','PPPppPPP'];side=['wYYw']+['YYyY','YyYY']*4+['yYYy','RrRR','PPpP']
    put(a,C,side,16,20,rng);put(a,C,front,20,20,rng);put(a,C,side,28,20,rng);put(a,C,back,32,20,rng);put(a,C,['YYYwwYYY']*4,20,16,rng);put(a,C,['pppppppp']*4,28,16,rng)
    for u,v in((40,16),(32,48)):limb(a,C,u,v,4,'wYYyYYYyYyHH',rng,'Y','H')
    for u,v in((0,16),(16,48)):limb(a,C,u,v,4,'PPPpPPPPpPRr',rng,'P','r')
    Image.fromarray(a.clip(0,255).round().astype(np.uint8),'RGBA').save(HERE+'/skins/starsee36.png')
if __name__=='__main__':alice();starsee()
