"""The title screen with the chibis of our players as silhouettes.  Logo, menu, zoom and the drifting dots stay like in the clip; the four figures come in at the same
moments, on the same way and with the same fade (title.json: measured picture by picture).
python title_chibi.py FOLDER_OF_TITLE_PICTURES FOLDER_OF_CHIBIS OUTDIR first last step      (title.py makes the first folder, player.py chibi the second one)"""
import sys,os,json,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));J=json.load(open(HERE+'/title.json'));SRC,CH,OUT=sys.argv[1:4];a,b,st=[int(v) for v in sys.argv[4:7]];W,H=1440,1072;UX,UY=W/968,H/720;cv2.setNumThreads(1);os.makedirs(OUT,exist_ok=True)
cx,cy=J['centre'];ZO=np.array(J['zoom']);PH=np.array(J['phase']);S=J['step'];OX=J['offset'];WHITE=np.array((254,254,254.));DOT=np.array((240,215,251.))          # colours: blue, green, red
# who stands where: the figure of the clip, player, colour, height of our chibi there (top and bottom in the picture the figure was measured in)
WHO=[('grey','ALICEGAMERPRO27',(213,189,221),(-30,346)),('violet','lumpain',(240,128,216),None),('purple','octoxxxy',(225,95,173),None),('pink','minimummin9497',(178,83,228),None)]
def shape(p):
    """the outline of a chibi, a little rounded like drawn with a pen; cut out"""
    m=(cv2.imread(p,-1)[...,3]>127).astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));k,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(m,k,-1,255,-1);m=cv2.GaussianBlur(m.astype(np.float32),(0,0),6);m=((m-127)*7+127).clip(0,255);ys,xs=np.where(m>127);return m/255,(xs.min(),xs.max(),ys.min(),ys.max())
FIG=[(J['figures'][n],*shape(f'{CH}/{w}.png'),np.array(c,np.float32),h) for n,w,c,h in WHO]
q=cv2.imread(HERE+'/title_panel.png',0);q[:,:OX+5]=255;PANEL=cv2.GaussianBlur(cv2.dilate(q,np.ones((5,5),np.uint8)),(0,0),.8).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);xx=(xx+.5)/UX-.5;yy=(yy+.5)/UY-.5
def at(v,p):n=min(int(p),len(v)-2);return v[n]+(v[n+1]-v[n])*(p-n)
for i in range(a,b+1,st):
    p=min(i/24*30,194.);z=at(ZO,p);f0,f1=at(PH,p);X=((xx-cx)/z+cx).astype(np.float32);Y=((yy-cy)/z+cy).astype(np.float32)
    u=(X+Y)/(2*S)-f0;v=(X-Y)/(2*S)-f1;u-=np.round(u);v-=np.round(v);d=np.hypot(S*(u+v),S*(u-v));k=np.clip((J['radius']-d)*z*UX/1.6+.5,0,1)[...,None];o=(WHITE*(1-k)+DOT*k).astype(np.float32)
    m=cv2.remap(PANEL,X+OX,Y+OX,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None];t=cv2.imread(f'{SRC}/{i:04d}.png')
    if p>FIG[2][0]['first']:                                               # tips of the purple hair of the clip touch the edge of the menu: gone
        g=((X>262)&(X<310)&(Y>290)&(t[...,2]<232)&(t[...,1]<205)).astype(np.uint8);t=cv2.inpaint(t,cv2.dilate(g,np.ones((7,7),np.uint8)),4,cv2.INPAINT_TELEA) if g.any() else t
    o=o*(1-m)+t.astype(np.float32)*m
    for f,im,(x0,x1,y0,y1),c,hh in FIG:
        if p<f['first']-.01:continue
        s,tx,ty,al,_=at(np.array(f['v']),max(p-f['first'],0));x,y,w,h=f['box'];mx,my=x+w/2,y+h/2;top,bot=hh or (y,y+h);k=(bot-top)/(y1-y0)
        # picture of the clip = middle + shift + ((point of the chibi, set into the box) - middle) * zoom of the figure
        ax=s*k;bx=mx+tx+(mx-(x0+x1)/2*k-mx)*s;by=my+ty+(top-y0*k-my)*s;M=np.float32([[ax*UX,0,(bx+.5)*UX-.5],[0,ax*UY,(by+.5)*UY-.5]]);e=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR);e=e[...,None]*al;o=o*(1-e)+c*e
    cv2.imwrite(f'{OUT}/{i:04d}.png',o.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
