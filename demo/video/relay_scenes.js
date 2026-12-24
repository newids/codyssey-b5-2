/* 글이 이끄는 장면: 제목(고쳐 쓰기), 제약(필름스트립), 마무리(낱말 롤러) */

/* typewriter-moves: 평범한 말을 치고, 망설이고, 지우고, 더 빠르게 고쳐 쓴다.
   치기 2프레임, 지우기와 다시 치기 1.5프레임. 속도 차이가 곧 연기다. */
const DRAFT='Git을 써 본 기록',FINAL='Git을 직접 만들고 확인한 기록',KEEP=5;
const TYPE_AT=1.1,HESITATE=16*F;
function retype(t){
  const typedAt=TYPE_AT+DRAFT.length*2*F,eraseAt=typedAt+HESITATE,erased=DRAFT.length-KEEP;
  const againAt=eraseAt+erased*1.5*F,doneAt=againAt+(FINAL.length-KEEP)*1.5*F;
  const value=t<eraseAt?DRAFT.slice(0,Math.max(0,Math.floor((t-TYPE_AT)/(2*F)+1e-6))):
    t<againAt?DRAFT.slice(0,DRAFT.length-Math.floor((t-eraseAt)/(1.5*F)+1e-6)):
    FINAL.slice(0,KEEP+Math.floor((t-againAt)/(1.5*F)+1e-6));
  const blink=from=>Math.floor((t-from)/(4*F))%2===0;
  const caret=t<TYPE_AT-.3?false:t<typedAt?true:t<eraseAt?blink(typedAt):t<doneAt?true:t<doneAt+HESITATE&&blink(doneAt);
  return {value,caret};
}
function sceneTitle(t){
  const y=[800,660],at=[[300,y[0]],[720,y[1]],[1120,y[0]],[1540,y[0]]];
  const hash=(i,when)=>pop(rect(at[i][0]-100,at[i][1]-36,200,72,{r:36,fill:C.paper})+mono(at[i][0],at[i][1]+12,COMMITS[i].hash,{size:34,weight:600,anchor:'middle',fill:C.blue}),t,when,...at[i]);
  const {value,caret}=retype(t),size=68;
  return rect(0,0,1920,1080,{r:0,fill:C.blue})+
    path(`M-20 ${y[0]}H1940`,{stroke:C.paper,sw:8,p:ramp(t,.1,2.4,io)})+
    path(`M300 ${y[0]}C510 ${y[0]} 510 ${y[1]} 720 ${y[1]}H1060C1300 ${y[1]} 1300 ${y[0]} 1540 ${y[0]}`,{stroke:C.paper,sw:8,p:ramp(t,.7,1.8,io)})+
    hash(0,.5)+hash(1,1.1)+hash(2,1.4)+hash(3,2)+
    rise(text(140,330,'Mini Git',{size:210,weight:700,fill:C.paper}),t,.2,50)+
    glyphs(150,450,value,{size,weight:600,fill:C.paper})+
    (caret?rect(150+spanOf(value,size)+8,392,6,72,{r:3,fill:C.paper}):'');
}

/* word-relay-filmstrip: 왼쪽 증거 카드는 낱말이 바뀌는 순간에만 정확히 한 칸 움직인다.
   낱말 묶음의 가운데와 초점 카드의 가운데는 언제나 y=540이다. */
const RULES=[
  {no:'sorted()  list.sort()',verb:'직접 정렬한다',note:'내장 정렬 대신 병합 정렬을 구현'},
  {no:'networkx',verb:'직접 탐색한다',note:'라이브러리 없이 BFS와 위상 정렬을 구현'},
  {no:'파일 내용 추적',verb:'기록만 남긴다',note:'파일 대신 커밋 메타데이터만 기록'},
  {no:'디스크 저장',verb:'메모리에 둔다',note:'저장소 상태는 실행하는 동안만 유지'},
];
const CARD=[120,860,480],CARD_STEP=576,WORD_X=1090;
const CUTS=[0,2.1,4.1,6.1],RULES_END=8.9;
const stripAt=t=>sum(CUTS.slice(1).map(at=>ramp(t,at,18*F,io)));
function evidenceCard(i,t){
  const {no}=RULES[i],{file,code}=DATA.evidence[i],[,w,h]=CARD,dark=i%2===1;
  const [fill,ink]=dark?[C.night,C.snow]:[C.paper,C.ink];
  const cut=ramp(t,CUTS[i]+(i?.75:.95),.4,io),isCode=i<2,size=46;
  const codeSize=Math.min(24,(w-112)/Math.max(...code.map(line=>wide(line,1))));
  return rect(0,0,w,h,{r:26,fill})+text(48,92,no,{size,weight:600,mono:isCode,fill:ink,op:mix(1,.5,cut)})+
    path(`M40 77h${n(spanOf(no,size,isCode)+16)}`,{stroke:dark?C.rose:C.red,sw:6,p:cut})+
    text(w-48,90,'쓰지 않음',{size:28,weight:600,anchor:'end',fill:dark?C.rose:C.red,op:cut})+
    rect(28,132,w-56,h-160,{r:18,fill:dark?C.panel:C.zone})+
    mono(56,178,`mini_git/${file}`,{size:24,weight:600,fill:dark?C.sky:C.blue})+
    code.map((line,k)=>mono(56,222+k*34,line,{size:n(codeSize),fill:ink})).join('');
}
function filmstrip(t){
  const pos=stripAt(t),speed=Math.abs(stripAt(t+F/2)-stripAt(t-F/2))*CARD_STEP,[x,w,h]=CARD;
  return RULES.map((_,i)=>{
    const off=i-pos,far=Math.min(1,Math.abs(off));
    if(Math.abs(off)>1.6)return'';
    const y=540-h/2+off*CARD_STEP;
    return blur(group(evidenceCard(i,t)+rect(0,0,w,h,{r:26,fill:C.deep,op:.62*far}),{x,y,cx:w/2,cy:h/2,s:mix(1,.94,far)}),2.5*far,2.5*far+Math.min(9,speed*.09))}).join('');
}
function relayWord(t){
  return RULES.map(({verb,note},i)=>{
    const from=i?CUTS[i]+7*F:.35,leave=(CUTS[i+1]??Infinity)-2*F,p=ramp(t,leave,8*F,cubicIn);
    if(t<from||p>=1)return'';
    const o={size:108,weight:700,fill:C.paper,op:1-.6*ramp(t,leave-8*F,8*F)};
    return clipTo('word',rect(WORD_X-10,546,840,142,{r:0,fill:'#000'}),group(glyphs(WORD_X,654,verb,o,k=>({y:150*(1-ramp(t,from+k*1.2*F,16*F))})),{y:-150*p}))+
      group(text(WORD_X+4,742,note,{size:32,fill:C.tint}),{op:ramp(t,from+.15,.4)*(1-p),y:12*(1-ramp(t,from+.15,.4))})}).join('');
}
function sceneRules(t,d){
  const p=ramp(t,d-.9,.9,io),now=CUTS.filter(at=>t>=at).length-1,cut=CUTS[now],next=CUTS[now+1]??Infinity;
  const line=ramp(t,cut+(now?10*F:.5),16*F)*(1-ramp(t,next-6*F,6*F)),lineX=CARD[0]+CARD[1]+14;
  /* 파란 화면이 줄어들어 첫 부품인 커밋 카드가 된다 */
  return rect(mix(0,CARD_BIG[0],p),mix(0,CARD_BIG[1],p),mix(1920,CARD_BIG[2],p),mix(1080,CARD_BIG[3],p),{r:28*p,fill:C.blue})+
    group(group(filmstrip(t),{y:(1-ramp(t,0,.7))*260,op:ramp(t,0,.3)})+
      (line>0?path(`M${lineX} 540H${WORD_X-24}`,{stroke:C.tint,sw:4,p:line})+dot(lineX,540,8,C.tint,line):'')+
      rise(text(WORD_X,512,'Mini Git은',{size:108,weight:600,fill:C.tint}),t,.15)+
      rise(mono(WORD_X+4,376,`${now+1} / ${RULES.length}`,{size:32,weight:600,fill:C.tint}),t,.15)+relayWord(t),{op:1-ramp(t,d-1.2,.35)});
}

/* vertical-word-roll-blur-cycle: 앞말은 못 박아 두고 끝 낱말만 롤러처럼 넘긴다.
   이웃 줄은 세로로만 흐리고, 자리를 잡는 순간에만 제 색이 된다. */
const ROLL=['병합 정렬','최소 힙','역색인','Mini Git'],ROLL_AT=[1.9,3,4.1],ROLL_ROW=172,ROLL_DUR=.55;
const outBack=x=>1+2.70158*Math.pow(x-1,3)+1.70158*Math.pow(x-1,2);
const rollEase=x=>.7*(1-Math.pow(1-x,5))+.3*outBack(x);
const rollPos=t=>sum(ROLL_AT.map(at=>ramp(t,at,ROLL_DUR,rollEase)));
function wordRoll(t,x,y,size){
  const p=rollPos(t),speed=Math.abs(rollPos(t+F/2)-rollPos(t-F/2))*ROLL_ROW,last=ramp(t,ROLL_AT.at(-1)+ROLL_DUR,.5);
  const rows=ROLL.map((word,i)=>{
    const d=Math.abs(i-p);if(d>1.7)return'';
    const op=d<1?1-.65*d:Math.max(.1,.35-.23*(d-1)),soft=d<1?6*d:6+4*Math.min(d-1,1);
    return blur(text(x,y+(i-p)*ROLL_ROW,word,{size,weight:700,fill:1-2.4*d>0?C.paper:C.tint,op:op*(d>.5?1-last:1)}),0,soft+Math.min(8,speed*.12))}).join('');
  return clipTo('roll',rect(x-20,y-ROLL_ROW*1.5-size*.35,760,ROLL_ROW*3,{r:0,fill:'#000'}),rows);
}
function sceneEnd(t){
  const wipe=ramp(t,0,.8,io),size=136,y=460,close=5.1;
  const tower=SLOTS.map((name,i)=>{const ty=912-i*98,p=ramp(t,.6+i*.1,.55);
    return group(rect(1440,ty,360,84,{r:14,fill:C.paper})+mono(1468,ty+54,name,{size:30,weight:600,fill:C.blue}),{y:(1-p)*-120,op:p})}).join('');
  const stem='직접 만든';
  return night+rect(0,1080*(1-wipe),1920,1080,{r:0,fill:C.blue})+tower+
    rise(text(140,y,stem,{size,weight:700,fill:C.paper}),t,.8,40)+
    group(wordRoll(t,140+spanOf(stem,size)+42,y,size),{op:ramp(t,1,.5)})+
    rise(text(148,720,'아래에서 위로 9단계, 파일 8개',{size:52,weight:500,fill:C.paper}),t,close)+
    rise(rect(148,790,640,100,{r:16,fill:C.night})+mono(184,854,'python main.py',{size:44,weight:600,fill:C.snow})+(Math.floor(t*2)%2?'':rect(570,814,24,50,{r:2,fill:C.sky})),t,close+.3);
}
