# I GIVE UP! 글씨: 원본이 이미 투명 배경이라 여백만 잘라냄 -> src/intermediate/giveup_cut.png
import cv2,numpy as np
im=cv2.imread('src/uploads/giveup_text.webp',cv2.IMREAD_UNCHANGED)
ys,xs=np.where(im[...,3]>6); out=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
cv2.imwrite('src/intermediate/giveup_cut.png',out); print(out.shape)
