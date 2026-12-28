"""Skins of the four and their faces.  cast.json: per name {file, slim, eyes:[[x,y,w,h],...], lid, mouth:[x,y,w], lip}  (pixels of the skin picture)"""
import os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));CF=json.load(open(HERE+'/cast.json'));_c={}
def read(p):
    import bpy
    im=bpy.data.images.load(os.path.join(HERE,p),check_existing=False);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=(a.reshape(h,w,4)[::-1]*255+.5).astype(np.uint8);bpy.data.images.remove(im)
    if h==32:   # the old skin format: left limbs are the right ones mirrored
        b=np.zeros((64,64,4),np.uint8);b[:32]=a
        for (sx,sy),(dx,dy) in(((0,16),(16,48)),((40,16),(32,48))):
            for x,y,w_,h_,tx in((4,0,4,4,4),(8,0,4,4,8),(0,4,4,12,8),(4,4,4,12,4),(8,4,4,12,0),(12,4,4,12,12)):b[dy+y:dy+y+h_,dx+tx:dx+tx+w_]=a[sy+y:sy+y+h_,sx+x:sx+x+w_][:,::-1]
        a=b
    if a.shape[0]==128:a=a[::2,::2]
    # half see-through pixels of the second layer show the skin below, like in the game; very faint ones only tint it
    for (y,x,h_,w_),(dy,dx) in(((0,32,16,32),(0,-32)),((32,0,16,56),(-16,0)),((48,0,16,16),(0,16)),((48,48,16,16),(0,-16))):
        o=a[y:y+h_,x:x+w_].astype(float);u=a[y+dy:y+dy+h_,x+dx:x+dx+w_].astype(float);k=o[...,3:]/255;mix=o[...,:3]*k+u[...,:3]*(1-k);half=(o[...,3]>0)&(o[...,3]<255);faint=half&(o[...,3]<100);o[half,:3]=mix[half];u[faint,:3]=mix[faint];o[...,3]=np.where(o[...,3]>=100,255,0);a[y:y+h_,x:x+w_]=o.round();a[y+dy:y+dy+h_,x+dx:x+dx+w_]=u.round()
    a[:16,:32,3]=np.where(a[:16,:32,3]>0,255,0);return a
def skin(who):
    if who not in _c:_c[who]=(read(CF[who]['file']),CF[who]['slim'])
    return _c[who]
def shade(c,k):return np.clip(np.array(c,float)*k,0,255).astype(np.uint8)
def faces(who):
    """eyes open/blink/happy/wide, each with the mouth shut and open"""
    px,_=skin(who);c=CF[who];out=[]
    for e in('open','blink','happy','wide'):
        for talk in(0,1):
            a=px.copy()
            for x,y,w,h in c['eyes']:
                lid=np.array(c['lid'],np.uint8);dk=np.array(c.get('lash',shade(lid,.56)),np.uint8)
                if e in('blink','happy'):
                    a[y:y+h,x:x+w,:3]=lid;row=y+h-1 if e=='blink' else y+max(0,h-2);a[row,x:x+w,:3]=dk
                    if e=='happy' and h>1:a[y+h-1,x:x+w,:3]=lid
                elif e=='wide' and 'wide' not in c.get('edit',{}):
                    a[y-1:y+h,x:x+w,:3]=(250,250,250);a[y+h//2-(0 if h>1 else 0),x+(w-1 if x<12 else 0),:3]=(190,20,40)
                for o in c.get('over',[]):pass
            if c.get('mouth'):
                x,y,w=c['mouth'];lip=np.array(c.get('lip',(110,40,46)),np.uint8)
                if talk:a[y,x:x+w,:3]=lip
                elif c.get('shut'):a[y,x:x+w,:3]=c['shut']
            for x,y,*q in c.get('edit',{}).get(e,[]):a[y,x]=[*q,255]
            if c.get('swap') and e=='blink':   # a face without eyes: the checks trade places for a moment
                f=a[8:16,8:16].copy();a[8:16,8:16]=f[:,::-1]
            out.append(a)
    return out
