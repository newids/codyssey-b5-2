/* 결과: 시나리오 실행, 보너스, 테스트와 체크리스트, 마무리 */
const heading=(t,title,sub)=>rise(text(80,130,title,{size:64,weight:700,fill:C.snow}),t,.1)+rise(text(80,188,sub,{size:32,fill:C.fog}),t,.25);

/* 명령마다 [입력 시작, 결과 표시] 시각을 앞에서부터 쌓는다 */
const HOLD={log:3.4,path:2.4,search:2.6};
const RUN=DATA.terminal.reduce((list,{line,out:reply})=>{
  const at=list.length?list.at(-1).end:.8,show=at+line.length/34+.2;
  return [...list,{line,reply:reply.split('\n'),at,show,end:show+(HOLD[line.split(' ')[0]]||.75)}]},[]);
const RUN_END=RUN.at(-1).end;
const TERM=[80,240,1000,760],LH=38,TS=24;
function terminal(t){
  const lines=RUN.filter(r=>t>=r.at).flatMap(r=>[{cmd:typed(r.line,t,r.at)},...(t>=r.show?r.reply.map(v=>({v})):[]),{gap:true}]);
  const heights=lines.map(l=>l.gap?16:LH),total=sum(heights),room=TERM[3]-60;
  const body=lines.map((l,i)=>{const y=TERM[1]+62+sum(heights.slice(0,i))-Math.max(0,total-room);
    if(y<TERM[1]+34||l.gap)return'';
    return l.cmd!==undefined?mono(112,y,'mini-git>',{size:TS,fill:C.fog})+mono(112+wide('mini-git> ',TS),y,l.cmd,{size:TS,weight:600,fill:C.sky}):mono(112,y,l.v,{size:TS,fill:C.snow})}).join('');
  return rect(...TERM,{r:20,fill:C.panel})+body;
}
const RPOS=[[1250,620],[1520,430],[1740,620]];
function liveGraph(t){
  const when=line=>RUN.find(r=>r.line.startsWith(line)).show;
  const born=[when('commit "Initial'),when('commit "Add login'),when('commit "Add pay')],fork=when('branch'),s1=when('switch feature'),s2=when('switch main');
  const log=when('log'),route=when('path'),search=when('search');
  const main=track(t,[[0,[1250,748]],[born[2],[1740,748]]],.5),feature=track(t,[[0,[1250,536]],[born[1],[1520,346]]],.5);
  const head=track(t,[[0,[main[0],main[1]+62]],[s1,[feature[0],feature[1]-62]],[s2,[main[0],main[1]+62]]],.5);
  const glow=i=>t>=search?(i===1?ramp(t,search,.3):0):t>=route?(i!==1?ramp(t,route+(i?.4:0),.3):0):t>=log?ramp(t,log+i*.6,.3)*(1-ramp(t,route-.4,.3)):0;
  const hot=t<search?ramp(t,route+.1,.4,io):0;
  return edge(RPOS[0],RPOS[1],{stroke:C.fog,p:ramp(t,born[1]-.1,.4,io)})+edge(RPOS[0],RPOS[2],{stroke:C.fog,p:ramp(t,born[2]-.1,.4,io)})+
    edge(RPOS[0],RPOS[2],{stroke:C.sky,sw:10,p:hot})+
    born.map((at,i)=>pop(node(RPOS[i],COMMITS[i],{skin:DARK,on:glow(i)}),t,at,...RPOS[i])).join('')+
    (t>=log&&t<route-.4?born.map((_,i)=>pop(badge(RPOS[i],i+1,{fill:C.gold,ink:C.night}),t,log+i*.6,RPOS[i][0]+86,RPOS[i][1]-34)).join(''):'')+
    pop(branchTag(main,'main',DARK),t,RUN[0].show,...main)+pop(branchTag(feature,'feature',DARK),t,fork,...feature)+
    rise(rect(head[0]-56,head[1]-24,112,48,{r:10,fill:C.snow})+mono(head[0],head[1]+10,'HEAD',{size:28,weight:700,anchor:'middle',fill:C.night}),t,RUN[0].show);
}
function sceneRun(t){
  /* 완성된 부품 더미의 맨 위 main.py가 터미널 화면으로 커진다 */
  const p=ramp(t,0,.8,io),box=slotBox(7),full=[0,0,1920,1080];
  return rect(...box.map((v,i)=>mix(v,full[i],p)),{r:14*(1-p),fill:p<.5?C.blue:C.night})+
    (p<.5?'':rect(0,0,1920,1080,{r:0,fill:C.blue,op:1-ramp(t,.4,.4)}))+
    group(heading(t-.4,'실행 결과','미션 결과 예시의 명령을 차례로 입력했다')+terminal(t)+liveGraph(t),{op:ramp(t,.6,.4)});
}

const night=rect(0,0,1920,1080,{r:0,fill:C.night});
function sceneDiff(t){
  const {old,new:fresh,out:lines}=DATA.diff,size=40,y=i=>400+i*96;
  const file=(x,name,rows,start)=>rise(mono(x,310,name,{size:32,fill:C.fog}),t,start)+rows.map((v,i)=>rise(rect(x,y(i)-52,380,76,{r:12,fill:C.panel})+mono(x+24,y(i),v,{size,fill:C.snow}),t,start+.1+i*.1)).join('');
  const kind={' ':[C.panel,C.snow],'-':['#51202b',C.rose],'+':['#4a3413',C.gold]};
  const oldAt=i=>lines.slice(0,i+1).filter(l=>l[0]!=='+').length-1,newAt=i=>lines.slice(0,i+1).filter(l=>l[0]!=='-').length-1;
  const merged=lines.map((l,i)=>{const p=ramp(t,1.4+i*.5,.6,io);if(p<=0)return'';
    const fromNew=l[0]==='+',fx=fromNew?540:80,fy=fromNew?y(newAt(i)):y(oldAt(i)),x=mix(fx,1080,p),yy=mix(fy,y(i),p),[fill,ink]=kind[l[0]];
    return rect(x,yy-52,mix(380,760,p),76,{r:12,fill})+mono(x+24,yy,p>.6?l:l.slice(2),{size,weight:600,fill:ink})}).join('');
  return night+heading(t,'보너스: diff','LCS로 두 파일의 공통 줄을 찾고, 나머지를 삭제와 추가로 표시한다')+file(80,'a.txt',old,.3)+file(540,'b.txt',fresh,.5)+rise(mono(1080,310,'diff a.txt b.txt',{size:32,fill:C.fog}),t,1.2)+merged;
}

const ALGO={merge:'병합',quick:'퀵',insertion:'삽입'},INPUT={random:'무작위 3,000개',sorted:'이미 정렬된 3,000개'};
function sceneBench(t){
  const top=Math.max(...DATA.bench.map(r=>r[3])),grow=ramp(t,1.2,2.6,io);
  const bar=([kind,,algo,ms],i)=>{
    const g=kind==='random'?0:1,y=330+g*340+(i%3)*78,w=Math.max(4,ms/top*1130*grow),mine=algo==='merge';
    return rise(text(80,y+38,ALGO[algo],{size:36,weight:mine?700:500,fill:mine?C.snow:C.fog}),t,.4+i*.07)+
      (grow>0?rect(220,y,w,54,{r:8,fill:mine?C.sky:C.nline})+mono(220+w+20,y+39,`${(ms*grow).toFixed(2)} ms`,{size:34,weight:600,fill:mine?C.snow:C.fog}):'')};
  return night+heading(t,'보너스: 정렬 성능 비교','병합 정렬은 입력 모양이 달라져도 느려지지 않아 log 정렬에 썼다')+
    [0,1].map(g=>rise(text(220,304+g*340,INPUT[g?'sorted':'random'],{size:32,weight:600,fill:C.snow}),t,.3+g*.1)).join('')+DATA.bench.map(bar).join('');
}

function sceneVerify(t){
  const total=sum(DATA.tests.map(r=>r.count)),shown=Math.round(ramp(t,.6,2.4,io)*total);
  let seen=0;                          /* 파일별 시작 번호 */
  const files=DATA.tests.map(({file,count},f)=>{const base=seen;seen+=count;const y=470+f*78;
    return rise(mono(80,y+10,file,{size:28,fill:C.fog}),t,.3+f*.05)+range(count).map(i=>{const on=base+i<shown;return dot(440+i*32,y,on?12:7,on?C.sky:C.nline)}).join('')}).join('');
  const checks=DATA.checks.filter(c=>c.ok).map(({label},i)=>{const y=290+i*62,at=2.6+i*.28,p=ramp(t,at,.35);
    return text(1090,y+11,label,{size:32,weight:500,fill:C.snow,op:mix(.35,1,p)})+rect(1020,y-20,40,40,{r:10,stroke:p>.5?C.sky:C.nline,sw:3,fill:p>.5?C.sky:'none'})+
      path(`M1030 ${y}l8 9 14-17`,{stroke:C.night,sw:5,p})}).join('');
  return night+heading(t,'테스트와 체크리스트','가이드 5장의 테스트와 7장의 최종 점검')+
    rise(mono(74,380,shown,{size:150,weight:700,fill:C.snow})+text(268,376,'개 테스트 통과',{size:44,weight:600,fill:C.snow}),t,.3)+files+group(checks,{op:ramp(t,.5,.5)});
}

function sceneEnd(t){
  const wipe=ramp(t,0,.8,io);
  const tower=SLOTS.map((name,i)=>{const y=912-i*98,p=ramp(t,.6+i*.1,.55);
    return group(rect(1400,y,400,84,{r:14,fill:C.paper})+mono(1432,y+54,name,{size:32,weight:600,fill:C.blue}),{y:(1-p)*-120,op:p})}).join('');
  return night+rect(0,1080*(1-wipe),1920,1080,{r:0,fill:C.blue})+tower+
    rise(text(140,430,'Mini Git',{size:190,weight:700,fill:C.paper}),t,.9,40)+
    rise(text(148,540,'아래에서 위로 9단계, 파일 8개',{size:52,weight:500,fill:C.paper}),t,1.3)+
    rise(rect(148,640,640,100,{r:16,fill:C.night})+mono(184,704,'python main.py',{size:44,weight:600,fill:C.snow})+(Math.floor(t*2)%2?'':rect(570,664,24,50,{r:2,fill:C.sky})),t,1.7);
}
