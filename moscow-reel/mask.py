# Cuts out the person in the portraits, so titles can sit behind them.
import sys,os,cv2,numpy as np,onnxruntime as ort
model,media,out=sys.argv[1:4];os.makedirs(out,exist_ok=True)
net=ort.InferenceSession(model,providers=['CPUExecutionProvider']);n=net.get_inputs()[0].name
def run(im):
    x=cv2.resize(im,(320,320),interpolation=cv2.INTER_AREA)[...,::-1]/255.
    x=((x/x.max()-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=net.run(None,{n:x})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    return cv2.resize(m,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
for k,(x0,y0,x1,y1) in {'fd45a8e0':(330,960,960,2000),'9e1f57b0':(260,1010,840,2000),'3534b6a9':(430,460,1125,1500)}.items():
    im=cv2.imread(f'{media}/{k}-image.jpg')
    if im is None:continue
    q=im.shape[1]/1125
    x0,y0,x1,y1=[int(v*q) for v in (x0,y0,x1,y1)];c=im[y0:y1,x0:x1];p=run(c)
    # refine the edge with GrabCut
    g=np.full(p.shape,cv2.GC_PR_FGD,np.uint8);g[p<.5]=cv2.GC_PR_BGD
    k5=np.ones((23,23),np.uint8);g[cv2.erode((p>.6).astype(np.uint8),k5)>0]=cv2.GC_FGD
    g[cv2.dilate((p>.4).astype(np.uint8),k5)==0]=cv2.GC_BGD
    cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    m=((g==1)|(g==3)).astype(np.uint8)*255;m=cv2.morphologyEx(cv2.medianBlur(m,7),cv2.MORPH_OPEN,np.ones((5,5)))
    f=np.zeros(im.shape[:2],np.uint8);f[y0:y1,x0:x1]=cv2.GaussianBlur(m,(0,0),1.3)
    cv2.imwrite(f'{out}/{k}.png',f)
