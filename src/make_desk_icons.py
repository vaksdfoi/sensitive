# 바탕화면 아이콘 그림만 오려냄(GrabCut, 4배 선명한 사진에서) -> desk/icons/*.png, 아이콘 빠진 바탕 -> desk/wall.jpg
# 아이콘 이름 글자는 index.html 에서 진짜 글자로 씀
import cv2,numpy as np,os,json
up=cv2.imread('src/intermediate/desktop_x4.png'); K=4; TB=396
COLS=[(20,["My Computer","Network","My Documents","My Pictures","Recycle Bin","Microsoft Edge","Windows Security","Windows Settings"]),
      (60,["Google Chrome","Mozilla Firefox","Microsoft Store","Windows Media Player","Canon Quick Menu","Acrobat Reader DC","Windows Paint","Microsoft OneDrive"]),
      (101,["Microsoft Word","Microsoft PowerPoint","Microsoft Excel","Microsoft Outlook","Microsoft Publisher","Microsoft Access","Microsoft OneNote","Skype for Business"]),
      (141,["LockDown Browser","MuseScore 3","Open-Shell Menu","Winaero Tweaker"])]
RIGHT=(706,["WindowsXP Theme Files","Desktop Slideshow","Installer Programs"])
items=[]
for cx,names in COLS:
    for r,n in enumerate(names): items.append((n,cx,1+r*48.5))
for r,n in enumerate(RIGHT[1]): items.append((n,RIGHT[0],240+r*48.5))
OUT=['site/','card2/site/']
for o in OUT: os.makedirs(o+'desk/icons',exist_ok=True)
meta=[]; hole=np.zeros(up.shape[:2],np.uint8)
for i,(n,cx,y0) in enumerate(items):
    x0,y0p,x1,y1=int((cx-15)*K),int((y0-1)*K),int((cx+15)*K),int((y0+23)*K)
    P=6*K; X0,Y0=max(0,x0-P),max(0,y0p-P); crop=up[Y0:y1+P,X0:x1+P].copy()
    mask=np.zeros(crop.shape[:2],np.uint8); rect=(x0-X0,y0p-Y0,x1-x0,y1-y0p)
    bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
    cv2.grabCut(crop,mask,rect,bg,fg,6,cv2.GC_INIT_WITH_RECT)
    a=np.where((mask==1)|(mask==3),1.0,0.0).astype(np.float32)
    nlab,lab,st,_=cv2.connectedComponentsWithStats((a>0).astype(np.uint8),8)
    if nlab>1:
        keep=np.zeros_like(a)
        for j in range(1,nlab):
            if st[j,cv2.CC_STAT_AREA]>60: keep[lab==j]=1
        a=keep
    a=cv2.GaussianBlur(a,(0,0),1.1)
    rgba=np.dstack([crop,(a*255).astype(np.uint8)])
    ys,xs=np.where(rgba[...,3]>10)
    if len(xs)==0: continue
    rgba=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
    fn=f'i{i:02d}.png'
    for o in OUT: cv2.imwrite(o+'desk/icons/'+fn,rgba)
    gx,gy=(X0+xs.min())/K,(Y0+ys.min())/K
    meta.append({'n':n,'f':fn,'x':round(gx,2),'y':round(gy,2),'w':round(rgba.shape[1]/K,2),'h':round(rgba.shape[0]/K,2),'cx':cx,'ly':round(y0+23.5,2)})
    hole[int((y0-2)*K):int((y0+42)*K),max(0,int((cx-25)*K)):int((cx+25)*K)]=1
# 아이콘 빠진 바탕: 왼쪽 띠는 옆을 거울로 뒤집어 채우고, 오른쪽 폴더 띠도 거울로
img=up[:TB*K].copy(); Hh,Ww=img.shape[:2]
L=172*K; img[:,0:L]=img[:,L:2*L][:,::-1]
R0,RY=672*K,232*K; w=Ww-R0; img[RY:,R0:]=img[RY:,R0-w:R0][:,::-1]
# 이음새 부드럽게
for xx,ww_ in ((L,10*K),(R0,6*K)):
    seg=img[:,xx-ww_:xx+ww_]; img[:,xx-ww_:xx+ww_]=cv2.GaussianBlur(seg,(0,0),3)
clean=cv2.resize(img,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA)
for o in OUT:
    cv2.imwrite(o+'desk/wall.jpg',clean,[cv2.IMWRITE_JPEG_QUALITY,90])
json.dump(meta,open('src/intermediate/desk_icons.json','w'),ensure_ascii=False)
print(len(meta),'icons')
