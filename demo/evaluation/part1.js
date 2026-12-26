/* 항목 1 기능 동작. BODY[번호](t, b): t는 장면 안의 시각, b는 답변마다 시작하는 시각 */

/* 1-1: 왼쪽 터미널의 출력과 오른쪽 저장소의 필드를 나란히 짚는다 */
BODY['1-1']=(t,b)=>{
  const {ran,branches,head,user}=DATA.init,rows=ran.flatMap(({line,out:reply})=>[{cmd:line},...reply.split('\n').map(v=>({v}))]);
  const start=[b[0],b[0]+1.6],hot=turn(t,b),pick=[/Initialized|Branches/,/HEAD|^Current branch/,/user/][hot],second=rows.findLastIndex(r=>r.cmd);
  const lines=rows.map((r,i)=>{const from=start[i>=second?1:0],k=i>=second?i-second:i,y=300+i*66;
    if(r.cmd)return t<from?'':mono(140,y,'mini-git>',{size:32,fill:C.fog})+mono(332,y,typed(r.cmd,t,from,26),{size:32,weight:600,fill:C.paper});
    const lit=pick?.test(r.v)&&t>start[1]+.6?ramp(t,b[hot],.4):0;
    return group((lit?rect(128,y-42,wide(r.v,32)+24,58,{r:10,fill:C.skyT,op:lit}):'')+mono(140,y,r.v,{size:32,fill:C.snow}),{op:ramp(t,from+.55+k*.08,.25)})}).join('');
  const fields=[['main 브랜치','self.branches',`{"main": ${branches.main===null?'None':branches.main}}`],['HEAD','self.head',`"${head}"`],['현재 사용자','self.user',`"${user}"`]];
  return rect(100,220,860,680,{r:24,fill:C.night})+lines+fields.map(([name,field,value],i)=>rise(card(1000,220+i*232,820,216,{on:hot===i})+text(1040,286+i*232,name,{size:40,weight:700})+
    mono(1040,336+i*232,field,{size:28,fill:C.mute})+mono(1040,398+i*232,value,{size:42,weight:600,fill:C.blue})+check(1756,328+i*232,32,ramp(t,b[i]+.8,.5)),t,b[i])).join('');
};

/* 1-2: 명령을 하나 실행할 때마다 표에 한 줄이 생긴다. 바뀐 칸만 칠한다 */
BODY['1-2']=(t,b)=>{
  const at=[b[0]-.3,b[0]+1.3,b[1],b[2]],cols=[['main',970],['feature',1290],['HEAD',1630]];
  const cell=(row,name)=>name==='HEAD'?row.head:row.branches[name]??'없음';
  const steady=ramp(t,b[3],.5);
  return text(140,262,'실행한 명령',{size:32,weight:600,fill:C.mute})+cols.map(([name,x])=>mono(x,262,name,{size:34,weight:600,anchor:'middle',fill:C.mute})).join('')+
    DATA.steps.map((row,i)=>rise(card(100,290+i*150,1720,134,{on:turn(t,at)===i&&!steady})+mono(140,370+i*150,row.line,{size:34,weight:600})+
      cols.map(([name,x])=>{const value=cell(row,name),fresh=!i?name==='main':value!==cell(DATA.steps[i-1],name),on=fresh?ramp(t,at[i]+.45,.4):0;
        return (on?rect(x-110,325+i*150,220,64,{r:32,fill:C.blue,op:on}):'')+mono(x,369+i*150,value,{size:value==='없음'?28:34,weight:fresh?700:500,anchor:'middle',fill:on>.5?C.paper:value==='없음'?C.mute:C.ink})}).join(''),t,at[i])).join('')+
    (steady?rect(842,302,256,560,{r:24,stroke:C.blue,sw:6,op:steady})+group(tag(970,916,'그대로',{fill:C.blue,ink:C.paper}),{op:steady}):'');
};

/* 1-3: 출력된 줄 사이에 자식에서 부모로 선을 긋는다. 선은 모두 위로 향한다 */
BODY['1-3']=(t,b)=>{
  const rowY=i=>268+i*112,place=Object.fromEntries(DATA.order.map((h,i)=>[h,i])),merge=DATA.order.findIndex(h=>byHash[h].parents.length>1),end=ramp(t,b[2],.5);
  const arcs=DATA.order.flatMap((h,i)=>byHash[h].parents.map(p=>[i,place[p]]));
  return DATA.order.map((h,i)=>{const c=byHash[h],on=end&&(i===merge||byHash[DATA.order[merge]].parents.includes(h));
    return rise(card(560,rowY(i)-46,1260,96,{on})+mono(600,rowY(i)+14,`${i+1}`,{size:36,weight:700,fill:C.blue})+mono(660,rowY(i)+13,h,{size:36,weight:600})+text(850,rowY(i)+12,c.message,{size:32})+
      mono(1784,rowY(i)+12,c.parents.length?`<- ${c.parents.join(', ')}`:'부모 없음',{size:28,anchor:'end',fill:on&&i===merge?C.blue:C.mute,weight:on&&i===merge?700:500}),t,b[0]+i*.22)}).join('')+
    arcs.map(([from,to],k)=>{const p=ramp(t,b[1]+k*.3,.6,io),reach=70+(from-to)*92,hot=end&&from===merge,y1=rowY(from),y2=rowY(to);
      return p?path(`M548 ${y1}C${548-reach} ${y1} ${548-reach} ${y2} 540 ${y2}`,{stroke:hot?C.blue:C.mute,sw:hot?8:5,p,op:end&&!hot?.35:1})+(p>=1?dot(540,y2,10,hot?C.blue:C.mute):''):''}).join('')+
    group(text(100,300,'부모',{size:36,weight:700})+text(100,800,'자식',{size:36,weight:700})+arrow([136,750],[136,330],{stroke:C.blue,sw:6,p:ramp(t,b[1]+.4,1,io),head:24}),{op:ramp(t,b[1],.4)});
};

/* 1-4: 최단, 동률, 경로 없음을 한 줄씩 */
const chain=(x,y,list,t,at,o={})=>list.map((h,i)=>pop(hashPill(x+i*236,y,h,{...o,on:o.on}),t,at+i*.25,x+i*236,y)+(i?path(`M${x+(i-1)*236+HASH_W/2+4} ${y}H${x+i*236-HASH_W/2-4}`,{stroke:o.on?C.blue:C.line,sw:6,p:ramp(t,at+i*.25-.1,.3)}):'')).join('');
BODY['1-4']=(t,b)=>{
  const {short,around,tie,none}=DATA.paths,walk=o=>o.out.replace('Path: ','').split(' -> '),y=i=>218+i*232,hot=turn(t,b);
  const other=walk(tie).map((h,i)=>i===1?'806ef5d':h),box=(i,line)=>card(100,y(i),1720,216,{on:hot===i})+mono(140,y(i)+58,line,{size:32,weight:600});
  const verdict=(i,value,at,fill=C.blue)=>rise(text(1776,y(i)+124,value,{size:52,weight:700,anchor:'end',fill}),t,at);
  return rise(box(0,short.line),t,b[0])+chain(650,y(0)+62,walk(short),t,b[0]+.5,{on:true})+chain(650,y(0)+150,around,t,b[0]+1.8)+
      verdict(0,'2칸',b[0]+1.4)+rise(text(1776,y(0)+176,'돌면 3칸',{size:30,anchor:'end',fill:C.mute}),t,b[0]+2.8)+
    rise(box(1,tie.line),t,b[1])+chain(650,y(1)+62,walk(tie),t,b[1]+.5,{on:true})+chain(650,y(1)+150,other,t,b[1]+1.2)+
      rise(mono(1776,y(1)+118,'567… < 806…',{size:36,weight:700,anchor:'end',fill:C.blue}),t,b[1]+1.9)+rise(text(1776,y(1)+168,'둘 다 2칸',{size:30,anchor:'end',fill:C.mute}),t,b[1]+1.9)+
    rise(box(2,none.line),t,b[2])+none.ends.map((h,i)=>pop(hashPill(650+i*472,y(2)+108,h),t,b[2]+.4+i*.2,650+i*472,y(2)+108)).join('')+
      path(`M752 ${y(2)+108}H1020`,{stroke:C.line,sw:6,p:ramp(t,b[2]+.8,.4)})+cross(886,y(2)+108,24,ramp(t,b[2]+1.2,.4,linear))+verdict(2,none.out,b[2]+1.5,C.red);
};

/* 1-5: 조상 카드가 아래에서 날아와 쌓이고, 닿을 때마다 쌓인 카드가 눌린다 (list-stack-press) */
const MAP={'05123e5':[1070,560],'806ef5d':[1240,420],'da1122f':[1420,420],'a2b633d':[1330,700],'bcb3434':[1590,560],'6c57917':[1750,560]};
const smallNode=(h,on,{op=1,ring=false}={})=>{const [x,y]=MAP[h];return rect(x-70,y-27,140,54,{r:27,fill:on?C.blue:C.paper,stroke:C.blue,sw:ring?7:3,op})+mono(x,y+9,h,{size:26,weight:600,anchor:'middle',fill:on?C.paper:C.ink,op})};
const smallEdges=(style=()=>({}))=>DATA.commits.flatMap(c=>c.parents.map(p=>{const a=MAP[c.hash],z=MAP[p];return path(`M${a[0]-66} ${a[1]}L${z[0]+66} ${z[1]}`,{stroke:C.line,sw:5,...style(c.hash,p)})})).join('');
const LANDING=22*F*.86,flight=x=>{const p=1-Math.pow(1-x,3);return p+Math.sin(Math.PI*x)*.045*x},dent=(t,at)=>{const k=(t-at)/(8*F);return k<=0||k>=1?0:Math.sin(Math.PI*k)};
const ancestorAt=(b,i)=>i<2?b[0]+1+i*1.1:b[1]-.2+(i-2)*.75;
BODY['1-5']=(t,b)=>{
  const {line,found}=DATA.ancestors,land=found.map((_,i)=>ancestorAt(b,i)+LANDING),seen=land.filter(at=>t>=at).length,meet='05123e5',again=ramp(t,b[2],.5);
  const cards=found.map((h,i)=>{const p=clamp((t-ancestorAt(b,i))/(22*F));if(!p)return'';
    const e=flight(p),air=1-Math.min(1,e),push=Math.max(0,...land.slice(i+1).map(at=>dent(t,at))),y=330+i*114+700*(1-e)+9*push,hot=again&&h===meet;
    return `<g transform="rotate(${n((i%2?-2:2)*air)} 520 ${n(y+50)})">${air>.01?blur(rect(108,y+14+30*air,824,96,{r:20,fill:C.deep,op:.22*(1-air*.5)}),6+16*air):''}${card(100,y,840,100,{on:hot})}${mono(140,y+62,h,{size:36,weight:600,fill:C.blue})}${text(340,y+61,messageLines(byHash[h].message)[0],{size:32})}</g>`}).join('');
  const start=line.split(' ')[1],reached=new Set(found.slice(0,seen));
  return rect(100,220,840,84,{r:18,fill:C.ink})+mono(136,273,line,{size:34,weight:600,fill:C.paper})+cards+
    smallEdges((child,parent)=>reached.has(parent)&&(child===start||reached.has(child))?{stroke:C.blue,sw:again&&parent===meet?9:6}:{})+
    DATA.commits.map(c=>smallNode(c.hash,reached.has(c.hash),{ring:c.hash===start||(again&&c.hash===meet)})).join('')+
    text(1750,506,'시작',{size:28,weight:600,anchor:'middle',fill:C.blue})+(again?rise(text(1070,506,'한 번만',{size:28,weight:700,anchor:'middle',fill:C.blue}),t,b[2]):'')+
    text(1060,310,'찾은 조상',{size:36,weight:600,fill:C.mute})+text(1240,314,`${seen}개`,{size:64,weight:700,fill:C.blue});
};

/* 1-6: 유리 입력창에 명령을 치면 아래 목록이 걸러지거나 다시 줄을 선다 (glass-pill-dictation-typing) */
BODY['1-6']=(t,b)=>{
  const now=Math.max(0,turn(t,b)),{line,hits,order}=DATA.queries[now],begin=DATA.people.map(c=>c.hash),done=b[now]+.2+line.length/24,typing=typed(line,t,b[now]+.1,24);
  const light=t<b[0]?1:1-ramp(t,b[now]+.1,line.length/24+.2,linear),slots=k=>DATA.queries[k]?.order??begin;
  const place=(h,k)=>k<0?begin.indexOf(h):slots(k).indexOf(h),p=ramp(t,done,.8,io),entry=ramp(t,b[0]-.5,20*F);
  const bar=rect(340,216,1240,116,{r:58,fill:C.night})+clipTo('ask',rect(340,216,1240,116,{r:58,fill:'#000'}),glow('askA',1400,300,420,C.blue,.95*light)+glow('askB',1530,270,220,C.sky,.8*light))+
    rect(340,216,1240,116,{r:58,stroke:C.sky,sw:3,op:.5})+mono(400,289,typing,{size:44,weight:600,fill:C.snow})+(t<done?rect(404+wide(typing,44),250,4,50,{r:2,fill:C.snow}):'');
  const rows=DATA.people.map((c,i)=>{
    const spot=mix(place(c.hash,now-1),place(c.hash,now),p),was=DATA.queries[now-1]?.hits,wasIn=was?+was.includes(c.hash):1,isIn=hits?+hits.includes(c.hash):1;
    const lit=mix(wasIn,isIn,p),y=370+spot*106,on=hits&&isIn&&p>.5,byName=!hits&&line.includes('author')&&p>.5,byDate=!hits&&!line.includes('author')&&p>.5;
    return {spot,body:group(card(240,y,1440,94,{on})+mono(280,y+59,c.hash,{size:34,weight:600,fill:C.blue})+text(480,y+59,c.message,{size:34,weight:500})+
      (byName?rect(1140,y+18,140,58,{r:12,fill:C.tint}):'')+text(1210,y+59,c.author,{size:34,weight:byName||(on&&now===1)?700:500,anchor:'middle'})+
      (byDate?rect(1488,y+18,160,58,{r:12,fill:C.tint}):'')+mono(1568,y+59,c.time.slice(11,16),{size:34,weight:byDate?700:500,anchor:'middle'}),{op:mix(.28,1,lit)})}});
  const count=hits&&t>done?rise(tag(1790,274,`${hits.length}개`,{fill:C.blue,ink:C.paper,size:34,h:62}),t,done):'';
  return blur(group(bar,{cx:960,cy:274,s:mix(1.25,1,entry)}),6*(1-entry))+rows.map(r=>r.body).join('')+['시각은','시연용 값'].map((v,i)=>text(1766,830+i*38,v,{size:28,anchor:'middle',fill:C.mute})).join('')+count;
};
