import os
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
CALM=os.environ.get('REEL')=='calm'
STORY=CALM or os.environ.get('REEL')=='story'
SOFT=os.environ.get('REEL')=='smooth'                   # (story and calm use the default arrangement)
FULL=os.environ.get('REEL')=='full'
SHORT=FULL or os.environ.get('REEL')=='short'
# bars, first bar of day/night/peak/close, length in seconds
NB,DAY,NIGHT,PEAK,CLOSE,LEN=(12,2,5,8,11,30) if SHORT else (20,3,10,16,18,48)
if FULL:NB,DAY,NIGHT,PEAK,CLOSE,LEN=18,2,5,12,17,44.4
if SOFT:NB,DAY,NIGHT,PEAK,CLOSE,LEN=40,4,24,31,38,96         # calm piano and strings, builds slowly
B=.6
if CALM:NB,DAY,NIGHT,PEAK,CLOSE,LEN,B=12,1,5,9,11,30,.625
elif STORY:PACE=int(os.environ.get('PACE') or 14)/18;B*=PACE;LEN*=PACE
END=(NB-1)*4 if SHORT else 0                               # beat of the closing shot
SR=48000;N=int(SR*(LEN+1.5));rng=np.random.default_rng(7)
drums=np.zeros((N,2));dry=np.zeros((N,2));wet=np.zeros((N,2))
f=lambda m:440*2**((m-69)/12)
def add(s,t,g,pan=0,w=.4,bus=None):
    i=int(t*SR);s=s[:max(0,N-i)];a=(pan+1)*np.pi/4
    st=np.stack([s*np.cos(a),s*np.sin(a)],1)*g
    (dry if bus is None else bus)[i:i+len(s)]+=st;wet[i:i+len(s)]+=st*w
def filt(x,fc,k='low',o=2):return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x)
def piano(m,d=3.,v=1.):
    t=np.arange(int(d*SR))/SR;x=0
    for k in range(1,9):
        x=x+np.sin(2*np.pi*f(m)*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.1+.65*k))*v**(k*.3)/k**1.7
    x*=1-np.exp(-t*350);x[-2400:]*=np.linspace(1,0,2400);return x
def bell(m,d=2.):
    t=np.arange(int(d*SR))/SR;F=f(m)
    return (np.sin(2*np.pi*F*t)*np.exp(-3*t)+.35*np.sin(2*np.pi*F*3.01*t)*np.exp(-7*t)+.12*np.sin(2*np.pi*F*5.4*t)*np.exp(-12*t))*(1-np.exp(-t*900))
def strings(m,d,att=.5,fc=1500):
    n=int(d*SR);t=np.arange(n)/SR;x=np.zeros(n)
    for c in(-9,-4,3,8):
        ph=2*np.pi*f(m+c/100)*t+rng.random()*6+.12*np.sin(2*np.pi*5*t+rng.random()*6)
        x+=sum(np.sin(ph*k)/k for k in range(1,12) if f(m)*k<9000)
    e=np.minimum(1,t/att)*np.minimum(1,(d-t)/min(.5,d/2))
    return filt(x/4,fc)*e
def kick():
    t=np.arange(int(.5*SR))/SR;return np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*28))))*np.exp(-t*8)
def boom():
    t=np.arange(int(3*SR))/SR
    return np.sin(2*np.pi*(34*t+10*(1-np.exp(-t*9))))*np.exp(-t*1.7)+.25*filt(rng.normal(size=len(t)),500)*np.exp(-t*5)
def riser(d):
    n=int(d*SR);t=np.arange(n)/n;x=rng.normal(size=n);return filt(x,3500,'high')*t**3*.4+filt(x,900)*t**2*.3
def shaker():
    t=np.arange(int(.08*SR))/SR;return filt(rng.normal(size=len(t)),6500,'high')*np.exp(-t*60)
def clap():
    t=np.arange(int(.3*SR))/SR;e=sum(np.where(t>=d,np.exp(-(t-d)*(90 if d<.02 else 16)),0) for d in(0,.01,.021))
    return filt(filt(rng.normal(size=len(t)),900,'high'),7000)*e*.5
def whoosh(d=.5):
    n=int(d*SR);t=np.arange(n)/n;return filt(filt(rng.normal(size=n),500,'high'),5000)*np.exp(-((t-.62)/.17)**2)
def sub(m,d):
    t=np.arange(int(d*SR))/SR;return np.tanh(1.6*np.sin(2*np.pi*f(m)*t))*np.minimum(1,t*200)*np.minimum(1,(d-t)*30)
CH=[(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67])]  # Dm Bb F C
mel=[[(0,74),(2,77),(3,76)],[(0,74),(2,70)],[(0,72),(2,77),(3,79)],[(0,76),(2,72)]]
for b in range(NB):
    T=b*4*B;r,c=CH[b%4]
    if b==NB-2:r,c=(36,[60,64,67]) if SHORT else (34,[62,65,70])
    if b==NB-1:r,c=41,[60,65,69]
    lvl=0 if b<DAY else 1 if b<NIGHT else 2 if b<PEAK else 3 if b<CLOSE else 0
    if SOFT and 12<=b<22:lvl=2
    for i,m in enumerate(c):
        add(strings(m-(12 if lvl<2 else 0),4*B+.5,.6,[900,1300,2000,2800][lvl]),T,[.05,.055,.065,.085][lvl],[-.5,0,.5][i],.6)
    add(strings(r,4*B+.4,.3,350),T,[.06,.12,.15,.18][lvl],0,.1)
    pat=[r+12,c[0],c[1],c[2],c[1]+12,c[2],c[1],c[0]]
    if b==NB-1:
        for i,m in enumerate([41,53,60,65,69,77]):add(piano(m,3.2,.9),T+i*.06,.16,-.3+.1*i,.7)
        continue
    for i,m in enumerate(pat):
        if lvl==0 and i%2 and b<2:continue
        add(piano(m,2.2,.7+.2*(i%4==0)),T+i*B/2+rng.normal()*.004,.15+.03*(i==0),-.3+.08*i,.5)
    if b>=1:
        for bt,m in mel[b%4]:
            add(piano(m,3,1),T+bt*B,.17,.15,.6)
            if lvl>=2:add(strings(m,B*1.9,.12,3000),T+bt*B,.05,.2,.7)
            if lvl==3:add(strings(m+12,B*1.9,.12,4000),T+bt*B,.035,-.2,.7)
    if b<DAY or lvl>=2:
        for i in range(0,8,2 if b<DAY else 1):add(bell(pat[1:][i%7]+(24 if lvl>=2 else 24)),T+i*B/2,.028,.5*(-1)**i,.8)
    if SHORT: # club-style groove for the reel
        go=lvl>=1
        for bt in range(4):
            if go:add(kick(),T+bt*B,.62,0,0,drums)
            if go:add(filt(rng.normal(size=int(.09*SR)),7500,'high')*np.exp(-np.arange(int(.09*SR))/SR*45),T+(bt+.5)*B,.11,.2,.05,drums)
            if go and bt%2:add(clap(),T+bt*B,.42,0,.25,drums)
        if go:
            for q,d in((0,1.4),(1.5,.9),(2.5,1.4)):add(sub(r-(0 if r<36 else 0),d*B),T+q*B,.24,0,0)
        if lvl>=2:
            for i in range(16):add(shaker(),T+i*B/4,.06*(1.4 if i%4==2 else .7),.35,.1,drums)
        if lvl==1:
            for i in(0,3,6):add(strings(c[i//3%3],.3,.01,2500),T+i*B/2,.10,.3,.5)
    if lvl and not SHORT:
        for bt in ([0,2] if lvl==1 else range(4)):add(kick(),T+bt*B,(.24 if SOFT else .42)+.08*lvl,0,.05)
        for i in range(8 if lvl==1 else 16):
            s=B/2 if lvl==1 else B/4
            add(shaker(),T+i*s,.05*(1 if i%2 else .5),.3,.2)
    if lvl>=2:
        for i in range(8):
            m=c[i%3]-12;add(strings(m,.24,.01,1800),T+i*B/2,.10,-.4,.4)
for b in(DAY,NIGHT,PEAK)+((9,) if FULL else (12,) if SOFT else ()):add(boom(),b*4*B,.5,0,.5)
add(boom(),(34 if CALM else 154 if SOFT else END-6 if SHORT else 62)*B,.3,0,.5)
for b,d in((DAY,1.8),(NIGHT,2.4),(PEAK,2.4))+(((9,2.4),) if FULL else ((12,2.4),) if SOFT else ()):add(riser(d),b*4*B-d,.22,0,.4)
if SHORT:
    for i,q in enumerate((0,1,1.5,2,2.5,3,3.5)):          # hook: one hit per picture
        add(kick(),q*B,.6,0,0,drums);add(clap(),q*B,.22+.03*i,0,.4,drums)
    add(boom(),4*B,.6,0,.5)
    for q in((4,9,11,14,17,20,22,24,28,32,36,38,41,46,48,51,52,54,57,60,62,68) if FULL else (4,9,11,14,17,20,22,24,28,33,35,38,44)):add(whoosh(),q*B-.31,.30,.3*(-1)**q,.3,drums)
    tt=np.arange(N)/SR;duck=np.ones(N)
    for q in range(8,END):
        k=tt-q*B;duck*=np.where(k>=0,1-.6*np.exp(-np.maximum(k,0)/.11),1)
    dry*=duck[:,None];wet*=(.35+.65*duck)[:,None]
    for q in((4,20,36,48) if FULL else (4,20,32)):                                     # a breath before each drop
        a,b=int((q*B-.2)*SR),int(q*B*SR);dry[a:b]*=.12;drums[a:b]*=.25
if STORY: # countdown hits, a breath, then midnight bells
    for i,q in enumerate((32.33,33.55,34.77) if CALM else (58,60,62)):
        for m in(50,62,69):add(piano(m,2.5,1.),q*B,.17,0,.8)
        add(boom(),q*B,.30+.05*i,0,.5);add(bell(86),q*B,.09,0,.9)
    DROP=36 if CALM else 64;R=DROP+(2 if CALM else 2.6);add(boom(),R*B,.5,0,.5);add(riser(1.1),R*B-1.1,.14,0,.4)          # the year rolls over
    a,b=int((DROP*B-.22)*SR),int(DROP*B*SR);dry[a:b]*=.15
    for i,m in enumerate((74,81,86,89,93,98)*2):add(bell(m,3.),(DROP+i*.5)*B,.075,.5*(-1)**i,1.)
dry+=drums
t=np.arange(int(2.6*SR))/SR
ir=np.stack([filt(rng.normal(size=len(t)),5000)*np.exp(-t*2.4) for _ in(0,1)],1);ir[:int(.02*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(filt(wet[:,i],180,'high'),ir[:,i])[:N] for i in(0,1)],1)
x=dry+.75*rv
for i in(0,1):x[:,i]=filt(x[:,i],28,'high')
x=x[:int(LEN*SR)];x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]**1.5
x/=np.abs(x).max()*.62;x=np.tanh(x)*.9
wavfile.write('music.wav',SR,(x*32767).astype(np.int16))
