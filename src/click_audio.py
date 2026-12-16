# -*- coding: utf-8 -*-
"""녹화 영상용 클릭 소리 만들기 (record_flow.js 가 자동 실행)
  python src/click_audio.py events.json out.wav
events.json = {"fps":30,"frames":N,"events":[[프레임,"mdown"|"mup"|"button"],...]}
소리는 파일을 가져오지 않고 여기서 직접 합성한다(무료).
  mdown/mup : 마우스 버튼 '딸깍'(누를 때 / 뗄 때, 뗄 때가 조금 작고 높음)
  button    : 화면 버튼이 눌리는 부드러운 '톡' 소리(손가락 커서일 때 뗄 때 같이 남)
  error     : 에러 창이 뜰 때 '띠-동' 경고음(짧은 두 음). 한꺼번에 많이 뜨면 하나하나는 자동으로 작아짐
소리 크기·높이는 아래 VOL 과 각 함수의 숫자로 조절. 마지막에 너무 커지지 않게 부드럽게 눌러 줌(tanh)."""
import sys, json, wave
import numpy as np
SR = 48000
VOL = {'mdown': .33, 'mup': .23, 'button': .19, 'error': .26}   # 예전(처음 영상) 0.55/0.38/0.32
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

def error():
    def note(f, dur):
        n = int(dur * SR)
        t = np.arange(n) / SR
        ph = 2 * np.pi * f * t
        tri = 2 / np.pi * np.arcsin(np.sin(ph))          # 부드러운 삼각파
        a = np.minimum(t / .004, 1) * env(n, dur * .45)
        return (tri * .8 + .2 * np.sin(2 * ph)) * a
    a, b = note(659.3, .11), note(440.0, .22)
    s = np.zeros(int(.09 * SR) + len(b))
    s[:len(a)] += a
    s[int(.09 * SR):] += b
    tail = np.zeros(len(s) + int(.12 * SR))             # 아주 살짝 울림
    tail[:len(s)] += s
    d = int(.06 * SR)
    tail[d:d + len(s)] += s * .25
    return tail / np.abs(tail).max()

SOUNDS = {'mdown': mouse(), 'mup': mouse(True), 'button': button(), 'error': error()}
DELAY = {'mdown': 0, 'mup': 0, 'button': .012, 'error': 0}

def main(src, dst):
    d = json.load(open(src, encoding='utf-8'))
    fps, frames = d['fps'], d['frames']
    out = np.zeros(int((frames / fps + .5) * SR))
    errs = [f for f, k in d['events'] if k == 'error']
    for f, kind in d['events']:
        g = VOL[kind]
        if kind == 'error':                               # 0.3초 안에 몰려 뜨면 하나하나를 작게
            near = sum(1 for e in errs if abs(e - f) <= fps * .3)
            g /= np.sqrt(near)
        snd = SOUNDS[kind] * g
        i = int((f / fps + DELAY[kind]) * SR)
        j = min(len(out), i + len(snd))
        if i < len(out):
            out[i:j] += snd[:j - i]
    out = np.tanh(out * 1.2) / 1.2
    pcm = (out * 32767).astype('<i2')
    st = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(dst, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())
    print('wav', dst, len(d['events']), 'events')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
