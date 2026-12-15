# 새 I GIVE UP! (어두운 배경 + 빛번짐) -> 글자는 그대로, 빛번짐은 반투명으로 남기고 회색 배경만 뺌
import cv2,numpy as np
g=cv2.imread('src/uploads/giveup_text2.webp',cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)
mn=g.min(2,keepdims=True); mx=g.max(2)
emis=(g-mn)+np.clip(mn-95,0,None)                       # 회색(배경)은 0, 색 빛·흰 반짝이는 남김
ga=np.clip((emis.max(2)-30)/130,0,1)**0.9
# 글자 몸통(분홍 + 은색 테두리)은 불투명
core=((mx>150)&((mx-g.min(2))>60))|(g.min(2)>150)
core=core.astype(np.uint8); core[:300]=0; core[730:]=0
core=cv2.morphologyEx(core,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(1-core,4)
for i in range(1,n):
    if st[i,cv2.CC_STAT_AREA]<1500: core[lab==i]=1       # 글자 속 작은 구멍 채움
n,lab,st,_=cv2.connectedComponentsWithStats(core,8)
for i in range(1,n):
    if st[i,cv2.CC_STAT_AREA]<800: core[lab==i]=0
ca=cv2.GaussianBlur(core.astype(np.float32),(0,0),1.2)
a=np.maximum(ga,ca)
glowcol=np.clip(emis/np.maximum(ga[...,None],1e-3),0,255)
col=g*ca[...,None]+glowcol*(1-ca[...,None])
out=np.dstack([col,a*255]).clip(0,255).astype(np.uint8)
ys,xs=np.where(core>0); P=70; out=out[max(0,ys.min()-P):ys.max()+P,max(0,xs.min()-P):xs.max()+P]   # 글자 둘레 빛번짐만 남김
m=np.ones(out.shape[:2],np.float32); F=40
for i in range(F): w=i/F; m[i,:]*=w; m[-1-i,:]*=w; m[:,i]*=w; m[:,-1-i]*=w
out[...,3]=(out[...,3]*m).astype(np.uint8)
cv2.imwrite('src/intermediate/giveup2_cut.png',out); print(out.shape)
