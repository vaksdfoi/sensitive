# 윈도우 바탕화면을 '진짜 바탕화면'처럼 조각냄 -> site/desk/, card2/site/desk/
#  wall.jpg  아이콘 없는 하늘·언덕 (화면 가득)   ic_left.png / ic_right.png  아이콘 묶음(아이콘 둘레만 보이고 나머지 투명)
#  tb_left.jpg / tb_mid.jpg / tb_right.jpg  작업표시줄 (가운데는 가로로 늘림)
import cv2,numpy as np,os
im=cv2.imread('src/uploads/bg_page_desktop.jpg'); H,W=im.shape[:2]
TB0,TB1=396,412; LX1=168; RX0,RY0=676,232
f=im.astype(np.float32); diff=np.abs(f-cv2.medianBlur(im,41).astype(np.float32)).max(2)
mask=np.zeros((H,W),np.float32)
def cell(cx,y0,w2=22):
    y0=int(y0); x0,x1=max(0,cx-w2),min(W,cx+w2)
    d=(diff[y0:y0+46,x0:x1]>30).astype(np.uint8)
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    ys,xs=np.where(d)
    if len(xs)<20: return
    a,b=max(0,y0+ys.min()-3),y0+ys.max()+4; c,e=max(0,x0+xs.min()-3),x0+xs.max()+4
    mask[a:b,c:e]=1
for cx in (20,60,101,141):
    for r in range(8): cell(cx,2+r*48.5)
for r in range(3): cell((RX0+W)//2,RY0+6+r*48.5,26)
mask=cv2.GaussianBlur(mask,(0,0),2.2)
rgba=np.dstack([im,(mask*255).astype(np.uint8)])
for out in ('site/desk/','card2/site/desk/'):
    os.makedirs(out,exist_ok=True)
    cv2.imwrite(out+'wall.jpg',im[0:TB0-2,LX1:RX0],[cv2.IMWRITE_JPEG_QUALITY,93])
    cv2.imwrite(out+'ic_left.png',rgba[0:TB0-2,0:LX1])
    cv2.imwrite(out+'ic_right.png',rgba[RY0:TB0-2,RX0:W])
    tb=im[TB0:TB1]
    cv2.imwrite(out+'tb_left.jpg',tb[:,0:300],[cv2.IMWRITE_JPEG_QUALITY,95])
    cv2.imwrite(out+'tb_mid.jpg',tb[:,330:336],[cv2.IMWRITE_JPEG_QUALITY,95])
    cv2.imwrite(out+'tb_right.jpg',tb[:,600:W],[cv2.IMWRITE_JPEG_QUALITY,95])
print('ok')
