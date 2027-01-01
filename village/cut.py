"""Puts the pictures together:  python cut.py PICTURES OUT.mp4 SONG      the whole film (1920x1080, 60 a second)
                                python cut.py PICTURES --still OUT.jpg n n n     single pictures
PICTURES/A: Alice close (see-through background), K: the village behind her (every third picture), P: the empty village (B street, A behind the last close shot), B: what moves in it.  The bars at the start are those of ../furina/film.py; the film and the song stop together in the middle of the strike."""
import sys,os,subprocess,glob,shutil,numpy as np,cv2;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.realpath(HERE+'/../furina')];import film as FF,story as ST
from multiprocessing import Pool
W,H,Q,F,xx,yy=FF.W,FF.H,FF.Q,FF.F,FF.xx,FF.yy;IN=''
def grade(d,gain=1.05,sat=1.10,con=1.05):
    g=d@np.array([.114,.587,.299],np.float32);d=g[...,None]+(d-g[...,None])*sat;d=np.clip(d,0,None)*gain;d=(d/255)**con*255*F((1.015,1.,.975));x=d/255;return np.where(x>.82,.82+(1-np.exp(-(x-.82)/.18))*.18,x)*255
VIG=np.clip(1.04-.16*(((xx/W-.5)*1.05)**2+((yy/H-.5)*.95)**2)*2.2,0,1)[...,None].astype(np.float32)
def scene(n,s):
    """the empty village with the part in which somebody moves"""
    b=[float(v) for v in open(IN+'/B/%04d.box'%n).read().split()];x0,y0,x1,y1=b[0]*W,(1-b[3])*H,b[2]*W,(1-b[1])*H;up=lambda a,lo:np.clip((a-lo-3)/16,0,1) if lo>1 else 1.;down=lambda a,hi,end:np.clip((hi-a-3)/16,0,1) if hi<end-1 else 1.
    m=np.ones_like(xx)*up(xx,x0)*down(xx,x1,W)*up(yy,y0)*down(yy,y1,H);d=cv2.imread(IN+'/P/%s.png'%s)[...,:3].astype(np.float32);return d+(FF.rd(IN+'/B/%04d.png'%n)[...,:3].astype(np.float32)-d)*m[...,None]
def picture(n):
    s,i,T=ST.where(n)
    if s=='A' and n>=ST.LAST:                                                    # the last close shot: what happens behind her gets sharp
        d=cv2.GaussianBlur(scene(n,'A'),(0,0),float(np.interp(T,(206,214),(4.2,1.1))));a=FF.blur(np.roll(FF.rd(IN+'/A/%04d.png'%i)[...,3].astype(np.float32)/255,(22,-18),(0,1)),26)[...,None];d=d*(1-.16*a);d,_=FF.over(d,IN+'/A/%04d.png'%i)
    elif s=='A':
        k=n//3*3;u=(n-k)/3;g=lambda q:cv2.GaussianBlur(cv2.resize(cv2.imread(IN+'/K/%04d.png'%q,-1)[...,:3],(W,H),interpolation=cv2.INTER_CUBIC),(0,0),4.2).astype(np.float32);d=g(k) if u==0 or not os.path.exists(IN+'/K/%04d.png'%(k+3)) else g(k)*(1-u)+g(k+3)*u;a=FF.blur(np.roll(FF.rd(IN+'/A/%04d.png'%i)[...,3].astype(np.float32)/255,(22,-18),(0,1)),26)[...,None];d=d*(1-.16*a);d,_=FF.over(d,IN+'/A/%04d.png'%i)
    else:d=scene(n,'B')
    d=grade(FF.glow(d,226,.16,12)*VIG);e=np.interp(T,range(len(FF.BAR)),FF.BAR)*Q
    if e>0:d=d*(np.clip(yy[:,:1]-e+1,0,1)*np.clip(H-e-yy[:,:1],0,1))[...,None]
    rng=np.random.default_rng(n);return np.clip(d+(rng.random((H,W,1),dtype=np.float32)-.5)*1.4,0,255).round().astype(np.uint8)
def _set(p):global IN;IN=p;FF.IN=p
if __name__=='__main__':
    IN=sys.argv[1]
    with Pool(4) as p:p.map(FF.merge,sorted(q[:-6]+'.png' for q in glob.glob(IN+'/[AB]/*_1.png')),1)
    if sys.argv[2]=='--still':
        with Pool(4,_set,(IN,)) as p:L=p.map(picture,[int(v) for v in sys.argv[4:]])
        c=2 if len(L)>1 else 1;L=[cv2.resize(a,(W//c,H//c),interpolation=cv2.INTER_AREA) for a in L];L+=[L[0]*0]*(-len(L)%c);cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[j:j+c]) for j in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,93]);sys.exit()
    ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg');t=ST.END/60
    q=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-af',f'atrim=0:{t:.4f},afade=t=out:st={t-.03:.4f}:d=0.03','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4,_set,(IN,)) as p:
        for a in p.imap(picture,range(ST.END),4):q.stdin.write(a.tobytes())
    q.stdin.close();sys.exit(q.wait())
