# Original waltz for the reel: music box, piano and strings, 24 bars of 3/4. Writes music.wav
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B=.62;NB=24;SR=48000;LEN=NB*3*B;N=int(SR*(LEN+2));rng=np.random.default_rng(4)
dry=np.zeros((N,2));wet=np.zeros((N,2))
hz=lambda m:440*2**((m-69)/12)
def filt(x,fc,k='low',o=2):return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x)
def add(s,t,g,pan=0,w=.4):
    i=max(0,int(t*SR));s=s[:max(0,N-i)];a=(pan+1)*np.pi/4
    st=np.stack([s*np.cos(a),s*np.sin(a)],1)*g;dry[i:i+len(s)]+=st;wet[i:i+len(s)]+=st*w
def T(d):return np.arange(int(d*SR))/SR
def piano(m,d=2.6,v=.8):
    t=T(d);x=sum(np.sin(2*np.pi*hz(m)*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.1+.65*k))*v**(k*.4)/k**1.7 for k in range(1,9))
    x*=1-np.exp(-t*350);x[-2400:]*=np.linspace(1,0,2400);return x
def box(m,d=2.2):
    t=T(d);F=hz(m);return (np.sin(2*np.pi*F*t)*np.exp(-2.8*t)+.3*np.sin(2*np.pi*F*3.01*t)*np.exp(-7*t)+.1*np.sin(2*np.pi*F*5.4*t)*np.exp(-13*t))*(1-np.exp(-t*900))
def strings(m,d,att=.4,fc=1600):
    t=T(d);x=0
    for c in(-8,-3,4,9):
        ph=2*np.pi*hz(m+c/100)*t+rng.random()*6+.1*np.sin(2*np.pi*5*t+rng.random()*6)
        x=x+sum(np.sin(ph*k)/k for k in range(1,11) if hz(m)*k<9000)
    return filt(x/4,fc)*np.minimum(1,t/att)*np.minimum(1,(d-t)/min(.45,d/2))
def boom():
    t=T(3);return np.sin(2*np.pi*(36*t+8*(1-np.exp(-t*9))))*np.exp(-t*1.8)
def sleigh():
    t=T(.16);return filt(rng.normal(size=len(t)),7000,'high')*np.exp(-t*32)
def swell(d):
    t=T(d)/d;return filt(rng.normal(size=len(t)),2600)*t**3
D,Bm,G,A,Em,Fs=(38,[62,66,69]),(35,[62,66,71]),(43,[62,67,71]),(33,[61,64,69]),(40,[64,67,71]),(42,[61,66,69])
CH=[D,D, D,Fs,Bm,G,Em,A,D,A, D,Fs,Bm,G,D,Em,A, G, D,Bm,G,A, D,D]
MEL=[[(0,78)],[(0,81),(2,78)],
 [(0,78),(1,81),(2,86)],[(0,85),(2,81)],[(0,83),(1,78),(2,83)],[(0,79),(2,83)],[(0,79),(1,83),(2,88)],[(0,85),(1,83),(2,81)],[(0,78),(1,81),(2,78)],[(0,76)],
 [(0,78),(1,81),(2,86)],[(0,85),(2,90)],[(0,86),(1,83),(2,78)],[(0,79),(1,83),(2,86)],[(0,90),(2,86)],[(0,88),(1,86),(2,83)],[(0,85),(1,88),(2,81)],
 [(0,83),(1,86),(2,91)],
 [(0,90),(1,86),(2,81)],[(0,83),(2,90)],[(0,91),(1,90),(2,86)],[(0,88),(2,85)],[(0,86)],[]]
for b,(r,c) in enumerate(CH):
    t0=b*3*B;lv=0 if b<2 else 1 if b<10 else 2 if b<17 else 3 if b<22 else 0
    if b==23:continue
    L=3*B*(2 if b==22 else 1)+.45
    for i,m in enumerate(c):add(strings(m-(0 if lv>1 else 12),L,.55,[900,1200,1900,2600][lv]),t0,[.05,.055,.07,.09][lv],[-.5,0,.5][i],.6)
    add(strings(r if r>36 else r+12,L,.3,420),t0,[.06,.10,.14,.17][lv],0,.1)
    if b==22:
        for i,m in enumerate([38,50,57,62,66,69,74]):add(piano(m,3.4),t0+i*.07,.15,-.3+.1*i,.8)
        for i,m in enumerate([86,90,93,98]):add(box(m,3),t0+.5+i*B/2,.05,.4*(-1)**i,1)
        continue
    add(piano(r+12 if r<36 else r,2.6),t0,[.13,.2,.24,.28][lv],-.1,.4)                     # oom
    for q in(1,2):                                                                       # pah pah
        for i,m in enumerate(c):
            if lv or q==2:add(piano(m,1.1,.6),t0+q*B+rng.normal()*.004,.06+.012*lv,-.3+.25*i,.5)
    for q,m in MEL[b]:
        add(box(m),t0+q*B,.13,.15,.8)
        if lv:add(piano(m-12,2.6),t0+q*B,.10+.02*lv,.1,.6)
        if lv>1:add(strings(m-12,B*1.7,.1,3000),t0+q*B,.045+.015*(lv==3),-.2,.7)
        if lv==3:add(strings(m,B*1.7,.1,4200),t0+q*B,.03,.3,.7)
    if lv>1:
        for q in range(6):add(sleigh(),t0+q*B/2,.05 if q%2==0 else .025,.35,.3)
        for q in range(6):add(box(c[q%3]+24,1.2),t0+q*B/2,.022,.6*(-1)**q,.9)
for b in(2,10,18,22):
    add(boom(),b*3*B,.34,0,.4);add(swell(1.6),b*3*B-1.6,.10,0,.5)
t=T(2.6);ir=np.stack([filt(rng.normal(size=len(t)),5000)*np.exp(-t*2.3) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
x=dry+.8*np.stack([fftconvolve(filt(wet[:,i],200,'high'),ir[:,i])[:N] for i in(0,1)],1)
for i in(0,1):x[:,i]=filt(x[:,i],30,'high')
x=x[:int(LEN*SR)];x[-int(1.3*SR):]*=np.linspace(1,0,int(1.3*SR))[:,None]**1.5
x=np.tanh(x/np.abs(x).max()*1.5)*.88;wavfile.write('music.wav',SR,(x*32767).astype(np.int16))
