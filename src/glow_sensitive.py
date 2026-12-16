# -*- coding: utf-8 -*-
"""SENSITIVE 글자 뒤에 I GIVE UP 처럼 반짝이는 빛번짐을 깔아 글자 사이를 살짝 채움
  python src/glow_sensitive.py   (y2k-card 폴더에서)
입력: src/intermediate/sensitive_cut_noglow.png (cut_sensitive.py 로 사이 배경 잘라낸 것)
      src/intermediate/sens_cut/keep.npy (글자 모양)
출력: site/sensitive.png  (빛번짐 + 반짝이 별·가루 위에 글자)
조절: GROW(글자에서 얼마나 번지나 px), BLUR(부드러움), A_MAX(가장 진한 곳 불투명도), 색 C_IN/C_OUT, 별 개수 N_STAR"""
import os, numpy as np, cv2
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
GROW, BLUR, A_MAX = 13, 7, .62
C_IN, C_OUT = np.array([250, 205, 255]), np.array([255, 120, 205])   # 글자 가까이 연보라빛 흰색 → 바깥 분홍
N_STAR, N_DUST = 16, 260
rng = np.random.default_rng(11)
src = np.array(Image.open(os.path.join(H, 'intermediate', 'sensitive_cut_noglow.png'))).astype(np.float32) / 255
letters = np.load(os.path.join(H, 'intermediate', 'sens_cut', 'keep.npy')).astype(np.uint8)
h, w = letters.shape
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GROW + 1, 2 * GROW + 1))
grown = cv2.dilate(letters, k).astype(np.float32)
glow = cv2.GaussianBlur(grown, (0, 0), BLUR)
near = cv2.GaussianBlur(cv2.dilate(letters, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(np.float32), (0, 0), 4)
ga = np.clip(glow, 0, 1) ** 1.2 * A_MAX
col = C_OUT[None, None] * (1 - near[..., None]) + C_IN[None, None] * near[..., None]
layer = np.zeros((h, w, 4), np.float32)
layer[..., :3] = col / 255
layer[..., 3] = ga
def over(dst, rgb, a):
    a = a[..., None]
    oa = a + dst[..., 3:] * (1 - a)
    orgb = (rgb * a + dst[..., :3] * dst[..., 3:] * (1 - a)) / np.maximum(oa, 1e-6)
    dst[..., :3], dst[..., 3:] = orgb, oa
# 반짝이 가루(빛번짐 안쪽 가장자리에 작은 점)
ys, xs = np.where((ga > .15) & (letters == 0))
for i in rng.choice(len(xs), min(N_DUST, len(xs)), replace=False):
    x, y = xs[i], ys[i]; r = rng.uniform(.6, 1.4)
    m = np.zeros((h, w), np.float32); cv2.circle(m, (int(x), int(y)), 2, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), r) ; m = m / m.max() * rng.uniform(.5, .95)
    over(layer, np.array([1, .95, 1]) * np.ones((h, w, 3), np.float32), m)
# 하늘빛 반짝이 별(4갈래), 글자 가장자리 쪽
edge = (cv2.dilate(letters, np.ones((5, 5), np.uint8)) - letters) > 0
ys, xs = np.where(edge)
for i in rng.choice(len(xs), N_STAR, replace=False):
    x, y = int(xs[i]), int(ys[i]); L = rng.uniform(7, 15)
    m = np.zeros((h, w), np.float32)
    cv2.line(m, (int(x - L), y), (int(x + L), y), 1, 1, cv2.LINE_AA)
    cv2.line(m, (x, int(y - L)), (x, int(y + L)), 1, 1, cv2.LINE_AA)
    cv2.circle(m, (x, y), 2, 1, -1, cv2.LINE_AA)
    m = np.maximum(cv2.GaussianBlur(m, (0, 0), .8), cv2.GaussianBlur(m, (0, 0), 2.5) * .6)
    m = np.clip(m / m.max(), 0, 1) * .95
    over(layer, np.array([.82, .93, 1]) * np.ones((h, w, 3), np.float32), m)
out = layer.copy()
over(out, src[..., :3], src[..., 3])          # 원래 글자·장식을 위에
Image.fromarray(np.clip(out * 255 + .5, 0, 255).astype(np.uint8)).save(os.path.join(H, '..', 'site', 'sensitive.png'))
for name, c in [('blue', (30, 90, 210)), ('dark', (40, 40, 40))]:
    bg = Image.new('RGBA', (w, h), c + (255,)); bg.alpha_composite(Image.open(os.path.join(H, '..', 'site', 'sensitive.png')))
    bg.convert('RGB').save(os.path.join(H, 'intermediate', 'sens_cut', f'glow_{name}.jpg'))
print('ok')
