"""Soft footsteps for walk.mp4 (loop; optional: seconds, step gap, first step). python3 steps.py out.wav"""
import numpy as np,sys,wave
A=[float(v) for v in sys.argv[2:]] or [8,.4,0]
SR=48000;N=int(A[0]*SR);o=np.zeros((N,2));r=np.random.default_rng(3)
def band(s,lo,hi):F=np.fft.rfft(s);f=np.maximum(np.fft.rfftfreq(len(s),1/SR),1);return np.fft.irfft(F/(1+(lo/f)**4)/(1+(f/hi)**4),len(s))
for k in range(round(A[0]/A[1])):
    t=np.arange(int(.2*SR))/SR;v=.9+.2*r.random()
    s=np.sin(2*np.pi*(95*v*t+50*(1-np.exp(-t*70))/70))*np.exp(-t*32)*.6+band(r.standard_normal(len(t)),350,2600*v)*np.exp(-t*60)*.5
    u=np.maximum(t-.05,0);s+=band(r.standard_normal(len(t)),700,3500)*np.exp(-u*80)*(t>.05)*.14
    s*=np.minimum(1,t/.001)*np.minimum(1,(t[-1]-t)/.02);p=.2 if k%2 else -.2;i=int((A[2]+k*A[1])*SR);idx=(i+np.arange(len(t)))%N
    o[idx,0]+=s*(1-p);o[idx,1]+=s*(1+p)
o*=.4/abs(o).max()
with wave.open(sys.argv[1],'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((o*32767).astype('<i2').tobytes())
