"""The finish of the pictures: light shafts, glow around the windows, warm lights and violet shade.
python look.py ROOM.png HAZE.png NOHAZE.png OUT.png     (haze: the same view with thin haze in the room, small and rough is enough)"""
import sys,cv2,numpy as np
def glow(a,k=1.,s=1.):
    """a: float picture 0..1, s: size of the glow"""
    h=a.shape[0];lum=a.max(-1,keepdims=True);hot=a*np.clip((lum-.80)/.20,0,1)**1.5;b=np.zeros_like(a)
    for r,w in((.010,.30),(.035,.28),(.11,.30)):
        q=cv2.resize(hot,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),max(.6,r*h*s*.25));b+=w*cv2.resize(q,(a.shape[1],h),interpolation=cv2.INTER_LINEAR)
    return 1-(1-a)*(1-np.clip(b*k,0,1)*np.array([.98,.92,.90]))
def tone(a):
    """soft contrast, violet shade, warm light, slightly milky like a painted background"""
    l=(a@np.array([.3,.59,.11]))[...,None];sh=np.clip(1-l*2.2,0,1);hi=np.clip(l*1.5-.45,0,1);a=a+sh*np.array([.020,.006,.040])+hi*np.array([.018,.004,-.016]);g=(a@np.array([.3,.59,.11]))[...,None];return np.clip(g+(a-g)*1.06,0,1)
REF={'front':[[59.4, 8.5, 5.9], [22.0, 7.8, 7.4]],'back':[[55.2, 6.9, 4.8], [24.3, 6.1, 7.9]]}      # colours of the two pictures to match: middle and spread of lightness, green-red, blue-yellow (Lab)
def match(a,room,k=.8):
    q=cv2.cvtColor(a.astype(np.float32),cv2.COLOR_RGB2Lab);(m,s)=np.array(REF[room]);M,S=q.reshape(-1,3).mean(0),q.reshape(-1,3).std(0);z=(q-M)/S*(S+(s-S)*[.35,.5,.5])+M+(m-M)*[.55,1,1];z[...,0]=z[...,0].clip(0,100);k=k*(1-np.clip((q[...,:1]-84)/14,0,1)*np.array([.2,.85,.85]));q=q+(z-q)*k;return cv2.cvtColor(q.astype(np.float32),cv2.COLOR_Lab2RGB).clip(0,1)
if __name__=='__main__':
    rd=lambda p:cv2.imread(p)[...,::-1].astype(np.float32)/255;a=rd(sys.argv[1]);h,w=a.shape[:2];m,n=rd(sys.argv[2]),rd(sys.argv[3]);d=np.clip(cv2.GaussianBlur(m-n,(0,0),m.shape[0]*.006),0,1);d=np.clip(d-np.percentile(d,12),0,1);d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC)
    a=1-(1-a)*(1-np.clip(d*float(sys.argv[5] if len(sys.argv)>5 else 1.),0,.75));a=glow(a,1.0);soft=cv2.GaussianBlur(a,(0,0),h*.006);a=a*.80+(1-(1-a)*(1-soft*.55))*.20;a=match(tone(a),'back' if 'back' in sys.argv[1] else 'front');cv2.imwrite(sys.argv[4],(a.clip(0,1)*255+.5).astype(np.uint8)[...,::-1])
