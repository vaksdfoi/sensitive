# -*- coding: utf-8 -*-
"""
카드 인터랙션 영상 녹화 (프로젝트 루트에서 실행)
  python src/record_video.py            -> output/card_tmp.mp4 (끝나면 이름 바꾸기)
  python src/record_video.py test 90,300 -> 지정 프레임만 output/test_*.jpg 로 저장(확인용)
필요: pip install playwright && playwright install chromium, ffmpeg (PATH)
site/ 를 녹화용으로 살짝 고친 사본(.rec/)을 만들어 http://localhost:8765 로 띄운 뒤 녹화한다.
 - 화면 9:16 (540x960 @2x = 1080x1920), 30fps, 가짜 시계로 한 프레임씩 진행
 - 녹화용 하얀 동그라미 커서, 카드 조금 크게, 아이콘 위치 조회 훅(window.__rec) 추가
"""
import shutil, threading, http.server, functools, os
def _prep():
    if os.path.exists('.rec'): shutil.rmtree('.rec')
    shutil.copytree('site','.rec')
    s=open('.rec/index.html',encoding='utf-8').read()
    a="LAY.icons.forEach(L=>{meshes[L.id].userData.fileBase=L.file});"
    s=s.replace(a,a+"window.__rec={pos:id=>toScreen(meshes[id])};")
    s=s.replace('</head>','<style>.stage{width:100vw!important;aspect-ratio:540/735!important}body{gap:8px!important;padding:12px 0 14px!important}</style>\n</head>',1)
    open('.rec/index.html','w',encoding='utf-8').write(s)
    h=functools.partial(http.server.SimpleHTTPRequestHandler,directory='.rec')
    srv=http.server.ThreadingHTTPServer(('localhost',8765),h); threading.Thread(target=srv.serve_forever,daemon=True).start()
_prep()
import asyncio, sys, subprocess, os
from playwright.async_api import async_playwright
TEST = len(sys.argv)>1 and sys.argv[1]=='test'
TESTF = set(int(x) for x in sys.argv[2].split(',')) if TEST else set()
INIT='''
addEventListener('DOMContentLoaded',()=>{
 const st=document.createElement('style');st.textContent='#flash.go{animation:none!important}#vcur{position:fixed;left:-60px;top:-60px;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;border:3px solid #fff;background:rgba(255,255,255,.28);box-shadow:0 0 12px rgba(143,243,255,.95),inset 0 0 8px rgba(255,179,236,.9);pointer-events:none;z-index:99}';
 document.head.appendChild(st);const c=document.createElement('div');c.id='vcur';document.body.appendChild(c);
 addEventListener('pointermove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px'},true);
 addEventListener('pointerdown',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px';c.style.transform='scale(.65)'},true);
 addEventListener('pointerup',()=>c.style.transform='',true);
 const fl=document.getElementById('flash');new MutationObserver(()=>{if(fl.classList.contains('go')){const t0=performance.now();const f=()=>{const k=(performance.now()-t0)/550;fl.style.opacity=k<1?String(.95*(1-k)):'0';if(k<1)requestAnimationFrame(f)};f()}}).observe(fl,{attributes:true,attributeFilter:['class']});
});'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--enable-webgl","--ignore-gpu-blocklist"])
        ctx=await b.new_context(viewport={'width':540,'height':960},device_scale_factor=2)
        pg=await ctx.new_page()
        await pg.add_init_script(INIT)
        await pg.clock.install()
        await pg.goto('http://localhost:8765/index.html')
        await pg.wait_for_timeout(4000)
        await pg.evaluate("document.fonts.ready.then(()=>1)")
        await pg.wait_for_timeout(1500)
        nowms=await pg.evaluate("Date.now()")
        await pg.clock.pause_at(nowms+300)
        await pg.clock.run_for(600)
        ff=None
        if not TEST:
            ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','output/card_tmp.mp4'],stdin=subprocess.PIPE)
        st={'f':0,'acc':0.0,'mx':400,'my':900}
        async def frame():
            st['acc']+=1000/30; ms=int(st['acc']); st['acc']-=ms
            await pg.clock.run_for(ms)
            if TEST:
                if st['f'] in TESTF: await pg.screenshot(path=f"output/test_{st['f']}.jpg",type='jpeg',quality=92)
            else:
                ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
            st['f']+=1
        async def hold(n):
            for _ in range(n): await frame()
        async def move(x,y,n,press=False):
            x0,y0=st['mx'],st['my']
            for i in range(1,n+1):
                t=i/n; e=t*t*(3-2*t)
                await pg.mouse.move(x0+(x-x0)*e,y0+(y-y0)*e); await frame()
            st['mx'],st['my']=x,y
        async def path(pts,n):
            # smooth polyline through pts over n frames
            import math
            seg=len(pts)-1
            for i in range(1,n+1):
                t=i/n*seg; k=min(int(t),seg-1); u=t-k
                x=pts[k][0]+(pts[k+1][0]-pts[k][0])*u; y=pts[k][1]+(pts[k+1][1]-pts[k][1])*u
                await pg.mouse.move(x,y); await frame()
            st['mx'],st['my']=pts[-1]
        async def click(after=0):
            await pg.mouse.down(); await frame(); await frame(); await pg.mouse.up(); await hold(after)
        async def pos(i): return await pg.evaluate(f"window.__rec.pos('{i}')")
        async def btn(sel):
            r=await pg.locator(sel).bounding_box(); return (r['x']+r['width']/2,r['y']+r['height']/2)
        # ---- timeline ----
        await hold(30)                                   # idle demo
        await move(300,420,12)
        await path([(300,420),(230,380),(200,470),(290,520),(340,450),(260,400),(220,560),(320,600)],56)
        cx,cy=270,480
        await move(cx,cy,8)
        await pg.mouse.down(); await frame()
        await path([(cx,cy),(cx+90,cy+10),(cx+170,cy+20)],20)
        await path([(cx+170,cy+20),(cx+60,cy-20),(cx-10,cy-10)],18)
        await pg.mouse.up(); await hold(28)
        for ic,wait in [('butterfly',34),('tama',10),('tama',16),('cd',22),('loading',34),('alien',18),('letter',28),('headphones',30)]:
            x,y=await pos(ic); await move(x,y,8); await click(wait)
        x,y=await pos('camera'); await move(x-20,y-6,10); await click(62)
        x,y=await btn('#spark'); await move(x,y,12); await click(8)
        for (x,y) in [(230,430),(360,330),(300,600)]:
            await move(x,y,8); await click(8)
        await hold(12)
        x,y=await btn('#flip'); await move(x,y,12); await click(42)
        x,y=await btn('#front'); await move(x,y,12); await click(40)
        await move(270,560,14); await hold(18)
        print('frames',st['f'])
        if ff:
            ff.stdin.close(); rc=ff.wait(); print('ffmpeg',rc)
        await b.close()
asyncio.run(main())
