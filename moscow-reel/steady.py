# Steadies a hand-held clip: track the scene, smooth the camera path, and stabilise + upscale in one resample.
# steady.py FILE START SECONDS STEP CROP SMOOTH OUTDIR   (STEP: source frames per output frame; SMOOTH 0 locks the camera)
import sys,os,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d
f,t0,dur,step,crop,smooth,out=sys.argv[1],*map(float,sys.argv[2:4]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),sys.argv[7]
os.makedirs(out,exist_ok=True);c=cv2.VideoCapture(f);fps=c.get(5);c.set(1,int(t0*fps));F=[]
while len(F)<int(dur*fps/step):
    ok,x=c.read()
    if not ok:break
    F.append(x)
    for _ in range(step-1):c.read()
h,w=F[0].shape[:2]
def track(a,b): # similarity from a to b on the static scene
    q=cv2.goodFeaturesToTrack(a,1500,.005,9);r,s,_=cv2.calcOpticalFlowPyrLK(a,b,q,None,winSize=(31,31),maxLevel=5,criteria=(3,50,.001))
    k,s2,_=cv2.calcOpticalFlowPyrLK(b,a,r,None,winSize=(31,31),maxLevel=5,criteria=(3,50,.001))
    ok=(s[:,0]==1)&(s2[:,0]==1)&(np.abs(k-q).max((1,2))<.4);M,_=cv2.estimateAffinePartial2D(q[ok],r[ok],ransacReprojThreshold=.8,maxIters=5000,confidence=.999)
    x=M@np.array([w/2,h/2,1]);return np.array([x[0]-w/2,x[1]-h/2,np.arctan2(M[1,0],M[0,0]),np.log(np.hypot(M[0,0],M[1,0]))])
g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in F]
p=np.array([np.zeros(4)]+[track(g[i-1],g[i]) for i in range(1,len(g))]).cumsum(0)
if smooth==0:q=np.repeat(p.mean(0)[None],len(p),0)
else: # straight camera move plus a very slow drift
    t=np.arange(len(p));lin=np.stack([np.polyval(np.polyfit(t,p[:,i],1),t) for i in range(4)],1);q=lin+gaussian_filter1d(p-lin,smooth,axis=0,mode='nearest')
d=q-p;need=1
for i,(x,D) in enumerate(zip(F,d)):
    s=np.exp(D[3])*1080/w*crop;s=max(s,1920/h*crop*np.exp(D[3]));a=D[2];k=s/np.exp(D[3])
    R=s*np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);T=np.array([540,960])+k*D[:2]-R@np.array([w/2,h/2])
    y=cv2.warpAffine(x,np.c_[R,T]*2,(2160,3840),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    y=cv2.resize(y,(1080,1920),interpolation=cv2.INTER_AREA).astype(np.float32);y=np.clip(y+.6*(y-cv2.GaussianBlur(y,(0,0),1.5)),0,255)
    cv2.imwrite(f'{out}/{i+1:04d}.jpg',y.astype(np.uint8),[1,96])
    m=np.abs(D[:2])+np.abs(a)*np.array([h,w])/2+np.abs(np.exp(D[3])-1)*np.array([w,h])/2;need=max(need,(1/(1-2*m/np.array([w,h]))).max())
print(out,len(F),'crop needed %.3f, used %.3f'%(need,crop))
