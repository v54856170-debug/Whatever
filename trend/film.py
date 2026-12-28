"""Puts everything together.  python film.py OUTDIR first last step   
needs in the folder WORK: title/NNNN.png (the opening of the original clip, see title.py), bg/front.png, bg/back.png, char/NNNN.png, heads/*.png"""
import os,sys,math,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import play as PL
WK=os.environ['WORK'];W,H=1440,1072;U=W/968;cv2.setNumThreads(1);from look import glow,tone
FN=HERE+'/font/jersey-10-latin-400-normal.woff2';ft=lambda s,b=0:ImageFont.truetype(FN,round(s*1.3*U))
rd=lambda p:cv2.imread(p,cv2.IMREAD_UNCHANGED)
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5));ss=lambda x:(lambda c:c*c*(3-2*c))(min(1,max(0,x)));out3=lambda x:1-(1-min(1,max(0,x)))**3
def prem(im):a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
def over(base,la,k=1.,x=0,y=0):
    """la: premultiplied RGBA float picture, placed with its corner at x,y"""
    h,w=la.shape[:2];x,y=int(round(x)),int(round(y));x0,y0,x1,y1=max(0,x),max(0,y),min(base.shape[1],x+w),min(base.shape[0],y+h)
    if x1<=x0 or y1<=y0:return
    q=la[y0-y:y1-y,x0-x:x1-x];a=q[...,3:]*(k/255);b=base[y0:y1,x0:x1];b*=1-a;b+=q[...,:3]*k
def rgba(p):a=rd(p).astype(np.float32)[...,[2,1,0,3]];a[...,:3]*=a[...,3:]/255;return a
def text(d,xy,s,f,fill,st,sc,anchor='la'):d.text(xy,s,font=f,fill=fill,stroke_width=round(st*U),stroke_fill=sc,anchor=anchor)
def steps(d,b,fill,k,line=None,lw=0):
    """a box with pixel-stepped corners"""
    x0,y0,x1,y1=b;k=round(k*U)
    for c,g in((line,0),(fill,round(lw*U))) if line else((fill,0),):
        for i,(a,e) in enumerate(((0,2),(1,1),(2,0))):d.rectangle((x0+g+a*k,y0+g+e*k,x1-g-a*k-1,y1-g-e*k-1),fill=c)
# ---------- the text box of the scenes
def boxes(name):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);B=(round(18*U),round(535*U),round(951*U),round(699*U));steps(d,B,(255,255,255,255),3)
    m=np.asarray(im)[...,3]>0;yy,xx=np.mgrid[0:H,0:W];g=np.zeros((H,W,4),np.float32);k=(yy-B[1])/(B[3]-B[1]);c0,c1=np.array(hx('#f77fbd')),np.array(hx('#ffc3e2'));mid=1-np.abs(k*2-1.25).clip(0,1);col=c0+(c1-c0)*(mid[...,None]*.55)
    px=round(4*U);gx,gy=(xx//px)*px,(yy//px)*px;st=36*U;u,v=(gx+gy)/st,(gx-gy)/st;dots=np.hypot(u-np.round(u),v-np.round(v))<.29;col=np.where(dots[...,None],col*np.array([.955,.80,.90]),col);g[...,:3]=col;g[...,3]=205;er=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=round(2.6*U));g[(er==0)]=(255,226,241,255);g[~m]=0;im=Image.fromarray(g.clip(0,255).astype(np.uint8),'RGBA');d=ImageDraw.Draw(im)
    f=ft(27);w=max(192*U,d.textlength(name,font=f)+54*U);t=Image.new('RGBA',(W,H),(0,0,0,0));td=ImageDraw.Draw(t);steps(td,(round(56*U),round(489*U),round(56*U+w),round(537*U)),(255,238,247,236),3);t=np.asarray(t).copy();t[round(535*U):]=0;im=Image.alpha_composite(im,Image.fromarray(t,'RGBA'));d=ImageDraw.Draw(im);text(d,(56*U+w/2,514*U),name,f,(255,255,255),2.4,hx('#8a3a8c'),'mm')
    f=ft(15.5,500);x=330*U
    for s in('History','Skip','Auto','Save','Load','Settings'):d.text((x,673*U),s,font=f,fill=hx('#6b3a55') if s!='Skip' else hx('#a45f83'));x+=d.textlength(s+' ',font=f)+4*U
    return prem(im)
# ---------- the sticker: the head with a white rim
def sticker(p,h):
    """h: height of a head without anything on it (all heads are rendered at the same size)"""
    q=np.where(rgba(os.path.join(os.path.dirname(p),PL.CAST[3]+'.png'))[...,3]>40)[0];a=rgba(p);ys,xs=np.where(a[...,3]>40);m=60;a=np.pad(a,((m,m),(m,m),(0,0)));y0,y1,x0,x1=ys.min(),ys.max()+2*m,xs.min(),xs.max()+2*m;a=a[y0:y1,x0:x1];k=h/(q.max()-q.min());a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);r=round(9*U);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));q=cv2.GaussianBlur(cv2.dilate(a[...,3],e),(0,0),1.1);z=np.zeros_like(a);z[...,:3]=q[...,None];z[...,3]=q;al=a[...,3:]/255;return z*(1-al)+a
def stick(base,im,cx,fy,rot):
    h,w=im.shape[:2];A=np.vstack([cv2.getRotationMatrix2D((w/2,h*.97),rot,1.),[0,0,1]]);A=np.array([[1,0,cx-w/2],[0,1,fy-h*.97],[0,0,1]])@A;x0,y0=int(cx-w*.8),int(fy-h*1.25);A[0,2]-=x0;A[1,2]-=y0;over(base,cv2.warpAffine(im,A[:2],(int(w*1.6),int(h*1.45)),flags=cv2.INTER_LINEAR),1,x0,y0)
_L={}
def get(k,f):
    if k not in _L:_L[k]=f()
    return _L[k]
def popup(name):
    """the little window: light pink, a thin edge, plain letters, a round OK"""
    q=3;w,h=round(266*U)*q,round(218*U)*q;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,w-1,h-1),round(4*U*q),fill=hx('#f6b9dc')+(255,));g=round(2.2*U*q);d.rounded_rectangle((g,g,w-1-g,h-1-g),round(3*U*q),fill=hx('#ffe6f4')+(255,));F=HERE+'/font/roboto-latin-400-normal.woff2';sz=25.5
    while ImageFont.truetype(F,round(sz*U*q)).getlength(f'Just {name}.')>w*.90:sz-=.5
    d.text((w/2,h*.337),f'Just {name}.',font=ImageFont.truetype(F,round(sz*U*q)),fill=(16,12,16),anchor='mm');d.text((w/2,h*.663),'OK',font=ImageFont.truetype(HERE+'/font/fredoka-latin-700-normal.woff2',round(29*U*q)),fill=(255,255,255),stroke_width=round(4.2*U*q),stroke_fill=hx('#b3589b'),anchor='mm');return prem(im.resize((w//q,h//q),Image.LANCZOS))
def shade(c,room):
    """light on the character like in the room: warm from the window side, a little violet on the other"""
    g=np.linspace(0,1,W,dtype=np.float32)[None,:,None];g=g if room=='back' else 1-g;c=c.copy();k=(np.array([1.0,.95,1.0])*(1-g)*.96+np.array([1.06,1.02,.97])*g).astype(np.float32);c[...,:3]=np.minimum(c[...,:3]*k,c[...,3:]);return c
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def red(b,c,who,u):
    """the glitch after the line, like in the clip: the room and the text box in red with burnt out windows, close in front of it the character, nearly black with thin
    pink lines; its red eyes and everything light slide down out of the face, which sinks into the black from the top"""
    n=c.shape[1]/W;z=1.95;A=np.array([[z/n,0,W*(.485-.5*z)],[0,z/n,H*(.055-.02*z)]],np.float32);c=cv2.warpAffine(c,A,(W,H),flags=cv2.INTER_LINEAR)
    b=b.copy();over(b,boxes(PL.NAME[who]));lum=lambda a:(a[...,:3]@np.array([.30,.59,.11],np.float32))/255;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    g=lum(b).astype(np.float32);k=sm(.62,.80,xx/W)*(yy<530*U)*min(1,.25+u*1.4);g=g*(1-k)+cv2.blur(g,(1,round(150*U)))*k                          # the window side smears downwards
    o=np.zeros((H,W,3),np.float32);box=yy>535*U;v=np.where(box,sm(.10,.62,g),sm(.24+.10*u,.86,g)*.86);burnt=(~box)&(g>.83-.05*u)&(g<.955);v=np.where(burnt,0,v);o[...,0]=255*v;hot=(~box)&(g>=.955)&(yy<490*U);o[hot]=(255,0,255)
    al=c[...,3:]/255;full=al[...,0]>.5;col=c[...,:3]/np.maximum(al,.02);L=cv2.medianBlur((lum(col).clip(0,1)*255).astype(np.uint8),9).astype(np.float32)/255
    eye=lambda q:(q[...,0]>150)&(q[...,1]<60)&(q[...,2]<60);hair=full&(yy<(44+8.5*24.5*.985)*z*U-(.02*z-.055)*H)&((L<.36)|((col[...,0]-col[...,1]>95)&~eye(col)))
    e0=eye(col)&full;ye,xe=np.where(e0) if e0.any() else (np.array([H*.4]),np.array([W*.5]));y0,y1=ye.min(),ye.max();eh=y1-y0;lid=yy<y0+eh*.20                                                                     # heavy lids
    hole=cv2.morphologyEx(e0.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((round(eh*.7),)*2,np.uint8))>0                                         # the eyes with their pupils
    dy=round((14+118*u)*U);mv=lambda q:np.concatenate([np.repeat(q[:1],dy,0),q[:-dy]],0) if dy else q;c2,L2,e2,h2=mv(col),mv(L),mv(e0&~lid),mv(hole)
    p=np.zeros_like(o);p[full&(L>.17)]=(44,0,0);p[full&(L>.27)&hair]=(70,0,0)
    low=full&~hair;edge=yy>y0-eh*.2+u*(y1-y0)*3.1;p[low]=(0,0,0);p[low&(L>.30)&(L<.42)&edge]=(88,0,0);p[low&(L2>.80)&edge&~h2]=(255,0,255)
    G=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.6);gr=np.hypot(cv2.Sobel(G,cv2.CV_32F,1,0),cv2.Sobel(G,cv2.CV_32F,0,1));line=full&(gr>.16)&low;p[line&(p[...,0]<120)]=(226,0,226)
    ring=cv2.morphologyEx(hole.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((round(3*U),)*2,np.uint8))>0;p[ring&full]=(170,0,170)                        # what is left of the face: the outline of the eyes
    show=h2&full&~(hair&(yy<y0));p[show]=(0,0,0);p[show&e2]=(255,22,14);gl=cv2.GaussianBlur((show&e2).astype(np.float32),(0,0),15*U);out=o*(1-al)+p*al;out[...,0]+=gl*150*al[...,0]
    return np.clip(out,0,255)
def frame(i):
    t=i/PL.FPS;k,s=PL.scene(t)
    if t<PL.SC[0][2]:return rd(f'{WK}/title/{i:04d}.png')[...,[2,1,0]].astype(np.float32)
    if t>=PL.FADE[1]:return np.zeros((H,W,3),np.float32)
    who,room,a,e=s;R=get(room,lambda:rd(f'{WK}/bg/{room}.png')[...,[2,1,0]].astype(np.float32));sp=(27 if k<3 else 39)*U;x=8+sp*(t-a);y=(R.shape[0]-H)/2
    zoom=math.exp(-(t-a)/.30) if k==0 else 0;z1,z2=1+.522*zoom,1+.254*zoom                                                                 # scene 1 opens with a quick zoom out: the room more than the character
    M=np.array([[1/z1,0,x+639*U*(1-1/z1)],[0,1/z1,y+331*U*(1-1/z1)]],np.float32);b=cv2.warpAffine(R,M,(W,H),flags=(cv2.INTER_CUBIC if z1>1.01 else cv2.INTER_LINEAR)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
    c=rgba(f'{WK}/char/{i:04d}.png')
    if PL.RED[0]<=t<PL.RED[1]:return red(b,c,who,(t-PL.RED[0])/(PL.RED[1]-PL.RED[0]))
    if c.shape[1]!=W:c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255)
    if z2>1.002:c=cv2.warpAffine(c,np.array([[1/z2,0,440*U*(1-1/z2)],[0,1/z2,348*U*(1-1/z2)]],np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    c=shade(c,room);sh=cv2.GaussianBlur(cv2.resize(c[...,3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),9);sh=cv2.resize(sh,(W,H));b*=1-(sh[...,None]/255)*.24
    # the bright room spills a little over the edge of the character
    q=cv2.GaussianBlur(cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),10);q=cv2.resize(q,(W,H));ed=c[...,3]/255*(1-cv2.resize(cv2.GaussianBlur(cv2.resize(c[...,3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),4),(W,H))/255);over(b,c);b+=(255-b)*(q/255)**2*np.clip(ed,0,1)[...,None]*.55
    b=tone(glow((b/255).clip(0,1),.30))*255;b=b.astype(np.float32);over(b,get(('box',who),lambda:boxes(PL.NAME[who])))
    aa=((t*1.6)%1);ax=918*U+3*U*math.sin(aa*2*math.pi);q=round(3*U);yy=681*U
    for r in range(4):cv2.rectangle(b,(int(ax+r*q),int(yy-(3-r)*q)),(int(ax+(r+1)*q)-1,int(yy+(4-r)*q)-1),(255,255,255),-1)
    stick(b,get(('st',who),lambda:sticker(f'{WK}/heads/{PL.CAST[who]}.png',206*U)),820*U,680*U,7.4*math.cos(2*math.pi*(t-a)/1.91))              # the head swings like the little figure in the clip
    if k==4:
        for tp,x,y in PL.POP:
            if t>=tp-.01:over(b,get('pop',lambda:popup(PL.NAME[who])),1,x*W,y*H)
    if t>PL.FADE[0]:b*=1-(t-PL.FADE[0])/(PL.FADE[1]-PL.FADE[0])
    return b
if __name__=='__main__':
    out=sys.argv[1];a,b,st=[int(v) for v in sys.argv[2:5]];os.makedirs(out,exist_ok=True)
    for i in range(a,b+1,st):cv2.imwrite(f'{out}/{i:04d}.png',frame(i).clip(0,255).round().astype(np.uint8)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
