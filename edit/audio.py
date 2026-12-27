"""Original soundtrack, synthesised from scratch. python3 audio.py out.wav"""
import numpy as np, sys, wave
SR=48000; B=60/128; N=int(15*SR); rng=np.random.default_rng(7)
bus={k:np.zeros((N+SR*3,2)) for k in('dr','mu','fx')}
def add(b,beat,s,g=1,pan=0):
    i=int(beat*B*SR); s=s*g; e=min(len(bus[b]),i+len(s))
    if s.ndim==1: s=np.stack([s*np.sqrt((1-pan)/2),s*np.sqrt((1+pan)/2)],1)*1.414
    bus[b][i:e]+=s[:e-i]
T=lambda d:np.arange(int(d*SR))/SR
def band(s,lo,hi,soft=.25):   # smooth FFT band-pass
    F=np.fft.rfft(s); f=np.maximum(np.fft.rfftfreq(len(s),1/SR),1)
    return np.fft.irfft(F/(1+(lo/f)**(1/soft))/(1+(f/hi)**(1/soft)),len(s))
nz=lambda d:rng.standard_normal(int(d*SR))
fade=lambda s,a=.002,r=.01:s*np.minimum(1,np.minimum(np.arange(len(s))/(a*SR),np.arange(len(s))[::-1]/(r*SR)))
def kick(d=.38): t=T(d); return fade(np.tanh(2.2*np.sin(2*np.pi*(47*t+150*(1-np.exp(-t*38))/38))*np.exp(-t*8))+.25*band(nz(d),2000,9000)*np.exp(-t*300),.0005)
def clap():
    t=T(.3); e=sum(np.where(t>=o,np.exp(-(t-o)*k),0) for o,k in((0,180),(.011,180),(.022,24))); return fade(band(nz(.3),900,6500)*e)*.8
def hat(d=.05): t=T(d+.03); return fade(band(nz(d+.03),7000,16000)*np.exp(-t/d*3))
def bass(m,d):
    t=T(d); f=440*2**((m-69)/12); return fade(np.tanh(2.6*np.sin(2*np.pi*(f*t+f*.5*(1-np.exp(-t*50))/50)))*np.exp(-t*1.6),.003,.03)
def stab(ms,d,br=3500):
    t=T(d); o=np.zeros((len(t),2))
    for m in ms:
        for k,dt in enumerate((-.09,-.03,.04,.1)):
            f=440*2**((m+dt-69)/12); s=2*((f*t+rng.random())%1)-1; o[:,k%2]+=s
    for c in(0,1): o[:,c]=band(o[:,c],160,br)*np.exp(-t*3.2)
    return np.tanh(o*.35)*np.minimum(1,np.arange(len(t))/(.004*SR))[:,None]*np.minimum(1,np.arange(len(t))[::-1]/(.03*SR))[:,None]
def dribble(): t=T(.28); return fade(np.sin(2*np.pi*(88*t+60*(1-np.exp(-t*60))/60))*np.exp(-t*17)+.35*np.sin(2*np.pi*410*t)*np.exp(-t*60)+.5*band(nz(.28),300,2500)*np.exp(-t*110),.0005)
def squeak(f0,f1,d=.13):
    t=T(d); f=f0+(f1-f0)*(t/d)**.6+140*np.sin(2*np.pi*46*t); p=2*np.pi*np.cumsum(f)/SR; return fade((np.sin(p)+.4*np.sin(2*p))*np.sin(np.pi*t/d)**.6,.004)
def whoosh(d,lo=400,hi=5000,pk=.8):
    t=T(d)/d; e=np.where(t<pk,(t/pk)**2.4,((1-t)/(1-pk))**1.5); return fade(band(nz(d),lo,hi)*e)
def swish():
    t=T(.55); return fade(band(nz(.55),2200,11000)*(np.exp(-((t-.07)/.045)**2)+.7*np.exp(-((t-.21)/.07)**2))+.3*band(nz(.55),500,1800)*np.exp(-((t-.15)/.08)**2),.003)
def clang():
    t=T(1.1); return fade(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((212,1,6),(537,.7,7),(871,.6,9),(1403,.45,12),(2290,.3,18)))+.6*band(nz(1.1),500,5000)*np.exp(-t*90),.0005)
def buzzer(d):
    t=T(d); return fade(np.tanh(sum(np.sign(np.sin(2*np.pi*f*t)) for f in(233,294,349.5))*.7),.004,.06)
def crowd(d,att,rel):
    out=[]
    for c in(0,1):
        t=T(d); s=band(nz(d),380,1500)+.55*band(nz(d),1500,4200)
        w=band(nz(d),.5,7); w=w/abs(w).max(); s=s*(1+.45*w)
        out.append(s*np.minimum(1,t/att)**1.5*np.minimum(1,(d-t)/rel))
    return np.stack(out,1)
def beep(f,d): t=T(d); return fade(np.sign(np.sin(2*np.pi*f*t))*.6*np.exp(-t*4),.002)
def riser(d):
    t=T(d); p=2*np.pi*np.cumsum(110*2**(3*(t/d)**1.4))/SR; return fade((np.sin(p)+.5*np.sin(1.5*p)+.8*band(nz(d),1500,9000))*(t/d)**2,.01,.004)

# --- picture-locked effects
for b in range(4): add('fx',b,dribble(),.85)
add('fx',3.35,whoosh(.65*B+.1,300,4000,.8),.75)
for b in(4,5,6,7): add('fx',b,beep(988,.09),.22)
for b,a,c,p in((8.45,2300,3000,-.4),(9.0,2700,2100,.3),(9.45,2100,3100,.4),(10.5,3000,2200,-.3),(11.0,2400,3300,0)): add('fx',b-.05,squeak(a,c),.17,p)
for b in np.arange(8,12,.5): add('fx',b,dribble(),.4)
add('fx',12.0,riser(2*B),.3); add('fx',13.85,whoosh(.45,500,7000,.4),.6)
# near-silence: heartbeat + room tone, clang, buzzer
for b in(16,17,18,19):
    for o,g in((0,1),(.3,.65)):
        t=T(.25); add('fx',b+o,fade(np.sin(2*np.pi*(44*t+18*(1-np.exp(-t*40))/40))*np.exp(-t*15),.002),.95*g)
add('fx',14.2,crowd(6*B,2.2,.12),.14)
add('fx',18.3,clang(),.42,.2); add('fx',19,buzzer(.93*B),.26)
add('fx',20.02,swish(),1.0); add('fx',20.35,swish(),.45)
add('fx',20.3,crowd(5.6,.5,2.4),.62); add('fx',23.9,crowd(2.6,.25,1.6),.38)
add('fx',22.5,beep(1318,.22),.3)
for k,b in enumerate((26,26.5,27,27.5)): add('fx',b-.1,whoosh(.16,800,9000,.6),.5,(-1)**k*.5)
add('fx',26,dribble(),.6); add('fx',26.5,squeak(2200,3100),.15); add('fx',27.55,swish(),.8)
for b,g in((28,.8),(29,.8),(30,.75),(31,.7)): add('fx',b,dribble(),g)

# --- music: F minor, half-time bounce
def drums(a,z,full=True):
    for b in np.arange(a,z,4):
        for o in(0,.75,2.5)if full else(0,2.5): add('dr',b+o,kick(),.95)
        for o in(1,3): add('dr',b+o,clap(),.8)
        for o in np.arange(0,4,.25):
            if full or o%.5==0: add('dr',b+o,hat(.09 if o%1==.5 else .035),.34 if o%.5==0 else .18,.25)
        if full:
            for o in(3.75,3.833,3.917): add('dr',b+o,hat(.025),.24,-.3)
def line(a,ns):
    for o,m,d in ns: add('mu',a+o,bass(m,d*B),.55)
for b in range(4): add('dr',b,kick(),.75)
add('mu',0,stab([53,60,65,68],.5),.45); add('mu',2,stab([53,60,65,68],.4),.3); add('dr',1,clap(),.6); add('dr',3,clap(),.6)
R=[(0,29,.7),(.75,29,.7),(2.5,32,.45),(3,34,.45),(3.5,27,.5)]
drums(4,8,False); line(4,R); drums(8,12); line(8,R)
for b in(4,8): 
    for o,c in((0,[53,60,65,68]),(1.5,[53,60,65,68]),(3,[51,58,63,67])): add('mu',b+o,stab(c,.35),.36)
add('dr',12,kick(),.95); add('mu',12,bass(25,2*B),.5); add('mu',12,stab([49,56,61,65],.9),.4)
for i,b in enumerate(np.concatenate([np.arange(12.5,13.25,.25),np.arange(13.25,14,.125)])): add('dr',b,clap(),.12+.035*i)
add('dr',14,kick(.38),1); add('mu',14,bass(29,1.9*B),.55)
drums(20,28); 
for b,n in((20,0),(24,-4)):
    line(b,[(o,m+n if m+n>24 else m+n+12,d) for o,m,d in R])
    for o,c in((0,[53,60,65,68,72]),(.75,[53,60,65,68,72]),(1.5,[53,60,65,70]),(2.5,[56,60,65,72]),(3,[51,58,63,67,75])): add('mu',b+o,stab([m+(n if n==0 else -4) for m in c],.4,5200),.4)
t=T(1.6); add('dr',20,fade(band(nz(1.6),3000,15000)*np.exp(-t*3.2)),.6); add('dr',20,fade(np.sin(2*np.pi*(36*t+70*(1-np.exp(-t*9))/9))*np.exp(-t*2.4)),.8)
for b in(28,28.5): add('dr',b,kick(),1); add('mu',b,stab([53,60,65,68,72],.5 if b<28.5 else 1.1,5200),.5)
add('mu',28.5,bass(29,2.2*B),.6)
for b in(29,30,31): add('dr',b,kick(),.5)
add('dr',31,clap(),.5)

# sidechain music under kicks, light room, soft limit
env=np.ones(len(bus['mu'])); d=np.abs(bus['dr']).max(1); w=1200
k=np.convolve(d,np.ones(w)/w,'same'); env=1-.45*np.minimum(1,k/.35)
mix=bus['dr']*.8+bus['mu']*env[:,None]*.8+bus['fx']*.85
ir=rng.standard_normal((int(.7*SR),2))*np.exp(-T(.7)*8)[:,None]; L=len(mix)+len(ir)
send=bus['fx']+.3*bus['mu']+.12*bus['dr']
wet=np.stack([np.fft.irfft(np.fft.rfft(send[:,c],L)*np.fft.rfft(band(ir[:,c],300,6000),L),L)[:len(mix)] for c in(0,1)],1)
mix+=wet*.018
mix=mix[:N]; mix=np.tanh(mix*1.05); mix*=.68/abs(mix).max()
mix[-480:]*=np.linspace(1,0,480)[:,None]
for q in range(8): s=mix[int(q*4*B*SR):int((q+1)*4*B*SR)]; print('bar',q+1,'rms %.1f dB'%(20*np.log10(np.sqrt((s**2).mean()))))
with wave.open(sys.argv[1],'wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((mix*32767).astype('<i2').tobytes())
