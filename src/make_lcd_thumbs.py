# -*- coding: utf-8 -*-
"""액정에 뜨는 '다음 카드' 작은 사진 만들기 (y2k-card 폴더에서 실행, build_linked.py 가 먼저 부름)
site/lcd_next.jpg       = 카드1 디카 액정(가로)에 뜨는 카드2 사진
card2/site/lcd_next.jpg = 카드2 워크맨 액정(세로)에 뜨는 카드1 사진"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
def thumb(card_img, W, H, out):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    bg=np.zeros((H,W,3),np.float32)
    t=(yy/H)[...,None]; bg[:]=np.array([90,30,12])*(1-t)+np.array([40,10,5])*t      # BGR 남색 그라데이션
    r=np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2); bg+=np.clip(.6-r,0,1)[...,None]*np.array([255,200,140])*.5
    c=cv2.imread(card_img); th=int(H*.84); tw=int(c.shape[1]*th/c.shape[0])
    if tw>W*.86: tw=int(W*.86); th=int(c.shape[0]*tw/c.shape[1])
    c=cv2.resize(c,(tw,th),interpolation=cv2.INTER_AREA)
    x0,y0=(W-tw)//2,(H-th)//2
    sh=np.zeros((H,W),np.float32); sh[y0+6:y0+th+6,x0+5:x0+tw+5]=1; sh=cv2.GaussianBlur(sh,(0,0),6)*.6
    bg*=(1-sh[...,None])
    b=4; bg[y0-b:y0+th+b,x0-b:x0+tw+b]=255; bg[y0:y0+th,x0:x0+tw]=c
    bg*=np.where((yy%3)<1,.93,1)[...,None]                                              # 액정 줄무늬
    band=np.exp(-((xx*.5+yy-H*.25)/(H*.16))**2)*.18; bg=bg*(1-band[...,None])+255*band[...,None]
    im=Image.fromarray(cv2.cvtColor(bg.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('Audiowide',int(H*.06))
    except Exception:
        import glob; f=ImageFont.truetype(glob.glob('/root/.fonts/Audiowide*.ttf')[0],int(H*.06))
    d.text((int(W*.04),int(H*.03)),'▶ NEXT',font=f,fill=(255,255,255)) if False else d.text((int(W*.04),int(H*.03)),'> NEXT',font=f,fill=(255,255,255))
    im.save(out,quality=90)
thumb('card2/site/y2k.jpg',536,400,'site/lcd_next.jpg')
thumb('site/y2k.jpg',372,500,'card2/site/lcd_next.jpg')
print('ok')
