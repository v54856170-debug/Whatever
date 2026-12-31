"""The players with the faces of their own skins: nothing is taken out and nothing is put on, the eyes are the painted ones.  Alice wears her usual skin.
Dance, knees, elbows and camera are those of ../furina (unchanged).      python cast.py      paints skins/starsee36.png (a Roblox avatar as a Minecraft skin, with the avatar's black eyes and glasses)"""
import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));FU=os.path.realpath(HERE+'/../furina');SKN=os.path.realpath(HERE+'/../trend/skins')
def starsee():
    import numpy as np
    from PIL import Image
    a=np.asarray(Image.open(FU+'/skins/starsee36.png')).copy();K,G,B=(30,28,34,255),(86,84,96,255),(10,8,8,255);lid=(150,128,116,255)
    a[12,9:15]=[lid]*6;a[12,11:13]=a[13,11]                                         # light glass, so the pupils can be seen
    for x in(10,13):a[12,x]=B                                                   # the black pupils of the avatar's face, lids beside them
    for y,s in((11,'KKKGKKKK'),(12,'K..KK..K'),(13,'KKK..KKK')):                 # the glasses lie on the second layer, like the glasses of any skin
        for x,c in enumerate(s):
            if c!='.':a[y,40+x]=K if c=='K' else G
    a[11,32:40]=[K]*8;a[11,48:52]=[K]*4;a[11,36:40]=[K]*4;a[11,32:36,3]=0;a[11,52:56,3]=0
    Image.fromarray(a).save(HERE+'/skins/starsee36.png')
if __name__=='__main__':starsee();sys.exit()
sys.path.insert(0,FU)
from rig import *
import rig as RG,render as RR
HERE=os.path.dirname(os.path.abspath(__file__))
for n in('lumpain','octoxxxy','minimummin9497'):SK.CF[n]=dict(file=f'{SKN}/{n}.png',slim=n=='minimummin9497',layer=1.)
SK.CF['ali']=dict(file=SKN+'/ALICEGAMERPRO27.png',slim=True,layer=.42,flat=True,bare=1);SK.CF['starsee36']=dict(file=HERE+'/skins/starsee36.png',slim=False,layer=.8)
def wear(who):
    """only the peak of the cap of starsee36"""
    h=Box()
    if who=='starsee36':h.box((0,-5.5,5.75),(7.6,3.2,.5),(66,140,98),(6,0,0));h.box((0,-5.5,5.47),(7.5,3.1,.2),(40,92,64),(6,0,0))
    return(h.make(who+' hat') if h.V else None),None
RG.wear=wear
