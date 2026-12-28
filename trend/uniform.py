"""Paints the school uniform of the clip on a copy of every skin: grey-brown blazer, white shirt with cuffs, red bow, brown vest, blue pleated skirt, long socks; everything is pixels on the skin, like on the Minecraft skins of the game's girls.
Heads, hair and the colour of the hands stay as they are.   python uniform.py   -> skins/uniform/*.png"""
import os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));CF=json.load(open(HERE+'/cast.json'));os.makedirs(HERE+'/skins/uniform',exist_ok=True)
C=dict(B='#a29089',l='#b5a49d',b='#917f7a',d='#7a6866',s='#5d4d50',W='#f6f3f5',w='#d9d3df',R='#b02f3f',r='#d3515c',q='#7f1c2e',V='#b8743f',v='#95592f',K='#3f62ae',k='#5a80cc',n='#2c4684',Y='#dcc27a')
C={n:np.array([int(h[i:i+2],16) for i in(1,3,5)],float) for n,h in C.items()}
# front of the body, 8 wide and 12 high
FRONT=['lWWwwWWl','BrRWWRrB','BRRqqRRB','BdWRRWdB','BBdVvdBB','BBldvdBB','BBBdsBbB','bBBYsBbb','bBBBsBbb','dbbbsbbd','nnnnnnnn','KnKkkKnK']
RIBBON=['........','.rR..Rr.','.RRqqRR.','...RR...']                      # on the second layer
BACK=['lWWWWWWl','BBBBBBBB','BBBBBBBB','BbBBBBbB','BBBBBBBB','BBBbbBBB','bBBbbBBb','bBBbbBBb','bBBbbBBb','dbbddbbd','nnnnnnnn','KnKkkKnK']
SIDE=['lBBl','BBBB','BBbB','BBbB','BbBB','BbBB','BBBb','bBBb','bBBb','dbbd','nnnn','kKnK']
PLEAT='KnKkkKnK';LONG=4                                                     # the skirt: two rows on the body and four on the legs, dark folds between the pleats
ARM=['l','B','B','B','B','b','B','B','b','W']                                 # top to cuff, then two rows of hand
def fold(part,side,i):
    """is this column of the skirt a fold?  side: 0 right, 1 front, 2 left, 3 back, like on the skin"""
    if part=='body':return [SIDE[11],FRONT[11],SIDE[11][::-1],BACK[11]][side][i]=='n'
    left=part=='ll';return (PLEAT[i+4*left] if side==1 else PLEAT[i+4*(1-left)] if side==3 else 'kKnK'[i])=='n'
def tint(a,rows,x,y,rng,amount=.018):
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c!='.':a[y+j,x+i]=[*np.clip(C[c]*(1+amount*(rng.random()-.5)*2),0,255),255]
def uniform(who):
    from PIL import Image                                                    # not in the Python of Blender, which only needs fold()
    cf=CF[who];im=np.asarray(Image.open(f'{HERE}/skins/{who}.png').convert('RGBA')).astype(float);assert im.shape==(64,64,4);a=im.copy();rng=np.random.default_rng(7);slim=cf['slim'];aw=3 if slim else 4
    a[16:48,:]=np.where(np.ones((32,64,1)),0,0);a[48:64,:]=0
    # body: right side, front, left side, back, top, bottom
    tint(a,SIDE,16,20,rng);tint(a,FRONT,20,20,rng);tint(a,[r[::-1] for r in SIDE],28,20,rng);tint(a,BACK,32,20,rng);tint(a,['lBBBBBBl','lBWWWWBl','lBWwwWBl','lBWwwWBl'],20,16,rng);tint(a,['n'*8]*4,28,16,rng)
    if not cf.get('bare'):
        tint(a,RIBBON,20,36,rng)
    hand=cf.get('hand')
    for u,v,left in((40,16,0),(32,48,1)):
        w=[4,aw,4,aw];x=u
        for f,W_ in enumerate(w):               # outer side, front, inner side, back (the left arm: inner first)
            for j,c in enumerate(ARM):
                for i in range(W_):
                    edge=(i==0 or i==W_-1) and c=='B' and f%2==0;q='b' if edge and j>3 else c
                    if j==8:q='d' if i%2==f%2 else 'b'
                    if c=='W' and (i+f)%3==2:q='w'
                    a[v+4+j,x+i]=[*np.clip(C[q]*(1+.036*(rng.random()-.5)),0,255),255]
            for j in(10,11):
                for i in range(W_):
                    if hand:a[v+4+j,x+i]=[*np.array(hand)*((.95 if j==11 else 1)*(1+.03*(rng.random()-.5))),255]
                    else:a[v+4+j,x+i]=im[v+4+j,x+i]
            x+=W_
        for j in range(4):
            for i in range(aw):a[v+j,u+4+i]=[*C['l' if j in(1,2) else 'B'],255];a[v+j,u+4+aw+i]=[*np.array(hand)*.92,255] if hand else im[v+j,u+4+aw+i]
    sock=np.array(cf.get('sock',[238,235,241]),float)
    for (u,v),(ou,ov),left in(((0,16),(0,32),0),((16,48),(0,48),1)):
        for x in range(16):                                                    # right side, front, left side, back of the leg
            side,i=x//4,x%4;c=PLEAT[i+4*left] if side==1 else PLEAT[i+4*(1-left)] if side==3 else 'kKnK'[i]
            for j in range(12):
                if j<LONG:q=C[c]*[1.0,1.07,1.0,.84][j]*(1+.05*(rng.random()-.5)*2)*(1.03 if (i+j)%2 else .98)
                elif j<10:q=sock*(.80 if j==LONG else .94 if i in(0,3) else 1)
                else:q=np.array([244,240,242.]) if j==10 else np.array([206,116,138.])
                a[v+4+j,u+x]=[*np.clip(q*(1+.02*(rng.random()-.5)),0,255),255]
        for j in range(4):
            for i in range(4):a[v+j,u+4+i]=[*C['n'],255];a[v+j,u+8+i]=[190,104,126,255]
    Image.fromarray(a.clip(0,255).round().astype(np.uint8),'RGBA').save(f'{HERE}/skins/uniform/{who}.png')
if __name__=='__main__':[uniform(w) for w in CF]
