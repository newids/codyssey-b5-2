/* 만드는 과정: Step 1~9 */
const SLOTS=['commit.py','repository.py','sorting.py','inverted_index.py','graph.py','parser.py','commands.py','main.py'];
const slotBox=i=>[80,912-i*98,330,84];
const MID=1160;                       /* 무대 가운데 x */
const COMMITS=DATA.commits,[ROOT,LOGIN,PAY,MERGE]=COMMITS;

/* Step 1, 2: 커밋 카드와 hash */
const CARD_BIG=[740,310,840,580],CARD_SLIM=[480,260,1360,150];
const FIELDS=[['message','"Initial commit"'],['author','"Alice"'],['timestamp',ROOT.time],['parents','()']];
const cells=(x,y,value,shown,fill,ink)=>range(7).map(i=>rect(x+i*38,y,33,50,{r:6,fill})+(i<shown?mono(x+i*38+16.5,y+37,value[i],{size:34,weight:700,anchor:'middle',fill:ink}):'')).join('');
function sceneCommit(t){
  const [x,y,w,h]=CARD_BIG,frozen=ramp(t,4.4,.6);
  const row=(i,name,value)=>rise(mono(x+56,y+92+i*102,name,{size:32,fill:C.tint})+(value?mono(x+330,y+92+i*102,value,{size:36,weight:600,fill:C.paper}):''),t,.35+i*.55);
  return (frozen>0?rect(x-mix(40,16,frozen),y-mix(40,16,frozen),w+2*mix(40,16,frozen),h+2*mix(40,16,frozen),{r:40,stroke:C.blue,sw:5,op:frozen}):'')+
    rect(x,y,w,h,{r:28,fill:C.blue})+row(0,'hash')+rise(cells(x+330,y+55,'',0,'#ffffff38',C.paper),t,.35)+
    FIELDS.map(([name,value],i)=>row(i+1,name,value)).join('')+
    pop(rect(MID-160,y+h-14,320,64,{r:32,fill:C.ink})+mono(MID,y+h+29,'frozen=True',{size:32,weight:600,anchor:'middle',fill:C.paper}),t,4.4,MID,y+h+18);
}

const HEX='0123456789abcdef';
function digest(value,t,at){           /* 왼쪽부터 글자가 정해진다 */
  const fixed=Math.floor(clamp((t-at)/1.2)*40);
  return [...value].map((c,i)=>i<fixed?c:HEX[(i*7+Math.floor(t*24)*(i%5+3))%16]).join('');
}
function hashRow({source,digest:full,hash},t,at,y){
  if(t<at)return'';
  const cut=ramp(t,at+2.1,.5),dx=24*.98;
  const chars=digest(full,t,at+.7),shown=ramp(t,at+.7,.3);
  return rise(text(480,y,'SHA-1 입력',{size:28,fill:C.mute})+mono(660,y,source,{size:36,weight:600,fill:C.ink}),t,at)+
    (shown>0?rect(480,y+28,7*dx+26,66,{r:12,fill:C.blue,op:cut})+
      [...chars].map((c,i)=>mono(493+i*dx+(i<7?0:22*cut),y+74,c,{size:38,weight:i<7?700:400,fill:i<7&&cut>.5?C.paper:C.ink,op:shown*(i<7?1:mix(1,.3,cut))})).join(''):'')+
    (cut>0?text(480+40*dx+80,y+73,'앞 7자리',{size:30,weight:600,fill:C.blue,op:cut}):'');
}
function sceneHash(t){
  const p=ramp(t,0,.8,io),[x,y,w,h]=CARD_BIG.map((v,i)=>mix(v,CARD_SLIM[i],p));
  const col=(cx,name,body)=>mono(cx,CARD_SLIM[1]+52,name,{size:28,fill:C.tint})+body;
  const val=(cx,v)=>mono(cx,CARD_SLIM[1]+110,v,{size:36,weight:600,fill:C.paper});
  const filled=Math.floor(clamp((t-3.7)/.5)*7);
  return rect(x,y,w,h,{r:28,fill:C.blue})+
    group(col(520,'hash',cells(520,CARD_SLIM[1]+72,ROOT.hash,filled,filled?C.paper:'#ffffff38',C.blue))+
      col(860,'seq',val(860,'0'))+col(1010,'author',val(1010,'"Alice"'))+col(1260,'message',val(1260,'"Initial commit"')),{op:ramp(t,.6,.4)})+
    hashRow(DATA.hashes[0],t,1.1,510)+hashRow(DATA.hashes[1],t,4.8,730);
}

/* Step 3: HEAD → 브랜치 → 커밋 */
const POS=[[700,650],[1010,430],[1320,650],[1650,650]];
function commandLine(t,list,y=930){
  const now=list.filter(([at])=>t>=at-.5).at(-1);if(!now)return'';
  const [at,line]=now;
  return rect(480,y-48,1360,76,{r:14,fill:C.ink})+mono(512,y+3,'mini-git>',{size:32,fill:C.fog})+mono(706,y+3,typed(line,t,at-.5,52),{size:32,weight:600,fill:C.paper});
}
const REPO_STEPS=[[.8,'init "Alice"'],[2.3,'commit "Initial commit"'],[4,'branch feature'],[5.3,'switch feature'],[6.8,'commit "Add login feature"'],[8.5,'switch main'],[9.9,'commit "Add payment feature"']];
function sceneRepo(t){
  const [init,first,fork,sw1,c2,sw2,c3]=REPO_STEPS.map(s=>s[0]);
  const under=([x,y])=>[x,y+128],over=([x,y])=>[x,y-84];
  const main=track(t,[[0,under(POS[0])],[c3,under(POS[2])]]);
  const feature=track(t,[[0,over(POS[0])],[c2,over(POS[1])]]);
  const head=track(t,[[0,[main[0]-154,main[1]]],[sw1,[feature[0]-154,feature[1]]],[sw2,[main[0]-154,main[1]]]]);
  const born=(i,at)=>pop(node(POS[i],COMMITS[i],{on:1-ramp(t,at+.9,.5)}),t,at,...POS[i]);
  const link=(at,h)=>path(`M${n(at[0])} ${n(h[0])}V${n(h[1])}`,{stroke:C.blue,sw:4});
  return edge(POS[0],POS[1],{p:ramp(t,c2-.1,.5,io)})+edge(POS[0],POS[2],{p:ramp(t,c3-.1,.5,io)})+
    (t<first?rise(text(POS[0][0],POS[0][1]+12,'커밋 없음',{size:30,anchor:'middle',fill:C.mute}),t,init):'')+
    born(0,first)+born(1,c2)+born(2,c3)+
    pop(branchTag(main,'main'),t,init,...main)+pop(branchTag(feature,'feature'),t,fork,...feature)+
    rise(headTag(head),t,init+.3)+commandLine(t,REPO_STEPS);
}

/* Step 4: 병합 정렬. 나눌 때 내려가고 합칠 때 올라온다 */
const SORT_AT=[0,1.3,2.2,3.1,4.2,5.2,6.2],SORT_LEVEL=[0,1,2,3,2,1,0];
const sortSpot=groups=>{
  const cw=212,gap=12,between=54,total=5*cw+4*gap+(groups.length-1)*(between-gap),flat=[];
  groups.reduce((x,g)=>{g.forEach((id,k)=>flat.push([id,x+k*(cw+gap)]));return x+g.length*(cw+gap)-gap+between},MID-total/2);
  return Object.fromEntries(flat);
};
/* element-body-moves: 정렬이 끝나면 책상을 비스듬히 눕히고 Alice의 카드를 한 장씩 들어 올린다.
   그림자는 책상에 남는다. 첫 장은 내려놓고, 둘째 장은 든 채로 끝난다. */
const DESK_AT=7.6,PICK_AT=[8.7,10];
function liftOf(t,k){
  const u=t-PICK_AT[k],up=k?settle(clamp(u/.8)):cubicOut(clamp(u/(10*F)));
  if(u<=0)return{lift:0,s:1};
  if(k)return{lift:up,s:1+.05*up};
  const down=cubicIn(clamp((u-26*F)/(8*F))),landed=u-34*F;
  return{lift:up-down,s:landed>0?.99+.01*cubicOut(clamp(landed/(5*F))):1+.05*(up-down)};
}
function sortDesk(t){
  const people=DATA.index.commits,order=DATA.sort.stages.at(-1)[0],spot=sortSpot([order]),tilt=ramp(t,DESK_AT,.9,io);
  const cam=camera({rx:30*tilt,cx:MID,cy:375,ty:mix(375,420,tilt),s:mix(1,1.1,tilt),f:1700}),x0=spot[order[0]],picks=order.filter(id=>people[id].author==='Alice');
  const moves=order.map(id=>picks.includes(id)?liftOf(t,picks.indexOf(id)):{lift:0,s:1}),busy=Math.max(...moves.map(m=>clamp(m.lift)));
  const card=(id,{lift,s})=>{
    const c=people[id],mine=picks.includes(id),w=212*s,h=150*s,x=spot[id]-(w-212)/2,y=300-(h-150)/2,z=110*lift,ink=mine?C.paper:C.ink;
    return groundShadow(cam,[x,y,w,h],lift)+layRect(cam,x,y,w,h,z,{r:16,fill:mine?C.blue:C.paper,stroke:C.blue,sw:3})+
      lay(cam,x+24*s,y+62*s,z,text(0,0,c.author,{size:42*s,weight:700,fill:ink}))+layMono(cam,x+24*s,y+114*s,z,`${id+1}번째`,{size:28*s,fill:mine?C.paper:C.mute})};
  const cards=order.map((id,i)=>({lift:moves[i].lift,body:group(card(id,moves[i]),{op:moves[i].lift>.01?1:1-.35*busy})}));
  return layRect(cam,x0-14-40*tilt,286-50*tilt,1136+80*tilt,178+100*tilt,0,{r:22,fill:C.tint})+
    [...cards.filter(c=>c.lift<=.01),...cards.filter(c=>c.lift>.01)].map(c=>c.body).join('');
}
function sceneSort(t){
  const note=rise(text(MID,680,'Alice의 두 커밋은 1번째, 3번째 순서를 그대로 지킨다',{size:40,weight:600,anchor:'middle'}),t,8.2)+
    rise(text(MID,740,'같은 값이면 먼저 온 쪽을 앞에 두는 안정 정렬',{size:32,anchor:'middle',fill:C.mute}),t,8.5);
  return t<DESK_AT?sortFlat(t):sortDesk(t)+text(MID,526,'작성자 순서',{size:36,weight:600,anchor:'middle',fill:C.blue,op:1-ramp(t,DESK_AT,.3)})+note;
}
function sortFlat(t){
  const people=DATA.index.commits,stages=DATA.sort.stages,spots=stages.map(sortSpot);
  const y=track(t,SORT_AT.map((at,i)=>[at,300+SORT_LEVEL[i]*130]),.65);
  const now=SORT_AT.filter(at=>t>=at).length-1,fade=ramp(t,SORT_AT[now],.65);
  const zones=stages[now].map(g=>{const x=spots[now][g[0]];return rect(x-14,y-14,g.length*224-12+28,178,{r:22,fill:now>3?C.tint:C.zone,op:fade})}).join('');
  const done=ramp(t,7.2,.5);
  const cards=people.map((c,id)=>{
    const x=track(t,SORT_AT.map((at,i)=>[at,spots[i][id]]),.65),alice=c.author==='Alice'?done:0;
    const moving=now>0&&spots[now][id]!==spots[now-1][id]&&now>3?Math.sin(Math.PI*clamp((t-SORT_AT[now])/.65)):0;
    return rise(rect(x,y-moving*(id%2?34:-34),212,150,{r:16,fill:C.paper,stroke:C.blue,sw:3})+(alice?rect(x,y,212,150,{r:16,fill:C.blue,op:alice}):'')+
      group(text(x+24,y+62,c.author,{size:42,weight:700,fill:alice>.5?C.paper:C.ink})+mono(x+24,y+114,`${id+1}번째`,{size:28,fill:alice>.5?C.paper:C.mute}),{y:-moving*(id%2?34:-34)}),t,.1+id*.08)}).join('');
  const label=now<1?'만든 순서':now<4?'반으로 나누기':now<6?'작은 이름부터 합치기':'작성자 순서';
  return zones+cards+text(MID,y+226,label,{size:36,weight:600,anchor:'middle',fill:C.blue,op:fade});
}

/* Step 5: 역색인 */
const LIST_X=480,LIST_Y=330,TABLE_X=1150,ROW=48;
function sceneIndex(t){
  const {commits,postings,found}=DATA.index,ask=6.6,hit=8,rowOf=Object.fromEntries(postings.map(([term],i)=>[term,i]));
  const rowY=i=>300+i*ROW,lit=ramp(t,hit,.4);
  const words=commits.flatMap((c,ci)=>c.message.split(' ').map((w,wi,all)=>({ci,w,hash:c.hash,x:LIST_X+150+wide(all.slice(0,wi).join(' ')+(wi?' ':''),28),y:LIST_Y+ci*96})));
  const timed=words.map((o,i)=>({...o,at:.9+o.ci*.95+(i%3)*.14}));
  const seenAt=postings.map(([term])=>Math.min(...timed.filter(o=>o.w.toLowerCase()===term).map(o=>o.at)));
  const list=commits.map((c,i)=>{const on=found.includes(c.hash)?lit:0;
    return rise((on?rect(LIST_X-14,LIST_Y+i*96-46,LIST_X+128,70,{r:12,fill:C.tint,op:on}):'')+mono(LIST_X,LIST_Y+i*96,c.hash,{size:28,weight:600,fill:C.blue})+mono(LIST_X+150,LIST_Y+i*96,c.message,{size:28}),t,.1+i*.08)}).join('');
  const rows=postings.map(([term,hashes],i)=>{
    const p=ramp(t,seenAt[i]+.55,.3),on=term==='login'?lit:0;
    return p<=0?'':(on?rect(TABLE_X-18,rowY(i)-35,708,ROW,{r:10,fill:C.blue,op:on}):'')+mono(TABLE_X,rowY(i),term,{size:30,weight:600,fill:on>.5?C.paper:C.ink,op:p})+
      hashes.map((h,k)=>{const from=timed.find(o=>o.hash===h&&o.w.toLowerCase()===term);return mono(TABLE_X+230+k*160,rowY(i),h,{size:28,fill:on>.5?C.paper:C.mute,op:ramp(t,from.at+.55,.3)})}).join('')}).join('');
  const flying=timed.map(o=>{const p=ramp(t,o.at,.6,io);if(p<=0||p>=1)return'';
    return mono(mix(o.x,TABLE_X,p),mix(o.y,rowY(rowOf[o.w.toLowerCase()]),p)-Math.sin(p*Math.PI)*40,p>.5?o.w.toLowerCase():o.w,{size:30,weight:700,fill:C.blue})}).join('');
  const go=ramp(t,hit-.55,.55,io);
  const query=t<ask-.4?'':commandLine(t,[[ask,'search "LOGIN"']],945)+
    (go>0&&go<1?mono(mix(870,TABLE_X,go),mix(948,rowY(rowOf.login),go),'login',{size:34,weight:700,fill:C.blue}):'');
  return rect(TABLE_X-40,250,730,610,{r:20,fill:C.zone,op:ramp(t,.3,.5)})+list+rows+flying+query+
    (lit?rise(text(LIST_X,LIST_Y+5*96-10,`Found ${found.length} commits`,{size:36,weight:700,fill:C.blue}),t,hit+.3):'');
}

/* Step 6: 위상 정렬, 최단 경로, 조상 */
const GPOS=[[620,560],[1160,400],[1160,690],[1690,560]];
const idOf=hash=>COMMITS.findIndex(c=>c.hash===hash);
const EDGES=[[0,1],[0,2],[2,3],[1,3]];
const LOG_AT=2.8,PATH_AT=8.2,ANC_AT=14.8,GAP=1;
function resultRow(label,items){
  return rect(480,880,1360,96,{r:16,fill:C.ink})+mono(516,940,label,{size:32,weight:600,fill:C.fog})+items;
}
function logBeat(t){
  const order=DATA.graph.order.map(idOf),popAt=order.map((_,k)=>LOG_AT+.9+k*GAP);
  const when=id=>popAt[order.indexOf(id)];
  return {on:id=>ramp(t,when(id),.3),
    over:COMMITS.map((c,id)=>{const parents=c.parents.map(idOf),left=parents.filter(p=>t<when(p)+.35).length;
      const bump=parents.some(p=>Math.abs(t-when(p)-.45)<.12)?1.3:1;
      return badge(GPOS[id],left,{op:ramp(t,LOG_AT,.4),s:bump,fill:left?C.amber:C.blue})}).join(''),
    row:resultRow('log',order.map((id,k)=>{const p=ramp(t,popAt[k]+.1,.6,io),x=730+k*240;
      return p<=0?'':pill(mix(GPOS[id][0],x,p),mix(GPOS[id][1],928,p),COMMITS[id].hash,{fill:C.paper,ink:C.blue,stroke:C.blue})}).join(''))};
}
function pathBeat(t){
  const dist=DATA.graph.dist,steps=DATA.graph.path.replace('Path: ','').split(' -> ').map(idOf),walk=PATH_AT+3.4;
  const seen=id=>PATH_AT+.6+dist[COMMITS[id].hash]*.8,reach=id=>steps.includes(id)?walk+steps.indexOf(id)*1:Infinity;
  return {on:id=>ramp(t,reach(id),.3),
    over:COMMITS.map((c,id)=>pop(badge(GPOS[id],dist[c.hash]),t,seen(id),GPOS[id][0]+86,GPOS[id][1]-34)).join('')+
      rise(mono(MID,560,`${PAY.hash} < ${LOGIN.hash}`,{size:36,weight:700,anchor:'middle',fill:C.blue}),t,walk+.3),
    hot:(a,b)=>{const i=steps.indexOf(a);return i>=0&&steps[i+1]===b?ramp(t,walk+.6+i*1,.4,io):0},
    row:resultRow('path',group(mono(630,940,`${DATA.graph.start} ${DATA.graph.goal}`,{size:32,weight:600,fill:C.paper}),{op:1-ramp(t,walk+2.1,.2)})+rise(mono(630,940,DATA.graph.path,{size:32,weight:600,fill:C.paper}),t,walk+2.3))};
}
function ancestorBeat(t){
  const list=DATA.graph.ancestors.map(idOf),at=list.map((_,k)=>ANC_AT+1.2+k*.9),again=ANC_AT+3.9;
  const travel=(from,to,start,fill)=>{const p=ramp(t,start,.7,io);if(p<=0||p>=1)return'';
    return dot(mix(GPOS[from][0]-92,GPOS[to][0]+92,p),mix(GPOS[from][1],GPOS[to][1],p),13,fill)};
  const root=GPOS[0],knock=ramp(t,again,.25);
  return {on:id=>id===3?ramp(t,ANC_AT+.3,.3):ramp(t,at[list.indexOf(id)],.3),
    over:travel(3,2,at[0]-.7,C.blue)+travel(3,1,at[1]-.7,C.blue)+travel(2,0,at[2]-.7,C.blue)+travel(1,0,again-.7,C.amber)+
      (knock?rise(text(root[0],root[1]-60,'이미 방문함',{size:30,weight:700,anchor:'middle',fill:C.amber}),t,again):''),
    row:resultRow('ancestors',list.map((id,k)=>{const p=ramp(t,at[k]+.1,.6,io);return p<=0?'':pill(mix(GPOS[id][0],860+k*240,p),mix(GPOS[id][1],928,p),COMMITS[id].hash,{fill:C.paper,ink:C.blue,stroke:C.blue})}).join(''))};
}
function sceneGraph(t){
  const beat=t<LOG_AT?null:t<PATH_AT?logBeat(t):t<ANC_AT?pathBeat(t):ancestorBeat(t);
  const start=t<PATH_AT?LOG_AT:t<ANC_AT?PATH_AT:ANC_AT,end=t<PATH_AT?PATH_AT:t<ANC_AT?ANC_AT:Infinity;
  const show=beat?Math.min(ramp(t,start,.4),1-ramp(t,end-.35,.35)):0;
  const p=ramp(t,0,.9,io),pos=GPOS.map((g,i)=>[mix(POS[i][0],g[0],p),mix(POS[i][1],g[1],p)]);
  const grown=i=>i===3?t>=1.2:true;
  const edges=EDGES.map(([a,b])=>edge(pos[a],pos[b],{p:b===3?ramp(t,1,.6,io):1})+(beat?.hot?edge(pos[a],pos[b],{stroke:C.blue,sw:10,p:beat.hot(a,b),op:show}):'')).join('');
  const nodes=COMMITS.map((c,i)=>!grown(i)?'':i===3?pop(node(pos[i],c,{on:beat?beat.on(i)*show:0}),t,1.2,...pos[i]):node(pos[i],c,{on:beat?beat.on(i)*show:0})).join('');
  return edges+nodes+(beat?group(beat.over+beat.row,{op:show}):'');
}

/* Step 7: 파서 */
function parseBeat(t,row){
  const size=60,{line,name,args}=row,x0=MID-wide(line,size)/2,cut=ramp(t,1.1,.7,io);
  const parts=[name,...args],bad=row.out==='Invalid args';
  const boxW=[330,...args.map(a=>Math.max(260,wide(a,48)+80))],total=sum(boxW)+(parts.length-1)*36;
  const lefts=parts.map((_,i)=>MID-total/2+sum(boxW.slice(0,i))+i*36);
  const low=line.toLowerCase(),starts=parts.map((p,i)=>low.indexOf(p.toLowerCase(),i?name.length:0));
  return mono(x0,380,typed(line,t,.1,40),{size,weight:600,fill:C.ink,op:mix(1,.22,cut)})+
    parts.map((part,i)=>{
      const from=line.slice(starts[i],starts[i]+part.length),tx=lefts[i]+boxW[i]/2-wide(part,48)/2;
      return rect(lefts[i],500,boxW[i],180,{r:20,fill:i?C.zone:C.tint,op:cut})+
        text(lefts[i]+boxW[i]/2,552,i?`인자 ${i}`:'명령',{size:28,anchor:'middle',fill:C.mute,op:cut})+
        (cut>0?mono(mix(x0+wide(line.slice(0,starts[i]),size),tx,cut),mix(380,630,cut),cut>.6?part:from,{size:mix(size,48,cut),weight:700,fill:C.blue}):'')}).join('')+
    pop(rect(MID-430,760,860,90,{r:45,fill:bad?C.redT:C.blue})+mono(MID,817,row.out,{size:36,weight:700,anchor:'middle',fill:bad?C.red:C.paper}),t,2.1,MID,805);
}
function sceneParser(t){
  const [good,bad]=DATA.parse,turn=4;
  return group(parseBeat(t,good),{op:1-ramp(t,turn-.35,.35)})+(t>=turn?parseBeat(t-turn,bad):'');
}

/* Step 8: 명령 처리와 에러 메시지 */
function sceneCommands(t){return t<HUB_END?hubIntro(t):commandFlow(t-HUB_END)}
function commandFlow(t){
  const notes=['init 전'],y=i=>330+i*125;
  return rect(960,270,240,600,{r:24,fill:C.blue})+group(mono(1080,560,'execute()',{size:36,weight:700,anchor:'middle',fill:C.paper})+text(1080,612,'문자열 반환',{size:28,anchor:'middle',fill:C.paper}),{op:ramp(t,0,.3)})+
    DATA.errors.map(({line,out:reply},i)=>{
      const at=.7+i*.95,p=ramp(t,at+.45,.5,io);
      return rise(mono(480,y(i)+12,line,{size:36,weight:600})+(notes[i]?text(480,y(i)+52,notes[i],{size:26,fill:C.mute}):''),t,at)+
        path(`M${500+wide(line,36)} ${y(i)}H944`,{stroke:C.line,p:ramp(t,at+.1,.4,io)})+
        (p>0&&p<1?dot(mix(500+wide(line,36),1230,p),y(i),12,p>.62&&p<.9?C.paper:C.blue):'')+
        rise(mono(1236,y(i)+10,reply,{size:26,weight:600,fill:C.red}),t,at+.9,0)}).join('');
}

/* Step 9: REPL */
const LOOP=[['input()','한 줄 읽기'],['execute()','명령 실행'],['print()','결과 출력']];
function sceneRepl(t){
  const spots=[[700,440],[1160,440],[1620,440]],lap=2.2,laps=['log','search "login"','exit'];
  const k=Math.min(2,Math.max(0,Math.floor((t-.9)/lap))),q=clamp((t-.9-k*lap)/lap),last=k===2;
  const at=last?track(q,[[0,spots[0]],[.15,[700,790]]],.35):q<.3?[mix(700,1160,io(q/.3)),440]:q<.6?[mix(1160,1620,io((q-.3)/.3)),440]:null;
  const back=q>=.6&&!last?io((q-.6)/.4):0;
  const round=back<.18?[1620,mix(440,680,back/.18)]:back<.82?[mix(1620,700,(back-.18)/.64),680]:[700,mix(680,440,(back-.82)/.18)];
  const [x,y]=at||round,label=laps[k],w=wide(label,30)+44;
  const active=i=>!last&&(i===0?q<.08||back>.9:i===1?q>.22&&q<.4:q>.52&&q<.68);
  return path('M700 440H1620V680H700V440',{stroke:C.line,sw:8,p:ramp(t,.1,.9,io)})+
    LOOP.map(([name,desc],i)=>rise(rect(spots[i][0]-170,360,340,160,{r:24,fill:active(i)?C.blue:C.tint})+mono(spots[i][0],432,name,{size:40,weight:700,anchor:'middle',fill:active(i)?C.paper:C.ink})+text(spots[i][0],484,desc,{size:28,anchor:'middle',fill:active(i)?C.paper:C.mute}),t,.1+i*.12)).join('')+
    (t>.9?group(rect(x-w/2,y+88,w,56,{r:28,fill:last?C.red:C.ink})+mono(x,y+126,label,{size:30,weight:600,anchor:'middle',fill:C.paper}),{}):'')+
    (last?rise(text(700,1000,'루프를 빠져나와 종료',{size:32,weight:600,anchor:'middle',fill:C.red}),t,.9+2*lap+1):'');
}
