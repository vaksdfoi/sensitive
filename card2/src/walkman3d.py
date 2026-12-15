# -*- coding: utf-8 -*-
"""워크맨(NW-S615F) 누끼에 두께·둥근 모서리·광택·질감을 입힌다. 액정 영역은 손대지 않는다."""
import numpy as np, cv2

def walkman3d(wm, scr, up=2, depth=15, R=26, seed=7):
    """wm: BGRA 누끼, scr: 액정 (x,y,w,h). 반환: (새 BGRA, 앞면 원점 오프셋 P, up 배율)"""
    rng=np.random.default_rng(seed)
    wm=cv2.resize(wm,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
    depth*=up; R*=up
    sx,sy,sw,sh=[v*up for v in scr]
    h0,w0=wm.shape[:2]; P=int(depth*1.3)+8
    cv_=np.zeros((h0+2*P,w0+2*P,4),np.uint8); cv_[P:P+h0,P:P+w0]=wm
    H,W=cv_.shape[:2]
    a=cv_[...,3].astype(np.float32)/255; rgb=cv_[...,:3].astype(np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    scrM=np.zeros((H,W),np.float32); cv2.rectangle(scrM,(P+sx-1,P+sy-1),(P+sx+sw+1,P+sy+sh+1),1,-1)
    keep=1-scrM                                              # 액정 = 손대지 않음
    hsv=cv2.cvtColor(cv_[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32)
    blue=((hsv[...,0]>95)&(hsv[...,0]<135)&(hsv[...,1]>90)).astype(np.float32)*a
    silver=((hsv[...,1]<45)&(hsv[...,2]>150)).astype(np.float32)*a*keep

    # --- 질감: 파란 몸체는 미세한 알갱이(아노다이징), 은색 판은 가로 헤어라인 ---
    n1=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)
    rgb+=(n1*5*blue)[...,None]
    br=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),sigmaX=30*up,sigmaY=.5)
    br=br/ (br.std()+1e-6)
    rgb+=(br*4.5*silver)[...,None]

    # --- 둥근 모서리 높이맵 → 법선 ---
    m=(a>.5).astype(np.uint8)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5)
    t=np.clip(d/R,0,1); hgt=np.sqrt(np.clip(1-(1-t)**2,0,1))*R*.9
    hgt=cv2.GaussianBlur(hgt,(0,0),1.5*up)
    gx=cv2.Sobel(hgt,cv2.CV_32F,1,0,ksize=5)/24; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1,ksize=5)/24
    n=np.dstack([-gx,-gy,np.ones_like(hgt)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([-.5,-.65,.58]); L/=np.linalg.norm(L)
    ndl=(n*L).sum(2)
    rim=(1-t)                                                  # 가장자리일수록 1
    shade=np.clip(1+ (ndl-L[2])*1.25,.62,1.35)
    rgb*= (1+(shade-1)*keep)[...,None]
    # 정반사(광택) + 가장자리 하이라이트
    Rv=2*ndl[...,None]*n-L; spec=np.clip(Rv[...,2],0,1)**16*(rim>0.02)
    L2=np.array([.55,.45,.7]); L2/=np.linalg.norm(L2); spec2=np.clip((n*L2).sum(2),0,1)**60*(rim>0.02)
    rgb+=((spec*260+spec2*120)*keep*a)[...,None]
    # 몸체 위를 지나는 넓은 반사 띠 (액정 제외)
    band=np.exp(-(((xx*.55+yy)-(H*.30))/(H*.10))**2)*.20+np.exp(-(((xx*.55+yy)-(H*.78))/(H*.05))**2)*.10
    rgb=rgb*(1-(band*keep*a)[...,None])+255*(band*keep*a)[...,None]
    # 액정 테두리 안쪽 그림자 (유리가 살짝 들어간 느낌)
    inner=cv2.GaussianBlur(scrM,(0,0),3*up); ring=np.clip(inner-scrM,0,1)*0  # 액정 자체는 그대로
    rgb=np.clip(rgb,0,255)

    # --- 옆면 두께 (오른쪽 아래로) ---
    out=np.zeros((H,W,4),np.float32)
    def lay(c,al):
        A=al[...,None]; ho=out[...,3:4]; oa=A+ho*(1-A)
        out[...,:3]=np.where(oa>1e-4,(c*A+out[...,:3]*ho*(1-A))/np.maximum(oa,1e-4),0); out[...,3:4]=oa
    sideBase=np.array([190,72,26],np.float32)     # BGR 진한 파랑
    D=int(depth); dx,dy=.45,1.0
    for k in range(D,0,-1):
        M=np.float32([[1,0,k*dx],[0,1,k*dy]])
        ak=cv2.warpAffine(a,M,(W,H))
        f=k/D
        col=sideBase*(0.62+0.38*(1-f))
        # 옆면 중간의 광택 줄
        gl=np.exp(-((f-.35)/.10)**2)*130+np.exp(-((f-.8)/.06)**2)*40
        col=np.clip(col+gl,0,255)
        lay(np.broadcast_to(col,(H,W,3)),np.clip(ak*1.3,0,1))
    lay(rgb,a)
    res=np.dstack([out[...,:3],out[...,3]*255]).clip(0,255).astype(np.uint8)
    return res,P,up
