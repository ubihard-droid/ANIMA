"""Foley de taller sincronizado a los eventos de agarre y pisada del modelo."""
from pathlib import Path
import csv,numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
from paso import FPS,frames
base=Path(__file__).resolve().parent
sr=48000
rng=np.random.default_rng(86)
t=np.arange(round(sr*frames/FPS))/sr
audio=np.zeros((len(t),2))
def band(t,lo,hi):
    b=sosfilt(butter(2,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    return b/b.std()
def put(start,x,pan):
    k=round(start*sr);n=min(len(x),len(audio)-k)
    if n>0 and k>=0:audio[k:k+n]+=x[:n,None]*np.sqrt([.5-.43*pan,.5+.43*pan])
for j in [0,1]:audio[:,j]=.006*band(t,72,310)+.0022*band(t,830,3800)
u=np.arange(sr*8//10)/sr
prev=[]
for row in csv.DictReader((base/'contactos.csv').open()):
    instant=float(row['segundos'])
    contacts=row['contactos'].split()
    for tag in set(prev)^set(contacts):
        active=tag in contacts
        hand=tag.startswith('mano')
        pan=.22 if tag.endswith('I') else -.22
        if not active:
            x=np.sin(np.linspace(0,np.pi,len(u)))**3
            motor=np.cumsum(235+54*x+130*hand)/sr
            servo=x*(.008*np.sin(2*np.pi*motor)+.008*band(u,300,1530)+.004*np.sin(4*np.pi*motor))
            put(instant,servo[:sr//2] if hand else servo,pan)
            put(instant,band(u,1800,4500)*.045*np.exp(-120*u),pan)
        elif instant>0:
            v=1+rng.uniform(-.04,.04)
            if hand:
                hit=.17*band(u,1600,3400)*np.exp(-125*u)+.068*np.sin(2*np.pi*2140*v*u)*np.exp(-77*u)
                put(instant+.038,hit*.58,pan)
            else:
                hit=.25*np.sin(2*np.pi*96*v*u)*np.exp(-36*u)+.155*band(u,140,720)*np.exp(-42*u)
                hit+=.075*band(u,2400,8200)*np.exp(-95*u)
                for hz in [332,880,1439,1960]:
                    hit+=.039*np.sin(2*np.pi*hz*v*u)*np.exp(-u*(12+hz*.006))
            hit*=np.minimum(1,u*1750)
            put(instant,hit,pan)
            for d in [.029,.063,.132,.19]:put(instant+d,hit*.14*np.exp(-d*7),-pan)
    prev=contacts
audio*=np.minimum(1,t/.2)[:,None]
audio*=np.minimum(1,(t[-1]-t)/.026)[:,None]
audio*=.73/np.abs(audio).max()
dest=(base.parents[1]/'Salidas' if base.parent.name=='ideas' else base.parent)/'EscaleraGT.wav'
if dest.exists():raise FileExistsError(dest)
write(dest,sr,(audio*32767).astype('<i2'))
