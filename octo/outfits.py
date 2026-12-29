"""Paints octo's outfits on copies of octo's skin (the head stays octo's): python outfits.py   -> skins/1.png ... 8.png
Every outfit: colours, the front, side and back of the body (rows from the neck to the hips, left of the picture first), a raised second layer, the sleeves, the trousers."""
import os,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));SKIN=HERE+'/../trend/skins/octoxxxy.png';HAND=(238,140,172)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float);E_='.'*8;E=[E_]*12
def rep(s,n=12):return [s]*n
OUT={
 # 1: white shirt, black waistcoat with gold buttons, red bow tie, sleeve garters, black gloves
 1:dict(c=dict(W='#f7f5f8',w='#dcd8e4',V='#2d2a38',v='#413d52',k='#1c1a24',g='#e6bd5a',R='#d23a4c',r='#8f1f33',K='#24222c',G='#34303f'),
   front=['WWWwwWWW','VWWWWWWV','VVWWwWVV','VVvWwvVV','vVVvkVVv','VVVgkVVV','VVVVkVVV','vVVgkVVv','VvvVkvvV','VVVgkVVV','kVVVkVVk','KKKGGKKK'],
   over=[E_,'..RrrR..','..R..R..']+[E_]*9,side=['WWWW']+['VVvV']*9+['kVVk','KKKK'],back=['WWWWWWWW']+['VVVvvVVV']*9+['kkkkkkkk','KKKKKKKK'],
   arm='WWWkWWwWwWGG',arm2='.........W..',leg='K',top='W',hand='G'),
 # 2: long camel coat with two rows of buttons, belt, brown gloves (the scarf is a real piece, see render.py)
 2:dict(c=dict(C='#c89a68',c='#b3855a',d='#97693f',l='#dbb285',B='#4d3021',W='#f3e9dc',b='#6d452c',G='#5a3a2a',K='#3a3038'),
   front=['lCCWWCCl','CdCWWCdC','CCdCCdCC','CCCdCdCC','CBCCdCBC','cCCCdCCc','CBCCdCBC','CCCCdCCC','bbbBBbbb','cBCCdCBc','CCCCdCCC','cCCCdCCc'],
   over=['ll....ll','Cl....lC','.Cl..lC.','..C..C..']+[E_]*4+['...BB...']+[E_]*3,side=['lCCl']+['CCcC']*7+['bbbb']+['cCCc']*3,back=['llllllll']+['CCCccCCC']*7+['bbbbbbbb']+['cCCddCCc']*3,
   arm='lCCCcCCcCdGG',arm2='.........C..',leg='C',top='l',hand='G',long=1),
 # 3: open green track jacket with two white stripes, high collar, white shirt, cross on a chain
 3:dict(c=dict(J='#2f9a68',j='#25805a',d='#1b6246',l='#4bb585',W='#ffffff',w='#e4e2ea',T='#f4f2f6',t='#d9d6e2',S='#8d93a3',s='#5d6374',K='#2b3040',k='#3b4257',N='#e98cab',n='#d8789a'),
   front=['jTNNNNTj','JTtNNtTJ','JTTttTTJ','JTTTTTTJ','JtTTTTTJ','JTTTTTtJ','JTTTTTTJ','JTTttTTJ','JtTTTTtJ','JTTTTTTJ','djtTTtjd','KKkKKkKK'],
   over=['ll....ll','Jl....lJ','JW....WJ','J......J','J......J','J......J','J......J','J......J','J......J','j......j','d......d',E_],side=['lJJl']+['JJjJ']*9+['dddd','KKKK'],back=['llllllll']+['JJJjjJJJ']*9+['dddddddd','KKKKKKKK'],
   arm='lJJJjJJjJd##',stripe='W',leg='K',top='J'),
 # 4: cream turtleneck under denim dungarees with big buttons, necklace, folded cuffs
 4:dict(c=dict(T='#f6ead6',t='#e2d1b6',u='#cdb999',D='#456a9f',d='#38578a',e='#2b4570',l='#6189bf',Y='#e9b94e',y='#b98427',S='#8a7f86',P='#5580b8'),
   front=['tTtTtTtT','lTTttTTl','DTTTTTTD','DDtTTtDD','DDDDDDDD','DlllllD'+'D','DlPPPPlD','DlPPPPlD','DlPddPlD','DDllllDD','eDDDDDDe','dDDeeDDd'],
   over=['uTuTuTuT','D......D','DD....DD','DY....YD','.y....y.']+[E_]*7,side=['tTtT','TTtT','TTTT','TtTt','TTTT']+['DDdD']*5+['eeee','dDDd'],back=['tTtTtTtT','TDTTTTDT','TDDTTDDT','TTDDDDTT','TTTDDTTT']+['DDDddDDD']*5+['eeeeeeee','dDDddDDd'],
   arm='TTtTTtTTtu##',arm2='........TT..',leg='D',top='T'),
 # 5: big lavender hoodie with a star, strings and a pocket
 5:dict(c=dict(H='#b79be8',h='#a487d8',d='#866abd',l='#cdb8f4',W='#ffffff',w='#e8defa',Y='#ffd866',K='#45425a',k='#57536f'),
   front=['dhWhhWhd','HHWHHWHH','HHWHHwHH','HHHYYHHH','HYYYYYYH','HHYYYYHH','HHYYYYHH','HYYHHYYH','HHHHHHHH','dhhhhhhd','dhhhhhhd','dddddddd'],
   over=['llllllll','ll....ll','l.W..W.l','..W..W..']+[E_]*4+['.lllllll'[:0]+'.HHHHHH.','.HHHHHH.','HHHHHHHH','hhhhhhhh'],side=['lHHl']+['HHhH']*9+['hHHh','dddd'],back=['llllllll','hllllllh','hhllllhh','HhhhhhhH']+['HHHhhHHH']*7+['dddddddd'],
   arm='lHHHhHHhHh##',arm2='.....HHHHd..',leg='K',top='l'),
 # 6: yellow raincoat with metal hooks, white shirt with blue stripes under it
 6:dict(c=dict(Y='#ffcf33',y='#f0b71f',d='#cf9110',l='#ffe27a',S='#8a909c',s='#5f6673',W='#ffffff',b='#5a8fd6',K='#35507e',k='#44639a'),
   front=['lWbWWbWl','YlWWWWlY','YYlbblYY','YYYlyYYY','YSsSyYYY','YYYYyYYY','YYYYyYYY','YSsSyYYY','YYYYyYYY','yddYydd'+'y','YYYYyYYY','dyyyyyyd'],
   over=['ll....ll','Yl....lY','.Yl..lY.',E_,'.SssS...',E_,E_,'.SssS...',E_,'.YY..YY.',E_,'yyyyyyyy'],side=['lYYl']+['YYyY']*10+['dyyd'],back=['llllllll','yllllll'+'y','yYllllYy']+['YYYyyYYY']*8+['dyyyyyyd'],
   arm='lYYYyYYyYd##',arm2='.........y..',leg='K',top='l'),
 # 7: black leather jacket with studs and zips, red checked shirt, fingerless gloves
 7:dict(c=dict(L='#34323d',l='#54515f',k='#1f1d26',m='#454250',S='#d5d9e2',s='#8e94a3',R='#d8394b',r='#a22336',q='#701526',K='#4b5f86',J='#5b719b',G='#26242d'),
   front=['lRrRRrRl','LlRqRrlL','LSlRrlSL','LLslRlLL','LLLsRrLL','LLLLsRLL','LssLLsLL','LLLLLsLL','mLLLLsLm','LLLsssLL','kLLLLsLk','KJKKKKJK'],
   over=['ml....lm','lml..lml','.lm..ml.','..l..l..']+[E_]*8,side=['mLLm']+['LLmL']*9+['kSSk','KJJK'],back=['llllllll']+['LLLmmLLL']*9+['kkkkkkkk','KJKKKKJK'],
   arm='SLLmLLmLsLG#',arm2='S........l..',leg='K',top='l'),
}
def tint(a,rows,x,y,C,rng,amount=.02):
    for j,row in enumerate(rows):
        for i,c in enumerate(row):
            if c!='.':a[y+j,x+i]=[*np.clip(C[c]*(1+amount*(rng.random()-.5)*2)*(1-.045*(j/11)**2),0,255),255]
def paint(n):
    o=OUT[n];im=np.asarray(Image.open(SKIN).convert('RGBA')).astype(float);a=im.copy();a[16:64]=0;rng=np.random.default_rng(n);C={k:hx(v) for k,v in o['c'].items()};C['#']=np.array(HAND,float);assert all(len(r)==8 for q in('front','over','back') for r in o[q]) and len(o['front'])==len(o['over'])==len(o['back'])==len(o['side'])==12,(n,[(q,len(o[q]),[len(r) for r in o[q]]) for q in('front','over','back','side')])
    tint(a,o['side'],16,20,C,rng);tint(a,o['front'],20,20,C,rng);tint(a,[r[::-1] for r in o['side']],28,20,C,rng);tint(a,o['back'],32,20,C,rng);tint(a,[o['top']*8]*4,20,16,C,rng);tint(a,[o['leg']*8]*4,28,16,C,rng);tint(a,o['over'],20,36,C,rng)
    for r,(sx,k) in enumerate(((16,0),(28,-1))):                               # the raised layer goes round the corner
        for j,row in enumerate(o['over']):
            if row[k]!='.' and j<11:tint(a,[row[k]*4],sx,36+j,C,rng)
    up=[r[::-1] if False else ''.join(c if c!='.' else '.' for c in (r[0]*8 if r[0]!='.' and r[-1]!='.' and j<3 else E_)) for j,r in enumerate(o['over'])];tint(a,up,32,36,C,rng)
    dark=lambda c:C[c]*.90
    for (u,v),(ou,ov),left in(((40,16),(40,32),0),((32,48),(48,48),1)):
        out=0 if not left else 2                                               # which side of the sleeve looks away from the body
        for f in range(4):
            for j,c in enumerate(o['arm']):
                for i in range(4):
                    q=C[c]*(1.0 if (i in(1,2) or c=='#') else .955)
                    if 'stripe' in o and f==out and i in(0,3)[:2] and j<9 and c!='#':q=C[o['stripe']]*(1 if j<8 else .92)
                    a[v+4+j,u+f*4+i]=[*np.clip(q*(1+.03*(rng.random()-.5))*(1-.05*(j/11)**2),0,255),255]
            for j,c in enumerate(o.get('arm2','.'*12)):
                if c!='.':tint(a,[c*4],ou+f*4,ov+4+j,C,rng)
        a[v:v+4,u+4:u+8]=[*C[o['top']],255];a[v:v+4,u+8:u+12]=[*(C[o['arm'][-1]]*.95),255]
    for (u,v) in((0,16),(16,48)):
        for x in range(16):
            for j in range(12):
                s,i=x//4,x%4;q=C[o['leg']]*(.93 if i in(0,3) else 1)*(.97 if (i+j)%3==0 else 1)
                if o.get('long') and s==1 and i==(3 if u==0 else 0):q=C['d'] if u==0 else q
                a[v+4+j,u+x]=[*np.clip(q*(1+.03*(rng.random()-.5)),0,255),255]
        a[v:v+4,u+4:u+12]=[*C[o['leg']],255]
    return a
def main():
    os.makedirs(HERE+'/skins',exist_ok=True)
    for n in OUT:Image.fromarray(paint(n).clip(0,255).round().astype(np.uint8),'RGBA').save(f'{HERE}/skins/{n}.png')
    a=np.asarray(Image.open(SKIN).convert('RGBA')).copy()                      # 8: octo's own dino suit; the topmost row of the sleeves is empty or pink in the skin and gets the blue of the row below
    a[20,40:56]=a[21,40:56];a[52,32:48]=a[53,32:48];Image.fromarray(a,'RGBA').save(f'{HERE}/skins/8.png')
if __name__=='__main__':main()
