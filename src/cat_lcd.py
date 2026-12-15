# 카드1 디카 액정 화면을 고양이 사진으로 바꿈 (외계인 없앰, AUTO/배터리/[36]/날짜 표시는 유지)
# site/camera.png 와 site/y2k.jpg 의 액정 부분만 덮어씀. 원래 파일: src/intermediate/camera_layer_before_cat.png, y2k_before_cat.jpg
import cv2,numpy as np,json,math,cairocffi as cairo
h=open('site/index.html',encoding='utf-8').read();a=h.index('const LAY=')+10;b=h.index(';\n',a);LAY=json.loads(h[a:b])
cam=[l for l in LAY['layers'] if l['id']=='camera'][0]; lcd=LAY['lcd']
# 액정 가장자리 연두색이 안 남게 3px씩 크게, U=5 는 export.py 원래 크기(3/0.6)와 같은 글씨 크기
U=5; ww,hh=int(round(lcd['w']))+6,int(round(lcd['h']))+6; LW,LH=ww*U,hh*U
cat=cv2.imread('src/uploads/lcd_cat.webp')[230:708,240:880]   # 액정이 작아서 고양이 쪽으로 조금 당겨 자름 (원본 전체를 쓰려면 이 [..] 를 지움)
k=max(LW/cat.shape[1],LH/cat.shape[0]); cs=cv2.resize(cat,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
oy=int((cs.shape[0]-LH)*.45); ox=(cs.shape[1]-LW)//2; img=cs[oy:oy+LH,ox:ox+LW].astype(np.float32)
# OSD (export.py 와 같은 표시)
os_=cairo.ImageSurface(cairo.FORMAT_ARGB32,LW,LH); oc=cairo.Context(os_)
oc.set_source_rgb(1,1,1); oc.set_line_width(6); oc.set_line_cap(cairo.LINE_CAP_ROUND)
fw,fh=LW*.3,LH*.36; fx,fy=LW/2-fw/2,LH/2-fh/2; L_=40
for (px_,py_,dx_,dy_) in [(fx,fy,1,1),(fx+fw,fy,-1,1),(fx,fy+fh,1,-1),(fx+fw,fy+fh,-1,-1)]:
    oc.move_to(px_,py_+dy_*L_); oc.line_to(px_,py_); oc.line_to(px_+dx_*L_,py_); oc.stroke()
oc.select_font_face("Audiowide",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); oc.set_font_size(48)
def otext(t,x,y):
    oc.move_to(x+3,y+3); oc.set_source_rgba(.1,.15,.4,.55); oc.show_text(t)
    oc.move_to(x,y); oc.set_source_rgb(1,1,1); oc.show_text(t)
oc.set_line_width(5); oc.rectangle(40,34,170,66); oc.set_source_rgb(1,1,1); oc.stroke(); otext("AUTO",52,86)
bx_,by_=LW-180,38
oc.set_line_width(5); oc.rectangle(bx_,by_,118,56); oc.stroke(); oc.rectangle(bx_+118,by_+16,12,24); oc.fill()
for i in range(3): oc.rectangle(bx_+12+i*35,by_+11,26,34); oc.fill()
oc.set_font_size(44); otext("[ 36 ]",40,LH-40)
oc.set_font_size(38); otext("2003.12.15",LW-300,LH-42)
osd=np.ndarray((LH,LW,4),np.uint8,os_.get_data()).copy(); a_=osd[...,3:4].astype(np.float32)/255
img=(img*(1-a_)+osd[...,:3].astype(np.float32)).clip(0,255)
# 액정 느낌 (2배 크기에서): 주사선, 유리 반사, 가장자리 어둡게
V=2; vw,vh=ww*V,hh*V; base=cv2.resize(img,(vw,vh),interpolation=cv2.INTER_AREA)
gy_,gx_=np.mgrid[0:vh,0:vw].astype(np.float32)
base*=np.where((gy_%(3*V))<V,0.92,1.0)[...,None]
band=np.exp(-((gx_*0.55+gy_-vh*0.25)/(vh*0.14))**2)*0.22; base=base*(1-band[...,None])+255*band[...,None]
vig=np.clip(np.minimum(np.minimum(gx_,vw-gx_),np.minimum(gy_,vh-gy_))/(12*V),0,1); base*=(0.6+0.4*vig)[...,None]
base=base.clip(0,255).astype(np.uint8)
def paste(dst,cx,cy):
    # 액정 사각형을 (cx,cy) 중심, ang 도 돌려서 덮어씀
    M=cv2.getRotationMatrix2D((vw/2,vh/2),lcd['ang'],1/V); M[0,2]+=cx-vw/2; M[1,2]+=cy-vh/2
    Hd,Wd=dst.shape[:2]
    rgb=cv2.warpAffine(base,M,(Wd,Hd),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros((vh,vw),np.float32); I=1; m[I:-I,I:-I]=1
    ma=cv2.warpAffine(m,M,(Wd,Hd),flags=cv2.INTER_LINEAR)[...,None]
    dst[...,:3]=(dst[...,:3].astype(np.float32)*(1-ma)+rgb.astype(np.float32)*ma).astype(np.uint8)
c=cv2.imread('src/intermediate/camera_layer_before_cat.png',cv2.IMREAD_UNCHANGED)
paste(c,lcd['cx']-cam['x'],lcd['cy']-cam['y']); cv2.imwrite('site/camera.png',c)
y=cv2.imread('src/intermediate/y2k_before_cat.jpg'); sc=y.shape[1]/LAY['W']
if abs(sc-1)<1e-6: paste(y,lcd['cx'],lcd['cy']); cv2.imwrite('site/y2k.jpg',y,[cv2.IMWRITE_JPEG_QUALITY,90])
else: print('y2k.jpg size differs, skipped',y.shape)
print('ok')
