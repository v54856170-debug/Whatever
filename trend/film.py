"""Puts everything together.  python film.py OUTDIR first last step   (needs bg/day.png, bg/dusk.png, char/NNNN.png, small/*.png in the folder WORK)"""
import os,sys,math,numpy as np,cv2;from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import play as PL
WK=os.environ['WORK'];W,H=1440,1072;U=W/968;cv2.setNumThreads(1)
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
def wrap(s,f,w):
    L=[''];
    for q in s.split(' '):
        z=(L[-1]+' '+q).strip()
        if f.getlength(z)>w:L.append(q)
        else:L[-1]=z
    return L
FT=ft(28.5)
def line(t):
    for s,a,b,x in PL.LN:
        k,sc=PL.scene(t)
        nx=[q[1] for q in PL.LN if q[1]>a]
        if k==s and a<=t<(nx[0] if nx else 99):
            n=min(len(x),int((t-a)/(b-a)*len(x))+1);im=Image.new('RGBA',(round(660*U),round(96*U)),(0,0,0,0));d=ImageDraw.Draw(im);c=0
            for r,l in enumerate(wrap('“'+x+'”',FT,628*U)):
                sh=l[:max(0,n+1-c)] if n<len(x) else l;c+=len(l)+1
                if sh:text(d,(6*U,(2+r*39)*U),sh,FT,(255,255,255),2.6,hx('#7d3f66'))
            return prem(im)
# ---------- the sticker: the chibi with a white rim
def sticker(p,h):
    a=rgba(p);ys,xs=np.where(a[...,3]>40);m=60;a=np.pad(a,((m,m),(m,m),(0,0)));y0,y1,x0,x1=ys.min(),ys.max()+2*m,xs.min(),xs.max()+2*m;a=a[y0:y1,x0:x1];k=h/(a.shape[0]-2*m);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);r=round(9*U);e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));q=cv2.GaussianBlur(cv2.dilate(a[...,3],e),(0,0),1.1);z=np.zeros_like(a);z[...,:3]=q[...,None];z[...,3]=q;al=a[...,3:]/255;return z*(1-al)+a
def stick(base,im,cx,fy,rot,sx,sy):
    h,w=im.shape[:2];M=cv2.getRotationMatrix2D((w/2,h*.93),rot,1.);M[0]=M[0]*1;A=np.array([[sx,0,cx-w/2*sx],[0,sy,fy-h*.93*sy],[0,0,1]])@np.vstack([M,[0,0,1]]);x0,y0=int(cx-w*.75),int(fy-h*1.15);A[0,2]-=x0;A[1,2]-=y0;over(base,cv2.warpAffine(im,A[:2],(int(w*1.5),int(h*1.35)),flags=cv2.INTER_LINEAR),1,x0,y0)
# ---------- title screen, painted big so the zoom stays sharp
Q=1.9
def title():
    w,h=round(W*Q),round(H*Q);u=U*Q;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);PK,LT=hx('#f7b3dc'),hx('#fde3f1');p=5*u;yy,xx=np.mgrid[0:h,0:w];gx,gy=(xx//p+.5)*p/u,(yy//p+.5)*p/u
    edge=262+18*np.sin((gy+40)/230);r=np.hypot(gx-150,gy-112);a=np.zeros((h,w,4),np.uint8);a[(gx<edge)]=(*LT,255);a[(gx>=edge-26)&(gx<edge)]=(*PK,255);a[r<192]=(*PK,255);a[r<172]=(*LT,255);im=Image.fromarray(a,'RGBA');d=ImageDraw.Draw(im)
    def art(rows,x,y,s,pal):
        for j,l in enumerate(rows):
            for i,c in enumerate(l):
                if c in pal:d.rectangle((round((x+i*s)*u),round((y+j*s)*u),round((x+(i+1)*s)*u)-1,round((y+(j+1)*s)*u)-1),fill=pal[c])
    # a pixel heart as the badge, a sword across it, a small heart
    HT=['..111111....111111..','.12222221..12222221.','1222222221122222222 1'.replace(' ',''),'12222222222222222221','12222222222222222221','12222222222222222221','12222222222222222221','12222222222222222221','.122222222222222221.','..1222222222222221..','...12222222222221...','....122222222221....','.....1222222221.....','......12222221......','.......122221.......','........1221........','.........11.........']
    art(HT,18,-6,13.4,{'1':hx('#3f8fb4'),'2':hx('#5cc3e6')});art([l.replace('1','.') for l in HT],24,-2,12.8,{'2':hx('#6ed0f0')})
    SW=['.............11','............121','...........121.','..........121..','.........121...','........121....','.......121.....','..3...121......','..33.121.......','...3321........','....33.........','...4.33........','..4...3........','55.............','55.............'];art(SW,240,-44,8.6,{'1':hx('#2f8f7d'),'2':hx('#7ff0dc'),'3':hx('#2b6f63'),'4':hx('#7a5530'),'5':hx('#4a3220')})
    art(['.11.11.','1221221','1222221','.12221.','..121..','...1...'],286,66,7.0,{'1':hx('#c2407e'),'2':hx('#ff7fb6')})
    big=ImageFont.truetype(FN,round(112*u))
    for s,y,cs,xs in(('DOKI',66,['#e8586a','#f58fc0','#8fe08a','#ffb45c'],[44,97,152,205]),('DOKI',138,['#a06be0','#f58fc0','#8fe08a','#a06be0'],[36,91,146,200])):
        for q,(c,cc,x) in enumerate(zip(s,cs,xs)):
            t=Image.new('RGBA',(round(110*u),round(120*u)),(0,0,0,0));ImageDraw.Draw(t).text((55*u,60*u),c,font=big,fill=hx(cc),stroke_width=round(4.5*u),stroke_fill=(255,255,255),anchor='mm');t=t.rotate([7,-5,4,-6][q]*(1 if y<100 else -1),resample=Image.BICUBIC);im.alpha_composite(t,(max(0,round((x-28)*u)),max(0,round((y-52)*u))))
    t=Image.new('RGBA',(round(270*u),round(80*u)),(0,0,0,0));td=ImageDraw.Draw(t);td.rectangle((round(8*u),round(16*u),round(262*u),round(62*u)),fill=(255,253,250),outline=hx('#3a3340'),width=round(3*u));td.text((135*u,39*u),'Minecraft Club!',font=ImageFont.truetype(FN,round(44*u)),fill=hx('#2b2530'),anchor='mm');t=t.rotate(4,resample=Image.BICUBIC);im.alpha_composite(t,(round(26*u),round(176*u)));d=ImageDraw.Draw(im)
    f=ImageFont.truetype(FN,round(45*u))
    for i,s in enumerate(('New Game','Load Game','Settings','Help','Quit')):d.text((34*u,(462+i*50)*u),s,font=f,fill=(255,255,255),stroke_width=round(4*u),stroke_fill=hx('#b4639b'))
    return prem(im)
def dots(t,z):
    """pink dots drifting over white, drawn directly at the right zoom"""
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);p=4*U;x=((xx-W*.49)/z+W*.49)/U;y=((yy-H*.54)/z+H*.54)/U;s=81.;x=x+9*t;y=y+9*t;c=np.floor(x/4)*4+2;e=np.floor(y/4)*4+2;u,v=(c+e)/(2*s),(c-e)/(2*s);d=np.hypot(u-np.round(u),v-np.round(v))*s*1.4142;m=(d<30)[...,None];return np.where(m,np.array(hx('#fdd5ec'),np.float32),np.array([255.,253.,254.],np.float32))
_L={}
def get(k,f):
    if k not in _L:_L[k]=f()
    return _L[k]
def popup(name):
    w,h=round(268*U),round(216*U);im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);steps(d,(0,0,w,h),hx('#ffe6f3')+(255,),3,hx('#f5b6da')+(255,),3);d.text((w/2,h*.34),f'Just {name}.',font=ft(26,500),fill=(25,18,24),anchor='mm');text(d,(w/2,h*.67),'OK',ft(31),(255,255,255),4,hx('#b4639b'),'mm');return prem(im)
def frame(i):
    t=i/PL.FPS;k,s=PL.scene(t)
    if t<PL.SC[0][2]:
        z=1+.35*math.exp(-t/.25)+.48*math.exp(-t/1.7);b=dots(t,z)
        for who,t0,cx,fy,sz,col in PL.SIL:
            a=ss((t-t0)/.42)
            if a<=0:continue
            m=get(('t',who),lambda:rgba(f'{WK}/small/title{who}.png')[...,3]);ys,xs=np.where(m>40);m=m[ys.min():ys.max()+1,xs.min():xs.max()+1];hh=sz*H*z;kk=hh/m.shape[0];mm=cv2.resize(m,None,fx=kk,fy=kk,interpolation=cv2.INTER_AREA if kk<1 else cv2.INTER_CUBIC).clip(0,255);la=np.zeros((*mm.shape,4),np.float32);la[...,:3]=np.array(hx(col))*(mm[...,None]/255);la[...,3]=mm
            y=fy+.13*(1-out3((t-t0)/.75))+.004*math.sin(2*math.pi*(t-t0)/1.8);X=((cx-.49)*z+.49)*W-mm.shape[1]/2;Y=((y-.54)*z+.54)*H-mm.shape[0];over(b,la,a,X,Y)
        T=get('title',title);M=np.array([[z/Q,0,W*.49*(1-z)],[0,z/Q,H*.54*(1-z)]],np.float32);over(b,cv2.warpAffine(T,M,(W,H),flags=cv2.INTER_AREA if z/Q<1 else cv2.INTER_LINEAR));return b
    if t>=PL.FADE[1]:return np.zeros((H,W,3),np.float32)
    who,room,a,e,*_=s;R=get(room,lambda:rd(f'{WK}/bg/{room}.png')[...,[2,1,0]].astype(np.float32));sp=(27 if k<3 else 39)*U;zz=1+.055*out3((t-47.45)/.35) if 47.45<=t<49.05 else 1.;x=(8+sp*(t-a))if k else 8+sp*(t-a);y=(R.shape[0]-H)/2;M=np.array([[1/zz,0,x+W/2*(1-1/zz)],[0,1/zz,y+H*.4*(1-1/zz)]],np.float32);b=cv2.warpAffine(R,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    c=rgba(f'{WK}/char/{i:04d}.png')
    if c.shape[1]!=W:c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC)
    if zz!=1:c=cv2.warpAffine(c,np.array([[1/zz,0,W/2*(1-1/zz)],[0,1/zz,H*.4*(1-1/zz)]],np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    sh=cv2.GaussianBlur(cv2.resize(c[...,3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),9);sh=cv2.resize(sh,(W,H));b*=1-(sh[...,None]/255)*.26;over(b,c);over(b,get(('box',who),lambda:boxes(PL.CAST[who])))
    if t<a+.05:pass
    L=line(t)
    if L is not None:over(b,L,1,38*U,547*U)
    aa=((t*1.6)%1);ax=918*U+3*U*math.sin(aa*2*math.pi);q=round(3*U);yy=681*U
    for r in range(4):cv2.rectangle(b,(int(ax+r*q),int(yy-(3-r)*q)),(int(ax+(r+1)*q)-1,int(yy+(4-r)*q)-1),(255,255,255),-1)
    ph=2*math.pi*(t-a)/1.8;e_,_=PL.face(t);nm='b' if e_ in('blink','happy') else 'a';st=get(('s',who,nm),lambda:sticker(f'{WK}/small/chibi{who}_{nm}.png',292*U));up=max(0,math.sin(ph-.6));sq=math.sin(2*ph-1.2)*.012;stick(b,st,(815+3*math.sin(ph))*U,(690-9*up)*U,2.4*math.sin(ph-.3),1+sq,1-sq)
    if k==4:
        for tp,x,y in PL.POP:
            if t>=tp:
                p=get('pop',lambda:popup(PL.CAST[who]));g=min(1,(t-tp)/.12);g=.6+.4*out3(g)+.05*math.sin(min(1,(t-tp)/.2)*math.pi);q=cv2.resize(p,None,fx=g,fy=g,interpolation=cv2.INTER_LINEAR) if abs(g-1)>.004 else p;over(b,q,1,x*W+(p.shape[1]-q.shape[1])/2,y*H+(p.shape[0]-q.shape[0])/2)
    if t>PL.FADE[0]:b*=1-ss((t-PL.FADE[0])/(PL.FADE[1]-PL.FADE[0]))
    return b
if __name__=='__main__':
    out=sys.argv[1];a,b,st=[int(v) for v in sys.argv[2:5]];os.makedirs(out,exist_ok=True)
    for i in range(a,b+1,st):cv2.imwrite(f'{out}/{i:04d}.png',frame(i).clip(0,255).round().astype(np.uint8)[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])
