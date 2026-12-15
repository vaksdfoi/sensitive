# -*- coding: utf-8 -*-
"""
카드 레이어 다시 만들기 (프로젝트 루트에서 실행: python src/export.py)
입력: src/uploads/, src/intermediate/  ->  출력: site/ 의 base.jpg, person.png, title.png,
      sensitive.png, camera.png, snap.jpg, y2k.jpg, ic/*.png, layers.json
실행 후 python src/embed_layers.py 로 layers.json 을 site/index.html 에 다시 넣어야 함.
필요: pip install opencv-python numpy cairocffi  (+ cairo 라이브러리)
글꼴(시스템 설치 필요): Archivo Black, Anonymous Pro, Noto Sans CJK JP, Audiowide(src/fonts)
"""
import cairocffi as cairo, numpy as np, cv2, math, random
W,H=1080,1440
random.seed(3)
def surf():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); return s,cairo.Context(s)
def arr(s): return np.ndarray((H,W,4),np.uint8,s.get_data()).copy()
def over(dst,src):
    sa=src[...,3:4].astype(np.float32)/255
    return (src.astype(np.float32)+dst.astype(np.float32)*(1-sa)).clip(0,255).astype(np.uint8)
def screen_add(dst,rgb,amt):  # rgb float 0..255 (H,W,3), amt (H,W)
    d=dst[...,:3].astype(np.float32); a=amt[...,None]
    o=255-(255-d)*(255-rgb*a)/255
    out=dst.copy(); out[...,:3]=o.clip(0,255).astype(np.uint8); return out
def premul(b):
    a=b[...,3:4].astype(np.float32)/255; o=b.astype(np.float32); o[...,:3]*=a; return o.astype(np.uint8)
def place(img,X,Y):
    out=np.zeros((H,W,img.shape[2]),img.dtype); h,w=img.shape[:2]
    x0,y0=max(X,0),max(Y,0); x1,y1=min(X+w,W),min(Y+h,H)
    if x1>x0 and y1>y0: out[y0:y1,x0:x1]=img[y0-Y:y1-Y,x0-X:x1-X]
    return out

def make3d(ic,depth,dx=0.55,dy=1.0):
    h0,w0=ic.shape[:2]; P=int(depth*1.2)+6
    cv_=np.zeros((h0+P*2,w0+P*2,4),np.uint8); cv_[P:P+h0,P:P+w0]=ic
    Hh,Ww=cv_.shape[:2]
    a=cv_[...,3].astype(np.float32)/255; rgb=cv_[...,:3].astype(np.float32)
    # spread edge colours outward for side walls
    pre=cv2.GaussianBlur(rgb*a[...,None],(0,0),3); aw=cv2.GaussianBlur(a,(0,0),3)[...,None]
    sidecol=np.where(aw>1e-3,pre/np.maximum(aw,1e-3),0)
    out=np.zeros((Hh,Ww,4),np.float32)
    def lay(c,al):
        A=al[...,None]; ho=out[...,3:4]; oa=A+ho*(1-A)
        out[...,:3]=np.where(oa>1e-4,(c*A+out[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); out[...,3:4]=oa
    D=max(2,int(depth))
    for k in range(D,0,-1):
        M=np.float32([[1,0,k*dx],[0,1,k*dy]])
        ak=cv2.warpAffine(a,M,(Ww,Hh),flags=cv2.INTER_LINEAR)
        ck=cv2.warpAffine(sidecol,M,(Ww,Hh),flags=cv2.INTER_LINEAR)
        f=0.42+0.38*(1-k/D)
        lay(ck*f+np.array([40,10,0],np.float32)*(1-f)*0.5,np.clip(ak*1.4,0,1)*(a.max()>0))
    g=cv2.GaussianBlur(a,(0,0),2.2)
    gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)
    sh=np.clip((gx+gy)*0.9,-1,1)
    front=np.clip(rgb+sh[...,None]*70,0,255)
    lay(front,a)
    return np.dstack([out[...,:3],out[...,3]*255]).clip(0,255).astype(np.uint8)

def hexc(h): return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))

# ===== background: user image (cover crop) =====
bgi=cv2.imread('src/uploads/bg_water_blue_card.png')
kb=max(W/bgi.shape[1],H/bgi.shape[0]); bgs=cv2.resize(bgi,None,fx=kb,fy=kb,interpolation=cv2.INTER_CUBIC)
ox=(bgs.shape[1]-W)//2; oy=(bgs.shape[0]-H)//2
bg=np.dstack([bgs[oy:oy+H,ox:ox+W],np.full((H,W),255,np.uint8)])

# ===== chrome blobs (numpy) =====
def chrome_blob(circles, tint=(1,1,1)):
    F=np.zeros((H,W),np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for (x,y,r) in circles: F+=r*r/((xx-x)**2+(yy-y)**2+1)
    mask=(F>1).astype(np.uint8)
    if mask.sum()==0: return np.zeros((H,W,4),np.uint8)
    R=max(r for _,_,r in circles)
    h=np.sqrt(np.clip(1-1/np.maximum(F,1e-3),0,1))*R*1.4
    h=cv2.GaussianBlur(h,(0,0),R*0.12)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=5)/48; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=5)/48
    n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    ny=n[...,1]; nx=n[...,0]
    # env: sky (bright) at ny<0 (up), dark horizon band, light ground
    t=ny*1.0
    v=np.interp(t,[-1,-.45,-.1,0.02,.15,.5,1],[1.0,.97,.72,.18,.42,.82,.6])
    v=v+0.12*np.cos(nx*4)
    col=np.dstack([v*0.92*tint[2]+0.08*np.clip(nx,0,1),v*0.95*tint[1],v*1.0*tint[0]])  # BGR, slight blue
    # iridescent fresnel rim
    fr=(1-n[...,2])**3
    irid=np.dstack([0.5+0.5*np.sin(nx*6+1),0.5+0.5*np.sin(nx*6+3),0.5+0.5*np.sin(nx*6+5)])
    col=col*(1-fr[...,None]*.5)+irid*fr[...,None]*.5
    # specular
    L=np.array([-.45,-.6,.66]); L/=np.linalg.norm(L)
    sp=np.clip((n*L).sum(2),0,1)**60
    col=np.clip(col+sp[...,None]*.9,0,1)
    a=cv2.GaussianBlur(mask.astype(np.float32),(3,3),0)
    out=np.zeros((H,W,4),np.uint8); out[...,:3]=(col*255*a[...,None]).astype(np.uint8); out[...,3]=(a*255).astype(np.uint8)
    return out
blob1=chrome_blob([(915,640,52),(960,700,38),(880,705,30)])
blob2=chrome_blob([(90,640,44),(60,710,30),(140,700,24)])
#blob3=chrome_blob([(860,1010,26),(905,990,18)])

# chrome stars (cairo)
def star_path(c,x,y,R,r,rot=0,n=5,round_=0.28):
    pts=[]
    for i in range(2*n):
        rad=R if i%2==0 else r; a=rot-math.pi/2+i*math.pi/n; pts.append((x+rad*math.cos(a),y+rad*math.sin(a)))
    mm=len(pts)
    def lerp(p,q,t): return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
    c.move_to(*lerp(pts[0],pts[1],round_))
    for i in range(mm):
        p=pts[(i+1)%mm]; a1=lerp(p,pts[i],round_); a2=lerp(p,pts[(i+2)%mm],round_)
        c.line_to(*a1); c.curve_to(p[0],p[1],p[0],p[1],*a2)
    c.close_path()
def chrome_star(c,x,y,R,rot,n=5,inner=.5):
    c.save(); star_path(c,x+8,y+14,R,R*inner,rot,n); c.set_source_rgba(.15,.2,.45,.22); c.fill(); c.restore()
    star_path(c,x,y,R,R*inner,rot,n)
    lg=cairo.LinearGradient(x-R,y-R,x+R*.7,y+R)
    for t,v in [(0,.98),(.22,.8),(.42,.42),(.5,.95),(.62,.6),(.8,.3),(1,.85)]: lg.add_color_stop_rgb(t,v*.97,v*.99,min(1,v*1.08))
    c.set_source(lg); c.fill_preserve(); c.set_line_width(R*.04); c.set_source_rgba(.2,.25,.4,.5); c.stroke()
    star_path(c,x-R*.06,y-R*.08,R*.6,R*.6*inner*.6,rot,n)
    lg2=cairo.LinearGradient(x-R*.5,y-R*.6,x+R*.4,y+R*.5)
    lg2.add_color_stop_rgba(0,1,1,1,.95); lg2.add_color_stop_rgba(.55,.68,.74,.86,.6); lg2.add_color_stop_rgba(1,.95,.97,1,.9)
    c.set_source(lg2); c.fill()
    c.save(); c.translate(x-R*.28,y-R*.38); c.rotate(-.6); c.scale(R*.2,R*.07); c.arc(0,0,1,0,2*math.pi); c.restore(); c.set_source_rgba(1,1,1,.95); c.fill()
def sparkle(c,x,y,R,col=(1,1,1)):
    rg=cairo.RadialGradient(x,y,0,x,y,R*1.3); rg.add_color_stop_rgba(0,*col,.75); rg.add_color_stop_rgba(1,*col,0)
    c.set_source(rg); c.arc(x,y,R*1.3,0,2*math.pi); c.fill()
    w=R*.15
    c.move_to(x,y-R); c.curve_to(x+w*.4,y-w,x+w,y-w*.4,x+R,y); c.curve_to(x+w,y+w*.4,x+w*.4,y+w,x,y+R)
    c.curve_to(x-w*.4,y+w,x-w,y+w*.4,x-R,y); c.curve_to(x-w,y-w*.4,x-w*.4,y-w,x,y-R); c.close_path(); c.set_source_rgb(*col); c.fill()
s,c=surf()
for (x,y,R,col) in [(560,70,24,(1,1,1)),(700,90,20,(.85,.95,1)),(990,470,30,(1,1,1)),(40,560,22,(1,.85,.97)),(990,860,20,(1,1,1)),(250,820,18,(1,1,1)),(640,300,16,(1,1,1))]: sparkle(c,x,y,R,col)
backdecor=arr(s)
# chrome star photo copies
stp=cv2.imread('src/intermediate/stars.png',cv2.IMREAD_UNCHANGED)
ysS,xsS=np.where(stp[...,3]>20); stp=stp[ysS.min():ysS.max()+1,xsS.min():xsS.max()+1]
def star_copy(size,X,Y,ang):
    k_=size/max(stp.shape[:2]); im_=cv2.resize(stp,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA)
    h0,w0=im_.shape[:2]; Mr=cv2.getRotationMatrix2D((w0/2,h0/2),ang,1)
    im_=cv2.warpAffine(im_,Mr,(w0,h0),borderValue=(0,0,0,0))
    return place(im_,X,Y)
starsA=star_copy(210,780,410,-12)
starsB=star_copy(120,60,380,18)


# ===== CANON top-left + japanese =====
s,c=surf()
c.select_font_face("Archivo Black",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL)
c.set_font_size(100)
xb_,yb_,tw_,th_,xa_,ya_=c.text_extents("CANON")
k=380/tw_; c.set_font_size(100*k)
xb_,yb_,tw_,th_,xa_,ya_=c.text_extents("CANON")
CX0,CY0=30,40
c.move_to(CX0-xb_,CY0-yb_); c.text_path("CANON"); c.set_source_rgb(1,1,1); c.fill()
cm=arr(s)[...,3].astype(np.float32)/255
so_,co_=surf(); co_.select_font_face("Archivo Black",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); co_.set_font_size(100*k)
co_.move_to(CX0-xb_,CY0-yb_); co_.text_path("CANON"); co_.set_line_join(cairo.LINE_JOIN_ROUND); co_.set_line_width(9); co_.set_source_rgb(1,1,1); co_.stroke()
cmo=arr(so_)[...,3].astype(np.float32)/255
cth=th_
s2,c2=surf()
c2.select_font_face("Noto Sans CJK JP",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
c2.set_font_size(40)
jt="敏感なカメラ"
e=c2.text_extents(jt); c2.move_to(CX0-e[0]+4,CY0+cth+7-e[1]); c2.text_path(jt)
c2.set_line_join(cairo.LINE_JOIN_ROUND); c2.set_line_width(6); c2.set_source_rgb(*hexc('#1a2f8f')); c2.stroke_preserve(); c2.set_source_rgb(1,1,1); c2.fill()
print('jp box', CX0, CY0+cth+7, e[2], e[3])
jp=arr(s2)
# soft shadow for jp
jps=cv2.GaussianBlur(np.roll(np.roll(jp[...,3],6,0),3,1),(0,0),4)

# ===== person (big, back) =====
per=cv2.imread('src/intermediate/person_final2.png',cv2.IMREAD_UNCHANGED)
ys,xs=np.where(per[...,3]>128); top=ys.min(); cx=(xs.min()+xs.max())/2
PS=1.1
perS=cv2.resize(per,None,fx=PS,fy=PS,interpolation=cv2.INTER_CUBIC)
PX=int(500-cx*PS); PY=int(255-top*PS)
perL=place(perS,PX,PY)
pa=perL[...,3]
dil=cv2.dilate(pa,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
dil=cv2.GaussianBlur(dil,(5,5),0)
outline=np.zeros((H,W,4),np.uint8); outline[...,:3]=255; outline[...,3]=dil
# outer iridescent glow
gl=cv2.GaussianBlur(dil,(0,0),16).astype(np.float32)/255
yy,xx=np.mgrid[0:H,0:W]
hue=np.dstack([0.5+0.5*np.sin(yy/90+0),0.5+0.5*np.sin(yy/90+2.1),0.5+0.5*np.sin(yy/90+4.2)])*255
perShadow=cv2.GaussianBlur(dil,(0,0),20); perShadow=np.roll(np.roll(perShadow,26,0),18,1)
psh=np.zeros((H,W,4),np.uint8); psh[...,0]=90; psh[...,1]=20; psh[...,2]=10; psh[...,3]=(perShadow*.4).astype(np.uint8)

# ===== 3D rounded futuristic SENSITIVE! (no outline) =====
BW=58
s,c=surf()
c.select_font_face("Audiowide",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL)
txt="SENSITIVE!"; c.set_font_size(100)
xb_,yb_,tw_,th_,xa_,ya_=c.text_extents(txt)
FS=100*(W-2*BW-150)/tw_; c.set_font_size(FS)
xb_,yb_,tw_,th_,xa_,ya_=c.text_extents(txt)
CY=1045; DX,DY=0.55,1.0; D=30
tx0=(W-tw_)/2-xb_-D*DX/2; ty0=CY-th_/2-D*DY/2
c.move_to(tx0,ty0-yb_); c.text_path(txt); c.set_source_rgb(1,1,1); c.fill()
front=arr(s)[...,3].astype(np.float32)/255
print('FS',FS,'tw',tw_,'th',th_)
cap=np.zeros((H,W,4),np.float32)
def lay(rgb,alpha):
    a=alpha[...,None]; ho=cap[...,3:4]; outA=a+ho*(1-a)
    cap[...,:3]=np.where(outA>1e-4,(rgb*a+cap[...,:3]*ho*(1-a))/np.maximum(outA,1e-4),0); cap[...,3:4]=outA
nearC=np.array([228,198,184],np.float32)   # BGR light lavender-silver
farC=np.array([120,52,36],np.float32)      # BGR deep navy
t=(xx*0.55+yy*1.1)/300.0
stops=np.array([[255,190,240],[170,245,255],[225,255,175],[200,190,255],[255,190,240]],np.float32)
def iridf(tt):
    tt=(tt%1.0)*(len(stops)-1); i0=np.floor(tt).astype(int); fr=(tt-i0)[...,None]
    return (stops[i0]*(1-fr)+stops[np.minimum(i0+1,len(stops)-1)]*fr)[...,::-1]
irid=iridf(t)
for kk in range(D,0,-1):
    M=np.float32([[1,0,kk*DX],[0,1,kk*DY]])
    mk=cv2.warpAffine(front,M,(W,H),flags=cv2.INTER_LINEAR)
    dep=kk/D
    col=nearC*(1-dep)+farC*dep
    col=col*0.88+irid*0.12
    lay(np.broadcast_to(col,(H,W,3)) if col.ndim==1 else col,mk)
# front chrome face
yy0=ty0; yy1=ty0+th_
v=np.clip((yy-yy0)/th_,0,1)
lut_t=[0,.38,.48,.52,.75,1]; lut_v=[1.0,.9,.58,.8,.97,1.0]
lum=np.interp(v,lut_t,lut_v)
chrome=np.dstack([lum*255*1.0,lum*255*0.97,lum*255*0.95])
frontRGB=chrome*0.78+irid*0.22*lum[...,None]
# soft inner bevel highlight near top edges
er=cv2.erode(front,np.ones((5,5),np.uint8)); bev=np.clip(front-np.roll(er,3,0),0,1)
frontRGB=frontRGB*(1-bev[...,None]*.5)+255*bev[...,None]*.5
lay(frontRGB,front)
capA=cap[...,3]
# ===== camera (small, front) =====
cam=cv2.imread('src/intermediate/camera.png',cv2.IMREAD_UNCHANGED)
scr=np.load('src/intermediate/screen.npy')
orig=cv2.imread('src/uploads/person_original.jpg')
# LCD: viewing chrome stars + Y2K scene with camera OSD
sy,sx=np.where(scr); x0,y0,x1,y1=sx.min(),sy.min(),sx.max(),sy.max()
hh,ww=y1-y0+1,x1-x0+1
U=3; LW,LH=ww*U,hh*U
ls=cairo.ImageSurface(cairo.FORMAT_ARGB32,LW,LH); lc=cairo.Context(ls)
g1=cairo.LinearGradient(0,0,LW,LH)
for t_,col in [(0,'#ffb8ec'),(.35,'#d6c4ff'),(.7,'#a9e9ff'),(1,'#e6ffb0')]: g1.add_color_stop_rgb(t_,*hexc(col))
lc.set_source(g1); lc.paint()
rg=cairo.RadialGradient(LW*.5,LH*.5,0,LW*.5,LH*.5,LW*.55); rg.add_color_stop_rgba(0,1,1,1,.7); rg.add_color_stop_rgba(1,1,1,1,0); lc.set_source(rg); lc.paint()
# halftone grid floor
lc.set_line_width(2); lc.set_source_rgba(1,1,1,.55)
for i in range(-10,11):
    lc.move_to(LW/2+i*40,LH*.62); lc.line_to(LW/2+i*170,LH); lc.stroke()
for k_ in range(1,7):
    yv=LH*.62+LH*.38*(k_/6)**1.8; lc.move_to(0,yv); lc.line_to(LW,yv); lc.stroke()
# bubbles
for (bx,by,br) in [(LW*.12,LH*.3,38),(LW*.86,LH*.22,30),(LW*.9,LH*.72,22),(LW*.2,LH*.78,18)]:
    rb=cairo.RadialGradient(bx-br*.3,by-br*.35,br*.05,bx,by,br)
    rb.add_color_stop_rgba(0,1,1,1,.6); rb.add_color_stop_rgba(.75,.9,.9,1,.15); rb.add_color_stop_rgba(1,1,1,1,.85)
    lc.set_source(rb); lc.arc(bx,by,br,0,2*math.pi); lc.fill()
_gy,_gx=np.mgrid[0:LH,0:LW].astype(np.float32)
_t=(_gy/LH)[...,None]
_lime=np.array([110,255,235],np.float32)*(1-_t)+np.array([25,240,215],np.float32)*_t   # shirt lime (BGR)
_r=np.sqrt(((_gx-LW/2)/(LW*.6))**2+((_gy-LH/2)/(LH*.6))**2)
_lime=_lime+np.clip(1-_r,0,1)[...,None]*np.array([60,15,10],np.float32)
lbg=np.dstack([_lime.clip(0,255).astype(np.uint8),np.full((LH,LW),255,np.uint8)])
# stars photo
st=cv2.imread('src/intermediate/icons/i43.png',cv2.IMREAD_UNCHANGED)
ysS,xsS=np.where(st[...,3]>20); st=st[ysS.min():ysS.max()+1,xsS.min():xsS.max()+1]
k_s=(LH*0.66)/st.shape[0]; stS=cv2.resize(st,None,fx=k_s,fy=k_s,interpolation=cv2.INTER_AREA); stS=make3d(stS,LH*0.05)
sxp=(LW-stS.shape[1])//2; syp=max(0,int(LH*0.5-stS.shape[0]/2))
lcd=lbg.astype(np.float32)
# star shadow
sha=np.zeros((LH,LW),np.float32); sha[syp:syp+stS.shape[0],sxp:sxp+stS.shape[1]]=stS[...,3]/255
sha=cv2.GaussianBlur(np.roll(np.roll(sha,18,0),12,1),(0,0),14)*0.35
lcd[...,:3]=lcd[...,:3]*(1-sha[...,None])+np.array([120,40,90],np.float32)*sha[...,None]
reg_=lcd[syp:syp+stS.shape[0],sxp:sxp+stS.shape[1],:3]; al=stS[...,3:4].astype(np.float32)/255
reg_[:]=reg_*(1-al)+stS[...,:3].astype(np.float32)*al
lcd=lcd.clip(0,255).astype(np.uint8)
# OSD overlay
os_=cairo.ImageSurface(cairo.FORMAT_ARGB32,LW,LH); oc=cairo.Context(os_)
oc.set_source_rgb(1,1,1); oc.set_line_width(6); oc.set_line_cap(cairo.LINE_CAP_ROUND)
fw,fh=LW*.3,LH*.36; fx,fy=LW/2-fw/2,LH/2-fh/2; L_=40
for (px_,py_,dx_,dy_) in [(fx,fy,1,1),(fx+fw,fy,-1,1),(fx,fy+fh,1,-1),(fx+fw,fy+fh,-1,-1)]:
    oc.move_to(px_,py_+dy_*L_); oc.line_to(px_,py_); oc.line_to(px_+dx_*L_,py_); oc.stroke()
oc.select_font_face("Audiowide",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); oc.set_font_size(48)
def otext(t,x,y):
    oc.move_to(x+3,y+3); oc.set_source_rgba(.1,.15,.4,.55); oc.show_text(t)
    oc.move_to(x,y); oc.set_source_rgb(1,1,1); oc.show_text(t)
# AUTO box
oc.set_line_width(5); oc.rectangle(40,34,170,66); oc.set_source_rgb(1,1,1); oc.stroke()
otext("AUTO",52,86)
# battery
bx_,by_=LW-180,38
oc.set_line_width(5); oc.rectangle(bx_,by_,118,56); oc.stroke(); oc.rectangle(bx_+118,by_+16,12,24); oc.fill()
for i in range(3): oc.rectangle(bx_+12+i*35,by_+11,26,34); oc.fill()
oc.set_font_size(44); otext("[ 36 ]",40,LH-40)
oc.set_font_size(38); otext("2003.12.15",LW-300,LH-42)
oc.set_font_size(40); otext("✦ STAR",LW/2-90,LH*.16+0) if False else None
osd=np.ndarray((LH,LW,4),np.uint8,os_.get_data()).copy()
a_=osd[...,3:4].astype(np.float32)/255
lcdF=(lcd[...,:3].astype(np.float32)*(1-a_)+osd[...,:3].astype(np.float32)).clip(0,255)
base=cv2.resize(lcdF,(ww,hh),interpolation=cv2.INTER_AREA)
# LCD feel: scanlines, glass reflection, edge vignette
gy_,gx_=np.mgrid[0:hh,0:ww].astype(np.float32)
base*=np.where((gy_%3)<1,0.92,1.0)[...,None]
band=np.exp(-((gx_*0.55+gy_-hh*0.25)/(hh*0.14))**2)*0.22
base=base*(1-band[...,None])+255*band[...,None]
vig=np.clip(np.minimum(np.minimum(gx_,ww-gx_),np.minimum(gy_,hh-gy_))/12,0,1)
base*=(0.6+0.4*vig)[...,None]
camF=cam.copy()
reg=camF[y0:y1+1,x0:x1+1]; m=scr[y0:y1+1,x0:x1+1]
reg[...,:3][m]=base.clip(0,255).astype(np.uint8)[m]; reg[...,3][m]=255
CS=0.6
camS=cv2.resize(camF,None,fx=CS,fy=CS,interpolation=cv2.INTER_AREA)
ang=8
h_,w_=camS.shape[:2]; M=cv2.getRotationMatrix2D((w_/2,h_/2),ang,1)
camR=cv2.warpAffine(camS,M,(w_,h_),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
camL=place(camR,548,1440-h_+195)
csh=cv2.GaussianBlur(camL[...,3],(0,0),16); csh=np.roll(np.roll(csh,26,0),16,1)
camSh=np.zeros((H,W,4),np.uint8); camSh[...,0]=110; camSh[...,1]=45; camSh[...,2]=25; camSh[...,3]=(csh*.5).astype(np.uint8)

# front sparkles
s,c=surf()
for (x,y,R) in [(110,980,30),(950,860,26),(640,1060,18),(470,770,14)]: sparkle(c,x,y,R)
front=arr(s)


# ===== icons (no chrome stars) =====
IC='src/intermediate/icons/'
layout=[('i01',858,64,150,-18),('i14',968,236,128,14),('i43',915,548,176,-12),('i22',935,862,134,18),
 ('cd',62,372,162,0),('i31',140,742,204,-9),('headphones',98,1288,186,15)]
iconL=np.zeros((H,W,4),np.uint8); iconSh=[]
for name,x,y,size,ang in layout:
    ic=cv2.imread(IC+name+'.png',cv2.IMREAD_UNCHANGED)
    k_=size/max(ic.shape[:2]); ic=cv2.resize(ic,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA)
    h0,w0=ic.shape[:2]; D_=int(np.hypot(h0,w0))+4
    padd=np.zeros((D_,D_,4),np.uint8); padd[(D_-h0)//2:(D_-h0)//2+h0,(D_-w0)//2:(D_-w0)//2+w0]=ic
    Mr=cv2.getRotationMatrix2D((D_/2,D_/2),ang,1); padd=cv2.warpAffine(padd,Mr,(D_,D_),borderValue=(0,0,0,0))
    ys_,xs_=np.where(padd[...,3]>3); padd=padd[ys_.min():ys_.max()+1,xs_.min():xs_.max()+1]
    p3=make3d(padd,size*0.09)
    # contact shadow
    shA=np.zeros(p3.shape[:2],np.float32)
    iconSh.append((cv2.GaussianBlur(p3[...,3],(0,0),size*0.06),int(x-p3.shape[1]/2)+int(size*0.07),int(y-p3.shape[0]/2)+int(size*0.1)))
    iconL=over(iconL,premul(place(p3,int(x-p3.shape[1]/2),int(y-p3.shape[0]/2))))


# =================== LAYER EXPORT ===================
import json, os
OUT='site/'
os.makedirs(OUT,exist_ok=True)
def straight(pm):  # premultiplied uint8 BGRA -> straight
    a=pm[...,3:4].astype(np.float32)/255; o=pm.astype(np.float32)
    o[...,:3]=np.where(a>0,o[...,:3]/np.maximum(a,1e-4),0); return o.clip(0,255).astype(np.uint8)
def crop_alpha(rgba,pad=2,th=10):
    ys,xs=np.where(rgba[...,3]>th); y0,y1,x0,x1=max(ys.min()-pad,0),ys.max()+pad+1,max(xs.min()-pad,0),xs.max()+pad+1
    return rgba[y0:y1,x0:x1],(int(x0),int(y0))
def place2(img,X,Y,HH,WW):
    out=np.zeros((HH,WW,img.shape[2]),img.dtype); h,w=img.shape[:2]
    x0,y0=max(X,0),max(Y,0); x1,y1=min(X+w,WW),min(Y+h,HH)
    if x1>x0 and y1>y0: out[y0:y1,x0:x1]=img[y0-Y:y1-Y,x0-X:x1-X]
    return out
def over_g(dst,src):
    sa=src[...,3:4].astype(np.float32)/255
    return (src.astype(np.float32)+dst.astype(np.float32)*(1-sa)).clip(0,255).astype(np.uint8)
L={'W':W,'H':H,'layers':[],'icons':[]}

# ---- person (pop-out, bigger) on extended canvas ----
TOP=220; H2=H+TOP
PS2=1.3
perS2=cv2.resize(per,None,fx=PS2,fy=PS2,interpolation=cv2.INTER_CUBIC)
PX2=int(530-cx*PS2); PY2=int(-120-top*PS2)+TOP
perB=place2(perS2,PX2,PY2,H2,W)
paB=perB[...,3]
dilB=cv2.GaussianBlur(cv2.dilate(paB,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(5,5),0)
outB=np.zeros((H2,W,4),np.uint8); outB[...,:3]=255; outB[...,3]=dilB
personPM=over_g(premul(outB),premul(perB))
personRGBA,(px0,py0)=crop_alpha(straight(personPM))
cv2.imwrite(OUT+'person.png',personRGBA)
L['layers'].append({'id':'person','file':'person.png','x':px0,'y':py0-TOP,'w':personRGBA.shape[1],'h':personRGBA.shape[0],'z':0.05})
# person shadow (onto base, card area only)
shB=cv2.GaussianBlur(dilB,(0,0),20); shB=np.roll(np.roll(shB,30,0),20,1)[TOP:TOP+H]
pshB=np.zeros((H,W,4),np.uint8); pshB[...,0]=90; pshB[...,1]=30; pshB[...,2]=20; pshB[...,3]=(shB*.45).astype(np.uint8)

# ---- base ----
img=bg.copy()
img=over(img,premul(pshB))
s,c=surf()
c.rectangle(W-BW,0,BW,H); c.set_source_rgb(1,1,1); c.fill()
c.select_font_face("Audiowide",cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_NORMAL); c.set_font_size(34)
vt="CANON  IXY  DIGITAL  50"; e=c.text_extents(vt)
c.save(); c.translate(W-BW/2,H/2); c.rotate(math.pi/2); c.move_to(-e[2]/2-e[0],-e[1]-e[3]/2); c.set_source_rgb(*hexc('#1747d6')); c.show_text(vt); c.restore()
bars=arr(s)
bsh=np.zeros((H,W),np.float32); bsh[:,W-BW:]=1; bsh=cv2.GaussianBlur(bsh,(0,0),10)*0.35; bsh[:,W-BW:]=0
d=img[...,:3].astype(np.float32); img[...,:3]=(d*(1-bsh[...,None])+np.array([90,25,8],np.float32)*bsh[...,None]).astype(np.uint8)
img=over(img,bars)
cv2.imwrite(OUT+'base.jpg',img[...,:3],[cv2.IMWRITE_JPEG_QUALITY,92])
# ---- title layer (CANON + JP), above person ----
T=np.zeros((H,W,4),np.float32)
def layT(col,al):
    global T
    A=al[...,None]; ho=T[...,3:4]; oa=A+ho*(1-A)
    T[...,:3]=np.where(oa>1e-4,(np.broadcast_to(col,(H,W,3))*A+T[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); T[...,3:4]=oa
csh2=cv2.GaussianBlur(np.roll(np.roll(cm,12,0),6,1),(0,0),7)*0.45
layT(np.array([70,20,5],np.float32),csh2)
layT(np.array([90,255,60],np.float32),np.clip(cv2.GaussianBlur(cm,(0,0),12)*0.45,0,1))
grad=np.clip((yy-CY0)/max(1,cth),0,1)[...,None]
gcol=np.array([170,255,120],np.float32)*(1-grad)+np.array([40,215,30],np.float32)*grad
edgeC=np.clip(cm-cv2.erode(cm,np.ones((5,5),np.uint8)),0,1)
gcol=gcol*(1-edgeC[...,None]*.6)+np.array([225,255,215],np.float32)*edgeC[...,None]*.6
layT(np.array([143,47,26],np.float32),cmo)
layT(gcol,cm)
layT(np.array([70,20,5],np.float32),jps.astype(np.float32)/255*.45)
jpa=jp[...,3].astype(np.float32)/255
layT(np.where(jpa[...,None]>0,jp[...,:3].astype(np.float32)/np.maximum(jpa[...,None],1e-3),0),jpa)
titleRGBA=np.dstack([T[...,:3],T[...,3]*255]).clip(0,255).astype(np.uint8)
titleRGBA,(tx0_,ty0_)=crop_alpha(titleRGBA)
cv2.imwrite(OUT+'title.png',titleRGBA)
L['layers'].append({'id':'title','file':'title.png','x':tx0_,'y':ty0_,'w':titleRGBA.shape[1],'h':titleRGBA.shape[0],'z':0.07})
base=img.copy()

# ---- SENSITIVE layer (with its own shadow) ----
shm=cv2.GaussianBlur(np.roll(np.roll(capA,16,0),8,1),(0,0),9)*0.5
sl=np.zeros((H,W,4),np.float32); sl[...,0]=90; sl[...,1]=25; sl[...,2]=8; sl[...,3]=shm
A1=cap[...,3:4]; A0=sl[...,3:4]; oa=A1+A0*(1-A1)
rgb=np.where(oa>1e-4,(cap[...,:3]*A1+sl[...,:3]*A0*(1-A1))/np.maximum(oa,1e-4),0)
sensRGBA=np.dstack([rgb,oa*255]).clip(0,255).astype(np.uint8)
sensRGBA,(sx0_,sy0_)=crop_alpha(sensRGBA)
# --- replaced by user's pink bubble SENSITIVE graphic ---
_sn=cv2.imread('src/intermediate/sens_new.png',cv2.IMREAD_UNCHANGED)
_k=(W-BW-60)/_sn.shape[1]; _sn=cv2.resize(_sn,None,fx=_k,fy=_k,interpolation=cv2.INTER_AREA)
_P=24; _cv=np.zeros((_sn.shape[0]+2*_P,_sn.shape[1]+2*_P,4),np.uint8); _cv[_P:_P+_sn.shape[0],_P:_P+_sn.shape[1]]=_sn
_sh=cv2.GaussianBlur(np.roll(np.roll(_cv[...,3],12,0),7,1),(0,0),8).astype(np.float32)/255*0.35
_shl=np.zeros_like(_cv); _shl[...,0]=90; _shl[...,1]=25; _shl[...,2]=40; _shl[...,3]=(_sh*255).astype(np.uint8)
sensRGBA=straight(over_g(premul(_shl),premul(_cv)))
sx0_=int((W-BW)/2-sensRGBA.shape[1]/2); sy0_=int(1045-(_P+0.545*_sn.shape[0]))
cv2.imwrite(OUT+'sensitive.png',sensRGBA)
L['layers'].append({'id':'sensitive','file':'sensitive.png','x':sx0_,'y':sy0_,'w':sensRGBA.shape[1],'h':sensRGBA.shape[0],'z':0.09})

# ---- camera layer (with shadow) ----
camPM=over_g(premul(camSh),premul(camL))
camRGBA,(cx0_,cy0_)=crop_alpha(straight(camPM))
cv2.imwrite(OUT+'camera.png',camRGBA)
L['layers'].append({'id':'camera','file':'camera.png','x':cx0_,'y':cy0_,'w':camRGBA.shape[1],'h':camRGBA.shape[0],'z':0.12})
# LCD quad -> center/size/angle in card px
cxL=(x0+x1)/2*CS; cyL=(y0+y1)/2*CS
pc=M@np.array([cxL,cyL,1.0]); offX,offY=548,1440-h_+195
L['lcd']={'cx':float(pc[0]+offX),'cy':float(pc[1]+offY),'w':float((x1-x0)*CS),'h':float((y1-y0)*CS),'ang':8}

# ---- icons with variants ----
def icon_render(raw,size,ang):
    k_=size/max(raw.shape[:2]); ic=cv2.resize(raw,None,fx=k_,fy=k_,interpolation=cv2.INTER_AREA)
    h0,w0=ic.shape[:2]; D_=int(np.hypot(h0,w0))+4
    padd=np.zeros((D_,D_,4),np.uint8); padd[(D_-h0)//2:(D_-h0)//2+h0,(D_-w0)//2:(D_-w0)//2+w0]=ic
    Mr=cv2.getRotationMatrix2D((D_/2,D_/2),ang,1); padd=cv2.warpAffine(padd,Mr,(D_,D_),borderValue=(0,0,0,0))
    ys_,xs_=np.where(padd[...,3]>3); padd=padd[ys_.min():ys_.max()+1,xs_.min():xs_.max()+1]
    return make3d(padd,size*0.09)
def pix(img,cx,cy,rows,ps,col):
    h=len(rows); w=len(rows[0])
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch=='#': cv2.rectangle(img,(int(cx-w*ps/2+i*ps),int(cy-h*ps/2+j*ps)),(int(cx-w*ps/2+(i+1)*ps)-1,int(cy-h*ps/2+(j+1)*ps)-1),col,-1)
def tama_variants(raw):
    out=[]
    lcd=tuple(int(v) for v in raw[88,52,:3])
    faces={
     'heart':[".##...##.","####.####","#########","#########",".#######.","..#####..","...###...","....#...."],
     'happy':["#.......#",".#.....#.","#.#...#.#","....#....","#...#...#",".#.....#.","..#####.."],
     'sleep':["......###","........#",".......#.","......###","###......","..#......","###......"],
     'wow':[".##...##.","#..#.#..#",".##...##.",".........","...###...","..#...#..","...###..."]}
    for k,rows in faces.items():
        v=raw.copy(); cv2.rectangle(v,(50,84),(120,145),lcd+(255,) if len(lcd)==3 else lcd,-1)
        v[84:146,50:121,3]=raw[84:146,50:121,3]
        pix(v,85,114,rows,6,(25,25,25,255)); out.append((k,v))
    return out
def load_variants(raw):
    out=[]; blue=tuple(int(t) for t in raw[83,40,:3]); 
    x0b,x1b,y0b,y1b=23,186,74,92; cw=(x1b-x0b)/7
    for n in (5,6,7):
        v=raw.copy()
        for i in range(4,n): cv2.rectangle(v,(int(x0b+i*cw+2),y0b+2),(int(x0b+(i+1)*cw-2),y1b-2),blue+(255,),-1)
        out.append((f'p{n}',v))
    v=out[-1][1].copy(); bgc=tuple(int(t) for t in raw[50,150,:3])
    cv2.rectangle(v,(18,40),(196,66),bgc+(255,),-1)
    cv2.putText(v,"Complete!",(22,62),cv2.FONT_HERSHEY_DUPLEX,0.78,(30,30,30,255),2,cv2.LINE_AA)
    out.append(('done',v)); return out
def alien_variants(raw):
    v=raw.copy(); hsv=cv2.cvtColor(raw[...,:3],cv2.COLOR_BGR2HSV)
    eye=(((hsv[...,1]>150)&(hsv[...,2]<235))|(hsv[...,2]<90)).astype(np.uint8)
    box=np.zeros_like(eye); box[68:130,12:68]=1; box[68:130,80:138]=1
    eye=eye*box
    n,l,st,_=cv2.connectedComponentsWithStats(eye,8)
    keep=np.zeros_like(eye)
    for i in range(1,n):
        if st[i,4]>150: keep[l==i]=1
    keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    keep=cv2.dilate(keep,np.ones((5,5),np.uint8))
    yy_,xx_=np.mgrid[0:raw.shape[0],0:raw.shape[1]]
    base=raw[...,:3].astype(np.float32)
    skin=np.array([236,222,208],np.float32)*(1-0.22*np.clip((yy_-72)/55,0,1))[...,None]
    m=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2)[...,None]
    v[...,:3]=(base*(1-m)+skin*m).astype(np.uint8)
    cv2.ellipse(v,(40,100),(22,8),28,15,165,(70,45,35,255),3,cv2.LINE_AA)
    cv2.ellipse(v,(108,100),(22,8),-28,15,165,(70,45,35,255),3,cv2.LINE_AA)
    return [('blink',v)]
VAR={'i22':tama_variants,'i31':load_variants,'i43':alien_variants}
NAMES={'i01':'butterfly','i14':'letter','i43':'alien','i22':'tama','cd':'cd','i31':'loading','headphones':'headphones'}
os.makedirs(OUT+'ic',exist_ok=True)
iconsPM=np.zeros((H,W,4),np.uint8)
for name,x,y,size,ang in layout:
    raw=cv2.imread(IC+name+'.png',cv2.IMREAD_UNCHANGED)
    p3=icon_render(raw,size,ang); nm=NAMES[name]
    cv2.imwrite(OUT+f'ic/{nm}.png',p3)
    ent={'id':nm,'file':f'ic/{nm}.png','x':int(x-p3.shape[1]/2),'y':int(y-p3.shape[0]/2),'w':p3.shape[1],'h':p3.shape[0],'z':0.03,'var':{}}
    for vk,vimg in (VAR[name](raw) if name in VAR else []):
        pv=icon_render(vimg,size,ang)
        if pv.shape!=p3.shape: pv=cv2.resize(pv,(p3.shape[1],p3.shape[0]))
        cv2.imwrite(OUT+f'ic/{nm}_{vk}.png',pv); ent['var'][vk]=f'ic/{nm}_{vk}.png'
    L['icons'].append(ent)
    iconsPM=over(iconsPM,premul(place(p3,ent['x'],ent['y'])))

# ---- flattened preview (fallback + snapshot) ----
flat=base.copy()
flat=over(flat,iconsPM)
flat=over(flat,premul(place2(personRGBA,px0,py0-TOP,H,W)))
flat=over(flat,premul(place(titleRGBA,tx0_,ty0_)))
flat=over(flat,premul(place(sensRGBA,sx0_,sy0_)))
flat=over(flat,premul(place(camRGBA,cx0_,cy0_)))
cv2.imwrite(OUT+'y2k.jpg',flat[...,:3],[cv2.IMWRITE_JPEG_QUALITY,90])
cv2.imwrite('src/intermediate/flat_small.jpg',cv2.resize(flat[...,:3],(540,720)))
snap=flat[300:300+585,150:150+780,:3].copy()
snap=cv2.resize(snap,(480,360),interpolation=cv2.INTER_AREA)
cv2.putText(snap,"'03 12 15",(330,340),cv2.FONT_HERSHEY_DUPLEX,0.8,(20,120,255),2,cv2.LINE_AA)
for (px_,py_,dx_,dy_) in [(150,110,1,1),(330,110,-1,1),(150,250,1,-1),(330,250,-1,-1)]:
    cv2.line(snap,(px_,py_),(px_+dx_*24,py_),(255,255,255),3); cv2.line(snap,(px_,py_),(px_,py_+dy_*24),(255,255,255),3)
cv2.imwrite(OUT+'snap.jpg',snap,[cv2.IMWRITE_JPEG_QUALITY,88])
json.dump(L,open(OUT+'layers.json','w'))
print(json.dumps(L)[:1500])
