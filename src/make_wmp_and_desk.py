# 1) 미디어 플레이어 창 조각 (src/uploads/wmp_window.jpg) -> wmp/
#    top.png(제목줄+메뉴+윗줄) left.png/right.png(옆 테두리, 세로로 늘림) bot.png(아래 조작부, 재생바 손잡이 지움) thumb.png(재생바 손잡이)
# 2) 바탕화면: 4배 선명하게 한 사진(src/intermediate/desktop_x4.png)에서 뭉개진 아이콘 이름 글자를 지움 -> desk/wall.jpg
#    아이콘 이름·작업표시줄·시계는 index.html 에서 진짜 글자로 다시 씀. 작업표시줄 조각: desk/start.png, desk/tray.png, wmp/icon.png
import cv2,numpy as np,os
m=cv2.imread('src/uploads/wmp_window.jpg'); Hm,Wm=m.shape[:2]
a=np.full((Hm,Wm),255,np.uint8)
wh=(m.min(2)>232).astype(np.uint8); ff=wh.copy(); mask=np.zeros((Hm+2,Wm+2),np.uint8)
for (x,y) in [(0,0),(Wm-1,0),(0,Hm-1),(Wm-1,Hm-1)]:
    if wh[y,x]: cv2.floodFill(ff,mask,(x,y),2)
a[ff==2]=0; a=cv2.GaussianBlur(a,(3,3),0)
rgba=np.dstack([m,a])
C0,C1,X0,X1=154,668,14,720            # 가운데 화면 칸
bot=rgba[C1:].copy()
# 재생바 손잡이 지우기 (x 164..188, y 678..716) -> 옆 트랙으로 덮음
y0,y1=678-C1,716-C1; bot[y0:y1,164:190]=bot[y0:y1,210:236]
thumb=rgba[678:716,164:190].copy()
B=Hm-1
while a[B,Wm//2]<128: B-=1
OUT=['site/','card2/site/']
for o in OUT:
    os.makedirs(o+'wmp',exist_ok=True)
    cv2.imwrite(o+'wmp/top.png',rgba[:C0]); cv2.imwrite(o+'wmp/bot.png',bot[:B-C1+1]); cv2.imwrite(o+'wmp/thumb.png',thumb)
    cv2.imwrite(o+'wmp/left.png',rgba[400:401,:X0]); cv2.imwrite(o+'wmp/right.png',rgba[400:401,X1:])
    cv2.imwrite(o+'wmp/icon.png',rgba[14:58,10:52])
print('wmp: top',C0,'bot',B-C1+1,'W',Wm)
# ---- desktop ----
up=cv2.imread('src/intermediate/desktop_x4.png'); K=4
TB=396
msk=np.zeros(up.shape[:2],np.uint8)
def lab(cx,y0,w2=24): msk[int((y0+26)*K):int((y0+47)*K),max(0,int((cx-w2)*K)):int((cx+w2)*K)]=255
for cx in (20,60,101,141):
    for r in range(8): lab(cx,2+r*48.5)
for r in range(3): lab(706,232+6+r*48.5,29)
msk=msk[:TB*K]; img=up[:TB*K]
clean=cv2.inpaint(img,msk,12,cv2.INPAINT_TELEA)
clean=cv2.resize(clean,None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA)   # 2208x1188
tb=up[TB*K:412*K]
for o in OUT:
    os.makedirs(o+'desk',exist_ok=True)
    cv2.imwrite(o+'desk/wall.jpg',clean,[cv2.IMWRITE_JPEG_QUALITY,90])
    cv2.imwrite(o+'desk/start.png',tb[:,0:50*K])
    cv2.imwrite(o+'desk/tray.png',tb[:,612*K:668*K])
print('desk ok',clean.shape)
