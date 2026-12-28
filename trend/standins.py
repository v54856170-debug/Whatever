"""Made-up skins for the players whose real one is not there yet (abyss909, smilezz90).  python standins.py"""
import numpy as np,json,os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));h=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)])
W=[('lumpain','#c9a6ec','#f1c9b4','#6a4bb0','#3a3550','#ffffff','#5b3fa8'),('abyss909','#2a2d3a','#e6c3ae','#1d2230','#4a7bd0','#8fd0ff','#2f6fd0'),('smilezz90','#ff9cc4','#f6d3c4','#f4f0f2','#e65f98','#ff5f9c','#d23c7c'),('octoxxxy','#e9e6ee','#dcb9a6','#b3262e','#241a1e','#ff7a5a','#a02a22')]
REAL={'lumpain','octoxxxy'};J={k:v for k,v in json.load(open(H+'/cast.json')).items() if k in REAL}
for i,(n,hair,skin,top,leg,acc,eye) in enumerate(W):
    if n in REAL:continue
    r=np.random.default_rng(i+3);a=np.zeros((64,64,4),float);hair,skin,top,leg,acc,eye=map(h,(hair,skin,top,leg,acc,eye))
    def f(x,y,w,q,c,s=.05,al=255):a[y:y+q,x:x+w,:3]=np.clip(c*(1+s*(r.random((q,w,1))*2-1)),0,255);a[y:y+q,x:x+w,3]=al
    f(0,0,32,16,skin,.02);f(8,0,8,8,hair);f(0,8,8,8,hair);f(16,8,16,8,hair);f(8,8,8,2,hair);a[10,8:16,:3]=hair*.92;a[10,10:14,:3]=skin;f(8,8,1,6,hair);f(15,8,1,5,hair);f(16,0,8,8,skin*.9)
    for x in(9,13):a[12,x]=[255,255,255,255];a[12,x+1]=[*eye,255]
    a[12,13]=[*eye,255];a[12,14]=[255,255,255,255];a[13,9]=a[13,14]=[*np.clip(skin*[1.02,.82,.82],0,255),255]
    f(40,0,8,8,hair,.07);f(32,8,8,6,hair,.07);f(48,8,8,6,hair,.07);f(56,8,8,8,hair,.07);f(40,8,8,2,hair*1.05,.07)
    for x in range(40,48):
        if r.random()<.45:f(x,10,1,1,hair)
    if i in(0,2):f(40,10,1,5,hair);f(47,10,1,4,hair)
    f(16,16,24,16,top);f(16,16,24,4,top*.95);f(20,20,8,1,acc);a[20:24,23:25,:3]=acc;f(20,29,8,3,top*.85);f(40,16,16,16,top);f(32,48,16,16,top);f(40,28,16,4,skin);f(32,60,16,4,skin);f(48,16,4,4,skin);f(40,48,4,4,skin);f(40,26,16,2,acc*.9);f(32,58,16,2,acc*.9)
    for x,y in((0,16),(16,48)):f(x,y,16,16,leg);f(x,y+12,16,4,acc*.55+40)
    f(16,36,24,3,top*1.08);f(20,36,8,2,acc*.92,al=255);a[38,20:28,3]=0
    a=np.clip(a,0,255).astype(np.uint8);Image.fromarray(a,'RGBA').save(f'{H}/skins/{n}.png');J[n]=dict(file=f'skins/{n}.png',slim=i in(0,2),eyes=[[9,12,2,1],[13,12,2,1]],lid=[int(v) for v in skin],mouth=[11,14,2],lip=[120,44,50])
json.dump(J,open(H+'/cast.json','w'),indent=1)
