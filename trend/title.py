"""The opening of the original clip, made to fit: 30 pictures a second become 24 (in-between pictures follow the movement), larger and cleaner.
python title.py FOLDER_WITH_JPGS OUTDIR first last step"""
import sys,os,cv2,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
F,out=sys.argv[1:3];a,b,st=[int(v) for v in sys.argv[3:6]];W,H=1440,1072;os.makedirs(out,exist_ok=True);cv2.setNumThreads(1);dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);LAST=195      # the last picture before the first cut
rd=lambda n:cv2.imread(f'{F}/{min(n,LAST)+1:04d}.jpg')
def at(p):
    n=int(p+1e-6);k=p-n;A=rd(n)
    if k<.02 or n>=LAST:return A
    B=rd(n+1);ga,gb=[cv2.cvtColor(q,cv2.COLOR_BGR2GRAY) for q in(A,B)];f=dis.calc(ga,gb,None);g=dis.calc(gb,ga,None);h,w=ga.shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);wa=cv2.remap(A,xx-f[...,0]*k,yy-f[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);wb=cv2.remap(B,xx-g[...,0]*(1-k),yy-g[...,1]*(1-k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return cv2.addWeighted(wa,1-k,wb,k,0)
for i in range(a,b+1,st):
    q=at(min(i/24*30,LAST));q=cv2.bilateralFilter(q,5,12,2);q=cv2.resize(q,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);q=q+.45*(q-cv2.GaussianBlur(q,(0,0),1.6));cv2.imwrite(f'{out}/{i:04d}.png',q.clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
