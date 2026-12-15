# -*- coding: utf-8 -*-
"""
카드2 레이어 만들기 (card2 폴더에서 실행: python src/export2.py)
입력: src/uploads/, src/intermediate/ -> 출력: site/ 의 base.jpg, person.png, title.png,
      word.png, walkman.png, ic/*.png, y2k.jpg, layers.json (그리고 site/index.html 의 const LAY= 갱신)
필요: pip install opencv-python numpy cairocffi
글꼴: Archivo Black, Audiowide, Rounded Mplus 1c (ExtraBold/Black)
"""
import cairocffi as cairo, numpy as np, cv2, math, json, os
W,H=1080,1440; BW=58
OUT='site/'; os.makedirs(OUT+'ic',exist_ok=True)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)

def surf(w=W,h=H):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); return s,cairo.Context(s)
def arr(s,w=W,h=H): return np.ndarray((h,w,4),np.uint8,s.get_data()).copy()
def premul(b):
    a=b[...,3:4].astype(np.float32)/255; o=b.astype(np.float32); o[...,:3]*=a; return o.astype(np.uint8)
def straight(pm):
    a=pm[...,3:4].astype(np.float32)/255; o=pm.astype(np.float32)
    o[...,:3]=np.where(a>0,o[...,:3]/np.maximum(a,1e-4),0); return o.clip(0,255).astype(np.uint8)
def over(dst,src):  # premultiplied
    sa=src[...,3:4].astype(np.float32)/255
    return (src.astype(np.float32)+dst.astype(np.float32)*(1-sa)).clip(0,255).astype(np.uint8)
def place(img,X,Y,HH=H,WW=W):
    out=np.zeros((HH,WW,img.shape[2]),img.dtype); h,w=img.shape[:2]
    x0,y0=max(X,0),max(Y,0); x1,y1=min(X+w,WW),min(Y+h,HH)
    if x1>x0 and y1>y0: out[y0:y1,x0:x1]=img[y0-Y:y1-Y,x0-X:x1-X]
    return out
def crop_alpha(rgba,pad=2,th=6):
    ys,xs=np.where(rgba[...,3]>th); y0,y1,x0,x1=max(ys.min()-pad,0),ys.max()+pad+1,max(xs.min()-pad,0),xs.max()+pad+1
    return rgba[y0:y1,x0:x1],(int(x0),int(y0))
def shadow_of(alpha,blur,dx,dy,col,amt):
    s=cv2.GaussianBlur(alpha.astype(np.float32),(0,0),blur); s=cv2.warpAffine(s,np.float32([[1,0,dx],[0,1,dy]]),(s.shape[1],s.shape[0]))
    o=np.zeros(alpha.shape+(4,),np.uint8); o[...,0]=col[0];o[...,1]=col[1];o[...,2]=col[2]; o[...,3]=(s*amt).clip(0,255).astype(np.uint8); return o
def hexc(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
SHC=(30,70,10)   # BGR 진한 초록 그림자

def make3d(ic,depth,dx=0.55,dy=1.0,tint=(10,45,0)):
    h0,w0=ic.shape[:2]; P=int(depth*1.2)+6
    cv_=np.zeros((h0+P*2,w0+P*2,4),np.uint8); cv_[P:P+h0,P:P+w0]=ic
    Hh,Ww=cv_.shape[:2]; a=cv_[...,3].astype(np.float32)/255; rgb=cv_[...,:3].astype(np.float32)
    pre=cv2.GaussianBlur(rgb*a[...,None],(0,0),3); aw=cv2.GaussianBlur(a,(0,0),3)[...,None]
    sidecol=np.where(aw>1e-3,pre/np.maximum(aw,1e-3),0)
    out=np.zeros((Hh,Ww,4),np.float32)
    def lay(c,al):
        A=al[...,None]; ho=out[...,3:4]; oa=A+ho*(1-A)
        out[...,:3]=np.where(oa>1e-4,(c*A+out[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); out[...,3:4]=oa
    D=max(2,int(depth))
    for k in range(D,0,-1):
        M=np.float32([[1,0,k*dx],[0,1,k*dy]])
        ak=cv2.warpAffine(a,M,(Ww,Hh)); ck=cv2.warpAffine(sidecol,M,(Ww,Hh))
        f=0.42+0.38*(1-k/D)
        lay(ck*f+np.array(tint,np.float32)*(1-f)*0.5,np.clip(ak*1.4,0,1))
    g=cv2.GaussianBlur(a,(0,0),2.2)
    sh=np.clip((cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)+cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3))*0.9,-1,1)
    lay(np.clip(rgb+sh[...,None]*70,0,255),a)
    return np.dstack([out[...,:3],out[...,3]*255]).clip(0,255).astype(np.uint8)

def rot_fit(ic,size,ang):
    k_=size/max(ic.shape[:2]); ic=cv2.resize(ic,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA)
    h0,w0=ic.shape[:2]; D_=int(np.hypot(h0,w0))+4
    padd=np.zeros((D_,D_,4),np.uint8); padd[(D_-h0)//2:(D_-h0)//2+h0,(D_-w0)//2:(D_-w0)//2+w0]=ic
    Mr=cv2.getRotationMatrix2D((D_/2,D_/2),ang,1); padd=cv2.warpAffine(padd,Mr,(D_,D_),borderValue=(0,0,0,0))
    ys_,xs_=np.where(padd[...,3]>3); return padd[ys_.min():ys_.max()+1,xs_.min():xs_.max()+1]

L={'W':W,'H':H,'layers':[],'icons':[]}

# ================= 바닥: 캡차(이미지 고르기) 화면 형식 =================
M=36                                  # 바깥 여백
HX,HY,HW,HH=M,M,W-2*M,230             # 위 파란 칸
G=W-2*M; GX,GY=M,HY+HH+24             # 3x3 그림 칸 (정사각형)
GAP=10; T=(G-2*GAP)/3
L['grid']={'x':GX,'y':GY,'t':T,'gap':GAP}   # 페이지에서 칸 클릭(체크)용
TM=np.zeros((H,W),np.float32)         # 칸 마스크 (칸 사이 흰 줄 = 0)
for i in range(3):
    for j in range(3):
        x0=int(round(GX+i*(T+GAP))); y0=int(round(GY+j*(T+GAP))); TM[y0:int(round(y0+T)),x0:int(round(x0+T))]=1
bgi=cv2.imread('src/uploads/bg_sky_hill_card.jpg')   # 예전: bg_green_card.webp
kb=max(G/bgi.shape[1],G/bgi.shape[0]); bgs=cv2.resize(bgi,None,fx=kb,fy=kb,interpolation=cv2.INTER_AREA)
ox=(bgs.shape[1]-G)//2; oy=(bgs.shape[0]-G)//2
base=np.full((H,W,4),255,np.uint8)
gimg=np.full((H,W,3),255,np.float32); gimg[GY:GY+G,GX:GX+G]=bgs[oy:oy+G,ox:ox+G]
base[...,:3]=(gimg*TM[...,None]+255*(1-TM[...,None])).astype(np.uint8)
s,c=surf()
# 위 파란 칸 + 영어 문구
c.rectangle(HX,HY,HW,HH); c.set_source_rgb(*hexc('#1a73e8')); c.fill()
c.select_font_face("Inter",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); c.set_font_size(36)
c.move_to(HX+40,HY+88); c.set_source_rgb(1,1,1); c.show_text("Click anywhere")
c.select_font_face("Inter",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(66)
c.move_to(HX+38,HY+172); c.show_text("Trust your instincts")
# 아래 줄: 새로고침 / 헤드폰 / 정보 아이콘 + VERIFY 버튼
WX_VERIFY=440   # VERIFY 버튼 왼쪽 x
BY=GY+G+14; c.rectangle(0,BY,W,2); c.set_source_rgb(*hexc('#dadce0')); c.fill()
cy_=BY+(H-BY)/2+2; gr=hexc('#5f6368'); c.set_source_rgb(*gr); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
x_=M+40; c.arc(x_,cy_,19,math.radians(-60),math.radians(250)); c.stroke()
c.move_to(x_+9,cy_-26); c.line_to(x_+12,cy_-14); c.line_to(x_+0,cy_-12); c.stroke()
x_=M+120; c.arc(x_,cy_+2,20,math.pi,0); c.stroke()
for dx in (-20,20):
    c.rectangle(x_+dx-(6 if dx<0 else 3),cy_,9,20); c.fill()
x_=M+200; c.arc(x_,cy_,21,0,2*math.pi); c.stroke(); c.arc(x_,cy_-10,3.2,0,2*math.pi); c.fill(); c.move_to(x_,cy_-1); c.line_to(x_,cy_+11); c.stroke()
VW,VH=230,78; VX=WX_VERIFY; VY=cy_-VH/2   # 워크맨에 가리지 않게 워크맨 왼쪽에
c.rectangle(VX,VY,VW,VH); c.set_source_rgb(*hexc('#1a73e8')); c.fill()
L['verify']={'x':VX,'y':float(VY),'w':VW,'h':VH}   # 페이지에서 VERIFY 클릭 영역
c.select_font_face("Inter",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(30); e=c.text_extents("VERIFY")
c.move_to(VX+VW/2-e[2]/2-e[0],VY+VH/2-e[3]/2-e[1]); c.set_source_rgb(1,1,1); c.show_text("VERIFY")
base=over(base,arr(s))
# 파란 칸 오른쪽 작은 예시 그림: 아래 캡차 칸 속 사진(하늘 배경 + 인물)을 작게 (예전: 고양이 header_cat.webp)
TS=176; tx_,ty_=HX+HW-TS-26,HY+(HH-TS)//2

# ================= 인물 =================
per=cv2.imread('src/intermediate/person2_cut.png',cv2.IMREAD_UNCHANGED)   # 예전 사진: person_cut.png
PS=G*.93/per.shape[0]; PX=GX; PY=GY+G-int(per.shape[0]*PS)   # 그림 칸 왼쪽 아래에 붙임
perS=cv2.resize(per,None,fx=PS,fy=PS,interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(perS[...,:3],(0,0),1.6); perS[...,:3]=cv2.addWeighted(perS[...,:3],1.45,bl,-.45,0)
perL=place(perS,PX,PY)
FADE0,FADE1=H+100,H+200   # 바닥에 붙여서 흐림 없음        # 사진 아래 잘린 선은 큰 글씨 뒤에서 흐려짐
fade=np.clip((FADE1-yy)/(FADE1-FADE0),0,1)
pa=(perL[...,3].astype(np.float32)*fade).astype(np.uint8)
dil=cv2.GaussianBlur(cv2.dilate(pa,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(5,5),0)
outl=np.zeros((H,W,4),np.uint8); outl[...,:3]=255; outl[...,3]=(dil*fade).astype(np.uint8)
perL[...,3]=(pa*TM).astype(np.uint8)
outl[...,3]=(outl[...,3]*TM).astype(np.uint8)
personPM=over(premul(outl),premul(perL))
personRGBA,(px0,py0)=crop_alpha(straight(personPM))
cv2.imwrite(OUT+'person.png',personRGBA)
L['layers'].append({'id':'person','file':'person.png','x':px0,'y':py0,'w':personRGBA.shape[1],'h':personRGBA.shape[0],'z':0.05})
psh=shadow_of(dil,20,20,30,SHC,.45); psh[...,3]=(psh[...,3]*TM).astype(np.uint8); base=over(base,premul(psh))

# 위 파란 칸 작은 사진 = 그림 칸(배경 + 인물, 칸 줄 없이)
_g=np.zeros((G,G,4),np.uint8); _g[...,:3]=bgs[oy:oy+G,ox:ox+G]; _g[...,3]=255
_pl=place(perS,PX-GX,PY-GY,G,G); _o=np.zeros((G,G,4),np.uint8); _o[...,:3]=255
_o[...,3]=cv2.GaussianBlur(cv2.dilate(_pl[...,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(5,5),0)
_g=straight(over(over(premul(_g),premul(_o)),premul(_pl)))
th_=cv2.resize(_g,(TS,TS),interpolation=cv2.INTER_AREA)
base[ty_-4:ty_+TS+4,tx_-4:tx_+TS+4,:3]=255; base[ty_:ty_+TS,tx_:tx_+TS,:3]=th_[...,:3]

# (오른쪽 흰 세로띠 SONY NW-S615F 는 캡차 형식에서 뺌 — export2_before_captcha.py 참고)
cv2.imwrite(OUT+'base.jpg',base[...,:3],[cv2.IMWRITE_JPEG_QUALITY,92])

# ================= 제목: 파란 SONY + 青空のもとで =================
TX0,TY0=GX+22,GY+20
s,c=surf(); c.select_font_face("Archivo Black"); c.set_font_size(100)
e=c.text_extents("SONY"); FSZ=100*330/e[2]; c.set_font_size(FSZ); e=c.text_extents("SONY")
def sony_path(cc): cc.move_to(TX0-e[0],TY0-e[1]); cc.text_path("SONY")
sony_path(c); c.set_source_rgb(1,1,1); c.fill()
cm=arr(s)[...,3].astype(np.float32)/255
s,c=surf(); c.select_font_face("Archivo Black"); c.set_font_size(FSZ); sony_path(c)
c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(16); c.set_source_rgb(1,1,1); c.stroke()
cwhite=arr(s)[...,3].astype(np.float32)/255
s,c=surf(); c.select_font_face("Archivo Black"); c.set_font_size(FSZ); sony_path(c)
c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(26); c.set_source_rgb(1,1,1); c.stroke()
cnavy=arr(s)[...,3].astype(np.float32)/255
cth=e[3]
s2,c2=surf(); c2.select_font_face("Rounded Mplus 1c",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c2.set_font_size(44)
jt="敏感なMP3"; ej=c2.text_extents(jt); c2.move_to(TX0-ej[0]+6,TY0+cth+16-ej[1]); c2.text_path(jt)
c2.set_line_join(cairo.LINE_JOIN_ROUND); c2.set_line_width(7); c2.set_source_rgb(*hexc('#0b1f7a')); c2.stroke_preserve(); c2.set_source_rgb(1,1,1); c2.fill()
jp=arr(s2)
T=np.zeros((H,W,4),np.float32)
def layT(col,al):
    A=al[...,None]; ho=T[...,3:4]; oa=A+ho*(1-A)
    T[...,:3]=np.where(oa>1e-4,(np.broadcast_to(col,(H,W,3))*A+T[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); T[...,3:4]=oa
layT(np.array([20,60,5],np.float32),cv2.GaussianBlur(np.roll(np.roll(cnavy,12,0),6,1),(0,0),7)*0.5)
layT(np.array([122,31,11],np.float32),cnavy)          # 남색 바깥 테두리
layT(np.array([255,255,255],np.float32),cwhite)       # 흰 테두리
grad=np.clip((yy-TY0)/max(1,cth),0,1)
lut=np.interp(grad,[0,.42,.5,.56,1],[1,.85,.35,.7,1])
gcol=np.dstack([255*np.ones_like(grad),110+120*lut,20+40*lut])  # BGR 파랑→하늘 크롬
gcol=gcol*(.55+.45*lut[...,None])+np.dstack([255*lut,230*lut,180*lut])*.25
edgeC=np.clip(cm-cv2.erode(cm,np.ones((5,5),np.uint8)),0,1)
gcol=gcol*(1-edgeC[...,None]*.5)+255*edgeC[...,None]*.5
layT(gcol.clip(0,255),cm)
layT(np.array([20,60,5],np.float32),cv2.GaussianBlur(np.roll(np.roll(jp[...,3],6,0),3,1),(0,0),4).astype(np.float32)/255*.5)
jpa=jp[...,3].astype(np.float32)/255
layT(np.where(jpa[...,None]>0,jp[...,:3].astype(np.float32)/np.maximum(jpa[...,None],1e-3),0),jpa)
titleRGBA,(tx0_,ty0_)=crop_alpha(np.dstack([T[...,:3],T[...,3]*255]).clip(0,255).astype(np.uint8))
cv2.imwrite(OUT+'title.png',titleRGBA)
L['layers'].append({'id':'title','file':'title.png','x':tx0_,'y':ty0_,'w':titleRGBA.shape[1],'h':titleRGBA.shape[0],'z':0.07})

# ================= 큰 글씨: 부풀린 크롬 ON REPEAT =================
SHOW_WORD=False   # ON REPEAT 글씨 (지금은 숨김)
WORD="ON REPEAT"; WCY=960
s,c=surf(); c.select_font_face("Rounded Mplus 1c",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD); c.set_font_size(100)
e=c.text_extents(WORD); FS=100*(W-BW-120)/e[2]; c.set_font_size(FS); e=c.text_extents(WORD)
c.save(); c.translate((W-BW)/2,WCY); c.transform(cairo.Matrix(1,0,-0.18,1,0,0))   # 살짝 기울임
c.move_to(-e[2]/2-e[0],-e[1]-e[3]/2); c.text_path(WORD); c.restore()
c.set_source_rgb(1,1,1); c.fill()
m0=(arr(s)[...,3]>127).astype(np.uint8)
m1=cv2.dilate(m0,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))         # 통통하게
m1=(cv2.GaussianBlur(m1.astype(np.float32),(0,0),3)>.5).astype(np.uint8)
dist=cv2.distanceTransform(m1,cv2.DIST_L2,5); R=max(8.,np.percentile(dist[m1>0],97))
hgt=np.sqrt(np.clip(1-(1-np.clip(dist/R,0,1))**2,0,1))*R*1.1
hgt=cv2.GaussianBlur(hgt,(0,0),2.0)
gx=cv2.Sobel(hgt,cv2.CV_32F,1,0,ksize=5)/24; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1,ksize=5)/24
n=np.dstack([-gx,-gy,np.ones_like(hgt)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
nx,ny,nz=n[...,0],n[...,1],n[...,2]
v=np.interp(ny,[-1,-.5,-.12,0.05,.2,.55,1],[1.0,.95,.62,.28,.55,.9,.7])          # 하늘/지평선/땅 크롬 반사
v=v+0.08*np.cos(nx*4)
base_c=np.dstack([np.full_like(v,1.0),np.full_like(v,.62),np.full_like(v,.22)])     # BGR 하늘색 기본
col=base_c*v[...,None]
fr=(1-nz)**2.2
irid=np.dstack([.5+.5*np.sin(nx*5+yy/60+1),.5+.5*np.sin(nx*5+yy/60+3),.5+.5*np.sin(nx*5+yy/60+5)])
pinkish=np.array([.95,.6,1.0])
col=col*(1-fr[...,None]*.45)+(irid*.6+pinkish*.4)*fr[...,None]*.45
Lv=np.array([-.45,-.6,.66]); Lv/=np.linalg.norm(Lv)
sp=np.clip((n*Lv).sum(2),0,1)**50; sp2=np.clip((n*np.array([.5,.55,.67])).sum(2),0,1)**90
col=np.clip(col+sp[...,None]*.95+sp2[...,None]*.5,0,1)
wa=cv2.GaussianBlur(m1.astype(np.float32),(0,0),.8)
# 외곽 흰 테두리 + 남색 그림자
ring=cv2.GaussianBlur(cv2.dilate(m1,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(np.float32),(0,0),1.2)
Wd=np.zeros((H,W,4),np.float32)
def layW(cc,al):
    A=al[...,None]; ho=Wd[...,3:4]; oa=A+ho*(1-A)
    Wd[...,:3]=np.where(oa>1e-4,(np.broadcast_to(cc,(H,W,3))*A+Wd[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); Wd[...,3:4]=oa
layW(np.array([30,70,10],np.float32),cv2.GaussianBlur(np.roll(np.roll(ring,16,0),8,1),(0,0),9)*.55)
glow=cv2.GaussianBlur(ring,(0,0),14)
layW(np.array([255,240,200],np.float32),np.clip(glow*.7,0,1))
layW(np.array([122,31,11],np.float32),ring)
layW(np.array([255,255,255],np.float32),cv2.GaussianBlur(cv2.dilate(m1,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32),(0,0),1))
layW(col*255,wa)
# 반짝이
s,c=surf()
def sparkle(c,x,y,R,col=(1,1,1)):
    rg=cairo.RadialGradient(x,y,0,x,y,R*1.3); rg.add_color_stop_rgba(0,*col,.75); rg.add_color_stop_rgba(1,*col,0)
    c.set_source(rg); c.arc(x,y,R*1.3,0,2*math.pi); c.fill(); w=R*.15
    c.move_to(x,y-R); c.curve_to(x+w*.4,y-w,x+w,y-w*.4,x+R,y); c.curve_to(x+w,y+w*.4,x+w*.4,y+w,x,y+R)
    c.curve_to(x-w*.4,y+w,x-w,y+w*.4,x-R,y); c.curve_to(x-w,y-w*.4,x-w*.4,y-w,x,y-R); c.close_path(); c.set_source_rgb(*col); c.fill()
ys_,xs_=np.where(m1>0); wx0,wx1,wy0,wy1=xs_.min(),xs_.max(),ys_.min(),ys_.max()
for (fx,fy,R_,cc) in [(.03,.1,34,(1,1,1)),(.3,.02,22,(1,.85,.97)),(.55,.9,26,(1,1,1)),(.82,.05,30,(.85,1,.75)),(.99,.75,24,(1,1,1)),(.15,.95,18,(.9,.95,1))]:
    sparkle(c,wx0+(wx1-wx0)*fx,wy0+(wy1-wy0)*fy,R_,cc)
spk=arr(s).astype(np.float32); spa=spk[...,3]/255
layW(np.where(spa[...,None]>0,spk[...,:3]/np.maximum(spa[...,None],1e-3),0),spa)
wordRGBA,(wx_,wy_)=crop_alpha(np.dstack([Wd[...,:3],Wd[...,3]*255]).clip(0,255).astype(np.uint8))
cv2.imwrite(OUT+'word.png',wordRGBA)
if SHOW_WORD: L['layers'].append({'id':'word','file':'word.png','x':wx_,'y':wy_,'w':wordRGBA.shape[1],'h':wordRGBA.shape[0],'z':0.09})


# ================= 뉴스 자막 박스 (왼쪽 아래) =================
CAP_NAME="Hanni, 22歳"
CAP_LINES=["時々、私と世界が","戦っているような気がするんです"]
CX,CYB=GX+14,GY+G-16          # 박스 왼쪽 x, 아래 끝 y
s,c=surf()
JPF="M PLUS 1p"
c.select_font_face(JPF,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
QF=40; c.set_font_size(QF)
ws=[c.text_extents(t) for t in CAP_LINES]; tw=max(e[4] for e in ws)
padx,pady,lh=26,20,QF*1.32
BWd=tw+padx*2; BHt=pady*2+lh*len(CAP_LINES)-(lh-QF)
by0=CYB-BHt
NF=30; c.set_font_size(NF); ne=c.text_extents(CAP_NAME)
NH=50; NW=ne[4]+40+22
ny0=by0-NH
# 그림자
c.save(); c.set_source_rgba(0,0,0,.35); c.rectangle(CX+8,ny0+10,NW,NH); c.fill(); c.rectangle(CX+8,by0+10,BWd,BHt); c.fill(); c.restore()
# 위 흰 줄 (이름)
g=cairo.LinearGradient(0,ny0,0,ny0+NH); g.add_color_stop_rgb(0,1,1,1); g.add_color_stop_rgb(.55,.97,.98,1); g.add_color_stop_rgb(1,.84,.88,.95)
c.rectangle(CX,ny0,NW,NH); c.set_source(g); c.fill()
c.rectangle(CX,ny0,12,NH); c.set_source_rgb(*hexc('#1747d6')); c.fill()
c.set_font_size(NF); c.move_to(CX+12+18-ne[0],ny0+NH/2-ne[1]-ne[3]/2); c.set_source_rgb(*hexc('#0b1f7a')); c.show_text(CAP_NAME)
# 아래 파란 박스 (대사)
g=cairo.LinearGradient(0,by0,0,by0+BHt); g.add_color_stop_rgb(0,*hexc('#2f6bff')); g.add_color_stop_rgb(.5,*hexc('#1747d6')); g.add_color_stop_rgb(1,*hexc('#0b2a9a'))
c.rectangle(CX,by0,BWd,BHt); c.set_source(g); c.fill()
c.rectangle(CX,by0,BWd,3); c.set_source_rgba(1,1,1,.55); c.fill()
c.set_font_size(QF)
for i,t in enumerate(CAP_LINES):
    e=ws[i]; x=CX+padx-e[0]; y=by0+pady+i*lh-e[1]
    c.move_to(x+2,y+3); c.text_path(t); c.set_source_rgba(0,.05,.3,.6); c.fill()
    c.move_to(x,y); c.text_path(t); c.set_source_rgb(1,1,1); c.fill()
capRGBA,(cx0_,cy0_)=crop_alpha(straight(arr(s)))
cv2.imwrite(OUT+'caption.png',capRGBA)
L['layers'].append({'id':'caption','file':'caption.png','x':cx0_,'y':cy0_,'w':capRGBA.shape[1],'h':capRGBA.shape[0],'z':0.10})

# ================= 워크맨 =================
import sys; sys.path.insert(0,'src'); from walkman3d import walkman3d
wm=cv2.imread('src/intermediate/walkman.png',cv2.IMREAD_UNCHANGED)
SCR0=(59,61,208,280)   # 원본 액정 x,y,w,h (액정은 그대로 둠)
wm,WP,WUP=walkman3d(wm,SCR0)   # 두께·둥근 모서리·광택·질감 (2배 크기로 작업)
SCR=(SCR0[0]*WUP+WP,SCR0[1]*WUP+WP,SCR0[2]*WUP,SCR0[3]*WUP)
WS=0.8/WUP; WANG=-9; WX,WY=585-int(WP*WS),1000-int(WP*WS)     # 배율, 기울기(도), 왼쪽 위 위치
wmS=cv2.resize(wm,None,fx=WS,fy=WS,interpolation=cv2.INTER_AREA)
h_,w_=wmS.shape[:2]; D_=int(np.hypot(h_,w_))+4
pad=np.zeros((D_,D_,4),np.uint8); oxp,oyp=(D_-w_)//2,(D_-h_)//2; pad[oyp:oyp+h_,oxp:oxp+w_]=wmS
Mw=cv2.getRotationMatrix2D((D_/2,D_/2),WANG,1); wmR=cv2.warpAffine(pad,Mw,(D_,D_),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
wmL=place(wmR,WX,WY,H+400,W)
wsh=shadow_of(wmL[...,3],16,16,26,SHC,.6)
wmRGBA,(wx0_,wy0_)=crop_alpha(straight(over(premul(wsh),premul(wmL))))
cv2.imwrite(OUT+'walkman.png',wmRGBA)
L['layers'].append({'id':'walkman','file':'walkman.png','x':wx0_,'y':wy0_,'w':wmRGBA.shape[1],'h':wmRGBA.shape[0],'z':0.12})
scx=(SCR[0]+SCR[2]/2)*WS+oxp; scy=(SCR[1]+SCR[3]/2)*WS+oyp
pc=Mw@np.array([scx,scy,1.0])
L['lcd']={'cx':float(pc[0]+WX),'cy':float(pc[1]+WY),'w':float(SCR[2]*WS),'h':float(SCR[3]*WS),'ang':WANG}

# ================= 아이콘 8개 =================
# (이름, 중심x, 중심y, 크기, 기울기)
# 예전 8개: heart(930,95,180,-8) phone(955,335,140,12) player(935,580,175,-7) fish(105,300,170,8)
#           sakura(88,660,150,10) hourglass(110,1300,160,-12) pill(450,1330,150,-32)
layout=[]   # 아이콘 없음 (네잎클로버였던 값: ('clover',GX+G-90,GY+int(G*.42),140,14))
iconsPM=np.zeros((H,W,4),np.uint8)
for name,x,y,size,ang in layout:
    raw=cv2.imread(f'src/intermediate/ic_{name}.png',cv2.IMREAD_UNCHANGED)
    p3=make3d(rot_fit(raw,size,ang),size*0.09)
    # 초록 배경 위에서 보이도록 얇은 흰 테두리 빛
    a3=p3[...,3]; P=8; cvs=np.zeros((p3.shape[0]+2*P,p3.shape[1]+2*P,4),np.uint8); cvs[P:-P,P:-P]=p3
    rim=cv2.GaussianBlur(cv2.dilate(cvs[...,3],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))),(0,0),1.5)
    rl=np.zeros_like(cvs); rl[...,:3]=255; rl[...,3]=(rim*.85).astype(np.uint8)
    sh=shadow_of(cvs[...,3],size*.05,int(size*.06),int(size*.09),SHC,.55)
    p3=straight(over(over(premul(sh),premul(rl)),premul(cvs)))
    cv2.imwrite(OUT+f'ic/{name}.png',p3)
    ent={'id':name,'file':f'ic/{name}.png','x':int(x-p3.shape[1]/2),'y':int(y-p3.shape[0]/2),'w':p3.shape[1],'h':p3.shape[0],'z':0.03,'var':{}}
    L['icons'].append(ent)
    iconsPM=over(iconsPM,premul(place(p3,ent['x'],ent['y'])))

# ================= I GIVE UP! 글씨 (카드1 SENSITIVE 처럼, 인물 오른쪽 머리에 비스듬히) =================
GU_W,GU_ANG,GU_CX,GU_CY=545,-14,790,575   # GU_W 는 빛번짐 여백 포함 너비(글자만 약 470)     # 글씨 너비, 기울기(도, +는 오른쪽이 올라감), 중심 x,y
gu=cv2.imread('src/intermediate/giveup2_cut.png',cv2.IMREAD_UNCHANGED)   # 새 글씨(빛번짐). 예전: giveup_cut.png
gu=cv2.resize(gu,None,fx=GU_W/gu.shape[1],fy=GU_W/gu.shape[1],interpolation=cv2.INTER_AREA)
gu=rot_fit(gu,GU_W,GU_ANG)
_P=24; _cv=np.zeros((gu.shape[0]+2*_P,gu.shape[1]+2*_P,4),np.uint8); _cv[_P:_P+gu.shape[0],_P:_P+gu.shape[1]]=gu
_sh=cv2.GaussianBlur(cv2.warpAffine(_cv[...,3],np.float32([[1,0,7],[0,1,12]]),(_cv.shape[1],_cv.shape[0])),(0,0),8).astype(np.float32)/255*0.35
_shl=np.zeros_like(_cv); _shl[...,0]=90; _shl[...,1]=25; _shl[...,2]=40; _shl[...,3]=(_sh*255).astype(np.uint8)
guRGBA=straight(over(premul(_shl),premul(_cv)))
cv2.imwrite(OUT+'giveup.png',guRGBA)
L['layers'].append({'id':'giveup','file':'giveup.png','x':int(GU_CX-guRGBA.shape[1]/2),'y':int(GU_CY-guRGBA.shape[0]/2),'w':guRGBA.shape[1],'h':guRGBA.shape[0],'z':0.09})

# ================= 평면 미리보기 (WebGL 안 될 때) =================
flat=over(base.copy(),iconsPM)
for Ly in L['layers']:
    im=cv2.imread(OUT+Ly['file'],cv2.IMREAD_UNCHANGED); flat=over(flat,premul(place(im,Ly['x'],Ly['y'])))
cv2.imwrite(OUT+'y2k.jpg',flat[...,:3],[cv2.IMWRITE_JPEG_QUALITY,90])
json.dump(L,open(OUT+'layers.json','w'))
p=OUT+'index.html'
if os.path.exists(p):
    s_=open(p,encoding='utf-8').read(); a=s_.index("const LAY="); b=s_.index(";\n",a)
    open(p,'w',encoding='utf-8').write(s_[:a]+"const LAY="+json.dumps(L)+s_[b:]); print('index.html LAY updated')
print(json.dumps(L)[:600])
