/* 질문 카드, 머리말, 자막, 소개와 마무리. 그리기 도구는 ../video의 kit.js와 motion.js를 함께 쓴다.
   레시피 참고: github.com/Vincentwei1021/video-shotcraft(Apache-2.0). 주석의 영어 이름이 레시피 이름이다. */
const QUESTIONS=DATA.scenes.filter(s=>s.question),GROUP_IDS=[...new Set(QUESTIONS.map(s=>s.id[0]))];
const byHash=Object.fromEntries(DATA.commits.map(c=>[c.hash,c]));
const BODY={};

/* 폭에 맞춰 낱말 단위로 줄을 나누고, 정한 줄 수에 들어가는 가장 큰 글자를 고른다 */
const wrapped=(value,size,max)=>value.split(' ').reduce((rows,word)=>{const next=rows.length?`${rows.at(-1)} ${word}`:word;
  return rows.length&&spanOf(next,size)<=max?[...rows.slice(0,-1),next]:[...rows,word]},[]);
function fitted(value,sizes,max,rows){
  for(const size of sizes){const lines=wrapped(value,size,max);if(lines.length<=rows)return{size,lines}}
  throw new Error(`글이 너무 깁니다: ${value}`);
}
const turn=(t,b)=>b.filter(at=>t>=at).length-1;          /* 지금 보고 있는 답변의 차례. 시작 전이면 -1 */
const within=(t,from,to,d=.4)=>ramp(t,from,d)*(1-ramp(t,to,d));
const card=(x,y,w,h,{on=0,fill=C.paper,r=20,bad=false,dash=''}={})=>rect(x,y,w,h,{r,fill,stroke:bad?C.red:on?C.blue:C.line,sw:on||bad?5:3,dash});
const tag=(x,y,value,{fill=C.tint,ink=C.ink,size=28,h=50}={})=>{const w=spanOf(value,size)+36;return rect(x-w/2,y-h/2,w,h,{r:h/2,fill})+text(x,y+size*.36,value,{size,weight:600,anchor:'middle',fill:ink})};
const check=(x,y,r,p,color=C.blue)=>p<=0?'':dot(x,y,r*Math.min(1,p*1.4),color)+path(`M${n(x-r*.42)} ${n(y+r*.02)}l${n(r*.3)} ${n(r*.32)}l${n(r*.56)} ${n(-r*.62)}`,{stroke:C.paper,sw:r*.2,p:ramp(p,.3,.7)});
const cross=(x,y,r,p,color=C.red)=>p<=0?'':path(`M${n(x-r)} ${n(y-r)}L${n(x+r)} ${n(y+r)}`,{stroke:color,sw:r*.36,p:clamp(p*2)})+path(`M${n(x+r)} ${n(y-r)}L${n(x-r)} ${n(y+r)}`,{stroke:color,sw:r*.36,p:clamp(p*2-1)});
const arrow=(from,to,{stroke=C.mute,sw=4,p=1,op=1,head=16}={})=>{                /* 곧은 화살표 */
  if(p<=0)return'';
  const len=Math.hypot(to[0]-from[0],to[1]-from[1]),ux=(to[0]-from[0])/len,uy=(to[1]-from[1])/len,x=from[0]+ux*len*p,y=from[1]+uy*len*p;
  return path(`M${n(from[0])} ${n(from[1])}L${n(x-ux*head*.6)} ${n(y-uy*head*.6)}`,{stroke,sw,op})+
    `<path d="M${n(x)} ${n(y)}L${n(x-ux*head-uy*head*.6)} ${n(y-uy*head+ux*head*.6)}L${n(x-ux*head+uy*head*.6)} ${n(y-uy*head-ux*head*.6)}Z" fill="${stroke}" opacity="${n(op)}"/>`};
const HASH_W=176;                       /* hash 알약의 너비 */
const hashPill=(x,y,hash,{on=false,bad=false,op=1,w=HASH_W}={})=>rect(x-w/2,y-31,w,62,{r:31,fill:on?C.blue:C.paper,stroke:bad?C.red:C.blue,sw:3,op})+mono(x,y+10,hash,{size:30,weight:600,anchor:'middle',fill:on?C.paper:C.ink,op});
const codeBar=(x,y,w,lines,{size=30,hot=-1,step=52,fill=C.ink}={})=>rect(x,y,w,lines.length*step+36,{r:18,fill})+
  lines.map((line,i)=>(i===hot?rect(x+14,y+18+i*step,w-28,step,{r:10,fill:C.skyT}):'')+mono(x+32,y+18+i*step+step/2+size*.34,line,{size,weight:i===hot?600:500,fill:i===hot?C.paper:C.tint})).join('');

/* ---- 질문: 번호와 질문 전문을 크게 보여 준 뒤 위로 물러난다 ---- */
const ticks=here=>QUESTIONS.map((q,i)=>rect(100+i*64+GROUP_IDS.indexOf(q.id[0])*40,930,50,12,{r:6,fill:i===here?C.paper:i<here?C.sky:C.deep})).join('');
function questionCard(scene,t){
  const {size,lines}=fitted(scene.question,[64,58,52],1660,3),here=QUESTIONS.indexOf(scene);
  return rect(0,0,1920,1080,{r:0,fill:C.blue})+rise(text(100,170,`항목 ${scene.id[0]}  ${scene.group}`,{size:44,weight:600,fill:C.tint})+
    mono(88,370,scene.id,{size:220,weight:700,fill:C.paper}),t,.1)+
    lines.map((line,i)=>rise(text(100,560+i*size*1.45,line,{size,weight:600,fill:C.paper}),t,.3+i*.12)).join('')+
    ticks(here)+mono(1820,946,`${here+1} / ${QUESTIONS.length}`,{size:34,anchor:'end',fill:C.tint});
}
/* 답변하는 동안에도 질문 전문을 위에 남겨 둔다 */
function heading(scene){
  const {size,lines}=fitted(scene.question,[36,33,30],1560,2),top=lines.length>1?78:100;
  return pill(160,88,scene.id,{size:38,h:68,pad:26})+lines.map((line,i)=>text(256,top+i*size*1.36+4,line,{size,weight:600})).join('');
}
function caption(scene,t,skin=LIGHT){
  const now=turn(t,scene.lines.map(l=>l[0]));if(now<0)return'';
  const [at,value]=scene.lines[now],{size,lines}=fitted(value,[38,36],1700,1);
  return rise(text(960,1022,lines[0],{size,weight:600,anchor:'middle',fill:skin.ink}),t,at,12);
}
const SWAP=.4;
function sceneItem(scene,t){
  const b=scene.lines.map(l=>l[0]),shut=ramp(t,scene.q-SWAP,SWAP*2,io);
  const answer=t<=scene.q-SWAP?'':rect(0,0,1920,1080,{r:0,fill:C.paper})+rect(0,956,1920,124,{r:0,fill:C.zone})+heading(scene)+
    group(BODY[scene.id](t,b),{op:ramp(t,scene.q,.5)*(1-ramp(t,scene.dur-.35,.3,linear))})+caption(scene,t);
  return answer+(shut<1?group(questionCard(scene,t),{y:-1080*shut}):'');
}

/* ---- 소개: 쓰던 말을 지우고 고쳐 쓴다 (typewriter-moves) ---- */
const FIRST='동작합니다',SECOND='이유까지 답합니다',TYPE={start:.9,wipe:.9+FIRST.length*4*F+16*F};
TYPE.again=TYPE.wipe+FIRST.length*3*F;TYPE.end=TYPE.again+SECOND.length*3*F;
function retyped(t){
  const count=(from,step)=>Math.max(0,Math.floor((t-from)/step+1e-6));
  return t<TYPE.wipe?FIRST.slice(0,count(TYPE.start,4*F)):t<TYPE.again?FIRST.slice(0,Math.max(0,FIRST.length-count(TYPE.wipe,3*F))):SECOND.slice(0,count(TYPE.again,3*F));
}
function sceneIntro(scene,t){
  const now=retyped(t),busy=t<TYPE.end&&!(t>TYPE.start+FIRST.length*4*F&&t<TYPE.wipe),blink=Math.floor(t/(4*F))%2===0,shown=t>.5&&(busy||(blink&&t<TYPE.end+.6));
  return rect(0,0,1920,1080,{r:0,fill:C.blue})+rise(text(100,170,'B5-2 평가 답변',{size:44,weight:600,fill:C.tint})+text(100,350,'Mini Git은',{size:124,weight:700,fill:C.paper}),t,.1)+
    glyphs(100,520,now,{size:124,weight:700,fill:C.paper})+(shown?rect(112+spanOf(now,124),422,10,116,{r:3,fill:C.paper}):'')+
    GROUP_IDS.map((id,g)=>{const mine=QUESTIONS.filter(q=>q.id[0]===id),x=100+g*438;
      return rise(rect(x,660,406,200,{r:22,stroke:C.sky,sw:3})+text(x+32,722,`항목 ${id}`,{size:32,weight:600,fill:C.tint})+text(x+374,722,`${mine.length}개`,{size:32,weight:600,anchor:'end',fill:C.paper})+
        text(x+32,784,mine[0].group,{size:42,weight:700,fill:C.paper})+mine.map((_,i)=>rect(x+32+i*56,816,44,12,{r:6,fill:C.sky})).join(''),t,TYPE.end+.1+g*.15)}).join('')+caption(scene,t,DARK);
}

/* ---- 마무리: 끝말이 세로로 굴러 멈춘다 (vertical-word-roll-blur-cycle) ---- */
const PROOFS=['출력으로','코드로','테스트로'],PROOF_AT=[1.6,2.9],PROOF_LEN=.55;
const rollEase=x=>x>=1?1:x<=0?0:.7*(1-Math.pow(1-x,5))+.3*(1+2.70158*Math.pow(x-1,3)+1.70158*Math.pow(x-1,2));
const rollAt=t=>sum(PROOF_AT.map(at=>rollEase((t-at)/PROOF_LEN)));
function sceneOutro(scene,t){
  const size=124,row=size*1.35,x=100,y=400,where=rollAt(t),speed=Math.abs(rollAt(t+F)-where)*16;
  const reel=PROOFS.map((word,i)=>{const d=Math.abs(i-where);return d>=1?'':blur(text(x,y+(i-where)*row,word,{size,weight:700,fill:d<.4?C.paper:C.sky,op:1-d}),0,Math.min(12,7*d+speed))}).join('');
  const links=[['시연 재생기','명령을 한 단계씩'],['가이드 영상','만드는 과정 3분'],['GitHub 저장소','코드와 테스트']];
  return rect(0,0,1920,1080,{r:0,fill:C.blue})+rise(text(100,170,'질문을 받으면',{size:44,weight:600,fill:C.tint}),t,.1)+
    clipTo('reel',rect(80,y-row*1.32,900,row*2.45,{r:0,fill:'#000'}),reel)+rise(text(590,y,'답합니다',{size,weight:700,fill:C.paper}),t,.2)+
    links.map(([name,about],i)=>rise(rect(100+i*584,680,552,176,{r:22,stroke:C.sky,sw:3})+text(136+i*584,752,name,{size:42,weight:700,fill:C.paper})+text(136+i*584,812,about,{size:32,fill:C.tint}),t,scene.lines[1][0]+.2+i*.2)).join('')+
    text(1820,920,'나레이션은 AI 합성 음성입니다',{size:28,anchor:'end',fill:C.tint,op:ramp(t,1)})+caption(scene,t,DARK);
}
