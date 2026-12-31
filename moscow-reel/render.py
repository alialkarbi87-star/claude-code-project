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
CALM=os.environ.get('REEL')=='calm'                  # the story in 30 s: 12 shots, steady camera, long dissolves
STORY=CALM or os.environ.get('REEL')=='story'                # 48 s: the last days of 2026, countdown, 2027
PACE=18.75/18 if CALM else int(os.environ.get('PACE') or 14)/18 if STORY else 1  # output frames per beat / 18; 14 gives 37 s, 18 gives 48 s
SOFT=STORY or os.environ.get('REEL')=='smooth'               # calm version: slow moves, dissolves, cleaner grade
FULL=SOFT or os.environ.get('REEL')=='full'                 # the short cut plus the second batch, 44 s
SHORT=FULL or os.environ.get('REEL')=='short'
if SHORT: # 30 s cut: (shot, beats)
    K={s[1]:s for s in S}
    CUT=[('carousel',1),('3d4fdcd1',.5),('9e1f57b0',.5),('b081872c',.5),('car',.5),('ec2792d1',.5),('664d1882',.5),
        ('tunnel',4),
        ('flowers',1),('car',2),('9e1f57b0',3),('0d43927f',1),('2d2d935a',1),('7281bcb3',1),('a2a455cc',1),('404b1279',1),('36b39b03',1),
        ('5129f9e1',2),('b081872c',2),('664d1882',1),('7f610238',2),('88b882a4',1),('0b631cc2',1),('busker',2),('1b3300f7',1),
        ('f2029433',1),('38bcd555',.5),('ec2792d1',.5),('3d4fdcd1',1),('2ae6b1d8',1),('ec9377c2',2),('carousel',6),('fd45a8e0',6)]
    K['2ae6b1d8']=('s','2ae6b1d8',2,(562,1150,1080),(545,1420,860),'night',1.05)
    if FULL:
        for z in [('v','tsum',2,'day',1.),('v','plaza',2,'day',1.),('v','forest',1,'snow',1.12),('v','aerial',3,'show',1.12),('v','beam',1,'show',1.),
            ('v','elephants',2,'show',1.12),('v','ring',2,'show',1.1),
            ('s','6f0ae906',1,(562,1000,1110),(540,1080,860),'snow',.97),('s','c0fe0da0',1,(640,800,980),(610,860,760),'day',.97),
            ('s','2a5a28fd',.5,(480,760,900),(420,620,760),'day',1.05),('s','fcc8d4a2',1,(520,1160,1050),(480,1060,800),'day',1.),
            ('s','d08f3ed2',2,(562,1050,1110),(450,960,800),'day',1.),('s','68500156',2,(1000,725,815),(1990,725,815),'day',1.05),
            ('s','d997b6c8',1,(562,1200,1110),(540,1260,900),'day',1.1),('s','faf5f314',1,(562,900,1125),(540,960,1030),'day',1.),
            ('s','aa2ebbc7',.5,(562,760,1125),(562,780,1085),'day',1.05),('s','73d86a59',1,(480,1050,1060),(440,1000,800),'dusk',1.12)]:K[z[1]]=z
        CUT=[('carousel',1),('3d4fdcd1',.5),('9e1f57b0',.5),('b081872c',.5),('car',.5),('aerial',.5),('664d1882',.5),('tunnel',4),
            ('flowers',1),('car',2),('9e1f57b0',3),('0d43927f',1),('2d2d935a',1),('6f0ae906',1),('c0fe0da0',1),('7281bcb3',1),('forest',1),
            ('tsum',2),('68500156',2),('fcc8d4a2',1),('2a5a28fd',.5),('aa2ebbc7',.5),('faf5f314',1),('a2a455cc',1),
            ('plaza',2),('d08f3ed2',2),('73d86a59',1),('404b1279',1),('36b39b03',1),('d997b6c8',1),
            ('b081872c',2),('5129f9e1',2),('664d1882',1),('7f610238',2),('88b882a4',1),('0b631cc2',1),('busker',2),('1b3300f7',1),
            ('aerial',3),('beam',1),('elephants',2),('ring',2),
            ('f2029433',1),('38bcd555',.5),('ec2792d1',.5),('3d4fdcd1',1),('2ae6b1d8',1),('ec9377c2',2),('carousel',6),('fd45a8e0',6)]
    if SOFT:
        CUT=[('tunnel',8),('flowers',4),('car',4),('9e1f57b0',6),('0d43927f',3),('2d2d935a',3),('6f0ae906',4),
            ('c0fe0da0',4),('7281bcb3',3),('forest',4),('a2a455cc',3),('tsum',6),('68500156',6),('fcc8d4a2',3),('2a5a28fd',3),
            ('aa2ebbc7',3),('faf5f314',3),('plaza',5),('d08f3ed2',5),('73d86a59',4),('404b1279',4),('36b39b03',4),('d997b6c8',4),
            ('b081872c',4),('5129f9e1',4),('7f610238',4),('0b631cc2',4),('busker',5),('1b3300f7',4),('f2029433',3),('3d4fdcd1',4),
            ('aerial',5),('beam',3),('elephants',4),('ring',4),('ec9377c2',4),('carousel',6),('fd45a8e0',6)]
    if STORY:
        for z in [('v','trees',3,'snow',1.),('s','40a540b2',3,(562,1000,1110),(520,960,880),'day',1.),('s','5a7f57fd',8,(562,1000,1115),(535,985,930),'dusk',1.),
            ('s','6f0ae906',4,(562,990,1115),(545,960,960),'snow',1.)]:K[z[1]]=z
        CUT=[('tunnel',6),('car',3),('6f0ae906',4),('0d43927f',3),
            ('trees',3),('fcc8d4a2',3),('68500156',4),('c0fe0da0',3),('40a540b2',3),
            ('36b39b03',3),('404b1279',3),('d997b6c8',2),('b081872c',3),('5129f9e1',3),('3d4fdcd1',2),
            ('aerial',4),('elephants',3),('ring',3),('ec9377c2',2),('f2029433',2),('1b3300f7',2),
            ('carousel',8),('5a7f57fd',8)]
    if CALM:
        CUT=[('tunnel',5),('6f0ae906',4),('0d43927f',3),('fcc8d4a2',3),('716951d6',3),('404b1279',3),('b081872c',4),('5129f9e1',3),
            ('aerial',4),('ec9377c2',4),('carousel',6),('5a7f57fd',6)]
        K['716951d6']=('s','716951d6',3,(1640,725,815),0,'day',1.05)
        for k,c in {'6f0ae906':(562,985,1100),'0d43927f':(530,950,1040),'fcc8d4a2':(500,1080,960),'404b1279':(600,960,1000),'b081872c':(562,1110,1000),
            '5129f9e1':(620,1000,980),'ec9377c2':(500,1060,900),'5a7f57fd':(562,990,1110),'716951d6':(2060,725,815)}.items():
            K[k]=K[k][:3]+(c,(c[0],c[1],c[2]*(1-.011*dict(CUT)[k])))+K[k][5:]      # same slow, centred push on every photo
    S=[(K[k][0],k,n)+K[k][3:] for k,n in CUT]
    S=[s[:3]+((1300,562,632),(720,562,632))+s[5:] if s[1]=='7f610238' else s for s in S]
ST=[];b=0
for s in S:ST.append(round(b*BF));b+=s[2]
TOT=round(b*BF);ST.append(TOT);assert TOT==(864 if CALM else 1440 if STORY else 2880 if SOFT else 1332 if FULL else 900 if SHORT else 1440),TOT
XF={1:14,2:14,25:16}                      # crossfades into shot
WHIP={6:1,8:-1,13:1,15:-1,17:1,18:-1}     # whip pans
ZOOM={3,9,14,19,20,21,22,23,24}           # zoom punches
FLASH=(3,13,24);LAB=(11,12,24);END=25;TI=(18,34,106);TE=(40,54,34);LU=8
if SHORT:
    XF={};WHIP={9:1,12:-1,15:1,20:1,22:-1,24:1};ZOOM={1,3,5,7,10,13,17,19,25,26,27,28,30,31}
    FLASH=(7,8,17,25,31);LAB=(17,18,31);END=32;TI=(76,88,140);TE=(8,24,10);LU=2
if FULL:
    WHIP={9:1,12:-1,14:1,17:1,20:-1,24:1,28:-1,34:1,37:-1,47:1};ZOOM={1,3,5,7,10,16,18,22,25,27,30,32,38,39,40,41,43,44,45,46,48}
    FLASH=(7,8,17,30,38,48);LAB=(17,30,31,38,48);END=49
XD=20 if CALM else 14 if STORY else 22                                        # dissolve length, frames
if SOFT:
    WHIP={};ZOOM=();FLASH=();TI=(22,44,128);TE=(26,46,10);END=len(S)-1
    XF={j:XD for j in range(1,len(S))};LAB=[] if STORY else [[s[1] for s in S].index(k) for k in('tsum','b081872c','5129f9e1','aerial','carousel')]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-.24*np.clip((((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.68))**2),0,1.6)**1.4)[...,None].astype(np.float32)
@functools.lru_cache(3)
def src(k):
    im=cv2.imread(U+k+'-image.jpg')
    if SOFT and LOOK[k] in('night','dusk') and k not in FACE:              # clean the phone noise once and keep the result
        c=f'fr/_{k}.png'
        if not os.path.exists(c):cv2.imwrite(c,cv2.fastNlMeansDenoisingColored(im,None,3,6,5,13))
        im=cv2.imread(c)
    im=im.astype(np.float32)/255
    g=im.max(2);op=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((13,13)))
    tw=np.clip((g-op-.18)*3,0,1)*np.clip((g-.55)*3,0,1)
    tw=cv2.GaussianBlur(cv2.dilate(tw,np.ones((3,3))),(0,0),1.5)
    im=np.clip(im+(.12 if SOFT and k in FACE else .35)*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,1)
    return im,tw
FACE=('fd45a8e0','9e1f57b0','d08f3ed2')         # portraits: gentle treatment, natural skin
LOOK={s[1]:s[5] for s in S if s[0]=='s'}
@functools.lru_cache(None)
def tone(k,look): # per-shot correction: black/white points, neutral whites, brightness
    c=f'{U}{k}-image.jpg';im=cv2.imread(c if os.path.exists(c) else f'fr/{k}/0060.jpg')
    im=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255;l=im@np.array([.114,.587,.299],np.float32)
    lo,hi=np.percentile(l,(.7,99.3));lo=min(lo,.10)*(.3 if k in FACE else .8);hi=max(hi,.72);hi=1-(1-hi)*.75;wb=np.ones(3,np.float32)
    if look in('day','snow'):
        sat=im.max(2)-im.min(2);m=(l>np.percentile(l,60))&(sat<.14)
        if m.mean()>.04:w=im[m].mean(0);wb=(1+.75*(w.mean()/w-1)).astype(np.float32)
    md=float(np.clip((l-lo)/(hi-lo),.001,1).mean());tg={'day':.52,'snow':.55,'dusk':.42,'night':.37,'show':.33}[look]
    g=float(np.clip(np.log(tg)/np.log(md),.74,1.12))
    return lo,hi,wb,g
def grade2(o,look,k):
    lo,hi,wb,g=tone(k,look)
    o=np.clip((o*wb-lo)/(hi-lo),0,1.2).astype(np.float32);l=(o@np.array([.114,.587,.299],np.float32))[...,None]
    o=o*(np.clip(l,.004,1)**(g-1))                              # brightness on luminance, so colours stay true
    l=(o@np.array([.114,.587,.299],np.float32))[...,None]
    q=cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA)
    base=cv2.resize(cv2.bilateralFilter(q,0,.18,9),(W,H))[...,None]
    d=np.clip(l-base,-.25,.25);o=o+d*(.10 if k in FACE else .15 if look=='show' else .38)*np.clip(1.4-abs(2*l-1),0,1)      # clarity
    l=(o@np.array([.114,.587,.299],np.float32))[...,None];sat=o.max(2,keepdims=True)-o.min(2,keepdims=True)
    v={'day':.40,'snow':.34,'dusk':.32,'night':.24,'show':.05}[look];o=l+(o-l)*(1+v*(.45 if k in FACE else 1)*(1.45 if STORY else 1)*(1-np.clip(sat*1.3,0,1)))        # vibrance
    c=np.clip(o,0,1);m=(.18 if k in FACE else .40) if STORY else .12 if k in FACE else .28;o=c*(1-m)+c*c*(3-2*c)*m
    if look in('dusk','night'):                                 # sodium-lamp haze out of skies and shadows, lights stay gold
        l=(o@np.array([.114,.587,.299],np.float32))[...,None];y=np.clip((np.minimum(o[...,1],o[...,2])-o[...,0])*7,0,1)[...,None]
        o=o+(l*np.array([1.05,.99,.99],np.float32)-o)*y*np.clip(1-(o[...,2:]-o[...,1:2])*7,0,1)*(0 if k in FACE else .72)*np.clip((.52-l)/.2,0,1)
        if STORY: # lemon LED light to warm gold
            y=np.clip((np.minimum(o[...,1],o[...,2])-o[...,0]-.12)*2.2,0,1)[...,None];o=o*(1-y*np.array([-.1,.17,0],np.float32))
        hi_=np.clip((l-.45)*1.8,0,1);o=o+hi_*np.array([-.025,.0,.018],np.float32)
    q=cv2.GaussianBlur(cv2.resize(np.clip(o-.72,0,1),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),10)
    o=1-(1-np.clip(o,0,1))*(1-np.clip(cv2.resize(q,(W,H))*(.10 if look in('day','snow') else .45),0,1))
    if STORY and k not in('elephants','ring'):                  # final output sharpening
        u=o.astype(np.float32);o=u+np.clip(u-cv2.GaussianBlur(u,(0,0),1.1),-.08,.08)*(.35 if k in FACE else .65)
    return o*(.55+.45*VIG)
def cam(s,p,h,w):
    a,b=np.array(s[3],float),np.array(s[4],float)
    q=1-(1-min(max(p,0),1))**4;e=.92*p if SOFT else .42*p+.58*q if SHORT else .7*p+.3*q
    c=a+(b-a)*e
    # widths interpolate geometrically so the push feels constant
    ww=a[2]*(b[2]/a[2])**e;ww=min(ww,w,h*W/H);k=w/1125 if w<h else 1
    ww=min(ww*k,w,h*W/H);cx,cy=c[0]*k,c[1]*k
    hh=ww*H/W;x=min(max(cx-ww/2,0),w-ww);y=min(max(cy-hh/2,0),h-hh);sc=W/ww
    return np.array([[sc,0,-x*sc],[0,sc,-y*sc]],np.float64)
def still(s,p,t):
    im,tw=src(s[1]);h,w=im.shape[:2];M=cam(s,p,h,w)
    if CALM: # drawn at twice the size, then averaged down: no crawling or shimmer on fine detail
        return cv2.resize(cv2.warpAffine(im,M*2+np.array([[0,0,.5],[0,0,.5]]),(2*W,2*H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),(W,H),interpolation=cv2.INTER_AREA)
    o=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    m=cv2.warpAffine(tw,M,(W,H),flags=cv2.INTER_LINEAR)
    if s[5] in('night','dusk'):
        r=np.random.default_rng(3);g1=r.random((26,15)).astype(np.float32)*6.283
        ph=cv2.warpAffine(cv2.resize(g1*1.3,(w,h),interpolation=cv2.INTER_CUBIC),M,(W,H),flags=cv2.INTER_LINEAR)
        o=o*(1+m*(.24*np.sin(ph+t*5.5)))[...,None]
    return o
def vid(s,i):
    n={'tunnel':214,'flowers':180,'busker':240,'carousel':180,'car':180,'tsum':105,'plaza':105,'forest':66,'aerial':135,'beam':66,'elephants':105,'ring':105}.get(s[1])
    if SOFT:
        n=len(os.listdir(f'fr/{s[1]}'))
        if CALM:i=round(i*PACE+1e-3)
        elif PACE<1:i=round(i*PACE)*(2 if s[1] in('car','aerial','elephants','ring') else 1)   # slow motion back to real time
    elif SHORT: # speed ramp: rush in, settle, and rush out of the longer shots
        L=s[2]*BF;i=int(i+(26 if L>30 else 10)*(1-np.exp(-i/5))+(16*max(0,(i-L+9)/9)**2 if L>30 else 0))
        if s[1]=='carousel' and L<30:i+=60
    im=cv2.imread(f'fr/{s[1]}/{min(max(i+(1 if SOFT else 15),1),n):04d}.jpg').astype(np.float32)/255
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
    sat={'day':1.14,'snow':1.12,'dusk':1.12,'night':1.18,'show':1.05}[look]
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
    if SOFT:
        o=grade2(o,look,s[1]);return snow(o,t*.6,.55) if look=='snow' and not CALM else o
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
NAMES=('الكرملين','مسرح البولشوي','الساحة الحمراء'),('Kremlin','Bolshoi Theatre','Red Square')
if FULL:NAMES=('تسوم','مسرح البولشوي','الكرملين','سيرك موسكو','الساحة الحمراء'),('TSUM','Bolshoi Theatre','Kremlin','Moscow Circus','Red Square')
LB={k:ar(v,'fonts/ElMessiri.ttf',76) for k,v in zip(LAB,NAMES[0])}
E1=ar('موسكو','fonts/ArefRuqaa-Bold.ttf',150);E2=ar('رأس السنة 2027','fonts/ElMessiri.ttf',68)
BIG=ar('موسكو','fonts/ArefRuqaa-Bold.ttf',400);SHITA=ar('شتاء','fonts/ArefRuqaa-Bold.ttf',470)
sm=lambda x:float(np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)))
def put(o,m,yc,a,col=(.90,.965,1.),rise=0,blur=0,sh=1.):
    if a<=.003:return o
    L=np.zeros((H,W),np.float32);y=int(yc-m.shape[0]/2+rise);L[y:y+m.shape[0]]=m
    if blur>.3:L=cv2.GaussianBlur(L,(0,0),blur)
    sd=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),7),(W,H))[...,None]
    o=o*(1-np.clip(sd*1.1,0,.6)*a*sh);L=L[...,None]*a
    return o*(1-L)+L*np.array(col,np.float32)
EN=SHORT and os.environ.get('REEL_LANG')=='en'
def caps(txt,width,h=None,bottom=None): # Anton line fitted to a width; returns mask and cap height
    F=ImageFont.truetype('fonts/Anton-Regular.ttf',200);F=ImageFont.truetype('fonts/Anton-Regular.ttf',int(200*width/F.getlength(txt)))
    x0,y0,x1,y1=F.getbbox(txt);c=y1-y0;h=h or int(c*1.6)
    y=(h-c)/2 if bottom is None else h/2+bottom*c-125-c     # bottom: share of the letters below the head top
    im=Image.new('L',(W,h));ImageDraw.Draw(im).text((W/2-(x0+x1)/2,y-y0),txt,font=F,fill=255)
    return np.asarray(im).astype(np.float32)/255,c
def tag(txt): # location pill with a pin
    F=ImageFont.truetype('fonts/ElMessiri.ttf',60,layout_engine=ImageFont.Layout.RAQM);F.set_variation_by_axes([700])
    D=dict(direction='ltr') if EN else dict(direction='rtl',language='ar')
    k=2;tw=F.getlength(txt,**D);w,h=int(tw+150),112
    A=Image.new('L',(w*k,h*k));ImageDraw.Draw(A).rounded_rectangle((0,0,w*k-1,h*k-1),h*k//2,fill=255);A=A.resize((w,h),3)
    B=Image.new('L',(w*k,h*k));d=ImageDraw.Draw(B);cx,cy=(62 if EN else w-62)*k,48*k
    d.ellipse((cx-19*k,cy-19*k,cx+19*k,cy+19*k),fill=255);d.polygon([(cx-17*k,cy+9*k),(cx+17*k,cy+9*k),(cx,cy+38*k)],fill=255);d.ellipse((cx-7*k,cy-7*k,cx+7*k,cy+7*k),fill=0);B=B.resize((w,h),3)
    ImageDraw.Draw(B).text(((w+92)/2-6 if EN else (w-92)/2+6,h/2),txt,font=F,fill=255,anchor='mm',**D)
    return np.asarray(A)/255.,np.asarray(B)/255.
def pill(o,ab,yc,t,al=1): # t: frames since the shot began; pops in with a slight overshoot
    if t<0:return o
    if SOFT:
        A,B=ab;a,b=[cv2.warpAffine(q.astype(np.float32),np.array([[1,0,W/2-A.shape[1]/2],[0,1,yc-A.shape[0]/2]]),(W,H))[...,None]*al for q in(A,B)]
        o=o*(1-a)+(cv2.blur(o,(41,41))*.45)*a;return o*(1-b)+b*np.array([.95,.98,1.],np.float32)
    x=min(t/9,1);z=max(.05,1+2.2*(x-1)**3+1.2*(x-1)**2);A,B=ab
    M=np.array([[z,0,W/2-z*A.shape[1]/2],[0,z,yc-z*A.shape[0]/2]])
    a,b=[cv2.warpAffine(q.astype(np.float32),M,(W,H))[...,None]*min(1,t/4) for q in(A,B)]
    o=o*(1-a)+(cv2.blur(o,(41,41))*.45)*a
    return o*(1-b)+b*np.array([.95,.98,1.],np.float32)
@functools.lru_cache(2)
def cut(k):return cv2.imread(f'masks/{k}.png',0).astype(np.float32)/255
def behind(o,s,p,m,top,a,z,sub=None,sa=0,col=(.92,.97,1.),sh=.5): # big word locked to the head, person in front
    C=cut(s[1]);h,w=C.shape;M=cam(s,p,h,w);yh=M[1,1]*top*(w/1125 if EN else 1)+M[1,2]
    L=cv2.warpAffine(m,np.array([[z,0,W/2*(1-z)],[0,z,yh-z*m.shape[0]/2+125]]),(W,H))
    q=cv2.warpAffine(C,M,(W,H),flags=cv2.INTER_LINEAR)
    L=(L*(1-q)*a)[...,None];sd=(cv2.blur(L[...,0],(61,61))*(1-q))[...,None]
    o=o*(1-sh*sd);o=o*(1-L)+L*np.array(col,np.float32)
    return put(o,sub,yh-(SUBY if EN else 200),sa,*(() if sh==.5 else (col,0,0,sh))) if sub is not None else o
def fade(f,a,b,i=16,u=14):return sm((f-a)/i)*sm((b-f)/u)
TG=dict(zip(LAB,map(tag,NAMES[EN]))) if SHORT else {}
if EN:
    T1,_=caps('A DAY IN MOSCOW',860);T2=en('NEW YEAR 2027',50,14)
    BIG,_c=caps('MOSCOW',900,1100,.22);SHITA,_=caps('WINTER',860,1100,.22);E2=en('NEW YEAR 2027',58,14);SUBY=int(.78*_c+75)
if STORY:
    BIG=caps('NEW MEMORIES',900)[0];E2=caps("HERE'S TO",430)[0];E3=caps('2027',330)[0];SHITA=caps('MEMORIES',920)[0];BYE,HI=caps('GOODBYE',560)[0],caps('WELCOME',560)[0]
    AF=lambda q:ImageFont.truetype('fonts/Anton-Regular.ttf',q)
    TOP,MID=caps('ONE LAST LOOK AT',620)[0],caps('2026',620)[0]
    AT=lambda k:ST[[s[1] for s in S].index(k)] if k in[s[1] for s in S] else 0
    CP=(('Some days stay with you',800,'fcc8d4a2','716951d6'),('Some nights never fade',780,'b081872c','5129f9e1'),('Thank you for every moment',860,'aerial','ec9377c2')) if CALM else None
    CAP=[(caps(t.upper(),w)[0],AT(a)+8,AT(b)+2) for t,w,a,b in CP or (('Some days stay with you',800,'trees','68500156'),('Some nights never fade',780,'b081872c','3d4fdcd1'),('Thank you for every moment',860,'aerial','ring'))]
    CNT=[(caps(t,w)[0],AT('ec9377c2')+6+22*q) for q,(t,w) in enumerate((('3',300),('2',300),('1',200)))] if CALM else [(caps(t,w)[0],AT(k)) for t,w,k in(('3',300,'ec9377c2'),('2',300,'f2029433'),('1',200,'1b3300f7'))]
def roll(q): # 2026 -> 2027, the last digit rolls over
    F=AF(430);w=F.getlength('2027');x=W/2-w/2;l=x+F.getlength('202');x0,y0,x1,y1=F.getbbox('0');c=y1-y0;h=int(c*1.25);m=(h-c)/2
    A=Image.new('L',(W,h));d=ImageDraw.Draw(A);d.text((x,m-y0),'202',font=F,fill=255)
    for t,o in(('6',-q),('7',1-q)):d.text((l,m-y0+o*h),t,font=F,fill=255)
    a=np.asarray(A).astype(np.float32)/255;e=np.clip(np.minimum(np.arange(h),h-1-np.arange(h))/(m*.9),0,1)
    return a*e[:,None].astype(np.float32)
def sparks(o,t,amt): # slow golden bokeh
    r=np.random.default_rng(5);L=np.zeros((H,W),np.float32)
    for _ in range(90):
        z=r.random();x0,y0,ph=r.random()*W,r.random()*H,r.random()*6
        cv2.circle(L,(int((x0+25*np.sin(t*.8+ph))*8),int(((y0+t*(35+90*z))%H)*8)),int((2+7*z*z)*8),float((.35+.4*(1-z))*(.6+.4*np.sin(t*3+ph))),-1,cv2.LINE_AA,3)
    return 1-(1-np.clip(o,0,1))*(1-cv2.GaussianBlur(L,(0,0),1.6)[...,None]*amt*np.array([.35,.75,1.],np.float32))
def story(o,j,i,f):
    o=put(o,TOP,560,fade(f,8,80 if CALM else 94),rise=14*(1-sm((f-14)/26)))
    o=put(o,MID,825,fade(f,18 if CALM else 24,80 if CALM else 94),rise=20*(1-sm((f-24)/28)),blur=8*(1-sm((f-24)/20)))
    for m,a,b in CAP:o=put(o,m,1370,fade(f,a,b,14,12),rise=12*(1-sm((f-a)/22)))
    for m,a in CNT:
        t=f-a
        if 0<=t<(22 if CALM else 40):
            z=1.12-.12*sm(t/14);h=m.shape[0]*2;b=np.pad(m,((m.shape[0]//2,)*2,(0,0)));h=b.shape[0]
            o=put(o,cv2.warpAffine(b,np.array([[z,0,W/2*(1-z)],[0,z,h/2*(1-z)]]),(W,h)),900,sm((t+1)/7)*sm(((22 if CALM else 36)-t)/(6 if CALM else 9)))
    if S[j][1]=='6f0ae906':                                     # red word in the sky, branches in front
        a=fade(i,XD,S[j][2]*BF-2,20,16);z=1.04-.04*sm((i-XD)/40)+.0004*i;h=SHITA.shape[0];y=int(470-h/2)
        L=np.zeros((H,W),np.float32);L[y:y+h]=SHITA;L=cv2.warpAffine(L,np.array([[z,0,W/2*(1-z)],[0,z,470*(1-z)]]),(W,H))
        l=o@np.array([.114,.587,.299],np.float32);sky=np.clip((l-.50)/.22,0,1);L=(L*sky*a)[...,None]
        o=o*(1-L)+L*np.array([.10,.05,.62],np.float32)
    if j==END:
        if CALM:i=i*1.45
        o=sparks(o,f/30,.8);t=i-28;z=1.05-.05*sm(t/40)+.0003*i;h=BIG.shape[0]
        o=put(o,cv2.warpAffine(BIG,np.array([[z,0,W/2*(1-z)],[0,z,h/2*(1-z)]]),(W,h)),555,sm(t/18),rise=16*(1-sm(t/30)))
        o=put(o,E2,370,sm((i-16)/16),rise=10*(1-sm((i-16)/24)));o=put(o,E3,745,sm((i-48)/18),rise=10*(1-sm((i-48)/24)))
    if S[j][1]=='carousel':
        if CALM:i=i*8/6                                         # same choreography in a shorter shot
        q=sm((i-36)/24);o=sparks(o,f/30,sm((i-48)/24))
        o=put(o,BYE,285,fade(i,-2,46,10,12));o=put(o,HI,285,fade(i,50,136,14,14),rise=12*(1-sm((i-50)/22)));o=put(o,roll(q),575,fade(i,-6,136,10,14))
        o=o+.10*np.exp(-((i-54)/9.)**2)
    return o
def frame(f):
    j=max(k for k in range(len(S)) if ST[k]<=f);i=f-ST[j];rem=ST[j+1]-f
    o=content(j,f)
    n=j+1
    if j in XF and i<XF[j]:
        a=sm((i+1)/(XF[j]+1));p=content(j-1,f);o=np.sqrt(np.clip(p,0,1)**2*(1-a)+np.clip(o,0,1)**2*a) if SOFT else p*(1-a)+o*a
    if n in WHIP and rem<=4:
        k=(5-rem)/4;o=shift(o,-WHIP[n]*380*k**2,300*k)
    if j in WHIP and i<6:
        k=(1-i/6)**2;o=shift(o,WHIP[j]*380*k,300*k)
    if SHORT and not SOFT:
        k=0;bt=f/BF;ph=f%BF
        if 20<=bt<(68 if FULL else 44):k=.03*np.exp(-ph/4)                 # pulse on every beat
        if j in FLASH:k+=.10*np.exp(-i/5)
        if k>.003 or j in FLASH:
            am=26*np.exp(-i/5) if j in FLASH else 0;z=1+k+am/300
            dx,dy=am*np.sin(i*2.3),am*np.cos(i*2.9)
            o=cv2.warpAffine(o,np.array([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
            c=int(am/2)
            if c:o=np.stack([np.roll(o[...,0],c,1),o[...,1],np.roll(o[...,2],-c,1)],2)
    if n in ZOOM and rem<=3:o=zoomblur(o,.14*(4-rem)/3)
    if j in ZOOM and i<5:o=zoomblur(o,.2*(1-i/5)**2)
    if j in FLASH and i<8:o=o+((.28 if SHORT else .42)*(1-i/8)**2)         # flash on the musical drops
    if STORY:o=story(o,j,i,f)
    if STORY:pass
    elif (f<TI[2]+4 and not SHORT) or (SHORT and TI[0]-4<f<TI[2]+4):
        a=fade(f,TI[0],TI[2]);o=put(o,T1,640,a,rise=22*(1-sm((f-TI[0])/26)),blur=9*(1-sm((f-TI[0])/20)))
        o=put(o,T2,815,fade(f,TI[1],TI[2]))
    if SHORT and j in LB:o=pill(o,TG[j],1400,i-2,fade(i,XD-4,min(rem+i,100)-2))
    if SOFT and S[j][1]=='9e1f57b0':o=behind(o,S[j],i/(S[j][2]*BF),SHITA,1068,fade(i,XD,rem+i-2,20,18),1.05-.05*sm((i-XD)/40)+.0004*i)
    elif SHORT and not SOFT and j==10:o=behind(o,S[j],i/(S[j][2]*BF),SHITA,1068,sm(i/7),1.18-.18*sm(i/12)+.0012*i)
    if SHORT and j==END and not STORY:
        o=behind(o,S[j],i/(S[j][2]*BF),BIG,1028,sm((i-TE[0])/8),1.05-.05*sm((i-TE[0])/40)+.0004*i if SOFT else 1.2-.2*sm((i-TE[0])/14)+.0008*i,E2,sm((i-TE[1])/12))
    if j in LB and not SHORT:
        a=fade(f,ST[j]+(3 if SHORT else 10),ST[j+1]-(LU if j!=LAB[2] else 60),6 if SHORT else 10,LU+2 if SHORT else 8);o=put(o,LB[j],1430,a,rise=14*(1-sm(i/22)))
    if j==END and not SHORT:
        k=sm((i-TE[2])/24);o=o*(1-.35*k*np.clip(1-yy/900,0,1)[...,None])
        o=put(o,E1,430,fade(f,ST[j]+TE[0],TOT+40),rise=18*(1-sm((i-TE[0])/24)),blur=8*(1-sm((i-TE[0])/18)))
        o=put(o,E2,590,fade(f,ST[j]+TE[1],TOT+40))
    g=np.random.default_rng(int(f*2)).normal(0,1,(H//2,W//2)).astype(np.float32)
    o=o+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*(.005 if SOFT else .016)
    o=o*(1 if SHORT and not SOFT else sm((f+1)/16))*(sm((TOT-1-f)/24) if f>TOT-26 else 1)
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='p':
        q=[int(x) for x in sys.argv[3:]]
        ims=[cv2.resize(frame(f if PACE==1 else f/PACE),(270,480),interpolation=cv2.INTER_AREA) for f in q]
        while len(ims)%8:ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(ims[r:r+8]) for r in range(0,len(ims),8)]))
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2])
        P=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv420p -threads 1 seg_{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):P.stdin.write(frame(f if PACE==1 else f/PACE).tobytes())
        P.stdin.close();sys.exit(P.wait())
