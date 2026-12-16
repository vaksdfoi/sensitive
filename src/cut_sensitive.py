# -*- coding: utf-8 -*-
"""카드1 SENSITIVE 글자 사이 보라색 배경 잘라내기 (y2k-card 폴더에서: python src/cut_sensitive.py)
원본(자르기 전) src/intermediate/sensitive_before_cut.png → src/intermediate/sensitive_cut_noglow.png (그다음 glow_sensitive.py 가 site/sensitive.png 를 만듦)
1) 글자 띠(불투명 덩어리)에서 GrabCut 으로 글자만 남김(보라 배경색 153,85,134 근처는 배경)
2) 가장자리 다듬기 + 손으로 지우는 곳(keep[...]=0 줄) + 띠 바깥 장식(별, 하트, 물방울 등)은 그대로
확인용 그림: src/intermediate/sens_cut/cut_*.jpg"""
import numpy as np, cv2
from PIL import Image
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'intermediate','sens_cut')+'/';os.makedirs(D,exist_ok=True)
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'intermediate','sensitive_before_cut.png')
im=np.array(Image.open(SRC)).astype(np.float32)
rgb=im[...,:3];a=im[...,3]
band=(a>235).astype(np.uint8)
band=cv2.morphologyEx(band,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
n,lab,stats,_=cv2.connectedComponentsWithStats(band)
big=np.argmax(stats[1:,cv2.CC_STAT_AREA])+1;band=(lab==big).astype(np.uint8)
print('band px',band.sum())
R,G,B=rgb[...,0],rgb[...,1],rgb[...,2]
mx=rgb.max(-1);mn=rgb.min(-1);sat=(mx-mn)/(mx+1e-3);lum=.3*R+.59*G+.11*B
# fill median: take dull pixels
dull=(band>0)&(lum<125)&(mx<190)
med=np.median(rgb[dull],0);print('fill median',med,dull.sum())
dist=np.linalg.norm(rgb-med,axis=-1)
Image.fromarray(np.clip(dist*2,0,255).astype(np.uint8)).save(D+'dist.png')
mask=np.full(a.shape,cv2.GC_PR_BGD,np.uint8)
mask[(band>0)&(dist>60)]=cv2.GC_PR_FGD
mask[(band>0)&((lum>185)|(mx>225))]=cv2.GC_FGD
mask[(band>0)&(dist<22)]=cv2.GC_BGD
mask[band==0]=cv2.GC_BGD
bgd=np.zeros((1,65),np.float64);fgd=np.zeros((1,65),np.float64)
img=np.ascontiguousarray(rgb[...,::-1].astype(np.uint8))
cv2.grabCut(img,mask,None,bgd,fgd,6,cv2.GC_INIT_WITH_MASK)
fg=((mask==1)|(mask==3)).astype(np.uint8)
np.save(D+'fg.npy',fg)
vis=img.copy();vis[fg==0]=(vis[fg==0]*.25+np.array([0,160,0])*.75).astype(np.uint8)
cv2.imwrite(D+'vis.jpg',vis)

# ---- 2) 다듬기 ----
im=np.array(Image.open(SRC)).astype(np.float32)
rgb=im[...,:3];a=im[...,3]/255
fg=np.load(D+'fg.npy')
n,lab,stats,_=cv2.connectedComponentsWithStats(fg)
keep=np.zeros_like(fg)
for i in range(1,n):
    if stats[i,cv2.CC_STAT_AREA]>2500: keep[lab==i]=1
print('letter comps',sum(stats[1:,cv2.CC_STAT_AREA]>2500))
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
keep=(cv2.GaussianBlur(keep.astype(np.float32),(0,0),2.2)>.5).astype(np.uint8)
n2,l2,s2,_=cv2.connectedComponentsWithStats(keep)
keep=np.isin(l2,[i for i in range(1,n2) if s2[i,4]>2500]).astype(np.uint8)
# 손으로 지우는 곳: 'SI' 밑 빛 받침, 마지막 E 오른쪽 아래 반짝이 꼬리
keep[353:,430:571]=0;keep[348:,870:]=0;keep[298:361,954:]=0
keep=(cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.5)>.5).astype(np.uint8)
np.save(D+'keep.npy',keep)
soft=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.0)
band=(im[...,3]>235).astype(np.uint8)
band=cv2.morphologyEx(band,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
nb,lb,sb,_=cv2.connectedComponentsWithStats(band);band=(lb==np.argmax(sb[1:,4])+1).astype(np.uint8)
ext=cv2.dilate(band,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(51,51)))
R,G,B=rgb[...,0],rgb[...,1],rgb[...,2]
lum=.3*R+.59*G+.11*B;mx=rgb.max(-1);mn=rgb.min(-1);sat=(mx-mn)/(mx+1e-3)
deco=np.clip((lum-175)/45,0,1)*np.clip((0.42-sat)/0.15,0,1)
newa=a.copy()
inside=ext>0
newa[inside]=np.maximum(soft[inside],a[inside]*deco[inside])
out=im.copy();out[...,3]=np.clip(newa*255,0,255)
Image.fromarray(out.astype(np.uint8)).save(os.path.join(os.path.dirname(D.rstrip('/')),'sensitive_cut_noglow.png'))
for name,col in [('dark',(40,40,40)),('green',(0,140,0)),('blue',(30,90,210))]:
    bg=Image.new('RGBA',out.shape[1::-1],col+(255,));bg.alpha_composite(Image.fromarray(out.astype(np.uint8)));bg.convert('RGB').save(D+f'cut_{name}.jpg')
