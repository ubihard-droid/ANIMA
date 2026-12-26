"""Ambiente original sin música para cine/bruma. Ejecutar con NumPy y SciPy."""
from pathlib import Path
from math import pi
import sys
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
dest=Path(sys.argv[1])
if dest.exists():raise FileExistsError(dest)
rng=np.random.default_rng(7185)
rate=48000
T=15
n=rate*T
time=np.arange(n)/rate
stereo=np.zeros((n,2))
def band(count,lo,hi):
    v=sosfilt(butter(2,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.normal(size=count))
    return v/v.std()
def put(t,v,pan):
    a=round(t*rate)
    if a>=n or a<0:return
    v=v[:n-a]
    stereo[a:a+len(v)]+=v[:,None]*np.sqrt([.5-.5*pan,.5+.5*pan])
for i in range(2):
    env=.67+.19*np.cos(time*1.13+i*.6)+.21*np.sin(time*.57)+.44*np.exp(-((time-11.8)/1.7)**2)
    stereo[:,i]=.012*env*band(n,105,412)+.004*env*band(n,700,3800)+.0024*band(n,2300,8900)
# Small discrete drops falling off the eaves.
for _ in range(128):
    a=np.arange(3600)/rate
    f=rng.uniform(730,3500)
    v=(np.sin(2*pi*f*a*(1+a*5))+.55*band(len(a),900,5400))*np.exp(-a*137)
    put(rng.uniform(0,T),v*rng.uniform(.003,.034),rng.uniform(-1,1))
# Shoe contacts coincide with the extrema of the forward stride.
for k,t in enumerate(np.arange(pi/2,5.45*T,pi)/5.45):
    side=(-1)**k
    pan=.065*side+.28*np.exp(-((t-7.1)/1.6)**2)
    level=rng.uniform(.84,1.06)*np.interp(t,[0,7,9,11,13,14.8],[.85,.96,.94,.66,.24,.045])
    for dt,vol in [(0,.88),(rng.uniform(.047,.079),.43)]:
        a=np.arange(10600)/rate
        hit=.112*band(len(a),310,2980)*np.exp(-a*167)+.043*band(len(a),1150,6300)*np.exp(-a*245)
        for freq,gain,decay in [(154,.119,36),(377,.108,53),(781,.065,83),(1709,.038,104)]:
            hit+=gain*np.sin(2*pi*freq*rng.uniform(.94,1.04)*a)*np.exp(-a*decay)
        put(t+dt,level*vol*hit*(1.-np.exp(-a*2900)),pan)
    a=np.arange(13200)/rate
    put(t-.178,.012*level*band(len(a),460,4400)*np.exp(-((a-.117)/.065)**2),side*.29)
# Short reflections from opposite wooden facades.
for i in range(2):
    a=np.arange(29200)/rate
    impulse=band(len(a),125,4000)*np.exp(-a*8.9)*.003*(a>.016)
    for dt,gain in [(.021,.134),(.043,.105),(.082,.078),(.142,.034)]:
        impulse[round((dt+.003*i)*rate)]+=gain
    stereo[:,i]+=fftconvolve(stereo[:,1-i],impulse)[:n]
stereo*=np.minimum(1,time/.23)[:,None]*np.clip((T-time)/.94,0,1)[:,None]
stereo*=.79/np.max(np.abs(stereo))
write(dest,rate,(stereo*32767).astype(np.int16))
