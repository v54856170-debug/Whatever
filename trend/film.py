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
    a=rgba(p);ys,xs=np.where(a[...,3]>40);m=60;a=np.pad(a,((m,m),(m,m),(0,0)));y0,y1,x0,x1=ys.min(),ys.max()+2*m,xs.min(),xs.max()+2*m;a=a[y0:y1,x0:x1];k=h/(a.shape[0]-2*m);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);r=round(9*U);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));q=cv2.GaussianBlur(cv2.dilate(a[...,3],e),(0,0),1.1);z=np.zeros_like(a);z[...,:3]=q[...,None];z[...,3]=q;al=a[...,3:]/255;return z*(1-al)+a
def stick(base,im,cx,fy,rot,sx,sy):
    h,w=im.shape[:2];M=cv2.getRotationMatrix2D((w/2,h*.93),rot,1.);M[0]=M[0]*1;A=np.array([[sx,0,cx-w/2*sx],[0,sy,fy-h*.93*sy],[0,0,1]])@np.vstack([M,[0,0,1]]);x0,y0=int(cx-w*.75),int(fy-h*1.15);A[0,2]-=x0;A[1,2]-=y0;over(base,cv2.warpAffine(im,A[:2],(int(w*1.5),int(h*1.35)),flags=cv2.INTER_LINEAR),1,x0,y0)
_L={}
def get(k,f):
    if k not in _L:_L[k]=f()
    return _L[k]
def popup(name):
    w,h=round(268*U),round(216*U);im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);steps(d,(0,0,w,h),hx('#ffe6f3')+(255,),3,hx('#f5b6da')+(255,),3);sz=26
    while ft(sz).getlength(f'Just {name}.')>w*.90:sz-=.5
    d.text((w/2,h*.34),f'Just {name}.',font=ft(sz),fill=(25,18,24),anchor='mm');text(d,(w/2,h*.67),'OK',ft(31),(255,255,255),4,hx('#b4639b'),'mm');return prem(im)
def shade(c,room):
    """light on the character like in the room: warm from the window side, a little violet on the other"""
    g=np.linspace(0,1,W,dtype=np.float32)[None,:,None];g=g if room=='back' else 1-g;c=c.copy();k=(np.array([1.0,.95,1.0])*(1-g)*.96+np.array([1.06,1.02,.97])*g).astype(np.float32);c[...,:3]=np.minimum(c[...,:3]*k,c[...,3:]);return c
def red(b,c,who,u):
    """the glitch after the line: the room and the text box in red, the character close in front of it in black and magenta, more of it sinks into the black with every picture"""
    z=1.42+.05*u;A=np.array([[z,0,W*(.47-.50*z)],[0,z,H*(.50-.36*z)+H*.03*u]],np.float32);c=cv2.warpAffine(c,A,(W,H),flags=cv2.INTER_LINEAR);b=b.copy();over(b,boxes(PL.CAST[who]));lum=lambda a:a[...,:3]@np.array([.30,.59,.11],np.float32)/255
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);g=cv2.remap(lum(b).astype(np.float32),xx+26*U*u*np.sin(yy/(31*U)+7*u)*(xx/W)**2,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);v=((g-.24-.22*u)/.50).clip(0,1);o=np.zeros((H,W,3),np.float32);o[...,0]=255*v;o[...,2]=255*((g-.93)/.05).clip(0,1)
    al=c[...,3:]/255;L=lum(c)/np.maximum(al[...,0],.02);hot=c[...,0]-np.maximum(c[...,1],c[...,2])>70;th=.62+.31*u;p=np.zeros_like(o);p[L>.26+.26*u]=(74,0,0);p[L>th]=(255,0,255);p[hot]=(255,16,8);p[(L<.13)]=(0,0,0);return o*(1-al)+p*al
def frame(i):
    t=i/PL.FPS;k,s=PL.scene(t)
    if t<PL.SC[0][2]:return rd(f'{WK}/title/{i:04d}.png')[...,[2,1,0]].astype(np.float32)
    if t>=PL.FADE[1]:return np.zeros((H,W,3),np.float32)
    who,room,a,e,*_=s;R=get(room,lambda:rd(f'{WK}/bg/{room}.png')[...,[2,1,0]].astype(np.float32));sp=(27 if k<3 else 39)*U;zz=1+.055*out3((t-PL.HIT)/.30) if PL.HIT<=t<PL.RED[1] else 1.;x=8+sp*(t-a);y=(R.shape[0]-H)/2;M=np.array([[1/zz,0,x+W/2*(1-1/zz)],[0,1/zz,y+H*.4*(1-1/zz)]],np.float32);b=cv2.warpAffine(R,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    c=rgba(f'{WK}/char/{i:04d}.png')
    if PL.RED[0]<=t<PL.RED[1]:return red(b,c,who,(t-PL.RED[0])/(PL.RED[1]-PL.RED[0]))
    if c.shape[1]!=W:c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255)
    if zz!=1:c=cv2.warpAffine(c,np.array([[1/zz,0,W/2*(1-1/zz)],[0,1/zz,H*.4*(1-1/zz)]],np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    c=shade(c,room);sh=cv2.GaussianBlur(cv2.resize(c[...,3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),9);sh=cv2.resize(sh,(W,H));b*=1-(sh[...,None]/255)*.24
    # the bright room spills a little over the edge of the character
    q=cv2.GaussianBlur(cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),10);q=cv2.resize(q,(W,H));ed=c[...,3]/255*(1-cv2.resize(cv2.GaussianBlur(cv2.resize(c[...,3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),4),(W,H))/255);over(b,c);b+=(255-b)*(q/255)**2*np.clip(ed,0,1)[...,None]*.55
    b=tone(glow((b/255).clip(0,1),.30))*255;b=b.astype(np.float32);over(b,get(('box',who),lambda:boxes(PL.CAST[who])))
    aa=((t*1.6)%1);ax=918*U+3*U*math.sin(aa*2*math.pi);q=round(3*U);yy=681*U
    for r in range(4):cv2.rectangle(b,(int(ax+r*q),int(yy-(3-r)*q)),(int(ax+(r+1)*q)-1,int(yy+(4-r)*q)-1),(255,255,255),-1)
    ph=2*math.pi*(t-a)/1.8;hn=PL.head_name(who,PL.eyes(t));st=get(hn,lambda:sticker(f'{WK}/heads/{hn}.png',190*U));up=.45*max(0,math.sin(ph-.6))+.75*PL.beat(t,.07,.10);sq=math.sin(2*ph-1.2)*.012;stick(b,st,(818+3*math.sin(ph))*U,(662-9*up)*U,3.4*math.sin(ph-.3),1+sq,1-sq)
    if k==4:
        for tp,x,y in PL.POP:
            if t>=tp:
                p=get('pop',lambda:popup(PL.CAST[who]));g=min(1,(t-tp)/.12);g=.6+.4*out3(g)+.05*math.sin(min(1,(t-tp)/.2)*math.pi);q=cv2.resize(p,None,fx=g,fy=g,interpolation=cv2.INTER_LINEAR) if abs(g-1)>.004 else p;over(b,q,1,x*W+(p.shape[1]-q.shape[1])/2,y*H+(p.shape[0]-q.shape[0])/2)
    if t>PL.FADE[0]:b*=1-ss((t-PL.FADE[0])/(PL.FADE[1]-PL.FADE[0]))
    return b
if __name__=='__main__':
    out=sys.argv[1];a,b,st=[int(v) for v in sys.argv[2:5]];os.makedirs(out,exist_ok=True)
    for i in range(a,b+1,st):cv2.imwrite(f'{out}/{i:04d}.png',frame(i).clip(0,255).round().astype(np.uint8)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
