/* 항목 3 원리 설명 */

/* 3-1: 왼쪽은 merge가 있는 이력, 오른쪽은 일부러 만든 사이클 */
BODY['3-1']=(t,b)=>{
  const dag=[[210,560],[470,400],[470,720],[740,560]],pairs=[[1,0],[2,0],[3,1],[3,2]],names=['05123e5','806ef5d','56701b8','6b5b581'],mid=[1400,540],R=190,hot=turn(t,b);
  const link=(a,z,o)=>{const d=Math.atan2(z[1]-a[1],z[0]-a[0]);return arrow([a[0]+Math.cos(d)*96,a[1]+Math.sin(d)*40],[z[0]-Math.cos(d)*104,z[1]-Math.sin(d)*44],o)};
  const ring=i=>[mid[0]+R*Math.cos(-Math.PI/2+i*2*Math.PI/3),mid[1]+R*Math.sin(-Math.PI/2+i*2*Math.PI/3)],turns=Math.max(0,t-b[1]-1)*1.6,stop=b[2]+.6,run=Math.min(turns,(stop-b[1]-1)*1.6);
  const visits=Math.floor(run)+1,angle=-Math.PI/2+run*2*Math.PI/3,seen=ramp(t,b[1]-.2,.5);
  const arcs=range(3).map(i=>{const from=-Math.PI/2+i*2*Math.PI/3+.36,to=from+2*Math.PI/3-.72,p=ramp(t,b[1]+.3+i*.2,.4),e=mix(from,to,p),x=mid[0]+R*Math.cos(e),y=mid[1]+R*Math.sin(e);
    return p?`<path d="M${n(mid[0]+R*Math.cos(from))} ${n(mid[1]+R*Math.sin(from))}A${R} ${R} 0 0 1 ${n(x)} ${n(y)}" fill="none" stroke="${C.red}" stroke-width="6"/>`+(p>=1?arrow([x+Math.sin(e)*20,y-Math.cos(e)*20],[x-Math.sin(e)*8,y+Math.cos(e)*8],{stroke:C.red,sw:6,head:24}):''):''}).join('');
  return card(100,212,800,690,{on:hot===0||hot===3})+text(140,276,'커밋 그래프 (DAG)',{size:38,weight:700,fill:C.blue})+
    pairs.map(([a,z],i)=>link(dag[a],dag[z],{stroke:C.blue,sw:5,p:ramp(t,b[0]+.6+i*.2,.4),head:22})).join('')+dag.map((p,i)=>pop(hashPill(...p,names[i],{on:i===3&&hot===0}),t,b[0]+i*.12,...p)).join('')+
    rise(text(740,634,'부모 2개',{size:32,weight:600,anchor:'middle',fill:C.blue}),t,b[0]+1.4)+rise(text(210,634,'시작점',{size:32,weight:600,anchor:'middle',fill:C.blue}),t,b[0]+1.6)+
    (t<b[3]?'':rise(rect(140,800,720,76,{r:16,fill:C.ink})+mono(500,850,'@dataclass(frozen=True)',{size:34,weight:600,anchor:'middle',fill:C.paper}),t,b[3]+.3))+
    group(card(940,212,880,690,{bad:hot===1||hot===2})+text(980,276,'사이클이 있다면 (일부러 만든 예)',{size:38,weight:700,fill:C.red})+arcs+
      ['A','B','C'].map((name,i)=>{const [x,y]=ring(i);return dot(x,y,50,C.red)+dot(x,y,45,C.paper)+mono(x,y+15,name,{size:44,weight:700,anchor:'middle'})}).join('')+
      (turns>0?dot(mid[0]+R*Math.cos(angle),mid[1]+R*Math.sin(angle),16,C.red)+text(1400,532,`${visits}번째`,{size:46,weight:700,anchor:'middle',fill:C.red})+text(1400,580,'방문',{size:32,anchor:'middle',fill:C.mute}):'')+
      (t<b[2]?'':rise(rect(970,800,820,76,{r:16,fill:C.redT})+mono(1380,848,DATA.cycle,{size:25,weight:600,anchor:'middle',fill:C.red}),t,b[2]+.6)),{op:seen});
};

/* 3-2: 줄은 커밋, 칸은 한 번 꺼낼 때마다의 남은 부모 수 */
const kahnAt=(b,i)=>i<1?b[1]+.4:i<2?b[2]+1.9:b[2]+2.6+(i-2)*.7;
BODY['3-2']=(t,b)=>{
  const rows=DATA.commits,x=i=>770+i*146,y=i=>330+i*88,done=DATA.kahn.filter((_,i)=>t>=kahnAt(b,i)).length;
  const head=text(140,262,'커밋',{size:30,weight:600,fill:C.mute})+DATA.kahn.map((_,i)=>rise(text(x(i),262,i?`${i+1}번째`:'처음',{size:30,weight:600,anchor:'middle',fill:C.mute}),t,i?kahnAt(b,i)-.4:b[0])).join('');
  const list=rows.map((c,r)=>rise(rect(100,y(r)-42,1720,80,{r:14,fill:r%2?C.paper:C.zone})+mono(140,y(r)+11,c.hash,{size:34,weight:600})+text(316,y(r)+11,messageLines(c.message)[0],{size:30,fill:C.mute}),t,b[0]+r*.06)).join('');
  const cells=DATA.kahn.map((step,i)=>{const from=i?kahnAt(b,i-1)+.35:b[0]+.6;
    return rows.map((c,r)=>{if(!(c.hash in step.left)||t<from)return'';const left=step.left[c.hash],picked=step.picked===c.hash&&t>=kahnAt(b,i),drop=i&&DATA.kahn[i-1].left[c.hash]!==left;
      return pop(rect(x(i)-52,y(r)-34,104,64,{r:14,fill:picked?C.blue:left===0?C.tint:'none',stroke:left===0?C.blue:'none',sw:3})+mono(x(i),y(r)+13,left,{size:38,weight:left===0||drop?700:500,anchor:'middle',fill:picked?C.paper:drop?C.blue:C.ink}),t,from+r*.03,x(i),y(r))}).join('')}).join('');
  const tie=within(t,b[2],kahnAt(b,1)-.1,.25),out=ramp(t,b[1]+.4,.4);
  return head+list+cells+(tie?group(tag(x(1)+232,y(2)+0,'0이 둘: 먼저 만든 쪽',{fill:C.amberT,ink:C.amber,size:28}),{op:tie}):'')+
    group(text(140,892,'꺼낸 순서',{size:32,weight:700,fill:C.blue}),{op:out})+DATA.kahn.slice(0,done).map((s,i)=>pop(hashPill(410+i*206,882,s.picked,{on:true}),t,kahnAt(b,i)+.1,410+i*206,882)).join('')+
    (t<b[3]?'':rise(mono(1812,892,'O((V+E)logV)',{size:26,weight:700,anchor:'end',fill:C.blue}),t,b[3]+.4));
};

/* 3-3: 왼쪽은 도착점에서 퍼지는 거리, 오른쪽은 방향이 있을 때와 없을 때 */
BODY['3-3']=(t,b)=>{
  const spots={'05123e5':[230,560],'806ef5d':[400,370],'da1122f':[620,370],'a2b633d':[510,750],'bcb3434':[760,560],'6c57917':[900,760]},far=Math.max(...Object.values(DATA.dist)),hot=turn(t,b);
  const waveAt=d=>b[0]+.6+d*1.1,lit=h=>ramp(t,waveAt(DATA.dist[h]),.4),lines=DATA.commits.flatMap(c=>c.parents.map(p=>[c.hash,p]));
  const goal=spots[DATA.goal],ripple=range(far+1).map(d=>{const u=(t-waveAt(d))/1;return u<=0||u>=1?'':`<circle cx="${goal[0]}" cy="${goal[1]}" r="${n(60+300*d*.5+150*u)}" fill="none" stroke="${C.blue}" stroke-width="6" opacity="${n(.35*(1-u))}"/>`}).join('');
  const left=card(100,212,920,690,{on:hot<2})+clipTo('sea',rect(103,215,914,684,{r:18,fill:'#000'}),ripple)+
    lines.map(([a,z])=>path(`M${spots[a]}L${spots[z]}`,{stroke:Math.min(lit(a),lit(z))>.5?C.blue:C.line,sw:6})).join('')+
    Object.entries(spots).map(([h,p])=>rect(p[0]-HASH_W/2,p[1]-31,HASH_W,62,{r:31,fill:C.paper})+hashPill(...p,h,{on:h===DATA.goal})+(lit(h)?pop(dot(p[0]+74,p[1]-36,27,C.amber)+mono(p[0]+74,p[1]-25,DATA.dist[h],{size:32,weight:700,anchor:'middle',fill:C.paper}),t,waveAt(DATA.dist[h]),p[0]+74,p[1]-36):'')).join('')+
    text(510,836,'도착',{size:32,weight:600,anchor:'middle',fill:C.blue})+text(140,270,'도착 커밋에서 잰 거리',{size:34,weight:700,fill:C.blue});
  const {both}=DATA.pairs[1],px=[1190,1440,1690],panel=(top,title,at,free)=>{if(t<at-.2)return'';const link=(i,dir)=>{const from=px[i]+(dir>0?92:-92),to=px[i+dir]+(dir>0?-92:92),p=ramp(t,at+.6,.4);return free?path(`M${from} ${top+170}H${to}`,{stroke:C.blue,sw:7,p}):arrow([from,top+170],[to,top+170],{stroke:C.mute,sw:6,p,head:22})};
    return rise(card(1060,top,760,335,{on:free&&hot===3,bad:!free&&hot===2})+text(1100,top+62,title,{size:34,weight:700,fill:free?C.blue:C.red})+both.map((h,i)=>hashPill(px[i],top+170,h,{on:free&&t>at+1})).join('')+
      (free?link(0,1)+link(1,1):link(0,1)+link(2,-1))+rise(text(1440,top+280,free?`${both.length-1}칸`:'No path',{size:48,weight:700,anchor:'middle',fill:free?C.blue:C.red}),t,at+1.4),t,at)};
  return left+panel(212,'부모 방향으로만',b[2],false)+panel(567,'무방향',b[3],true);
};

/* 3-4: 표, 비교 코드, 실측 막대 */
const SORTS=[['merge','병합 (사용)','n log n','n log n','안정'],['quick','퀵 (비교용)','n log n','n²','안정 (제자리는 불안정)'],['insertion','삽입 (비교용)','n²','n²','안정']];
BODY['3-4']=(t,b)=>{
  const cols=[640,880,1150],hot=turn(t,b),y=i=>280+i*112,time=Object.fromEntries(DATA.bench.filter(r=>r[0]==='sorted').map(r=>[r[2],r[3]])),top=Math.max(...Object.values(time)),bar=ramp(t,b[3]+.4,1.6,io);
  return ['평균','최악','안정성'].map((v,i)=>text(cols[i],252,v,{size:32,weight:600,anchor:'middle',fill:C.mute})).join('')+(t<b[3]?'':rise(text(1340,252,'정렬된 3000개 실측 (ms)',{size:32,weight:600,fill:C.mute}),t,b[3]))+
    SORTS.map(([key,name,avg,worst,stable],i)=>{const from=i?b[0]+.6+i*.3:b[0]-.2,slow=key==='quick'&&hot>=2;
      return rise(card(100,y(i),1720,100,{on:i===0&&hot<2,bad:slow&&hot===2})+text(140,y(i)+63,name,{size:36,weight:700,fill:i?C.ink:C.blue})+mono(cols[0],y(i)+63,avg,{size:36,anchor:'middle'})+
        mono(cols[1],y(i)+63,worst,{size:36,weight:slow?700:500,anchor:'middle',fill:slow?C.red:C.ink})+text(cols[2],y(i)+63,stable,{size:stable.length>2?30:32,anchor:'middle'})+
        (bar?rect(1340,y(i)+28,Math.max(6,260*bar*time[key]/top),44,{r:8,fill:slow?C.red:C.blue})+mono(1784,y(i)+63,(time[key]*bar).toFixed(2),{size:34,weight:700,anchor:'end'}):''),t,from)}).join('')+
    (t<b[1]?'':rise(codeBar(100,650,1010,DATA.stable,{size:34,step:70}),t,b[1])+rise(text(100,816,'키가 같으면 왼쪽 먼저 (설명용 예시)',{size:32,weight:600,fill:C.mute}),t,b[1]+.4)+
      [['왼쪽','Alice','1번째'],['오른쪽','Alice','3번째']].map(([side,who,nth],i)=>{const x=660+i*330,go=ramp(t,b[1]+1.4+i*.7,.6,io),tx=mix(x,1200+i*320,go),ty=mix(780,690,go);
        return rise(rect(tx,ty,290,110,{r:18,fill:i?C.paper:C.blue,stroke:C.blue,sw:4})+text(tx+28,ty+46,`${who}  ${side}`,{size:32,weight:700,fill:i?C.ink:C.paper})+text(tx+28,ty+90,nth,{size:30,fill:i?C.mute:C.tint}),t,b[1]+.5+i*.15)}).join('')+rise(text(1200,860,'합친 뒤에도 1번째가 앞',{size:34,weight:700,fill:C.blue}),t,b[1]+2.8));
};

/* 3-5: 200개를 모두 훑는 검색과 한 번에 짚는 검색 */
BODY['3-5']=(t,b)=>{
  const {total,places,found}=DATA.scan,sweep=ramp(t,b[0]+.2,3.4,linear)*total,hot=turn(t,b),jump=b[1]+.5;
  const grid=range(total).map(i=>{const x=152+(i%20)*40,y=400+Math.floor(i/20)*42,seen=i<sweep,hit=places.includes(i);return rect(x-15,y-15,30,30,{r:7,fill:hit&&seen?C.blue:seen?C.fog:C.zone,stroke:C.line,sw:1.5})}).join('');
  const right=t<b[1]-.2?'':rise(card(1010,212,810,430,{on:hot===1})+text(1050,276,'역색인',{size:38,weight:700,fill:C.blue})+text(1780,276,'O(1 + k)',{size:38,weight:700,anchor:'end',fill:C.blue})+
    rect(1050,330,200,72,{r:14,fill:C.ink})+mono(1150,378,'login',{size:36,weight:700,anchor:'middle',fill:C.paper})+arrow([1262,366],[1370,366],{stroke:C.blue,sw:6,p:ramp(t,jump,.3),head:22})+
    found.map((h,i)=>pop(hashPill(1480,366+i*76,h,{on:true}),t,jump+.3+i*.1,1480,366+i*76)).join('')+rise(text(1050,566,'꺼낸 결과',{size:32,fill:C.mute})+text(1220,570,`${found.length}개`,{size:60,weight:700,fill:C.blue}),t,jump+.7),t,b[1]-.2);
  const cost=t<b[2]?'':rise(card(1010,666,810,236,{on:hot>=2})+text(1050,726,'커밋할 때 미리',{size:34,weight:700,fill:C.blue})+text(1050,776,'메시지 단어마다 색인에 추가',{size:32}),t,b[2])+(t<b[3]?'':rise(path('M1050 806H1780',{stroke:C.line,sw:3})+text(1050,860,'대가: 색인 메모리와 갱신 비용',{size:32,weight:600,fill:C.amber}),t,b[3]));
  return card(100,212,870,690,{on:hot===0})+text(140,276,'순회 검색 (비교용 가정)',{size:38,weight:700})+text(930,276,'O(N × L)',{size:38,weight:700,anchor:'end'})+text(140,334,'확인한 커밋',{size:32,fill:C.mute})+text(330,338,`${Math.floor(sweep)}개`,{size:52,weight:700,fill:sweep>=total?C.red:C.ink})+
    grid+text(140,866,'N은 커밋 수, L은 메시지 길이, k는 결과 수',{size:28,fill:C.mute})+right+cost;
};
