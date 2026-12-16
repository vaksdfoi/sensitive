/* xp.js — 바탕화면 아이콘(진짜 글자)·작업표시줄 시계·미디어 플레이어 재생 모션(소리 없음) */
(()=>{
const ICONS=[{"n": "My Computer", "f": "i00.png", "x": 10.5, "y": 3.75, "w": 20.0, "h": 16.75, "cx": 20, "ly": 24.5}, {"n": "Network", "f": "i01.png", "x": 10.0, "y": 49.75, "w": 20.25, "h": 20.5, "cx": 20, "ly": 73.0}, {"n": "My Documents", "f": "i02.png", "x": 9.75, "y": 98.25, "w": 18.5, "h": 19.25, "cx": 20, "ly": 121.5}, {"n": "My Pictures", "f": "i03.png", "x": 11.5, "y": 147.5, "w": 15.75, "h": 16.5, "cx": 20, "ly": 170.0}, {"n": "Recycle Bin", "f": "i04.png", "x": 10.25, "y": 194.0, "w": 18.0, "h": 18.75, "cx": 20, "ly": 218.5}, {"n": "Microsoft Edge", "f": "i05.png", "x": 10.0, "y": 244.25, "w": 19.25, "h": 17.25, "cx": 20, "ly": 267.0}, {"n": "Windows Security", "f": "i06.png", "x": 10.0, "y": 290.5, "w": 18.5, "h": 19.0, "cx": 20, "ly": 315.5}, {"n": "Windows Settings", "f": "i07.png", "x": 9.75, "y": 339.0, "w": 18.75, "h": 18.5, "cx": 20, "ly": 364.0}, {"n": "Google Chrome", "f": "i08.png", "x": 50.5, "y": 0.0, "w": 18.75, "h": 21.25, "cx": 60, "ly": 24.5}, {"n": "Mozilla Firefox", "f": "i09.png", "x": 50.5, "y": 50.5, "w": 18.75, "h": 18.75, "cx": 60, "ly": 73.0}, {"n": "Microsoft Store", "f": "i10.png", "x": 50.25, "y": 97.75, "w": 19.0, "h": 19.75, "cx": 60, "ly": 121.5}, {"n": "Windows Media Player", "f": "i11.png", "x": 50.5, "y": 148.5, "w": 16.0, "h": 16.75, "cx": 60, "ly": 170.0}, {"n": "Canon Quick Menu", "f": "i12.png", "x": 50.5, "y": 194.0, "w": 16.75, "h": 19.5, "cx": 60, "ly": 218.5}, {"n": "Acrobat Reader DC", "f": "i13.png", "x": 50.5, "y": 242.0, "w": 19.5, "h": 19.5, "cx": 60, "ly": 267.0}, {"n": "Windows Paint", "f": "i14.png", "x": 50.25, "y": 290.5, "w": 15.5, "h": 19.0, "cx": 60, "ly": 315.5}, {"n": "Microsoft OneDrive", "f": "i15.png", "x": 49.75, "y": 340.75, "w": 20.75, "h": 16.75, "cx": 60, "ly": 364.0}, {"n": "Microsoft Word", "f": "i16.png", "x": 88.25, "y": 0.0, "w": 23.5, "h": 21.75, "cx": 101, "ly": 24.5}, {"n": "Microsoft PowerPoint", "f": "i17.png", "x": 92.25, "y": 49.5, "w": 18.75, "h": 21.0, "cx": 101, "ly": 73.0}, {"n": "Microsoft Excel", "f": "i18.png", "x": 90.5, "y": 97.25, "w": 21.0, "h": 21.25, "cx": 101, "ly": 121.5}, {"n": "Microsoft Outlook", "f": "i19.png", "x": 90.25, "y": 145.25, "w": 19.75, "h": 20.0, "cx": 101, "ly": 170.0}, {"n": "Microsoft Publisher", "f": "i20.png", "x": 90.5, "y": 193.5, "w": 19.25, "h": 19.75, "cx": 101, "ly": 218.5}, {"n": "Microsoft Access", "f": "i21.png", "x": 90.5, "y": 243.5, "w": 18.75, "h": 17.75, "cx": 101, "ly": 267.0}, {"n": "Microsoft OneNote", "f": "i22.png", "x": 90.5, "y": 290.5, "w": 20.5, "h": 19.0, "cx": 101, "ly": 315.5}, {"n": "Skype for Business", "f": "i23.png", "x": 90.75, "y": 339.25, "w": 18.25, "h": 18.0, "cx": 101, "ly": 364.0}, {"n": "LockDown Browser", "f": "i24.png", "x": 132.75, "y": 7.75, "w": 17.5, "h": 12.75, "cx": 141, "ly": 24.5}, {"n": "MuseScore 3", "f": "i25.png", "x": 131.0, "y": 49.5, "w": 20.25, "h": 20.5, "cx": 141, "ly": 73.0}, {"n": "Open-Shell Menu", "f": "i26.png", "x": 131.5, "y": 101.25, "w": 18.75, "h": 16.0, "cx": 141, "ly": 121.5}, {"n": "Winaero Tweaker", "f": "i27.png", "x": 131.25, "y": 147.5, "w": 16.0, "h": 18.0, "cx": 141, "ly": 170.0}, {"n": "WindowsXP Theme Files", "f": "i28.png", "x": 698.75, "y": 244.5, "w": 15.0, "h": 14.5, "cx": 706, "ly": 263.5}, {"n": "Desktop Slideshow", "f": "i29.png", "x": 698.75, "y": 292.25, "w": 15.0, "h": 15.0, "cx": 706, "ly": 312.0}, {"n": "Installer Programs", "f": "i30.png", "x": 698.5, "y": 340.25, "w": 15.5, "h": 15.0, "cx": 706, "ly": 360.5}];
// ---------- 바탕화면 ----------
const desk=document.createElement('div');desk.id='desk';desk.setAttribute('aria-hidden','true');
const dk=document.createElement('div');dk.className='dk';desk.appendChild(dk);
ICONS.forEach(m=>{const d=document.createElement('div');d.className='ic';d.style.left=2*m.cx+'px';d.style.top=2*(m.y-1)+'px';
 const im=new Image();im.src='desk/icons/'+m.f;im.alt='';im.draggable=false;im.style.cssText=`left:${43+2*(m.x-m.cx)}px;top:2px;width:${2*m.w}px;height:${2*m.h}px`;
 const sp=document.createElement('span');sp.textContent=m.n;sp.style.marginTop=(2*(m.ly-m.y)+2)+'px';
 d.append(im,sp);d.addEventListener('pointerdown',e=>{e.stopPropagation();dk.querySelectorAll('.sel').forEach(x=>x.classList.remove('sel'));d.classList.add('sel')});dk.appendChild(d)});
desk.addEventListener('pointerdown',()=>dk.querySelectorAll('.sel').forEach(x=>x.classList.remove('sel')));
document.body.prepend(desk);
const fitDesk=()=>{const W=innerWidth,H=innerHeight-30,s=Math.max(W/736,H/396)/2;dk.style.transform=`scale(${s})`};
fitDesk();addEventListener('resize',fitDesk);
// ---------- 작업표시줄 ----------
const tb=document.createElement('div');tb.id='tbar';tb.setAttribute('aria-hidden','true');
tb.innerHTML='<img class="st" src="desk/start.png" alt=""><div class="tk"><img src="wmp/icon.png" alt="">Windows Media Player</div><i class="sp"></i><div class="tr"><img src="desk/tray.png" alt=""><span class="clk"></span></div>';
document.body.appendChild(tb);
const clk=tb.querySelector('.clk');const tick=()=>{clk.textContent=new Date().toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})};tick();setInterval(tick,10000);
// ---------- 플레이어: 노래 소리는 없고 '재생되는 모션'만 (재생/일시정지 버튼, 재생바, 시간) ----------
const wmp=document.getElementById('wmp');if(!wmp)return;
// 다른 카드로 넘어가도 플레이어 내용 유지: 넘어갈 때(__goCard) 곡·위치·재생 상태를 window.name 에 적어 두고, 도착한 쪽이 이어서 보여 줌
const KEY='__xpwmp:';let carried=null;try{if(window.name.indexOf(KEY)===0){carried=JSON.parse(window.name.slice(KEY.length));window.name=''}}catch(e){}
const S=(carried&&carried.song)||window.XP_SONG||{};const TITLE=S.title||'Y2K',LEN=S.len||96;
// 재생바 밑 곡 정보(XP_SONG.sub 가 있을 때만): 재생 누르면 뜸
let sub=null;if(S.sub){sub=document.createElement(S.subUrl?'a':'span');sub.className='sub';sub.textContent=S.sub;
 if(S.subUrl){sub.href=S.subUrl;sub.target='_blank';sub.rel='noopener'}wmp.querySelector('.wb').appendChild(sub)}
const np=wmp.querySelector('.np'),th=wmp.querySelector('.th'),bplay=document.getElementById('wplay'),bstop=document.getElementById('wstop');
let startT=0,played=0,playing=false;const now=()=>performance.now()/1000;
const fmt=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const ui=()=>{const pos=playing?played+(now()-startT):played;const p=(pos%LEN)/LEN;
 th.style.left=(22.6+p*(87.1-22.6))+'%';np.textContent=(playing||pos>0)?(playing?'再生中: ':'一時停止: ')+TITLE+'  '+fmt(pos%LEN)+' / '+fmt(LEN):'';
 if(sub)sub.classList.toggle('on',playing||pos>0);if(playing)requestAnimationFrame(ui)};
const play=()=>{if(playing)return;playing=true;startT=now();wmp.classList.add('playing');bplay.setAttribute('aria-label','一時停止');ui()};
const pause=()=>{if(!playing)return;played+=now()-startT;playing=false;wmp.classList.remove('playing');bplay.setAttribute('aria-label','再生');ui()};
const stop=()=>{pause();played=0;ui()};
bplay.addEventListener('click',()=>playing?pause():play());bstop.addEventListener('click',stop);
window.__xpSave=()=>{const pos=playing?played+(now()-startT):played;if(!playing&&pos<=0)return;
 try{window.name=KEY+JSON.stringify({song:{title:TITLE,len:LEN,sub:S.sub||'',subUrl:S.subUrl||''},pos:pos%LEN,playing})}catch(e){}};
if(carried){played=(+carried.pos||0)+(carried.playing?.5:0);if(carried.playing)play()}
ui();
})();
