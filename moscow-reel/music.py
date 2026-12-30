import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;B=.6;N=int(SR*49.5);rng=np.random.default_rng(7)
dry=np.zeros((N,2));wet=np.zeros((N,2))
f=lambda m:440*2**((m-69)/12)
def add(s,t,g,pan=0,w=.4):
    i=int(t*SR);s=s[:max(0,N-i)];a=(pan+1)*np.pi/4
    st=np.stack([s*np.cos(a),s*np.sin(a)],1)*g
    dry[i:i+len(s)]+=st;wet[i:i+len(s)]+=st*w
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
CH=[(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67])]  # Dm Bb F C
mel=[[(0,74),(2,77),(3,76)],[(0,74),(2,70)],[(0,72),(2,77),(3,79)],[(0,76),(2,72)]]
for b in range(20):
    T=b*4*B;r,c=CH[b%4]
    if b==18:r,c=34,[62,65,70]
    if b==19:r,c=41,[60,65,69]
    lvl=0 if b<3 else 1 if b<10 else 2 if b<16 else 3 if b<18 else 0
    for i,m in enumerate(c):
        add(strings(m-(12 if lvl<2 else 0),4*B+.5,.6,[900,1300,2000,2800][lvl]),T,[.05,.055,.065,.085][lvl],[-.5,0,.5][i],.6)
    add(strings(r,4*B+.4,.3,350),T,[.06,.12,.15,.18][lvl],0,.1)
    pat=[r+12,c[0],c[1],c[2],c[1]+12,c[2],c[1],c[0]]
    if b==19: 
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
    if b<3 or lvl>=2:
        for i in range(0,8,2 if b<3 else 1):add(bell(pat[1:][i%7]+(24 if lvl>=2 else 24)),T+i*B/2,.028,.5*(-1)**i,.8)
    if lvl:
        for bt in ([0,2] if lvl==1 else range(4)):add(kick(),T+bt*B,.42+.08*lvl,0,.05)
        for i in range(8 if lvl==1 else 16):
            s=B/2 if lvl==1 else B/4
            add(shaker(),T+i*s,.05*(1 if i%2 else .5),.3,.2)
    if lvl>=2:
        for i in range(8):
            m=c[i%3]-12;add(strings(m,.24,.01,1800),T+i*B/2,.10,-.4,.4)
for b in(3,10,16):add(boom(),b*4*B,.5,0,.5)
add(boom(),62*B,.3,0,.5)
for b,d in((3,1.8),(10,2.4),(16,2.4)):add(riser(d),b*4*B-d,.22,0,.4)
t=np.arange(int(2.6*SR))/SR
ir=np.stack([filt(rng.normal(size=len(t)),5000)*np.exp(-t*2.4) for _ in(0,1)],1);ir[:int(.02*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(filt(wet[:,i],180,'high'),ir[:,i])[:N] for i in(0,1)],1)
x=dry+.75*rv
for i in(0,1):x[:,i]=filt(x[:,i],28,'high')
x=x[:48*SR];x[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]**1.5
x/=np.abs(x).max()*.62;x=np.tanh(x)*.9
wavfile.write('music.wav',SR,(x*32767).astype(np.int16))
