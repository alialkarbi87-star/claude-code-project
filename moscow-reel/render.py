import os,cv2,numpy as np,sys,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
U=os.environ.get('MEDIA_DIR','media').rstrip('/')+'/'
W,H,BF=1080,1920,18
# still: id, beats, window start(cx,cy,w) -> end, look, exposure
S=[('v','tunnel',6,'day',1.0),('v','flowers',3,'day',1.0),
('s','ed0c79c5',3,(562,900,1090),(540,960,900),'snow',.95),
('v','car',4,'day',1.0),
('s','9e1f57b0',4,(562,1000,1120),(575,1210,820),'snow',.97),
('s','0d43927f',2,(500,1000,900),(560,900,1080),'snow',1.),
('s','2d2d935a',2,(640,960,960),(560,1000,1090),'snow',.97),
('s','7281bcb3',2,(520,1080,1000),(520,960,1000),'day',1.05),
('s','a2a455cc',2,(560,1150,960),(560,1000,1090),'day',.95),
('s','404b1279',2,(560,960,1080),(620,960,860),'dusk',1.05),
('s','36b39b03',2,(562,1080,1000),(562,930,1000),'dusk',.92),
('s','5129f9e1',4,(560,1000,1090),(680,1000,800),'dusk',1.0),
('s','b081872c',4,(562,1110,1000),(510,1100,780),'dusk',1.1),
('s','664d1882',2,(562,1010,1100),(570,960,900),'night',1.05),
('s','7f610238',4,(1420,562,632),(420,562,632),'night',1.05),
('s','88b882a4',2,(562,1000,1110),(552,1040,880),'night',1.05),
('s','0b631cc2',2,(480,1050,900),(640,1050,900),'night',1.12),
('v','busker',4,'night',1.05),
('s','1b3300f7',2,(562,1000,1110),(545,1130,900),'night',1.),
('s','f2029433',2,(655,1040,930),(655,1040,760),'night',1.0),
('s','38bcd555',1,(562,900,1100),(562,860,980),'night',1.15),
('s','ec2792d1',1,(562,1000,1100),(562,1040,980),'night',1.1),
('s','3d4fdcd1',2,(562,900,1110),(530,960,880),'night',1.08),
('s','ec9377c2',2,(480,1050,900),(500,1080,740),'night',1.05),
('v','carousel',8,'night',1.08),
('s','fd45a8e0',8,(602,940,945),(622,1090,740),'night',1.05)]
ST=[];b=0
for s in S:ST.append(b*BF);b+=s[2]
TOT=b*BF;ST.append(TOT);assert TOT==1440,TOT
XF={1:14,2:14,25:16}                      # crossfades into shot
WHIP={6:1,8:-1,13:1,15:-1,17:1,18:-1}     # whip pans
ZOOM={3,9,14,19,20,21,22,23,24}           # zoom punches
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.24*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2),0,1.6)**1.4)[...,None].astype(np.float32)
@functools.lru_cache(3)
def src(k):
    im=cv2.imread(U+k+'-image.jpg').astype(np.float32)/255
    g=im.max(2);op=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((13,13)))
    tw=np.clip((g-op-.18)*3,0,1)*np.clip((g-.55)*3,0,1)
    tw=cv2.GaussianBlur(cv2.dilate(tw,np.ones((3,3))),(0,0),1.5)
    im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,1)
    return im,tw
def still(s,p,t):
    im,tw=src(s[1]);h,w=im.shape[:2]
    a,b=np.array(s[3],float),np.array(s[4],float)
    e=.7*p+.3*(1-(1-min(max(p,0),1))**4)
    c=a+(b-a)*e
    # widths interpolate geometrically so the push feels constant
    ww=a[2]*(b[2]/a[2])**e;ww=min(ww,w,h*W/H);k=w/1125 if w<h else 1
    ww=min(ww*k,w,h*W/H);cx,cy=c[0]*k,c[1]*k
    hh=ww*H/W;x=min(max(cx-ww/2,0),w-ww);y=min(max(cy-hh/2,0),h-hh);sc=W/ww
    M=np.array([[sc,0,-x*sc],[0,sc,-y*sc]],np.float64)
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=cv2.warpAffine(tw,M,(W,H),flags=cv2.INTER_LINEAR)
    if s[5] in('night','dusk'):
        r=np.random.default_rng(3);g1=r.random((26,15)).astype(np.float32)*6.283
        ph=cv2.warpAffine(cv2.resize(g1*1.3,(w,h),interpolation=cv2.INTER_CUBIC),M,(W,H),flags=cv2.INTER_LINEAR)
        o=o*(1+m*(.24*np.sin(ph+t*5.5)))[...,None]
    return o
def vid(s,i):
    n={'tunnel':214,'flowers':180,'busker':240,'carousel':180,'car':180}[s[1]]
    im=cv2.imread(f'fr/{s[1]}/{min(max(i+15,1),n):04d}.jpg').astype(np.float32)/255
    return im
def snow(o,t,amt):
    r=np.random.default_rng(11);L=np.zeros((H,W),np.float32)
    for _ in range(150):
        z=r.random()**2;x0,y0,ph=r.random()*W,r.random()*(H+80),r.random()*6
        y=(y0+t*(150+430*z))%(H+80)-40;x=(x0+t*(-60-110*z)+18*np.sin(t*1.5+ph))%W
        rad=1.6+5*z
        cv2.circle(L,(int(x*8),int(y*8)),int(rad*8),float(.85-.5*z),-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.7)[...,None]*amt
    return o*(1-L)+L*.97
def grade(o,look,ex):
    o=np.clip(o*ex*1.05,0,1.3);o=np.where(o<1,np.clip(o,0,1)**(.86 if look in('day','snow') else .88),o).astype(np.float32)
    l=o@np.array([.114,.587,.299],np.float32);l=l[...,None]
    sat={'day':1.14,'snow':1.12,'dusk':1.12,'night':1.18}[look]
    # tame neon yellow/green, keep reds
    o=l+(o-l)*sat
    yel=np.clip(np.minimum(o[...,1],o[...,2])-o[...,0]-.25,0,1)[...,None]
    o=o*(1-.3*yel*np.array([0,.42,.05],np.float32))+yel*np.array([.18,0,0],np.float32)
    c=np.clip(o,0,1);c=c*c*(3-2*c);o=o*.62+c*.38                     # contrast
    sh=(1-np.clip(l*2.2,0,1))**1.5;hi=np.clip((l-.45)*1.8,0,1)
    d=1. if look in('dusk','night') else .55
    o=o+sh*np.array([.028,.010,-.012],np.float32)*d+hi*np.array([-.045,.004,.03],np.float32)*d
    q=cv2.resize(np.clip(o-.68,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA)
    gl=cv2.GaussianBlur(q,(0,0),7)+.7*cv2.GaussianBlur(q,(0,0),24)
    g=cv2.resize(gl,(W,H))*np.array([.75,.9,1.15],np.float32)
    o=1-(1-np.clip(o,0,1))*(1-np.clip(g*(.55 if d==1 else .18),0,1))
    return o*VIG
def content(j,f):
    s=S[j];i=f-ST[j];n=s[2]*BF;t=f/30
    if s[0]=='v':o=vid(s,i);look,ex=s[3],s[4]
    else:o=still(s,i/n,t);look,ex=s[5],s[6]
    if look=='snow':o=snow(o,t,.75)
    return grade(o,look,ex)
def shift(o,dx,k):
    o=np.roll(o,int(dx),1);k=int(k)|1
    return cv2.blur(o,(k,1)) if k>2 else o
def zoomblur(o,a):
    r=np.zeros_like(o)
    for i in range(8):
        z=1+a*i/7;r+=cv2.warpAffine(o,np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H))
    return r/8
def ar(txt,font,size,track=0):
    F=ImageFont.truetype(font,size,layout_engine=ImageFont.Layout.RAQM)
    if 'Messiri' in font:F.set_variation_by_axes([700])
    im=Image.new('L',(W,int(size*2.4)));ImageDraw.Draw(im).text((W//2,int(size*1.2)),txt,font=F,fill=255,anchor='mm',direction='rtl',language='ar')
    return np.asarray(im).astype(np.float32)/255
def en(txt,size,tr):
    F=ImageFont.truetype('fonts/ElMessiri.ttf',size);F.set_variation_by_axes([700]);im=Image.new('L',(W,size*2));d=ImageDraw.Draw(im)
    w=sum(F.getlength(c)+tr for c in txt)-tr;x=W/2-w/2
    for c in txt:d.text((x,size),c,font=F,fill=255,anchor='lm');x+=F.getlength(c)+tr
    return np.asarray(im).astype(np.float32)/255
T1=ar('يوم في موسكو','fonts/ArefRuqaa-Bold.ttf',168);T2=en('MOSCOW',54,30)
LB={k:ar(v,'fonts/ElMessiri.ttf',76) for k,v in {11:'الكرملين',12:'مسرح البولشوي',24:'الساحة الحمراء'}.items()}
E1=ar('موسكو','fonts/ArefRuqaa-Bold.ttf',150);E2=ar('رأس السنة 2027','fonts/ElMessiri.ttf',68)
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
def put(o,m,yc,a,col=(.90,.965,1.),rise=0,blur=0):
    if a<=.003:return o
    L=np.zeros((H,W),np.float32);y=int(yc-m.shape[0]/2+rise);L[y:y+m.shape[0]]=m
    if blur>.3:L=cv2.GaussianBlur(L,(0,0),blur)
    sd=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),7),(W,H))[...,None]
    o=o*(1-np.clip(sd*1.1,0,.6)*a);L=L[...,None]*a
    return o*(1-L)+L*np.array(col,np.float32)
def fade(f,a,b,i=16,u=14):return sm((f-a)/i)*sm((b-f)/u)
def frame(f):
    j=max(k for k in range(len(S)) if ST[k]<=f);i=f-ST[j];rem=ST[j+1]-f
    o=content(j,f)
    n=j+1
    if j in XF and i<XF[j]:
        a=sm((i+1)/(XF[j]+1));o=content(j-1,f)*(1-a)+o*a
    if n in WHIP and rem<=4:
        k=(5-rem)/4;o=shift(o,-WHIP[n]*380*k**2,300*k)
    if j in WHIP and i<6:
        k=(1-i/6)**2;o=shift(o,WHIP[j]*380*k,300*k)
    if n in ZOOM and rem<=3:o=zoomblur(o,.14*(4-rem)/3)
    if j in ZOOM and i<5:o=zoomblur(o,.2*(1-i/5)**2)
    if j in(3,13,24) and i<8:o=o+(.42*(1-i/8)**2)         # flash on the musical drops
    if f<110:
        a=fade(f,18,106);o=put(o,T1,640,a,rise=22*(1-sm((f-18)/26)),blur=9*(1-sm((f-18)/20)))
        o=put(o,T2,815,fade(f,34,106))
    if j in LB:
        a=fade(f,ST[j]+10,ST[j+1]-(8 if j!=24 else 60),10,8);o=put(o,LB[j],1430,a,rise=14*(1-sm(i/22)))
    if j==25:
        k=sm((i-34)/24);o=o*(1-.35*k*np.clip(1-yy/900,0,1)[...,None])
        o=put(o,E1,430,fade(f,ST[j]+40,TOT+40),rise=18*(1-sm((i-40)/24)),blur=8*(1-sm((i-40)/18)))
        o=put(o,E2,590,fade(f,ST[j]+54,TOT+40))
    g=np.random.default_rng(f).normal(0,1,(H//2,W//2)).astype(np.float32)
    o=o+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*.016
    o=o*sm((f+1)/16)*(sm((TOT-1-f)/24) if f>TOT-26 else 1)
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        q=[int(x) for x in sys.argv[3:]]
        ims=[cv2.resize(frame(f),(270,480),interpolation=cv2.INTER_AREA) for f in q]
        while len(ims)%8:ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[r:r+8]) for r in range(0,len(ims),8)]))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2])
        P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -threads 1 seg_{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):P.stdin.write(frame(f).tobytes())
        P.stdin.close();sys.exit(P.wait())
