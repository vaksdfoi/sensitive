# -*- coding: utf-8 -*-
"""녹화 영상용 클릭 소리 만들기 (record_flow.js 가 자동 실행)
  python src/click_audio.py events.json out.wav
events.json = {"fps":30,"frames":N,"events":[[프레임,"mdown"|"mup"|"button"],...]}
소리는 파일을 가져오지 않고 여기서 직접 합성한다(무료).
  mdown/mup : 마우스 버튼 '딸깍'(누를 때 / 뗄 때, 뗄 때가 조금 작고 높음)
  button    : 화면 버튼이 눌리는 부드러운 '톡' 소리(손가락 커서일 때 뗄 때 같이 남)
소리 크기·높이는 아래 VOL 과 각 함수의 숫자로 조절."""
import sys, json, wave
import numpy as np
SR = 48000
VOL = {'mdown': .55, 'mup': .38, 'button': .32}
rng = np.random.default_rng(7)

def env(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))

def mouse(high=False):
    n = int(.045 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0)                 # 높은 소리 쪽만 남김(딸깍)
    click = noise * env(n, .0022)
    f = 3900 if high else 3200
    ping = np.sin(2 * np.pi * f * t) * env(n, .005) * .6
    body = np.sin(2 * np.pi * (230 if high else 170) * t) * env(n, .009) * .7
    s = click * .35 + ping + body
    return s / np.abs(s).max()

def button():
    n = int(.11 * SR)
    t = np.arange(n) / SR
    f = 700 + 900 * np.exp(-t / .012)                 # 높은 데서 빨리 내려오는 '톡'
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.minimum(t / .002, 1) * env(n, .028)
    s = (np.sin(ph) + .25 * np.sin(2 * ph)) * a
    return s / np.abs(s).max()

SOUNDS = {'mdown': mouse(), 'mup': mouse(True), 'button': button()}
DELAY = {'mdown': 0, 'mup': 0, 'button': .012}

def main(src, dst):
    d = json.load(open(src, encoding='utf-8'))
    fps, frames = d['fps'], d['frames']
    out = np.zeros(int((frames / fps + .5) * SR))
    for f, kind in d['events']:
        snd = SOUNDS[kind] * VOL[kind]
        i = int((f / fps + DELAY[kind]) * SR)
        j = min(len(out), i + len(snd))
        if i < len(out):
            out[i:j] += snd[:j - i]
    out = np.clip(out, -1, 1)
    pcm = (out * 32767).astype('<i2')
    st = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(dst, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())
    print('wav', dst, len(d['events']), 'events')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
