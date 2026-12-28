"""Skins of the four and their eyes (nobody has a mouth, everything is said with the eyes).  cast.json, in pixels of the skin picture: file, slim, layer (thickness of the second layer),
flat (half see-through pixels are painted on instead of raised), bare (no second layer on shirt, sleeves and trousers),
eyes: at [x,y,w,h], side (column that shows the white) or white (its colour), iris (column), lid (upper, lower), lash"""
import os,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));CF=json.load(open(HERE+'/cast.json'));_c={}
def read(p,flat=False,bare=False):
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
        if bare and (y,x)!=(0,32):a[y:y+h_,x:x+w_,3]=0;continue
        lim=100 if not flat else 250;o=a[y:y+h_,x:x+w_].astype(float);u=a[y+dy:y+dy+h_,x+dx:x+dx+w_].astype(float);k=o[...,3:]/255;mix=o[...,:3]*k+u[...,:3]*(1-k);half=(o[...,3]>0)&(o[...,3]<255);faint=half&(o[...,3]<lim);o[half,:3]=mix[half];u[faint,:3]=mix[faint];o[...,3]=np.where(o[...,3]>=lim,255,0);a[y:y+h_,x:x+w_]=o.round();a[y+dy:y+dy+h_,x+dx:x+dx+w_]=u.round()
    a[:16,:32,3]=np.where(a[:16,:32,3]>0,255,0);return a
def close(a,slim):
    """see-through and half see-through places in the skin itself get the nearest colour of the same side; the end of a hand like that gets the colour of the hand"""
    aw=3 if slim else 4
    for (u,v),w,h,d in(((16,16),8,12,4),((40,16),aw,12,4),((32,48),aw,12,4),((0,16),4,12,4),((16,48),4,12,4)):
        for x,y,W,H in((u,v+d,d,h),(u+d,v+d,w,h),(u+d+w,v+d,d,h),(u+2*d+w,v+d,w,h),(u+d,v,w,d),(u+d+w,v,w,d)):
            f=a[y:y+H,x:x+W];hole=np.argwhere(f[...,3]<250);full=np.argwhere(f[...,3]>=250)
            if not len(hole):continue
            if (x,y)==(u+d+w,v) and u in(40,32) and v>=16:
                for i in range(W):
                    q=a[v+d+h-3:v+d+h,u+d+i];q=q[q[:,3]>=250];a[y:y+H,x+i]=[*(q[-1] if len(q) else a[v+d+h-3,u+d+i])[:3],255]
                continue
            if len(full):src=[f[tuple(full[np.argmin(np.abs(full-p)@np.array([1.,1.3]))])].copy() for p in hole]
            else:src=[a[min(y+H,63) if y+H<v+d+h else v+d+h-1,min(max(u+d,x),u+d+w-1)].copy()]*len(hole)
            for p,c in zip(hole,src):f[tuple(p)]=[*c[:3],255]
    return a
def skin(who):
    if who not in _c:a=read(CF[who]['file'],CF[who].get('flat',False),CF[who].get('bare',False));_c[who]=(close(a,CF[who]['slim']) if CF[who].get('bare') else a,CF[who]['slim'])
    return _c[who]
def face(who):
    """the skin with the eyes taken out (player.py puts them back as movable pieces), and the colours of those eyes: white and iris row by row, as painted on the skin"""
    a=skin(who)[0].copy();out=[]
    for q in CF[who].get('eyes') or []:
        x,y,w,h=q['at'];ix=q['iris'];W=[tuple(int(v) for v in(q['white'][j] if 'white' in q else a[y+j,q['side'],:3])) for j in range(h)];I=[tuple(int(v) for v in a[y+j,ix,:3]) for j in range(h)];out.append(dict(q,white=W,colour=I))
    for q in out:x,y,w,h=q['at'];a[y:y+h,x:x+w,:3]=np.array(q['white'],np.uint8)[:,None]
    return a,out
