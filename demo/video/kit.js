/* 그리기 도구. 모든 장면은 시각 t만 받아 SVG 문자열을 돌려주는 순수 함수다. */
const C={blue:'#1240e0',deep:'#0d2796',tint:'#d5deff',zone:'#eef2ff',paper:'#ffffff',ink:'#0b1020',mute:'#525c7a',line:'#c3cdf2',
  red:'#c81e2b',redT:'#ffdfe1',amber:'#8a4b00',amberT:'#ffe9c7',
  night:'#0a0d18',panel:'#131a30',nline:'#33406e',sky:'#8ea6ff',skyT:'#22326f',snow:'#eef1ff',fog:'#a3aed0',rose:'#ff8088',gold:'#f5b95e'};
const LIGHT={bg:C.paper,node:C.paper,ink:C.ink,mute:C.mute,line:C.line,accent:C.blue,on:C.paper,tint:C.tint};
const DARK={bg:C.night,node:C.panel,ink:C.snow,mute:C.fog,line:C.nline,accent:C.sky,on:C.night,tint:C.skyT};

const clamp=x=>Math.max(0,Math.min(1,x));
const mix=(a,b,p)=>a+(b-a)*p;
const out=x=>1-Math.pow(1-x,4);
const io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const settle=x=>x>=1?1:1-Math.exp(-7*x)*Math.cos(7.5*x)*(1-x);   /* 살짝 넘쳤다가 멈춘다 */
const ramp=(t,start,dur=.6,ease=out)=>ease(clamp((t-start)/dur));
const sum=list=>list.reduce((a,b)=>a+b,0);
const range=n=>Array.from({length:n},(_,i)=>i);
const esc=v=>String(v).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`);
const n=v=>Math.round(v*100)/100;
/* [[시각, 값]...] 을 따라 움직이는 값. 값이 배열이면 원소마다 보간한다. */
const track=(t,keys,dur=.7,ease=io)=>keys.slice(1).reduce((now,[at,to])=>{
  const p=ramp(t,at,dur,ease);
  return Array.isArray(to)?to.map((v,i)=>mix(now[i],v,p)):mix(now,to,p)},keys[0][1]);

const rect=(x,y,w,h,{r=14,fill='none',stroke='none',sw=2,op=1,dash=''}={})=>
  `<rect x="${n(x)}" y="${n(y)}" width="${n(Math.max(0,w))}" height="${n(Math.max(0,h))}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" opacity="${n(op)}"${dash?` stroke-dasharray="${dash}"`:''}/>`;
const text=(x,y,value,{size=32,fill=C.ink,weight=500,anchor='start',mono=false,op=1}={})=>
  `<text class="${mono?'m':'s'}" x="${n(x)}" y="${n(y)}" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}" opacity="${n(op)}">${esc(value)}</text>`;
const mono=(x,y,value,o={})=>text(x,y,value,{...o,mono:true});
/* 선은 p(0~1)만큼 그려진다 */
const path=(d,{stroke=C.mute,sw=4,p=1,op=1}={})=>p<=0?'':
  `<path d="${d}" fill="none" stroke="${stroke}" stroke-width="${sw}" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="${n(1-p)}" opacity="${n(op)}"/>`;
const dot=(x,y,r,fill,op=1)=>`<circle cx="${n(x)}" cy="${n(y)}" r="${n(Math.max(0,r))}" fill="${fill}" opacity="${n(op)}"/>`;
const group=(body,{x=0,y=0,s=1,cx=0,cy=0,op=1}={})=>op<=0?'':
  `<g transform="translate(${n(x+cx)} ${n(y+cy)}) scale(${Math.round(s*1e4)/1e4}) translate(${n(-cx)} ${n(-cy)})" opacity="${n(op)}">${body}</g>`;
/* 등장: 아래에서 올라오며 나타난다 */
const rise=(body,t,at,dist=26)=>{const p=ramp(t,at,.6);return group(body,{y:(1-p)*dist,op:p})};
const pop=(body,t,at,cx,cy)=>{const p=clamp((t-at)/.7);return p<=0?'':group(body,{cx,cy,s:settle(p),op:clamp(p*5)})};
const MONO=.6;   /* IBM Plex Mono 글자 너비 / 글자 크기 */
const wide=(value,size)=>value.length*size*MONO;
const pill=(x,y,value,{size=28,fill=C.blue,ink=C.paper,stroke='none',h=56,pad=20,op=1}={})=>{
  const w=wide(value,size)+pad*2;
  return rect(x-w/2,y-h/2,w,h,{r:h/2,fill,stroke,op})+mono(x,y+size*.35,value,{size,fill:ink,anchor:'middle',weight:600,op})};
const typed=(value,t,at,speed=34)=>value.slice(0,Math.max(0,Math.floor((t-at)*speed)));

/* ---- 커밋 그래프 ---- */
const curve=(a,b)=>{const m=(a[0]+b[0])/2;return `M${n(a[0])} ${n(a[1])}C${n(m)} ${n(a[1])} ${n(m)} ${n(b[1])} ${n(b[0])} ${n(b[1])}`};
const NODE_W=184,NODE_H=64;
const edge=(from,to,o={})=>curve([from[0]+NODE_W/2,from[1]],[to[0]-NODE_W/2,to[1]])&&path(curve([from[0]+NODE_W/2,from[1]],[to[0]-NODE_W/2,to[1]]),o);
const messageLines=message=>{const cut=message.indexOf(' into ');return cut<0?[message]:[message.slice(0,cut),message.slice(cut+1)]};
const node=([x,y],commit,{on=0,skin=LIGHT,label=true}={})=>
  rect(x-NODE_W/2,y-NODE_H/2,NODE_W,NODE_H,{r:32,fill:skin.node,stroke:skin.accent,sw:3})+
  (on>0?rect(x-NODE_W/2,y-NODE_H/2,NODE_W,NODE_H,{r:32,fill:skin.accent,op:on}):'')+
  mono(x,y+10,commit.hash,{size:30,weight:600,anchor:'middle',fill:on>.5?skin.on:skin.ink})+
  (label?messageLines(commit.message).map((line,i)=>text(x,y+68+i*32,line,{size:26,anchor:'middle',fill:skin.ink})).join(''):'');
const badge=([x,y],value,{fill=C.amber,ink=C.paper,op=1,s=1}={})=>
  group(dot(x+NODE_W/2-6,y-NODE_H/2-2,23,fill)+mono(x+NODE_W/2-6,y-NODE_H/2+8,value,{size:28,weight:700,anchor:'middle',fill:ink}),{op,s,cx:x+NODE_W/2-6,cy:y-NODE_H/2-2});
const branchTag=([x,y],name,skin=LIGHT)=>rect(x-72,y-24,144,48,{r:10,fill:skin.tint})+mono(x,y+10,name,{size:28,weight:600,anchor:'middle',fill:skin.ink});
const headTag=([x,y],skin=LIGHT)=>rect(x-56,y-24,112,48,{r:10,fill:skin.ink})+mono(x,y+10,'HEAD',{size:28,weight:700,anchor:'middle',fill:skin.bg})+
  path(`M${n(x+58)} ${n(y)}h24`,{stroke:skin.ink,sw:4});
