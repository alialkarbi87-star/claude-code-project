# render.py START END | render.py p OUT.jpg FRAME...      REEL=family (default) | public
import os,sys,subprocess,functools,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
cv2.setNumThreads(1)
U=os.environ.get('MEDIA_DIR','media').rstrip('/')+'/';PUB=os.environ.get('REEL')=='public'
FD='../moscow-reel/fonts/';W,H=1080,1920;BAR=55.8;XF=13                       # one 3/4 bar of music, dissolve (frames)
# still: id, bars, window start (centre x, centre y, height as shares of the photo) -> end, look
# clip:  name, bars, look
FAMILY=[('v','tunnel',2,'day'),
('s','d1f1dff6',1,(.5,.5,1.),(.52,.56,.86),'day'),
('s','f0ee08d5',1,(.5,.5,1.),(.49,.56,.87),'day'),
('v','square',1,'day'),('v','star',1,'day'),
('s','cf80b500',1,(.495,.5,1.),(.495,.52,.94),'day'),
('s','1b2_dom',1,(.27,.58,.84),(.27,.42,.84),'day'),
('v','truck',1,'day'),('v','hofburg',1,'day'),
('v','wheel',1,'night'),
('s','1b345efc',1,(.60,.36,.60),(.62,.33,.52),'night'),
('s','c805a498',1,(.52,.54,.90),(.50,.55,.74),'night'),
('s','9004a5ad',1,(.5,.50,1.),(.5,.52,.92),'night'),
('s','b7eb83ae',1,(.5,.5,1.),(.55,.54,.91),'night'),
('v','play',1,'night'),
('s','363c143c',1,(.5,.50,.98),(.5,.56,.86),'night'),
('v','advent',2,'night'),
('s','ad3920ae',1,(.5,.45,.86),(.5,.52,.86),'day'),
('s','c5c879ab',1,(.5,.50,.92),(.45,.49,.78),'day'),
('s','382fa2b5',1,(.5,.47,.92),(.5,.50,.78),'day'),
('s','5764843a',2,(.51,.50,1.),(.51,.52,.84),'day')]
PUBLIC=[('v','tunnel',2,'day'),
('s','d1f1dff6',1,(.5,.5,1.),(.52,.56,.86),'day'),
('s','4b254246',1,(.5,.50,.96),(.52,.47,.82),'day'),
('v','square',2,'day'),
('s','1b2_dom',1,(.27,.58,.84),(.27,.42,.84),'day'),
('v','passage',1,'day'),('v','museum',1,'day'),('v','hofburg2',1,'day'),
('v','wheel',2,'night'),
('s','1b345efc',1,(.60,.36,.60),(.62,.33,.52),'night'),
('s','813d13fb',1,(.5,.48,.90),(.47,.42,.74),'night'),
('s','9004a5ad',1,(.5,.50,1.),(.5,.52,.92),'night'),
('s','ec4eda37',2,(.5,.52,.94),(.56,.48,.74),'night'),
('v','advent',2,'night'),
('s','eb727332',2,(.5,.54,.90),(.53,.44,.80),'day'),
('s','ad3920ae',3,(.5,.50,1.),(.5,.46,.84),'day')]
S=PUBLIC if PUB else FAMILY
FILES={'1b2_dom':'4ca92e30'}
ST=[int(round(x*BAR)) for x in np.cumsum([0]+[s[2] for s in S])];TOT=ST[-1];END=len(S)-1
names=[s[1] for s in S]
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
def fade(t,a,b,i=14,u=12):return sm((t-a)/i)*sm((b-t)/u)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.20*np.clip(np.hypot((xx-W/2)/W,(yy-H/2)/H)*1.35-.35,0,1)**1.5)[...,None]
@functools.lru_cache(3)
def src(k):
    im=ImageOps.exif_transpose(Image.open(f'{U}{FILES.get(k,k)}-image.jpg')).convert('RGB')
    return np.asarray(im)[...,::-1].astype(np.float32)/255
def still(s,p):
    im=src(s[1]);h,w=im.shape[:2];a,b=map(np.array,(s[3],s[4]));e=.75*p+.25*sm(p);c=a+(b-a)*e
    hh=a[2]*(b[2]/a[2])**e*h;hh=min(hh,h,w*H/W);ww=hh*W/H
    x=min(max(c[0]*w-ww/2,0),w-ww);y=min(max(c[1]*h-hh/2,0),h-hh);k=2*H/hh          # drawn at 2x, averaged down: no shimmer
    o=cv2.warpAffine(im,np.array([[k,0,-x*k+.5],[0,k,-y*k+.5]]),(2*W,2*H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
def clip(n,i):
    m=len(os.listdir(f'fr/{n}'));return cv2.imread(f'fr/{n}/{min(max(i,0)+1,m):04d}.jpg').astype(np.float32)/255
LIFT={'wheel':.84,'advent':.74,'play':.9}
def grade(o,look,g=1):
    o=np.clip(o,0,1)**g;l=(o@np.array([.114,.587,.299],np.float32))[...,None]
    o=l+(o-l)*(1.12 if look=='day' else 1.06)
    c=np.clip(o,0,1);o=o*.72+c*c*(3-2*c)*.28
    hi=np.clip((l-.35)*1.5,0,1);sh=1-np.clip(l*2.2,0,1)
    o=o+hi*np.array([-.022,.002,.018],np.float32)+sh*np.array([.012,.003,-.006],np.float32)   # cream highlights, cool shadows
    if look=='night':
        q=cv2.GaussianBlur(cv2.resize(np.clip(o-.7,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),12)
        o=1-(1-np.clip(o,0,1))*(1-np.clip(cv2.resize(q,(W,H))*.45,0,1))
    return np.clip(o,0,1)*VIG
def shot(j,f):
    s=S[j];i=f-ST[j]
    return grade(clip(s[1],i),s[3],LIFT.get(s[1],1)) if s[0]=='v' else grade(still(s,i/(s[2]*BAR+XF)),s[5])
def ar(t,font,size):
    F=ImageFont.truetype(FD+font,size,layout_engine=ImageFont.Layout.RAQM)
    if 'Messiri' in font:F.set_variation_by_axes([600])
    im=Image.new('L',(W,int(size*2.4)));ImageDraw.Draw(im).text((W//2,int(size*1.2)),t,font=F,fill=255,anchor='mm',direction='rtl',language='ar')
    return np.asarray(im).astype(np.float32)/255
def en(t,size,tr):
    F=ImageFont.truetype(FD+'ElMessiri.ttf',size);F.set_variation_by_axes([600]);im=Image.new('L',(W,size*2));d=ImageDraw.Draw(im)
    x=W/2-(sum(F.getlength(c)+tr for c in t)-tr)/2
    for c in t:d.text((x,size),c,font=F,fill=255,anchor='lm');x+=F.getlength(c)+tr
    return np.asarray(im).astype(np.float32)/255
def put(o,m,yc,a,rise=0,blur=0):
    if a<=.003:return o
    L=np.zeros((H,W),np.float32);y=int(yc-m.shape[0]/2);L[y:y+m.shape[0]]=m
    if rise:L=cv2.warpAffine(L,np.array([[1,0,0],[0,1,rise]],np.float64),(W,H))
    if blur>.3:L=cv2.GaussianBlur(L,(0,0),blur)
    sd=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),9),(W,H))[...,None]
    o=o*(1-np.clip(sd*1.2,0,.55)*a);L=L[...,None]*a
    return o*(1-L)+L*np.array([.93,.98,1.],np.float32)
R,M='ArefRuqaa-Bold.ttf','ElMessiri.ttf'
T1,T2=ar('شتاء النمسا',R,190),en('AUSTRIA',50,30)
E1,E2=ar('ذكريات لا تذوب',R,150),ar('فيينا  •  سالزبورغ',M,58)
LAB={'square':'فيينا','star':'قصر شونبرون','1b2_dom':'كاتدرائية شتيفان','wheel':'سوق الميلاد','eb727332' if PUB else 'ad3920ae':'سالزبورغ'}
LY={'star':300,'ad3920ae':430}                              # label heights that keep faces clear
LAB={k:ar(v,R,112) for k,v in LAB.items()}
if os.environ.get('REEL_LANG','en')=='en':
    two=lambda a,p,b,q:np.vstack([en(a,p,12),en(b,q,12)])
    T1,T2=two('WINTER IN',76,'AUSTRIA',150),en('VIENNA  &  SALZBURG',44,10)
    E1,E2=two('MEMORIES THAT',72,'NEVER MELT',112),en('VIENNA  &  SALZBURG',44,10)
    X={'square':'VIENNA','star':'SCHÖNBRUNN','1b2_dom':"ST. STEPHEN'S CATHEDRAL",'wheel':'CHRISTMAS MARKET','eb727332':'SALZBURG','ad3920ae':'SALZBURG'}
    LAB={k:en(X[k],62,6) for k in LAB}
def snow(o,t,amt):
    r=np.random.default_rng(11);L=np.zeros((H,W),np.float32)
    for _ in range(130):
        z=r.random()**2;x0,y0,ph=r.random()*W,r.random()*(H+80),r.random()*6
        y=(y0+t*(90+230*z))%(H+80)-40;x=(x0-t*(25+50*z)+18*np.sin(t*1.1+ph))%W
        cv2.circle(L,(int(x*8),int(y*8)),int((1.6+5*z)*8),float(.85-.5*z),-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.6)[...,None]*amt;return o*(1-L)+L*.98
def frame(f):
    j=max(k for k in range(len(S)) if ST[k]<=f);i=f-ST[j];o=shot(j,f)
    if j and i<XF:
        a=sm((i+1)/(XF+1));o=np.sqrt(shot(j-1,f)**2*(1-a)+o**2*a)                    # dissolve in linear light
    if f<ST[1]+XF:
        o=put(o,T1,1210,fade(f,14,ST[1]-4,20),22*(1-sm((f-14)/28)),8*(1-sm((f-14)/22)));o=put(o,T2,1420,fade(f,28,ST[1]-4,20))
    for k in(j,j-1):
        if k>=0 and names[k] in LAB:
            t=f-ST[k];o=put(o,LAB[names[k]],LY.get(names[k],1370),fade(t,7,min(ST[k+1]-ST[k],90)+2,12,10),14*(1-sm((t-7)/20)))
    if j==END:
        k=sm((i-10)/24);o=o*(1-.34*k*np.clip(1-yy/1000,0,1)[...,None]);o=snow(o,f/30,.8*k)
        o=put(o,E1,400,sm((i-16)/20),20*(1-sm((i-16)/28)),8*(1-sm((i-16)/22)));o=put(o,E2,610,sm((i-34)/18))
    g=np.random.default_rng(f).normal(0,.006,(H//2,W//2)).astype(np.float32);o=o+cv2.resize(g,(W,H))[...,None]
    o=o*sm((f+1)/14)*(sm((TOT-1-f)/22) if f>TOT-24 else 1)
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        q=[int(x) for x in sys.argv[3:]] or [(ST[k]+ST[k+1])//2+8 for k in range(len(S))]
        I=[cv2.resize(frame(min(f,TOT-26)),(270,480),interpolation=cv2.INTER_AREA) for f in q]
        while len(I)%7:I.append(I[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[r:r+7]) for r in range(0,len(I),7)]))
    elif sys.argv[1]=='n':print(TOT)
    else:
        a,b=int(sys.argv[1]),min(int(sys.argv[2]),TOT)
        P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p -threads 1 seg_{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):P.stdin.write(frame(f).tobytes())
        P.stdin.close();sys.exit(P.wait())
