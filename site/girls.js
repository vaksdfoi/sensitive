/* girls.js — 카드1 배경: 스티커 캐릭터 5명이 돌아다니다 화면 끝에서 튕기고, 서로 부딪히면 튕겨 나감 */
(()=>{const box=document.createElement('div');box.id='girls';box.setAttribute('aria-hidden','true');document.body.appendChild(box);
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const G=[0,1,2,3,4].map(i=>{const im=new Image();im.src='girls/g'+i+'.png';im.alt='';im.draggable=false;box.appendChild(im);return{im,x:0,y:0,vx:0,vy:0,a:0,va:0,w:0,h:0,r:0,ready:false}});
const area=()=>({W:box.clientWidth,H:box.clientHeight});
const sizeAll=()=>{const {W,H}=area(),S=Math.max(70,Math.min(150,Math.min(W,H)*.17));
 G.forEach(g=>{if(!g.im.naturalWidth)return;const k=S/Math.max(g.im.naturalWidth,g.im.naturalHeight);g.w=g.im.naturalWidth*k;g.h=g.im.naturalHeight*k;g.r=Math.max(g.w,g.h)*.42;g.im.style.width=g.w+'px';g.im.style.height=g.h+'px'})};
const place=()=>{const {W,H}=area();G.forEach((g,i)=>{let ok=false,t=0;while(!ok&&t++<200){g.x=g.r+Math.random()*Math.max(1,W-2*g.r);g.y=g.r+Math.random()*Math.max(1,H-2*g.r);ok=G.slice(0,i).every(o=>Math.hypot(o.x-g.x,o.y-g.y)>o.r+g.r)}
 const sp=70+Math.random()*60,an=Math.random()*Math.PI*2;g.vx=Math.cos(an)*sp;g.vy=Math.sin(an)*sp;g.a=(Math.random()-.5)*20;g.va=(Math.random()-.5)*30;g.ready=true})};
let last=0,started=false;
const step=t=>{const dt=Math.min(.05,(t-last)/1000||0);last=t;const {W,H}=area();
 for(const g of G){if(!g.ready)continue;g.x+=g.vx*dt;g.y+=g.vy*dt;g.a+=g.va*dt;
  if(g.x<g.r){g.x=g.r;g.vx=Math.abs(g.vx);g.va=-g.va}if(g.x>W-g.r){g.x=W-g.r;g.vx=-Math.abs(g.vx);g.va=-g.va}
  if(g.y<g.r){g.y=g.r;g.vy=Math.abs(g.vy);g.va=-g.va}if(g.y>H-g.r){g.y=H-g.r;g.vy=-Math.abs(g.vy);g.va=-g.va}}
 for(let i=0;i<G.length;i++)for(let j=i+1;j<G.length;j++){const a=G[i],b=G[j];if(!a.ready||!b.ready)continue;
  const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||1,m=a.r+b.r;if(d>=m)continue;
  const nx=dx/d,ny=dy/d,o=(m-d)/2;a.x-=nx*o;a.y-=ny*o;b.x+=nx*o;b.y+=ny*o;   // 겹친 만큼 밀어냄
  const rv=(b.vx-a.vx)*nx+(b.vy-a.vy)*ny;if(rv<0){a.vx+=rv*nx;a.vy+=rv*ny;b.vx-=rv*nx;b.vy-=rv*ny;a.va=(Math.random()-.5)*60;b.va=(Math.random()-.5)*60}}   // 같은 무게로 튕김
 for(const g of G){if(!g.ready)continue;g.a=Math.max(-25,Math.min(25,g.a));g.im.style.transform=`translate(${g.x-g.w/2}px,${g.y-g.h/2}px) rotate(${g.a}deg)`}
 if(!RM)requestAnimationFrame(step)};
const go=()=>{sizeAll();if(!started){started=true;place();requestAnimationFrame(t=>{last=t;step(t)})}};
let n=0;G.forEach(g=>{const f=()=>{if(++n===G.length)go()};g.im.complete&&g.im.naturalWidth?f():g.im.addEventListener('load',f)});
addEventListener('resize',sizeAll);
})();
