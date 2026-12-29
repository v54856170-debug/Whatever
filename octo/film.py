"""Puts everything together: python film.py OUTDIR first last step    needs in the folder WORK: char/NNNN.png and lines/NNNN.png from render.py"""
import os,sys,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import dance as DA
WK=os.environ['WORK'];W,H=1152,1440;U=W/576;cv2.setNumThreads(1);WHITE=np.array([251,253,250],np.float32);SHADE=np.array([184,187,184],np.float32)
rd=lambda p:cv2.imread(p,cv2.IMREAD_UNCHANGED)
def rgba(p):
    a=rd(p).astype(np.float32)[...,[2,1,0,3]]
    if a.shape[1]!=W:a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
    a[...,:3]*=a[...,3:]/255;return a
# ---------- the soft shadows of leaves on the wall: shots 1 and 5 (top left, bottom left) and 2 and 6 (top right, a big one at the bottom right)
def leaves():
    rng=np.random.default_rng(5);S=2;L=[]
    def blob(d,c,n,spread,size,ang):
        for _ in range(n):
            x,y=c+rng.normal(0,1,2)*spread;q=np.radians(ang+rng.normal(0,34));l=size*(.7+.6*rng.random());w=l*.30;t=np.linspace(0,2*np.pi,24);p=np.stack([np.cos(t)*l,np.sin(t)*w*(1-.35*np.cos(t))],1)@np.array([[np.cos(q),np.sin(q)],[-np.sin(q),np.cos(q)]])+[x,y];d.polygon([(a*S,b*S) for a,b in p],fill=255)
    for k in(0,1):
        im=Image.new('L',(576*S,720*S),0);d=ImageDraw.Draw(im);z=lambda *P:d.polygon([(a*S,b*S) for a,b in P],fill=255)
        if k==0:z((-20,-20),(165,-20),(120,60),(95,150),(40,215),(-20,300));blob(d,np.array([95.,95.]),26,np.array([42,52]),40,135);z((-20,560),(40,590),(95,650),(110,740),(-20,740));blob(d,np.array([40.,650.]),8,np.array([30,34]),36,50)
        else:z((600,-20),(505,-20),(540,70),(600,110));blob(d,np.array([560.,35.]),14,np.array([34,34]),34,60);z((600,235),(600,740),(255,740),(330,560),(470,400))
        a=cv2.resize(np.asarray(im),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255;L.append(cv2.GaussianBlur(a,(0,0),9*U)[...,None])
    return L
LEAF=leaves()
def ink(i):
    """thin lines around every part, like in the drawing"""
    a=rd(f'{WK}/lines/{i:04d}.png');q=(a.astype(np.int32)+32)//64;q=q[...,0]*125+q[...,1]*25+q[...,2]*5+(q[...,3]>2);e=np.zeros(q.shape,np.uint8);e[:,1:]|=q[:,1:]!=q[:,:-1];e[1:]|=q[1:]!=q[:-1];al=(a[...,3]>127).astype(np.uint8);o=np.zeros_like(e);o[:,1:]|=al[:,1:]!=al[:,:-1];o[1:]|=al[1:]!=al[:-1]
    f=lambda e,w:cv2.GaussianBlur(cv2.dilate(e*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(w,w))),(0,0),.8).astype(np.float32)/255
    return np.maximum(f(e,2)*.80,f(o,4)*.96)[...,None]
_T={}
def words(n,white):
    """black letters at the top left, with a white rim"""
    if (n,white) not in _T:
        q=3;im=Image.new('RGBA',(round(230*U)*q,round(70*U)*q),(0,0,0,0));d=ImageDraw.Draw(im);f=ImageFont.truetype(HERE+'/font/league-spartan-latin-500-normal.woff2',round(27*U*q));L=DA.SAY[n].split('\n');y0=31-(len(L)-1)*14.4
        for w_,c in((round(2.6*U*q),(255,255,255)),(round(.42*U*q),(10,10,12))):
            if c[0]>200 and not white:continue
            for j,s in enumerate(L):d.text((6.5*U*q,(y0+j*28.8+9)*U*q),s,font=f,fill=c,stroke_width=w_,stroke_fill=c,anchor='ls')
        a=np.asarray(im.resize((im.width//q,im.height//q),Image.LANCZOS)).astype(np.float32);a[...,:3]*=a[...,3:]/255;_T[n,white]=a
    return _T[n,white]
def focus(f,i):
    """the start: everything is out of focus and a little brighter, and gets sharp on the first word"""
    s=DA.src(i);q=np.clip((s-8.5)/7.,0,1);q=1-q*q*(3-2*q)
    if q<.004:return f
    z=1+.05*q;f=cv2.warpAffine(f,np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]],np.float32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);f=cv2.GaussianBlur(f,(0,0),max(.3,15*U*q),borderType=cv2.BORDER_REPLICATE);return f+(255-f)*.10*q
def frame(i):
    k=DA.shot(i);mv=DA.move(i);b=np.empty((H,W,3),np.float32);b[:]=WHITE;leaf=None
    if k%4<2:
        l=LEAF[k%4];M=np.array([[1.06,0,-.03*W+mv[3]*U*.30],[0,1.06,-.03*H+mv[4]*U*.30]],np.float32);l=cv2.warpAffine(l,M,(W,H),borderMode=cv2.BORDER_REPLICATE)[...,None];leaf=l;b+=(SHADE-WHITE)*l        # the wall moves a third as much as octo
    c=rgba(f'{WK}/char/{i:04d}.png');al=c[...,3:]/255;L=ink(i)
    if k%4==1:c[...,:3]*=1-.26*leaf                                            # the big shadow also falls on octo
    if k==7:                                                                   # the last one stands in the dark, only the rim stays light
        x=(DA.src(i)-DA.CUT[7])/45;small=cv2.resize(al[...,0],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);inner=cv2.erode(small,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)));inner=np.roll(np.roll(inner,5,0),-4,1);inner=cv2.resize(cv2.GaussianBlur(inner,(0,0),5.5),(W,H))[...,None]
        g=(c[...,:3]@np.array([.30,.59,.11],np.float32))[...,None];d=(c[...,:3]*.72+g*.28)*np.array([.50,.46,.55],np.float32);c[...,:3]=c[...,:3]*(1-inner)+d*inner
        n=np.random.default_rng(i//2).normal(0,1,(H//2,W//2,3)).astype(np.float32);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR);c[...,:3]+=n*(5+20*max(0,x-.35))*al                       # and the grain grows
    f=b*(1-al)+c[...,:3];f=f*(1-L)+np.array([26,20,30],np.float32)*L
    if DA.word(i)<0:return focus(f,i).clip(0,255)
    f=focus(f,i);t=words(DA.word(i),True);h,w=t.shape[:2];a=t[...,3:]/255;f[:h,:w]=f[:h,:w]*(1-a)+t[...,:3];return f.clip(0,255)
if __name__=='__main__':
    out=sys.argv[1];a,b,st=[int(v) for v in sys.argv[2:5]];os.makedirs(out,exist_ok=True)
    for i in range(a,b+1,st):cv2.imwrite(f'{out}/{i:04d}.png',(frame(i)[...,::-1]+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2])
