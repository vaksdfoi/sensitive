// 카드1 → 카드2 → 블루스크린 흐름 영상 녹화 (y2k-card 폴더에서 실행)
//   python src/build_linked.py && node src/record_flow.js        -> output/flow.mp4
//   node src/record_flow.js test 30,200                          -> output/test_*.jpg 만(확인용)
// linked/ 를 녹화용으로 살짝 고친 사본(위치 조회 훅 window.__rec)을 메모리에서 띄움.
// 9:16 (540x960 @2x = 1080x1920), 30fps, 마우스·버튼 클릭 소리(src/click_audio.py 로 직접 만든 소리), 가짜 시계로 한 프레임씩 진행. CSS 애니메이션도 같은 시계로 맞춤.
// 흐름: 카드1 → 카드 한 번 돌리기 → 나비·로딩창 아이콘 → 재생 → 다마고치 → 카메라 → 카드2 → 칸 4개 체크 → VERIFY → 블루스크린에서 끝
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const ROOT=path.resolve(__dirname,'..'),LINK=path.join(ROOT,'linked'),OUT=path.join(ROOT,'output');
const THREE_LOCAL=process.env.THREE_JS||'';            // 인터넷이 막힌 곳에서만: three.min.js 경로
const TEST=process.argv[2]==='test',TESTF=new Set(TEST?(process.argv[3]||'').split(',').map(Number):[]);
const HOOK=`window.__rec={pos:id=>toScreen(meshes[id]),
 px:(x,y)=>{const v=new THREE.Vector3(x*PXU-CW/2,CH/2-y*PXU,ZF);card.localToWorld(v);v.project(cam);const r=cv.getBoundingClientRect();return[r.left+(v.x+1)/2*r.width,r.top+(1-v.y)/2*r.height]},
 lay:LAY,on:()=>typeof tiles!=='undefined'?tiles.filter(c=>c.on).length:0};`;
const patch=s=>{const a="LAY.icons.forEach(L=>{meshes[L.id].userData.fileBase=L.file});";if(!s.includes(a))throw 'hook';s=s.replace(a,a+HOOK);return s.replace('const pop=()=>{','const pop=()=>{window.__popN=(window.__popN||0)+1;')};
// 진짜 마우스 같은 커서(윈도우 화살표 / 버튼 위에서는 손가락). 그림은 직접 그린 SVG
const ARROW=`<svg xmlns="http://www.w3.org/2000/svg" width="24" height="34" viewBox="-0.5 -0.5 13 19.5"><defs><filter id="s" x="-30%" y="-30%" width="180%" height="160%"><feDropShadow dx="1.1" dy="1.1" stdDeviation=".55" flood-opacity=".45"/></filter></defs><path filter="url(#s)" d="M0 0V16.2L3.9 12.5L6.4 18.3L8.9 17.2L6.4 11.6H11.6Z" fill="#fff" stroke="#000" stroke-width=".9" stroke-linejoin="round"/></svg>`;
const HAND=`<svg xmlns="http://www.w3.org/2000/svg" width="28" height="34" viewBox="0 -0.5 17.5 21.5"><defs><filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="1.1" dy="1.1" stdDeviation=".55" flood-opacity=".45"/></filter></defs><g filter="url(#s)" stroke="#000" stroke-width=".85" stroke-linejoin="round" stroke-linecap="round"><path fill="#fff" d="M5.2 1.6C5.2 .3 7.6 .3 7.6 1.6V8.2C7.6 7 10 7 10 8.4V9.2C10 8 12.4 8 12.4 9.5V10.1C12.4 9 14.8 9 14.8 10.6V15.6C14.8 17.2 14.1 18.2 13.4 19.2V20.6H5.6V19.4C4.8 18.6 3.9 17.4 3.2 16.2L.9 12.6C.2 11.5 1.6 10.3 2.6 11.2L5.2 13.6Z"/><path fill="none" d="M7.6 8.2V12.4M10 9.2V12.4M12.4 10.1V12.4"/></g></svg>`;
const INIT=`addEventListener('DOMContentLoaded',()=>{
 const st=document.createElement('style');st.textContent='#vcur{position:fixed;left:-60px;top:-60px;width:24px;height:34px;pointer-events:none;z-index:99;background:no-repeat 0 0/100% 100%}#vcur.hand{width:28px;height:34px;margin-left:-8.5px}html.bsod #vcur{display:none}';
 document.head.appendChild(st);const c=document.createElement('div');c.id='vcur';document.body.appendChild(c);
 const A='url("data:image/svg+xml,'+encodeURIComponent(${JSON.stringify(ARROW)})+'")',H='url("data:image/svg+xml,'+encodeURIComponent(${JSON.stringify(HAND)})+'")';
 let cx=-60,cy=-60;const at=localStorage.getItem('__cur');if(at){[cx,cy]=at.split(',').map(Number)}
 const put=()=>{c.style.left=cx+'px';c.style.top=cy+'px';const el=document.elementFromPoint(cx,cy);const h=!!el&&!el.classList.contains('drag')&&getComputedStyle(el).cursor==='pointer';
  window.__hand=h;c.classList.toggle('hand',h);c.style.backgroundImage=h?H:A};
 window.__curPut=put;put();
 addEventListener('pointermove',e=>{cx=e.clientX;cy=e.clientY;localStorage.setItem('__cur',cx+','+cy);put()},true);
});
// CSS 애니메이션·트랜지션을 가짜 시계에 맞춰 한 프레임씩 진행 + 커서 모양 갱신
window.__step=()=>{const t=performance.now();for(const a of document.getAnimations()){if(a.__t0==null){a.__t0=t;a.pause()}a.currentTime=t-a.__t0}if(window.__curPut)window.__curPut();return window.__popN||0};`;
(async()=>{
 fs.mkdirSync(OUT,{recursive:true});
 const b=await chromium.launch({args:['--enable-webgl','--ignore-gpu-blocklist','--use-angle=swiftshader']});
 const ctx=await b.newContext({viewport:{width:540,height:960},deviceScaleFactor:2});
 await ctx.route('http://rec.local/**',r=>{const u=new URL(r.request().url());let f=path.join(LINK,decodeURIComponent(u.pathname));
  if(f.endsWith('/'))f+='index.html';if(!fs.existsSync(f))return r.fulfill({status:404,body:''});
  if(f.endsWith('index.html'))return r.fulfill({body:patch(fs.readFileSync(f,'utf8')),contentType:'text/html; charset=utf-8'});
  return r.fulfill({path:f})});
 if(THREE_LOCAL)await ctx.route('**/cdnjs.cloudflare.com/**',r=>r.fulfill({path:THREE_LOCAL,contentType:'application/javascript'}));
 await ctx.addInitScript(INIT);
 const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.clock.install();
 await pg.goto('http://rec.local/index.html');
 await pg.waitForTimeout(4000);await pg.evaluate(()=>document.fonts.ready.then(()=>1));
 await pg.clock.pauseAt(await pg.evaluate(()=>Date.now())+300);await pg.clock.runFor(600);
 let ff=null;
 if(!TEST)ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',path.join(OUT,'flow.mp4')],{stdio:['pipe','inherit','inherit']});
 const st={f:0,acc:0,mx:270,my:1000,pop:0};const SND=[];   // 소리 넣을 때: [프레임, 종류]  mdown/mup = 마우스 딸깍, button = 버튼 눌림, error = 에러 창
 const frame=async()=>{st.acc+=1000/30;const ms=Math.floor(st.acc);st.acc-=ms;await pg.clock.runFor(ms);
  const pn=await pg.evaluate(()=>window.__step?window.__step():0).catch(()=>0);
  if(pn<st.pop)st.pop=0;for(;st.pop<pn;st.pop++)SND.push([st.f,'error']);      // 에러 창이 뜬 프레임마다 에러 소리
  const shot=TEST?(TESTF.has(st.f)?await pg.screenshot({type:'jpeg',quality:92}):null):await pg.screenshot({type:'jpeg',quality:92});
  if(shot&&TEST)fs.writeFileSync(path.join(OUT,`test_${st.f}.jpg`),shot);
  if(shot&&ff&&!ff.stdin.write(shot))await new Promise(r=>ff.stdin.once('drain',r));st.f++};
 const hold=async n=>{for(let i=0;i<n;i++)await frame()};
 const move=async(x,y,n)=>{const x0=st.mx,y0=st.my;for(let i=1;i<=n;i++){const t=i/n,e=t*t*(3-2*t);await pg.mouse.move(x0+(x-x0)*e,y0+(y-y0)*e);await frame()}st.mx=x;st.my=y};
 const drag=async(pts,n)=>{const seg=pts.length-1;for(let i=1;i<=n;i++){const t=i/n*seg,k=Math.min(Math.floor(t),seg-1),u=t-k,e=u*u*(3-2*u);
  const x=pts[k][0]+(pts[k+1][0]-pts[k][0])*e,y=pts[k][1]+(pts[k+1][1]-pts[k][1])*e;await pg.mouse.move(x,y);await frame()}[st.mx,st.my]=pts[pts.length-1]};
 const isHand=()=>pg.evaluate(()=>{window.__step&&window.__step();return !!window.__hand}).catch(()=>false);
 const click=async after=>{const h=await isHand();SND.push([st.f,'mdown']);await pg.mouse.down();await hold(3);
  SND.push([st.f,'mup']);if(h)SND.push([st.f,'button']);await pg.mouse.up();await hold(after||0)};
 const ev=(f,a)=>pg.evaluate(f,a);
 const btn=async sel=>{const r=await pg.locator(sel).boundingBox();return[r.x+r.width/2,r.y+r.height/2]};
 // ---- 카드1 ----
 await hold(24);
 let [cx,cy]=await btn('#cv');
 await move(cx-120,cy+40,14);await hold(4);
 SND.push([st.f,'mdown']);await pg.mouse.down();await frame();                    // 카드 한 바퀴 돌리기: 오른쪽으로 휙 밀고 놓으면 관성으로 돌아감
 for(let i=1;i<=14;i++){await pg.mouse.move(cx-120+i*20,cy+40+i*.5);await frame()}
 SND.push([st.f,'mup']);await pg.mouse.up();await frame();await pg.mouse.move(cx+161,cy+47);st.mx=cx+161;st.my=cy+47;await hold(75);
 let [x,y]=await ev(()=>__rec.pos('butterfly'));await move(x,y,16);await click(40); // 나비
 [x,y]=await ev(()=>__rec.pos('loading'));await move(x,y,16);await click(70);   // 로딩창(진행바가 차오름)
 [x,y]=await btn('#wplay');await move(x,y,18);await click(30);                  // 재생 → 재생바 밑 곡 정보
 [x,y]=await ev(()=>__rec.pos('tama'));await move(x,y,18);await click(36);      // 다마고치
 [x,y]=await ev(()=>__rec.pos('camera'));await move(x,y,16);
 await click(0);                                                                 // 카메라 → 카드2
 const nav=pg.waitForURL(/card2/,{timeout:60000});
 for(let i=0;i<60&&!pg.url().includes('card2');i++){await frame()}
 await nav;await pg.waitForLoadState('load');
 await pg.waitForFunction(()=>window.__rec&&window.__rec.lay,null,{timeout:30000,polling:200}).catch(()=>{});
 for(let i=0;i<300;i++){await pg.waitForTimeout(200);if(await ev(()=>!!(window.__rec&&__rec.lay&&__rec.lay.grid&&__rec.lay.verify)).catch(()=>false))break}
 await pg.waitForTimeout(1500);
 console.log('card2 at frame',st.f,new Date().toISOString());
 // ---- 카드2 ----
 await hold(36);
 const G=await ev(()=>__rec.lay.grid);
 for(const [i,j,w] of [[1,0,10],[2,0,22],[2,0,14],[0,1,10],[2,1,10],[1,2,10]]){ // 아무 칸 4개 (2,0은 체크했다가 망설이고 취소)
  [x,y]=await ev(([i,j,G])=>__rec.px(G.x+i*(G.t+G.gap)+G.t*.5,G.y+j*(G.t+G.gap)+G.t*.42),[i,j,G]);
  await move(x,y,12);await click(w)}
 console.log("checked",await ev(()=>__rec.on()),pg.url());
 const V=await ev(()=>__rec.lay.verify);
 [x,y]=await ev(V=>__rec.px(V.x+V.w/2,V.y+V.h/2),V);await move(x,y,14);await click(0);  // VERIFY
 for(let i=0;i<30*14&&!(await ev(()=>document.documentElement.classList.contains('bsod')));i++)await frame();
 await hold(45);                                                                 // 블루스크린 잠깐 보여주고 끝
 console.log('frames',st.f,'errors',JSON.stringify(errs));
 if(ff){ff.stdin.end();await new Promise(r=>ff.on('close',r));
  // 클릭 소리 넣기: src/click_audio.py 가 events → wav, ffmpeg 로 영상에 합침 → output/flow.mp4
  const evf=path.join(OUT,'flow_clicks.json');fs.writeFileSync(evf,JSON.stringify({fps:30,frames:st.f,events:SND}));
  const wav=path.join(OUT,'flow_clicks.wav'),tmp=path.join(OUT,'flow_novoice.mp4');
  const run=(c,a)=>new Promise((res,rej)=>spawn(c,a,{stdio:'inherit'}).on('close',k=>k?rej(c+' '+k):res()));
  await run(process.env.PYTHON||'python3',[path.join(__dirname,'click_audio.py'),evf,wav]);
  fs.renameSync(path.join(OUT,'flow.mp4'),tmp);
  await run('ffmpeg',['-y','-loglevel','error','-i',tmp,'-i',wav,'-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',path.join(OUT,'flow.mp4')]);
  fs.unlinkSync(tmp)}
 await b.close();
})();
