/* 항목 4 확장과 변형 */

/* 4-1: 100개와 1000개에서 센 일의 양, 그리고 개선 방향 */
BODY['4-1']=(t,b)=>{
  const [small,large]=DATA.growth,hot=turn(t,b),y=i=>296+i*206,wideBar=ramp(t,b[0]+1.2,1.4,io);
  const rows=[['PATH','방문한 커밋','path',['자식 목록을 커밋할 때 갱신','양쪽 끝에서 함께 탐색'],b[1]],['작성자순 LOG','정렬 비교 횟수','sort',['기본 LOG는 생성 순서를 사용','정렬 결과를 다음 커밋까지 보관'],b[2]],['SEARCH','흔한 단어의 결과','search',['짧은 목록부터 교집합'],b[3]]];
  return text(140,262,'명령',{size:30,weight:600,fill:C.mute})+text(470,262,'커밋 100개 → 1000개에서 센 값',{size:30,weight:600,fill:C.mute})+(t<b[1]?'':rise(text(1240,262,'개선 방향',{size:30,weight:600,fill:C.mute}),t,b[1]))+
    rows.map(([name,unit,key,fix,at],i)=>{const a=small[key],z=large[key],times=z/a,on=hot===i+1||(hot===0&&i===0);
      return rise(card(100,y(i)-16,1080,190,{on,bad:hot===0&&i===0})+text(140,y(i)+72,name,{size:42,weight:700})+text(140,y(i)+122,unit,{size:30,fill:C.mute})+
        [[a,'100개'],[z,'1000개']].map(([v,label],k)=>text(470,y(i)+58+k*68,label,{size:28,fill:C.mute})+rect(590,y(i)+30+k*68,Math.max(8,(k?260*(times>1?1:.03):260/Math.max(times,1)*(times>1?1:.03))*(k?wideBar:1)),36,{r:8,fill:k&&times>1?C.red:C.blue})+
          mono(1000,y(i)+60+k*68,v,{size:34,weight:700,anchor:'end'})).join('')+rise(text(1158,y(i)+92,times>1.5?`${times<11?Math.round(times):times.toFixed(1)}배`:'그대로',{size:times>1.5?38:28,weight:700,anchor:'end',fill:times>1.5?C.red:C.blue}),t,b[0]+2.6),t,b[0]-.2+i*.15)+
        (t<at?'':rise(card(1210,y(i)-16,610,190,{on:hot===i+1,fill:C.zone})+fix.map((v,k)=>dot(1252,y(i)+(fix.length>1?52:80)+k*62,8,C.blue)+text(1276,y(i)+(fix.length>1?63:91)+k*62,v,{size:32,weight:600})).join(''),t,at))}).join('');
};

/* 4-2: 같은 두 커밋을 두 규칙으로 찾은 결과 */
BODY['4-2']=(t,b)=>{
  const y=i=>300+i*136,at=[b[0],b[1],b[1]+1.2],hot=turn(t,b),short=list=>list?list.map((h,i)=>[h,i]):null;
  const route=(x,yy,list,from)=>list?short(list).map(([h,i])=>pop(hashPill(x+i*208,yy,h,{on:true,w:168}),t,from+i*.15,x+i*208,yy)+(i?path(`M${x+(i-1)*208+86} ${yy}H${x+i*208-86}`,{stroke:C.blue,sw:7,p:ramp(t,from+i*.15,.2)}):'')).join(''):rise(text(x+208,yy+16,'No path',{size:44,weight:700,anchor:'middle',fill:C.red}),t,from);
  return text(140,262,'도착 커밋',{size:30,weight:600,fill:C.mute})+text(700,262,'지금: 무방향',{size:32,weight:700,anchor:'middle',fill:C.blue})+text(1420,262,'부모 방향만',{size:32,weight:700,anchor:'middle',fill:C.blue})+
    DATA.pairs.map(({kind,both,parents},i)=>t<at[i]-.3?'':rise(card(100,y(i)-14,1720,122,{on:i?hot===1:hot===0})+text(140,y(i)+60,kind,{size:36,weight:700})+route(492,y(i)+47,both,at[i]+.3)+path(`M1086 ${y(i)+8}V${y(i)+86}`,{stroke:C.line,sw:3})+route(1212,y(i)+47,parents,at[i]+.8),t,at[i]-.2)).join('')+
    (t<b[2]?'':rise(codeBar(100,722,1720,DATA.directed,{size:32,step:62,hot:t<b[2]+2.6?0:t<b[3]?1:-1}),t,b[2]))+(t<b[3]?'':rise(tag(1520,908,'test_directed_variant_only_follows_parents',{fill:C.blue,ink:C.paper,size:24,h:48}),t,b[3]+.4));
};

/* 4-3: 같은 커밋 네 개가 기준에 따라 다시 줄을 선다 */
BODY['4-3']=(t,b)=>{
  const {commits,plain,log,priority}=DATA.mixed,hot=turn(t,b),of=Object.fromEntries(commits.map(c=>[c.hash,c])),xs=[100,690,1280],y=i=>330+i*118;
  const lists=[['지금 LOG',log,b[0]-.3],['작성자순 정렬',plain,b[0]+.6],['위상 정렬 + 작성자 우선',priority,b[1]+.6]];
  const broken=list=>list.filter((h,i)=>of[h].parents.some(p=>list.indexOf(p)>i));
  return lists.map(([name,list,at],k)=>{if(t<at)return'';const bad=broken(list),src=k===2?lists[0][1]:lists[Math.max(0,k-1)][1];
    return rise(rect(xs[k],220,540,590,{r:24,fill:k===2?C.tint:C.zone})+text(xs[k]+30,284,name,{size:36,weight:700,fill:k===1?C.red:C.blue}),t,at)+
      list.map((h,i)=>{const p=k?ramp(t,at+.2+i*.12,.7,io):1,x=mix(xs[k===2?0:Math.max(0,k-1)],xs[k],p)+24,yy=mix(y(src.indexOf(h)),y(i),p),wrong=bad.includes(h)?ramp(t,b[0]+2,.4):0,c=of[h];
        return group(card(x,yy-10,492,104,{bad:wrong>.5})+text(x+28,yy+54,c.author,{size:36,weight:700})+text(x+150,yy+38,c.message,{size:30})+mono(x+150,yy+76,c.parents.length?`${h} <- ${c.parents[0]}`:h,{size:24,fill:wrong>.5?C.red:C.mute}),{op:k?ramp(p,0,.2):ramp(t,at+i*.08,.4)})}).join('')+
      (bad.length?group(rise(tag(xs[k]+270,848,`${of[bad[0]].message}가 부모보다 먼저`,{fill:C.redT,ink:C.red,size:28}),t,b[0]+2.2),{op:1-ramp(t,b[3]-.3,.3)}):k===2?rise(tag(xs[k]+270,848,'부모가 먼저, 그 안에서 작성자순',{fill:C.blue,ink:C.paper,size:28}),t,b[2]):'')}).join('')+
    (t<b[3]?'':rise(rect(100,820,1130,76,{r:18,fill:C.ink})+mono(130,869,'topological_order(commits, priority=…)',{size:32,weight:600,fill:C.paper})+text(1200,868,'기준만 교체',{size:28,anchor:'end',fill:C.tint}),t,b[3]));
};

/* 4-4: 왼쪽 근거 카드가 한 칸씩 넘어가고 오른쪽 큰 낱말이 교대한다 (word-relay-filmstrip) */
const RELAY=[
  {word:'테스트',note:'기대값을 그대로 적는다',rows:[['순번 (설명용 예시)',['assertEqual(hash,',`            "${DATA.hash.hash}")`]],['난수',['출력에서 hash를 읽어','다음 명령에 넣어야 한다']]]},
  {word:'재현성',note:'몇 번을 실행해도 같다',rows:[['순번 (이 구현)',[`1회  ${DATA.hash.hash}`,`2회  ${DATA.hash.hash}`]],['난수 (설명용 예시)',['1회  3f9a1c7','2회  b07e42d']]]},
  {word:'디버깅',note:'같은 상황을 다시 만든다',rows:[['순번 (이 구현)',['신고받은 hash로','같은 커밋을 찾는다']],['난수',['실행마다 hash가 달라','로그를 맞춰 보기 어렵다']]]},
  {word:'바꾼다면',note:'make_hash를 갈아 끼운다',rows:[['시드 고정',['같은 난수 순서를','다시 만든다']],['가짜 생성기 주입',['테스트가 정한 hash를','차례로 돌려준다']]]}];
BODY['4-4']=(t,b)=>{
  const STEP=18*F,H=560,GAP_Y=90,swift=x=>x<.5?8*x**4:1-Math.pow(-2*x+2,4)/2,pos=sum(b.slice(1).map(at=>swift(clamp((t-at+.1)/STEP)))),speed=Math.abs(sum(b.slice(1).map(at=>swift(clamp((t-at+.1+F)/STEP))))-pos)*24;
  const film=RELAY.map(({rows},i)=>{const d=Math.abs(i-pos);if(d>1.4)return'';const y=275+(i-pos)*(H+GAP_Y),dark=i%2,ink=dark?C.paper:C.ink;
    return blur(group(rect(100,y,960,H,{r:28,fill:dark?C.ink:C.zone,stroke:dark?C.ink:C.line,sw:3})+rows.map(([name,lines],k)=>{const yy=y+34+k*254;
      return rect(136,yy,888,238,{r:20,fill:dark?C.panel:C.paper,stroke:dark?C.nline:C.line,sw:3})+text(172,yy+58,name,{size:32,weight:700,fill:dark?C.sky:k&&i<3?C.mute:C.blue})+lines.map((v,m)=>mono(172,yy+122+m*62,v,{size:38,weight:600,fill:ink})).join('')}).join(''),{cx:580,cy:y+H/2,s:1-.06*Math.min(1,d),op:1-.6*Math.min(1,d)}),0,Math.min(8,3*Math.min(1,d)+speed))}).join('');
  const now=Math.max(0,turn(t,b)),old=now&&t<b[now]+8*F?RELAY[now-1]:null,leave=old?cubicIn(clamp((t-b[now])/(8*F))):0,enter=b[now]+(now?7*F:0);
  const word=[...RELAY[now].word].map((c,i,all)=>c===' '?'':text(1190+spanOf(all.slice(0,i).join(''),124),555+150*(1-ramp(t,enter+i*1.6*F,.4)),c,{size:124,weight:700,fill:C.blue})).join('');
  return clipTo('strip',rect(90,205,980,710,{r:0,fill:'#000'}),film)+path('M1060 555H1160',{stroke:C.blue,sw:5,p:ramp(t,b[now]+10*F,16*F)})+
    mono(1190,390,`0${now+1} / 0${RELAY.length}`,{size:34,weight:600,fill:C.mute})+clipTo('word',rect(1180,430,660,160,{r:0,fill:'#000'}),(old?text(1190,555-160*leave,old.word,{size:124,weight:700,fill:C.fog}):'')+(t>=enter?word:''))+
    rise(text(1194,660,RELAY[now].note,{size:38,weight:500,fill:C.ink}),t,enter+.2,14);
};
