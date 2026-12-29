"""Foley local para el paso del bípedo. Audio estéreo a 48 kHz."""
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io.wavfile import write
rng=np.random.default_rng(85)
sr=48000
t=np.arange(sr*12)/sr
mix=np.zeros((len(t),2))
def noise(time,lo,hi):
    n=sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(time)))
    return n/n.std()
def add(when,sig,pan=0.):
    i=round(when*sr)
    for c in range(2):
        j=max(0,i);k=min(i+len(sig),len(t))
        if k>j:mix[j:k,c]+=sig[j-i:k-i]*np.sqrt(.5+(c-.5)*pan)
for c in range(2):
    mix[:,c]=noise(t,80,390)*.009+noise(t,460,2800)*.0038
for center in (2.35,9.85):
    # Tránsito lejano.
    env=np.exp(-((t-center)/1.5)**2)
    body=noise(t,105,620)*.018+noise(t,1200,3200)*.003
    for c in range(2):mix[:,c]+=env*body*(.72+(c-.5)*np.tanh(t-center))
for i in range(17):
    beat=i*.75
    pan=(-1)**i*.18
    u=np.arange(round(.68*sr))/sr
    hit=(.33*np.sin(2*np.pi*(123*u-184*u*u))+.12*noise(u,180,940))*np.exp(-44*u)
    hit+=.18*noise(u,1300,6500)*np.exp(-138*u)
    for hz in (719,1724,2548):
        hit+=.046*np.sin(2*np.pi*hz*u)*np.exp(-32*u)
    hit*=np.minimum(1,u*1700)*rng.uniform(.83,1.)
    add(beat,hit,pan)
    add(beat+.056,hit*.24,-pan)
    add(beat+.105,hit*.09,pan)
    env=np.sin(np.pi*u/.68)**2
    motor=np.cumsum(365+env*232+15*(-1)**i)/sr
    add(beat+.03,env*(.015*np.sin(2*np.pi*motor)+.009*np.sin(4*np.pi*motor)+.012*noise(u,650,2250)),-pan)
mix*=(np.clip(t/.16,0,1)*np.clip((12-t)/.36,0,1))[:,None]
mix*=.72/np.max(abs(mix))
dest=Path(__file__).resolve().parents[2]/'Salidas'/'Montevideo-ambiente.wav'
if dest.exists():raise FileExistsError(dest)
write(dest,sr,(mix*32767).astype('<i2'))
