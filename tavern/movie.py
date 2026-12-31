"""Puts the pictures together:  python movie.py PICTURES OUT.mp4 SONG            the whole film (1920x1080, 60 a second)
                                python movie.py PICTURES --still OUT.jpg n n n     single pictures
Close shot: the tavern behind her a little out of focus, Alice, a beam of daylight from the door.  Hall: the finished picture, daylight that comes in as the door opens.  The cuts, the bars at the start and the timing are those of ../furina/film.py."""
import sys,os,subprocess,glob,shutil,numpy as np,cv2;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.realpath(HERE+'/../furina'));import film as FF,dance as DA
from multiprocessing import Pool
W,H,Q,F,xx,yy=FF.W,FF.H,FF.Q,FF.F,FF.xx,FF.yy;IN='';DAY=F((255,238,206));AIR=F((255,250,238));N0=np.zeros((H,W,3),np.float32)
def dust(t,k):return FF.motes(N0,t)[...,:1]/255*DAY*.42*k
def grade(d,gain=1.06,sat=1.10,con=1.06):
    g=d@np.array([.114,.587,.299],np.float32);d=g[...,None]+(d-g[...,None])*sat;d=np.clip(d,0,None)*gain;d=(d/255)**con*255;x=d/255;return np.where(x>.80,.80+(1-np.exp(-(x-.80)/.20))*.20,x)*255
VIG=np.clip(1.05-.24*(((xx/W-.5)*1.05)**2+((yy/H-.5)*.95)**2)*2.2,0,1)[...,None].astype(np.float32)
def close(i,r,t):
    f=i/60*24;b=cv2.GaussianBlur(cv2.resize(cv2.imread(IN+'/K/%04d.png'%i,-1)[...,:3],(W,H),interpolation=cv2.INTER_CUBIC),(0,0),5.0).astype(np.float32)*1.12
    k=FF.ramp(f,13,34);s=((FF.shaft(1.02,.80,.035,.070)+.55*FF.shaft(.93,.72,.012,.026)+.35*FF.shaft(1.10,.93,.02,.05))*k)[...,None]*DAY*.34;d=b+s*.8
    a=FF.blur(np.roll(FF.rd(IN+'/A/%04d.png'%i)[...,3].astype(np.float32)/255,(26,20),(0,1)),26)[...,None];d=d*(1-.34*a);d,_=FF.over(d,IN+'/A/%04d.png'%i);d=d+s*.22
    return grade(FF.glow(d+dust(t,.8),205,.34,14)*VIG)
def hall(i,r,t):
    f=i/60*24;d=FF.rd(IN+'/B/%04d.png'%i)[...,:3].astype(np.float32)*1.10;k=FF.ramp(f,3,30);g=np.exp(-(((xx/W-.49)/.17)**2+((yy/H-.33)/.42)**2))[...,None]
    d=d+AIR*g*.15*k+((FF.shaft(.46,.30,.05,.13)+.7*FF.shaft(.54,.62,.04,.10))*np.clip((yy/H-.12)*2.2,0,1))[...,None]*DAY*.075*k
    return grade(FF.glow(d+dust(t,.7),212,.30+.10*k,16)*VIG,1.05,1.08,1.02)
def picture(n):
    s,i,r=DA.where(n);d=(close if s=='A' else hall)(i,r,n/60);e=np.interp(n/60*24,range(len(FF.BAR)),FF.BAR)*Q
    if e>0:d=d*(np.clip(yy[:,:1]-e+1,0,1)*np.clip(H-e-yy[:,:1],0,1))[...,None]
    rng=np.random.default_rng(n);return np.clip(d+(rng.random((H,W,1),dtype=np.float32)-.5)*1.4,0,255).round().astype(np.uint8)
def _set(p):global IN;IN=p;FF.IN=p
if __name__=='__main__':
    IN=sys.argv[1]
    with Pool(4) as p:p.map(FF.merge,sorted(q[:-6]+'.png' for q in glob.glob(IN+'/[AB]/*_1.png')),1)
    if sys.argv[2]=='--still':
        with Pool(4,_set,(IN,)) as p:L=p.map(picture,[int(v) for v in sys.argv[4:]])
        c=2 if len(L)>1 else 1;L=[cv2.resize(a,(W//c,H//c),interpolation=cv2.INTER_AREA) for a in L];L+=[L[0]*0]*(-len(L)%c);cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[j:j+c]) for j in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,93]);sys.exit()
    ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    q=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','copy','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4,_set,(IN,)) as p:
        for a in p.imap(picture,range(DA.N),4):q.stdin.write(a.tobytes())
    q.stdin.close();sys.exit(q.wait())
