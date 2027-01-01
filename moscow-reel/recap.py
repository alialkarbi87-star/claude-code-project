# Year recap with film end credits (layout: ../templates/year-recap.md), 27 s, 1080x1920, 30 fps, cuts on a 120 BPM grid.
# recap.py pics | music | p OUT.jpg FRAME... | FIRST LAST     (run through recap.sh)
import os,sys,cv2,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,TOT=1080,1920,30,810
CREAM=np.array([195,227,230],np.float32);RED=np.array([8,8,158],np.float32);WHITE=np.array([255]*3,np.float32)   # BGR
# word, picture, look, centre height of the band that shows through the letters
WORDS=[('SNOW','ed0c79c5','snow',1000),('PARK','tunnel','snow',800),('GIFTS','30210486','day',1080),('TREES','73d86a59','day',1000),
  ('BOWS','fcc8d4a2','day',920),('SWEET','0d43927f','day',1050),('TRAIN','68500156','day',960),('TOYS','404b1279','dusk',1050),
  ('GOLD','5a7f57fd','night',1180),('LIGHTS','3d4fdcd1','night',560),('CIRCUS','elephants','show',940),('MOSCOW','ec9377c2','night',1010)]
PICS='''feb8dc76:snow ed0c79c5:snow 5a130bba:snow 30210486:day 2bf55496:snow 73d86a59:day a2a455cc:day 6f0ae906:day 40a540b2:day 7281bcb3:day
408c7d22:day 2d2d935a:day c0fe0da0:day c1a0e331:day 0d43927f:day fcc8d4a2:day aa2ebbc7:day faf5f314:day 68500156:day d997b6c8:day 404b1279:dusk
36b39b03:dusk 2ae6b1d8:night 5129f9e1:dusk 3d4fdcd1:night aerial:show 664d1882:night ec2792d1:night 1b3300f7:night bdb3f2ee:night 5a7f57fd:night ec9377c2:night'''.split()
PICS=[p.split(':') for p in PICS];LAST='carousel'
CROP={'68500156':(1010,725,815)}                         # landscape originals: centre and width
CREDITS=[('RECAP',['MOSCOW','IN *Frames*']),('STARRING',['SNOW, LIGHTS','AND ME']),('CAMERA',['MY PHONE AND','COLD *Hands*']),
  ('THE CITY',['RED SQUARE','THE BOLSHOI','THE KREMLIN']),('THE STREETS',['RED RIBBONS,','PINE TREES','AND GOLDEN','*Lights*']),
  ('AT THE CIRCUS',['ONE NIGHT','OF *Wonder*']),('CATERING',['HOT DRINKS','IN THE SNOW']),
  ('SPECIAL THANKS',['TO EVERYONE','WHO SHARED','A *Moment*']),('NEXT CHAPTER',['NEW YEAR,','NEW PLACES,','NEW *Memories*'])]
WHEEL,CARDS,CRED,STOP=0,165,240,720                     # first frames: word wheel, title cards, credits, last picture
BOX=(30,330,660,1100);CX=886;YEAR_Y=880
font=lambda n,s:ImageFont.truetype('fonts/'+n,s)
sm=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
cache=lambda k:f'fr/recap_{k}.png'

def pics():
    import render as R
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(1)
    def one(a):
        k,look=a;R.LOOK[k]=look
        if os.path.isdir(f'fr/{k}'):im=cv2.imread(f'fr/{k}/0060.jpg').astype(np.float32)/255
        else:
            im,_=R.src(k);h,w=im.shape[:2];cx,cy,ww=CROP.get(k,(w/2,h/2,min(w,h*W/H)));hh=ww*H/W;s=W/ww
            im=cv2.warpAffine(cv2.GaussianBlur(im,(0,0),max(.01,.45*(1/s-1))) if s<.95 else im,np.array([[s,0,-(cx-ww/2)*s],[0,s,-(cy-hh/2)*s]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        cv2.imwrite(cache(k),(np.clip(R.grade2(im.astype(np.float32),look,k),0,1)*255).astype(np.uint8))
    todo=dict([(k,l) for _,k,l,_ in WORDS]+[tuple(p) for p in PICS])
    with ThreadPoolExecutor(4) as e:list(e.map(one,todo.items()))
    for i in range(1,91): # the last picture keeps moving
        im=cv2.imread(f'fr/{LAST}/{i:04d}.jpg').astype(np.float32)/255
        cv2.imwrite(f'fr/recap_last_{i:03d}.png',(np.clip(R.grade2(im,'night',LAST),0,1)*255).astype(np.uint8))

def line(txt,f,track=0):
    w=sum(f.getlength(c) for c in txt)+track*(len(txt)-1) if track else f.getlength(txt)
    im=Image.new('L',(int(w)+80,int(f.size*2)+20));d=ImageDraw.Draw(im);x=40
    if track:
        for c in txt:d.text((x,f.size*1.4),c,255,f,anchor='ls');x+=f.getlength(c)+track
    else:d.text((40,f.size*1.4),txt,255,f,anchor='ls')
    return np.asarray(im,np.float32)/255,w
def big(txt,width,height): # Anton fitted into a box, trimmed to the letters
    f=font('Anton-Regular.ttf',600);im=Image.new('L',(4200,1000));ImageDraw.Draw(im).text((60,760),txt,255,f,anchor='ls');im=im.crop(im.getbbox())
    s=min(width/im.width,height/im.height);return np.asarray(im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS),np.float32)/255
def paste(o,m,cx,cy,col):
    h,w=m.shape;x,y=round(cx-w/2),round(cy-h/2);y0,y1,x0,x1=max(0,-y),min(h,o.shape[0]-y),max(0,-x),min(w,o.shape[1]-x)
    if y1<=y0 or x1<=x0:return
    a=m[y0:y1,x0:x1,None];r=o[y+y0:y+y1,x+x0:x+x1];r[:]=r*(1-a)+col*a

# ---- word wheel
PW,PH,PITCH=1000,620,600
STEPS=[0]+[round(15+150/12*i) for i in range(12)]        # frame on which each item is centred
_w=[]
def wheel():
    if not _w:
        for i,(t,k,l,y) in enumerate([('2026',None,None,0)]+WORDS):
            m=np.zeros((PH,PW),np.float32);b=big(t,890,520);h,w=b.shape;m[(PH-h)//2:(PH-h)//2+h,(PW-w)//2:(PW-w)//2+w]=b
            if k:
                im=cv2.imread(cache(k)).astype(np.float32)[y-PH//2:y+PH//2,(W-PW)//2:(W+PW)//2];x=im/255
                q=max(.05,float(x[m>.5].mean()));x=x**(np.log(.50)/np.log(q) if q<.50 else 1);im=x*255
            else:im=np.ones((PH,PW,3),np.float32)*RED
            s=im*m[...,None];_w.append((s,cv2.GaussianBlur(s,(0,0),9)))
    return _w
def pos(f): # settles on every word, then snaps to the next
    for i in range(12,-1,-1):
        if f>=STEPS[i]:
            if i==12:return 12.
            n=STEPS[i+1];return i+sm((f-(n-7))/7)
    return 0.
def draw_wheel(f):
    L=wheel();o=np.zeros((H,W,3),np.float32);mv=abs(pos(f+.5)-pos(f-.5));ns=1 if mv<.004 else 18
    for s in range(ns):
        p=pos(f+(s+.5)/ns*.6-.3)
        for i in range(max(0,int(p)-1),min(13,int(p)+4)):
            d=i-p
            if abs(d)>1.7:continue
            a=d*.62;y=np.sin(a)*PITCH/.58;sy=np.cos(a);br=max(.0,1-abs(d)*.86)**1.3+.13*max(0,1-abs(abs(d)-1)/.7);bl=min(1,abs(d)*1.6)
            M=np.array([[1,0,(W-PW)/2+18],[0,sy,H/2+y-PH/2*sy]])
            src=L[i][0] if bl<.02 else L[i][1] if bl>.98 else L[i][0]*(1-bl)+L[i][1]*bl
            o+=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR)*(br/ns)
    p=pos(f)
    for j in range(-9,10): # dial ticks
        y=H/2+(j-(p*3)%1)*78;a=max(0,1-abs(y-H/2)/720);yy=int(round(y))
        o[yy-1:yy+2,26:52]+=150*a*(1 if (j+int(p*3))%3==0 else .5)
    o[H//2-3:H//2+3,26:70]=RED*1.25
    return o*sm((f+5)/7)
# ---- title cards
def card(f):
    i=min((f-CARDS)//15,3);a,y=(('GOODBYE',None),('GOODBYE','2026'),('WELCOME',None),('WELCOME','2027'))[i]
    o=np.ones((H,W,3),np.float32)*(CREAM if y else 0);m=big('GOODBYE' if 0 else a,800,330);k=m.shape[0]
    if y:paste(o,m,W/2,H/2-k/2-18,0);paste(o,big(y,560,330),W/2,H/2+k/2+28,RED)
    else:paste(o,m,W/2,H/2,WHITE)
    g=sm((f-(CRED-5))/5);return o*(1-g)+255*g
# ---- end credits
_s=[]
def strip():
    if _s:return _s[0]
    B=[];cap=font('Lato-Bold.ttf',30);lab=font('Lato-Bold.ttf',19);scr=font('AlexBrush-Regular.ttf',62)
    y=0;items=[]
    for l,ls in CREDITS:
        items.append((l,lab,5,y,150.));y+=42
        for t in ls:
            y+=8*('*' in t);items.append((t,cap,2,y,250.));y+=42
        y+=46
    n=len(CREDITS);span=V*(STOP-CRED-15);top=150;bottom=330         # red year to first block; laurel and WELCOME before the new year
    k=(span-top-bottom)/y;S=np.zeros((span+700,400,3),np.float32);Y0=250
    paste(S,big('2026',300,150),200,Y0,RED)
    for t,f,tr,yy,g in items:
        yy=Y0+top+yy*k;parts=[q for q in t.replace('*','|*').split('|') if q] if '*' in t else [t]
        seg=[]
        for q in t.split('*') if '*' in t else [t]:
            if q.strip():seg.append((q.strip(),('*'+q+'*') in t))
        ms=[(line(q,scr if s else f,0 if s else tr),s) for q,s in seg];tot=sum(m[1] for m,_ in ms)+12*(len(ms)-1);x=200-tot/2
        for (m,w),s in ms:
            a=m.shape[0];b=(scr if s else f).size*1.4;cy=yy-b+a/2;paste(S,m,x-40+m.shape[1]/2,cy+(4 if s else 0),g);x+=w+12
    yl=Y0+span-262
    for i,t in enumerate(('THANK YOU','2026')):m,_=line(t,font('Lato-Bold.ttf',24),4);paste(S,m,200,yl+i*34,235.)
    for sgn in(-1,1): # laurel branches
        im=Image.new('L',(1600,800));d=ImageDraw.Draw(im)
        for j in range(7):
            t=np.radians(-52+j*19);cx,cy=800+sgn*500*np.cos(t),400-360*np.sin(t)
            for w in(-1,1):
                e=Image.new('L',(120,50));ImageDraw.Draw(e).ellipse((4,8,114,42),fill=255);e=e.rotate((np.degrees(t)+90+w*34)*(1 if sgn>0 else -1)+(0 if sgn>0 else 180),expand=True,resample=3)
                im.paste(255,(int(cx+w*26*np.cos(t)*sgn-e.width/2),int(cy-w*26*np.sin(t)-e.height/2)),e)
        paste(S,np.asarray(im.resize((400,200),Image.LANCZOS),np.float32)/255,200,yl+12,225.)
    m,_=line('WELCOME',font('Lato-Bold.ttf',34),5);paste(S,m,200,Y0+span-118,WHITE)
    paste(S,big('2027',310,160),200,Y0+span,RED);_s.append((S,Y0,span));return _s[0]
V=5                                                         # whole pixels per frame, so the small type stays crisp
def scroll(f):
    t=f-CRED;n=STOP-CRED
    if t<=n-30:return V*t
    u=min(t-(n-30),30);return int(round(V*(n-30)+V*(u-u*u/60)))
_e=[]
def frame_pic(f):
    if f>=STOP:im=cv2.imread(f'fr/recap_last_{min(f-STOP+1,90):03d}.png')
    else:im=pic((f-CRED)//15)
    x,y,w,h=BOX;s=W/w;ch=round(h*s);t=(H-ch)//2
    return cv2.resize(im[t:t+ch],(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)
_p={}
def pic(i):
    if i not in _p:_p.clear();_p[i]=cv2.imread(cache(PICS[i][0]))
    return _p[i]
def credits(f):
    if not _e:
        im=Image.new('L',(BOX[2]*4,BOX[3]*4));ImageDraw.Draw(im).rounded_rectangle((0,0,BOX[2]*4-1,BOX[3]*4-1),64,fill=255);_e.append(np.asarray(im.resize(BOX[2:4],Image.LANCZOS),np.float32)/255)
        a,wa=line('THE',font('Lato-Bold.ttf',46),10);b,wb=line('End',font('AlexBrush-Regular.ttf',92));_e.append((a,wa,b,wb))
        g=np.ones(H,np.float32)
        for y in range(H):g[y]=sm((y-230)/110)*sm((1690-y)/110)
        _e.append(g[:,None,None])
    o=np.zeros((H,W,3),np.float32);x,y,w,h=BOX;o[y:y+h,x:x+w]=frame_pic(f)*_e[0][...,None]
    a,wa,b,wb=_e[1];x0=x+w/2-(wa+wb+18)/2;base=y+h+108
    paste(o,a,x0-40+a.shape[1]/2,base-46*1.4+a.shape[0]/2,WHITE);paste(o,b,x0+wa+18-40+b.shape[1]/2,base+6-92*1.4+b.shape[0]/2,WHITE)
    S,Y0,_=strip();t=YEAR_Y-Y0-scroll(f);y0,y1=max(0,t),min(H,t+len(S));o[y0:y1,CX-200:CX+194]+=(S[y0-t:y1-t]*_e[2][y0:y1])[:,:394]
    g=1-sm((f-CRED+1)/7);return o*(1-g)+255*g
def frame(f):
    o=draw_wheel(f) if f<CARDS else card(f) if f<CRED else credits(f)
    o=o*sm((TOT-1-f)/10)
    return np.clip(o+np.random.default_rng(f).random((H,W,1),np.float32)*.99,0,255).astype(np.uint8)

def music(): # original: D minor to F major, 120 BPM; every picture change is on a beat
    src=open('music.py').read();G={'os':os};os.environ['REEL']='';exec(src[:src.index('CH=[')],G)
    B=.5;LEN=TOT/FPS;SR=G['SR'];N=G['N']=int(SR*(LEN+1.5))
    dry,wet,drums=[np.zeros((N,2)) for _ in range(3)];G.update(dry=dry,wet=wet,drums=drums);rng=G['rng']
    add,piano,bell,strings,kick,boom,riser,shaker,clap,whoosh,sub,filt=[G[k] for k in 'add piano bell strings kick boom riser shaker clap whoosh sub filt'.split()]
    add(boom(),0,.42,0,.5);add(strings(38,5.6,1.,500),0,.16,0,.5);add(strings(50,5.6,2.5,900),0,.10,.2,.6)
    for i,s in enumerate(STEPS[1:]): # a click and a climbing note for every word
        t=s/FPS;add(whoosh(.22),t-.15,.22,.3*(-1)**i,.2);add(clap(),t,.10+.012*i,0,.2);add(kick(),t,.26+.015*i,0,.05)
        add(piano((62,65,69,74,70,65,70,74,72,76,79,81)[i],1.4,.8),t,.16,.25*(-1)**i,.6)
    add(riser(1.6),3.7,.20,0,.4)
    for i,t in enumerate((5.5,6,6.5,7)): # title cards
        add(boom(),t,(.30,.46,.30,.6)[i],0,.45);add(kick(),t,.55,0,0);add(clap(),t,.26,0,.5)
        for m in((50,57,62),(46,58,65),(48,60,67),(41,60,69,77))[i]:add(piano(m,2.,1.),t,.17,0,.6)
    add(riser(.9),7.08,.24,0,.4)
    CH=[(41,[60,65,69]),(36,[60,64,67]),(38,[57,62,65]),(34,[58,62,65])];T0=8.
    mel=[[(0,81),(1.5,79),(2.5,77)],[(0,79),(1.5,76),(2.5,72)],[(0,77),(1.5,76),(2.5,74)],[(0,74),(1.5,77),(2.5,79)]]
    add(boom(),T0,.6,0,.5)
    for b in range(8):
        T=T0+b*4*B;r,c=CH[b%4]
        for m in c:add(strings(m,2.2,.15,1700+150*b),T,.07,.3*(m%3-1),.6)
        for q in range(8):add(sub(r,.22),T+q*B/2,.22 if q%2 else .15,0,0)
        for q in range(4):
            add(kick(),T+q*B,.62,0,0,drums);add(shaker(),T+(q+.5)*B,.13,.3,.1,drums)
            if q%2:add(clap(),T+q*B,.36,0,.25,drums)
        if b>3:
            for q in range(16):add(shaker(),T+q*B/4,.05,-.35,.1,drums)
        for q in range(8):add(piano(c[(0,2,1,2,0,2,1,2)[q]],.9,.7),T+q*B/2,.10,-.3,.4)
        for q,m in mel[b%4]:
            add(piano(m,2.,1.),T+q*B,.17,.1,.6)
            if b>3:add(bell(m+12),T+q*B,.05,.3,.9)
        if b in(3,7):add(riser(1.),T+1.,.14,0,.3)
    for m in(29,41,53,60,65,69,77):add(piano(m,3.,1.),24.,.17,0,.7);add(strings(m,3.,.05,1800),24.,.05,0,.6) if m>40 else None
    add(boom(),24.,.55,0,.5);add(kick(),24.,.6)
    for i,m in enumerate((77,81,84,89,93,96)):add(bell(m,3.),24+i*.25,.09,.5*(-1)**i,1.)
    tt=np.arange(N)/SR;duck=np.ones(N)
    for q in range(32):k=tt-T0-q*B;duck*=np.where(k>=0,1-.5*np.exp(-np.maximum(k,0)/.1),1)
    dry*=duck[:,None];wet*=(.4+.6*duck)[:,None]
    a,b=int(5.36*SR),int(5.5*SR);dry[a:b]*=.1;wet[a:b]*=.2;dry+=drums
    from scipy.signal import fftconvolve
    from scipy.io import wavfile
    t=np.arange(int(2.2*SR))/SR;ir=np.stack([filt(rng.normal(size=len(t)),5000)*np.exp(-t*2.9) for _ in(0,1)],1);ir[:int(.015*SR)]=0;ir/=np.sqrt((ir**2).sum(0))
    x=dry+.6*np.stack([fftconvolve(filt(wet[:,i],200,'high'),ir[:,i])[:N] for i in(0,1)],1)
    for i in(0,1):x[:,i]=filt(x[:,i],28,'high')
    x=x[:int(LEN*SR)];x[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]**1.3
    x/=np.abs(x).max()*.62;wavfile.write('music.wav',SR,(np.tanh(x)*.9*32767).astype(np.int16))

if __name__=='__main__':
    c=sys.argv[1]
    if c=='pics':pics()
    elif c=='music':music()
    elif c=='p':
        q=[cv2.resize(frame(int(x)),(270,480),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]];cv2.imwrite(sys.argv[2],np.hstack(q))
    else:
        a,b=int(c),int(sys.argv[2])
        e=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 12 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 seg_{a:04d}.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):e.stdin.write(frame(f).tobytes())
        e.stdin.close();sys.exit(e.wait())
