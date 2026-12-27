# Original 15 s loop, 128 BPM, 8 bars: two falling bars, drop on bar 3, lift on bar 7. Everything is synthesised here.
import numpy as np,sys,wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;BT=60/128;N=int(round(32*BT*SR));rng=np.random.default_rng(7);L=np.zeros(N+SR*3);Rr=L.copy()
hz=lambda m:440*2**((m-69)/12)
def add(x,t,g=1,p=0.):
    i=int(round(t*SR));x=np.asarray(x);x=x if x.ndim==2 else np.stack([x*np.cos((p+1)*np.pi/4)*1.414,x*np.sin((p+1)*np.pi/4)*1.414]);n=min(x.shape[1],len(L)-i);L[i:i+n]+=x[0,:n]*g;Rr[i:i+n]+=x[1,:n]*g
flt=lambda x,f,k='low',o=2:sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
def kick():t=T(.42);f=46+150*np.exp(-t*34);return np.tanh(1.9*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7.5))+.35*flt(rng.standard_normal(len(t)),4000,'high')*np.exp(-t*260)
def clap():t=T(.34);n=flt(rng.standard_normal(len(t)),[900,7500],'band');e=sum(np.where(t>=d,np.exp(-(t-d)*(120 if d<.025 else 17)),0) for d in(0,.011,.022,.03));return n*e*.8
def hat(o=0):t=T(.3 if o else .06);return flt(rng.standard_normal(len(t)),8200,'high')*np.exp(-t*(13 if o else 75))
def saw(f,t,ph=0):  # band-limited enough: polyblep
    p=(f*t+ph)%1;d=f/SR;y=2*p-1;a=p<d;y[a]-=2*(p[a]/d)-(p[a]/d)**2-1;b=p>1-d;q=(p[b]-1)/d;y[b]-=q**2+2*q+1;return y
def stack(ms,d,cut0,cut1,det=.011,v=7):
    t=T(d);o=np.zeros((2,len(t)))
    for m in ms:
        for k in range(v):
            q=(k-(v-1)/2)/((v-1)/2);s=saw(hz(m)*(1+q*det),t,rng.random());pan=q*.8;o+=np.stack([s*(1-pan)*.5,s*(1+pan)*.5])
    o/=len(ms)*v**.5;n=8;seg=np.linspace(0,1,n+1);y=np.zeros_like(o)
    for i in range(n):  # stepped filter opening, cross-faded
        c=cut0*(cut1/cut0)**((i+.5)/n);w=np.interp(np.linspace(0,1,len(t)),[(i-.5)/n,(i+.5)/n,(i+1.5)/n],[0,1,0]) if n>1 else 1
        if i==0:w=np.where(np.linspace(0,1,len(t))<.5/n,1,w)
        if i==n-1:w=np.where(np.linspace(0,1,len(t))>1-.5/n,1,w)
        y+=np.stack([flt(c_,min(c,18000)) for c_ in o])*w
    return y
def pluck(m,d=.5,b=1.):t=T(d);f=hz(m);x=np.sin(2*np.pi*f*t+2.2*b*np.exp(-t*16)*np.sin(2*np.pi*f*2*t))*np.exp(-t*7)+.25*np.sin(2*np.pi*f*3*t)*np.exp(-t*18);return x*np.minimum(1,t*600)
def bass(m,d):t=T(d);f=hz(m);x=np.tanh(1.6*(np.sin(2*np.pi*f*t)+.45*flt(saw(f,t),700)));return x*np.minimum(1,t*300)*np.minimum(1,(d-t)*60)
CH=[[53,57,60,64],[55,59,62,64],[57,60,64,67],[52,59,62,67],[53,57,60,64],[55,59,62,64],[57,60,64,67],[60,64,67,71]];BS=[41,43,45,40,41,43,45,36]
beat=lambda b:b*BT
side=np.ones(len(L))
def duck(b,g=.72,r=.30):
    i=int(beat(b)*SR);n=int(r*SR);e=1-g*(1-np.linspace(0,1,n)**1.6);side[i:i+n]=np.minimum(side[i:i+n],e)
music=[]
def mus(x,t,g=1,p=0):music.append((x,t,g,p))
# bars 1-2: the fall. dark pad opening up, bell arp, a heartbeat on each beat, riser into the drop
for b in(0,1):mus(stack(CH[b],4*BT+.1,300 if b==0 else 900,1000 if b==0 else 5200),beat(4*b),.46)
arp=[0,2,3,1,2,3,1,2,0,2,3,1,3,2,1,3]
for b in range(8):
    for s,k in enumerate(arp):
        if b in(0,) and s<0:continue
        m=CH[b][k]+(24 if s%4 else 12);g=(.10+.10*s/16 if b<2 else .15)*(1.15 if s%4==0 else 1);mus(pluck(m,.6,.5+b*.12),beat(4*b+s*.25),g,(-1)**s*.55)
        if b>=2:mus(pluck(m,.4,.4),beat(4*b+s*.25+.75),g*.28,-(-1)**s*.8)
for b in range(7):add(kick()*.8 if b%2==0 else kick()*.45,beat(b),.42)
t=T(4*BT);n=rng.standard_normal(len(t));ris=np.zeros(len(t))
for i in range(12):a,c=i*len(t)//12,(i+1)*len(t)//12;ris[a:c]=flt(n,[500*1.22**i,min(16000,2600*1.18**i)],'band')[a:c]
add(ris*np.linspace(0,1,len(t))**2.2,beat(4),.30);add(np.sin(2*np.pi*np.cumsum(180*2**(3*(t/t[-1])**2))/SR)*np.linspace(0,1,len(t))**3,beat(4),.09)
for i,b in enumerate(np.r_[np.arange(6,7,.5),np.arange(7,7.75,.25)]):add(clap(),beat(b),.12+.05*i)
# the drop, bars 3-8
t=T(2.4);add((np.sin(2*np.pi*np.cumsum(30+70*np.exp(-t*5))/SR)*np.exp(-t*1.9)),beat(8),.55);add(flt(rng.standard_normal(len(t)),[300,9000],'band')*np.exp(-t*2.6),beat(8),.20,0)
for b in range(2,8):
    B=4*b;last=b==7
    for q in range(4):
        if last and q==3:continue
        if b==4 and q in(2,3):  # leap: the drums drop out for two beats
            continue
        add(kick(),beat(B+q),.80);duck(B+q)
        if q%2:add(clap(),beat(B+q),.44,.05)
        add(hat(1),beat(B+q+.5),.13,.25)
        for s in(0,.25,.75):add(hat(),beat(B+q+s),.075+.04*(s==0),-.3)
    if b==4:t=T(2*BT);add(flt(rng.standard_normal(len(t)),[400,6000],'band')*np.linspace(0,1,len(t))**2.5,beat(18),.22)
    if b==5:
        for s in(3.25,3.5,3.75):add(clap(),beat(B+s),.2+.08*(s-3))
    for s,d in((0,.75),(.75,.75),(1.5,.5),(2,.75),(2.75,.75),(3.5,.5)):
        if last and s>=3:continue
        if b==4 and s>=2:continue
        mus(bass(BS[b]+(12 if s==3.5 else 0),d*BT*.95),beat(B+s),.42)
    if b==4:mus(bass(BS[b],2*BT),beat(B+2),.34)
    for s,d in((0,.75),(.75,.75),(1.5,1.),(2.5,.75),(3.25,.75)):
        if last and s>=3:continue
        if b==4 and s>=2:continue
        mus(stack([m+12 for m in CH[b]]+[CH[b][0]],d*BT*.97,5200 if b<6 else 7500,3200 if b<6 else 6000,v=5),beat(B+s),.40 if b<6 else .47)
    if b==4:mus(stack([m+12 for m in CH[b]],2*BT,900,6500),beat(B+2),.40)
# lead: a simple hook that answers itself
HOOK={2:[(0,76,.75),(.75,79,.75),(1.5,81,1.5),(3,79,.5),(3.5,76,.5)],3:[(0,74,1.5),(1.5,71,.5),(2,74,1),(3,76,1)],4:[(0,77,.75),(.75,76,.75),(1.5,72,.5),(2,84,2)],5:[(0,83,.75),(.75,79,.75),(1.5,76,1.5),(3,79,1)],6:[(0,81,.75),(.75,84,.75),(1.5,88,1.5),(3,86,.5),(3.5,84,.5)],7:[(0,83,1.5),(1.5,79,.5),(2,88,1)]}
for b,h in HOOK.items():
    for s,m,d in h:
        t=T(d*BT+.12);f=hz(m)*(1+.004*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*4));x=(np.sin(2*np.pi*np.cumsum(f)/SR)+.35*flt(saw(hz(m),t),4200))*np.minimum(1,t*150)*np.minimum(1,np.maximum(0,(t[-1]-t))*14);mus(x,beat(4*b+s),.13,.0);mus(x,beat(4*b+s+.75),.035,.7);mus(x,beat(4*b+s+1.5),.018,-.7)
# last beat: everything falls away, back into the first chord
t=T(BT*1.0);add(np.sin(2*np.pi*np.cumsum(520*2**(-3.2*t/t[-1]))/SR)*(1-t/t[-1])**.6,beat(31),.13);add(flt(rng.standard_normal(len(t)),[200,3500],'band')*np.linspace(0,1,len(t))**2,beat(31),.14)
D=(L.copy(),Rr.copy());L[:]=0;Rr[:]=0
for x,t0,g,p in music:add(x,t0,g,p)
ML,MR=L*side,Rr*side
ir=rng.standard_normal((2,int(1.7*SR)))*np.exp(-np.arange(int(1.7*SR))/SR*4.2);ir=np.stack([flt(c,[260,7000],'band') for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
wet=lambda x,i:fftconvolve(x,ir[i])[:len(x)]
O=np.stack([D[0]+ML+.20*wet(ML,0)*(.4+.6*side)+.05*wet(D[0],0),D[1]+MR+.20*wet(MR,1)*(.4+.6*side)+.05*wet(D[1],1)])
# wrap the tail onto the start so the loop has no gap
O[:,:O.shape[1]-N]+=O[:,N:]*np.exp(-np.arange(O.shape[1]-N)/SR*1.5);O=O[:,:N];O=np.stack([flt(c,28,'high') for c in O])
O/=np.abs(O).max();O=np.tanh(O*2.1)/np.tanh(2.1);O*=.89/np.abs(O).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((O.T*32767).astype('<i2').tobytes());w.close()
r=lambda a,b:20*np.log10(np.sqrt((O[:,int(beat(a)*SR):int(beat(b)*SR)]**2).mean())+1e-9)
print('len',O.shape[1]/SR,'peak',np.abs(O).max().round(3),'rms dB per bar',[round(r(4*i,4*i+4),1) for i in range(8)],'loop step',np.abs(O[:,0]-O[:,-1]).round(4))
