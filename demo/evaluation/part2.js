/* 항목 2 설계 설명 */

/* 2-1: 가운데 Repository에 필드와 모듈이 한꺼번에 이어지고 관 안으로 신호가 흐른다 (integration-hub-map) */
const FIELDS=[['commits','dict[hash, Commit]','커밋 저장'],['branches','dict[name, hash]','이름표'],['head','str','현재 브랜치 이름'],['user','str','새 커밋의 작성자'],['keyword_index, author_index','InvertedIndex','검색']];
const MODULE_ROLE={graph:'탐색: LOG, PATH, ANCESTORS',sorting:'병합 정렬',inverted_index:'단어를 커밋으로 연결',commit:'커밋 노드와 hash'};
const MODULES=DATA.modules.map(line=>line.match(/mini_git\.(\w+)|import (\w+)$/)).map(m=>m[1]??m[2]);
BODY['2-1']=(t,b)=>{
  const hub=[800,400,320,300],hot=turn(t,b),fieldY=i=>216+i*138,modY=i=>240+i*166,flow=(t*1.1)%1;
  const pipe=(from,to,at,i,inward)=>{const p=ramp(t,at,9*F,linear);if(!p)return'';const m=(from[0]+to[0])/2,q=(flow+i*.23)%1,k=inward?q:1-q,u=1-k,
      x=u*u*u*from[0]+3*u*u*k*m+3*u*k*k*m+k*k*k*to[0],y=u*u*u*from[1]+3*u*u*k*from[1]+3*u*k*k*to[1]+k*k*k*to[1];
    return path(`M${from[0]} ${from[1]}C${m} ${from[1]} ${m} ${to[1]} ${to[0]} ${to[1]}`,{stroke:C.tint,sw:14,p})+path(`M${from[0]} ${from[1]}C${m} ${from[1]} ${m} ${to[1]} ${to[0]} ${to[1]}`,{stroke:C.blue,sw:4,p})+(p>=1?dot(x,y,9,C.blue):'')};
  const refer=[2,1,0].map((k,i)=>[k,b[1]+.2+i*.9]),lit=k=>hot===1&&refer.some(([f,at])=>f===k&&t>at);
  return FIELDS.map((_,i)=>pipe([660,fieldY(i)+62],[hub[0],470+i*40],b[0]+.6,i,true)).join('')+MODULES.map((_,i)=>pipe([hub[0]+hub[2],480+i*46],[1260,modY(i)+70],b[2]+.5,i,false)).join('')+
    pop(rect(...hub,{r:30,fill:C.blue})+text(960,540,'Repository',{size:46,weight:700,anchor:'middle',fill:C.paper})+text(960,596,hot===3?'상태를 지키고 불러 쓴다':'상태와 조율',{size:28,anchor:'middle',fill:C.tint}),t,b[0]-.3,960,550)+
    FIELDS.map(([name,type,role],i)=>pop(card(100,fieldY(i),560,124,{on:lit(i)||hot===0})+mono(132,fieldY(i)+52,name,{size:name.length>12?28:36,weight:700})+
      mono(132,fieldY(i)+98,type,{size:28,fill:C.mute})+text(630,fieldY(i)+98,role,{size:28,weight:600,anchor:'end',fill:C.blue}),t,b[0]+.2,380,fieldY(i)+62)).join('')+
    MODULES.map((name,i)=>pop(card(1260,modY(i),560,140,{on:hot===2})+mono(1296,modY(i)+60,`${name}.py`,{size:36,weight:700})+text(1296,modY(i)+110,MODULE_ROLE[name],{size:30,fill:C.mute}),t,b[2],1540,modY(i)+70)).join('');
};

/* 2-2: 조회, 만들기, 겹쳤을 때를 위에서 아래로 */
BODY['2-2']=(t,b)=>{
  const {source,digest:full,hash,longer,made,unique}=DATA.hash,hot=turn(t,b),y=[216,404,676],dx=26;
  const cells=(top,size,on,color=C.blue)=>rect(150,top-42,size*dx+22,62,{r:12,fill:color,op:on})+[...full].map((c,i)=>mono(161+i*dx+(i<size?0:24),top+4,c,{size:40,weight:i<size?700:400,fill:i<size&&on>.5?C.paper:C.mute,op:i<size?1:.45})).join('');
  const grow=ramp(t,b[2]+1.7,.5),fixed=Math.floor(clamp((t-b[1]-1)/1.2)*40),shown=[...full].map((c,i)=>i<fixed?c:'0123456789abcdef'[(i*7+Math.floor(t*24)*(i%5+3))%16]).join('');
  return rise(card(100,y[0],1720,172,{on:hot===0})+text(140,y[0]+56,'조회',{size:34,weight:700,fill:C.blue})+mono(140,y[0]+124,`commits["${hash}"]`,{size:40,weight:600}),t,b[0]-.2)+
      arrow([700,y[0]+108],[900,y[0]+108],{stroke:C.blue,sw:6,p:ramp(t,b[0]+1,.4),head:22})+rise(rect(930,y[0]+58,620,100,{r:18,fill:C.tint})+text(962,y[0]+122,`Commit  ${byHash[hash].message}`,{size:36,weight:600}),t,b[0]+1.3)+rise(mono(1776,y[0]+122,'O(1)',{size:46,weight:700,anchor:'end',fill:C.blue}),t,b[0]+1.7)+
    (t<b[1]-.2?'':rise(card(100,y[1],1720,256,{on:hot===1})+text(140,y[1]+56,'만들기',{size:34,weight:700,fill:C.blue})+mono(300,y[1]+56,source,{size:36,weight:600})+text(1776,y[1]+56,'순번 | 작성자 | 메시지',{size:30,anchor:'end',fill:C.mute})+
      text(140,y[1]+112,'SHA-1',{size:28,fill:C.mute})+(fixed<40?mono(161,y[1]+182,'',{}):'')+(fixed<40?[...shown].map((c,i)=>mono(161+i*dx,y[1]+182,c,{size:40,fill:C.ink})).join(''):cells(y[1]+178,7,ramp(t,b[1]+2.4,.4)))+
      rise(text(1776,y[1]+182,'앞 7자리를 hash로',{size:34,weight:700,anchor:'end',fill:C.blue}),t,b[1]+2.6),t,b[1]))+
    (t<b[2]-.2?'':rise(card(100,y[2],1720,226,{on:hot>=2})+text(140,y[2]+56,'겹치면',{size:34,weight:700,fill:C.blue})+mono(300,y[2]+56,hash,{size:36,weight:600,fill:C.red})+text(482,y[2]+56,'이미 있음 (일부러 겹치게 한 시험)',{size:30,fill:C.mute})+
      (grow>.5?cells(y[2]+140,8,1):cells(y[2]+140,7,ramp(t,b[2]+.6,.4),C.red))+rise(text(1776,y[2]+144,`${longer.length}자리로 늘림`,{size:34,weight:700,anchor:'end',fill:C.blue}),t,b[2]+2),t,b[2]))+
    rise(rect(1300,y[2]+18,484,64,{r:32,fill:C.blue})+text(1542,y[2]+61,`커밋 ${made}번 → hash ${unique}개`,{size:32,weight:700,anchor:'middle',fill:C.paper}),t,b[3]+.4);
};

/* 2-3: 실제 코드가 한 줄씩 실행되면서 색인이 채워진다 */
BODY['2-3']=(t,b)=>{
  const {message,code,words,writer,repeat}=DATA.index,at=[b[0]+.2,b[0]+1.1,b[0]+1.9,b[0]+2.6,b[1],b[1]+1.4,b[2]],hot=turn(t,at);
  const parts=message.split(' '),fly=i=>ramp(t,b[1]+1+i*.45,.7,io),rowY=i=>470+i*82,from=i=>1180+spanOf(parts.slice(0,i).join(' ')+(i?' ':''),36);
  const table=(x,y,w,[term,list],p,on)=>group(card(x,y,w,72,{on,r:14})+mono(x+28,y+47,term,{size:32,weight:700})+mono(x+w-28,y+47,list.join(', '),{size:32,anchor:'end',fill:C.blue,weight:600}),{op:p});
  const gone=ramp(t,b[3]-.4,.3,linear),swap=ramp(t,b[3]-.05,.35);
  return group(text(100,250,'repository.py',{size:30,weight:600,fill:C.mute}))+codeBar(100,276,1010,code.slice(0,4),{size:24,hot:hot<4?hot:3,step:62})+
    text(100,602,'_index(commit)',{size:30,weight:600,fill:C.mute,op:ramp(t,b[0]+2.6,.4)})+group(codeBar(100,622,1010,code.slice(4),{size:23,hot:hot-4,step:62}),{op:ramp(t,b[0]+2.6,.4)})+
    group(text(1150,250,'커밋 메시지',{size:30,weight:600,fill:C.mute})+card(1150,276,670,100)+text(1180,340,message,{size:36,weight:600})+
      text(1150,446,'keyword_index',{size:30,weight:600,fill:C.mute})+words.map((row,i)=>table(1150,rowY(i),670,row,ramp(fly(i),.8,.2),t>=b[1]&&t<b[2])).join('')+
      parts.map((w,i)=>{const p=fly(i);return p<=0||p>=1?'':text(mix(from(i),1178,p),mix(340,rowY(i)+47,p),p>.5?w.toLowerCase():w,{size:mix(36,32,p),weight:700,fill:C.blue})}).join('')+
      text(1150,770,'author_index',{size:30,weight:600,fill:C.mute,op:ramp(t,b[2],.4)})+table(1150,794,670,writer,ramp(t,b[2]+.6,.4),t>=b[2]),{op:1-gone})+
    (swap?group(text(1150,250,'같은 단어가 반복된 메시지',{size:30,weight:600,fill:C.mute})+card(1150,276,670,100)+text(1180,340,'fix fix bug',{size:36,weight:600})+
      text(1150,446,'keyword_index',{size:30,weight:600,fill:C.mute})+repeat.map((row,i)=>table(1150,rowY(i),670,row,ramp(t,b[3]+.6+i*.4,.4),i===0)).join('')+
      rise(tag(1485,690,`fix 목록에는 hash가 ${repeat[0][1].length}개`,{fill:C.blue,ink:C.paper,size:32,h:64}),t,b[3]+1.6),{op:swap}):'');
};

/* 2-4: 책상 위의 카드 세 장을 차례로 들어 올린다. 그림자는 책상에 남는다 (element-body-moves) */
const USERS=[['ANCESTORS','parent_neighbors','시작: 기준 커밋','시작 커밋만 뺀다'],['PATH','undirected_neighbors','시작: 도착 커밋','거리표를 따라 걷는다'],['LOG','build_children','남은 부모 수를 센다','최소 힙으로 꺼낸다']];
BODY['2-4']=(t,b)=>{
  const cam=camera({rx:24,cx:960,cy:660,ty:680,f:2200}),hot=turn(t,b);
  const lift=i=>{const u=t-b[i+1],end=i<2?b[i+2]-.35-b[i+1]:99;return u<=0?0:u<end?settle(clamp(u/.7)):1-cubicIn(clamp((u-end)/.3))};
  const cards=USERS.map(([name,func,start,after],i)=>{const h=lift(i),x=130+i*570,y=470,w=520,z=110*h,on=h>.3;
    const line=(dy,value,o)=>o.mono?layMono(cam,x+36,y+dy,z,value,o,4):lay(cam,x+36,y+dy,z,text(0,0,value,o));
    return {h,body:groundShadow(cam,[x,y,w,370],h)+layRect(cam,x,y,w,370,z,{r:22,fill:on?C.blue:C.paper,stroke:C.blue,sw:4})+line(76,name,{size:50,weight:700,fill:on?C.paper:C.ink})+
      line(142,i<2?'이웃 함수':'함께 쓰는 함수',{size:28,fill:on?C.tint:C.mute})+line(194,func,{mono:true,size:36,weight:600,fill:on?C.paper:C.blue})+line(272,start,{size:32,fill:on?C.paper:C.ink})+line(324,after,{size:32,fill:on?C.paper:C.ink})}});
  const top=hot===3;
  return layRect(cam,60,430,1800,450,0,{r:30,fill:C.tint})+[...cards].sort((a,z)=>a.h-z.h).map(c=>c.body).join('')+
    rise(rect(420,222,1080,120,{r:24,fill:C.ink,op:top?.45:1})+mono(960,298,'bfs_distances(sources, neighbors)',{size:42,weight:700,anchor:'middle',fill:C.paper}),t,b[0]-.2)+
    range(2).map(i=>{const p=ramp(t,b[0]+1.2+i*.3,.5),to=[400,960][i];return path(`M${to===960?960:680} 342V${to===960?430:386}${to===960?'':`H${to}V430`}`,{stroke:C.blue,sw:6,p,op:1-ramp(t,b[3],.4)})}).join('')+
    (top?rise(tag(1555,390,'topological_order에서 사용',{size:28}),t,b[3]+.3):'');
};

/* 2-5: 비스듬히 누운 소스 위로 글이 내려앉고, 화면이 바로 서면 기준을 하나씩 짚는다 (graze-face-tour) */
BODY['2-5']=(t,b)=>{
  const flat=ramp(t,b[0]-.5,2.2,io),cam=camera({rx:mix(34,0,flat),rz:mix(-5,0,flat),cx:960,cy:560,tx:960,ty:560,s:mix(.9,1,flat),f:1700}),hot=turn(t,b);
  const rows=[...DATA.doc.map((v,i)=>[v,318+i*96]),[DATA.comment[0],796]],why=[['무엇을',0],['복잡도',1],['왜',3],['의도',4]];
  const lines=rows.map(([value,y],i)=>{const h=1-fall(clamp((t-(b[0]-.4+i*.22))/.5)),size=i===4?28:32,o={size,weight:500,fill:C.ink},z=44*h;
    return (h>.01?group(blur(layMono(cam,170+z*.3,y+z*.5,0,value,{...o,fill:C.deep},5),3+12*h),{op:.12+.2*(1-h)}):'')+group(layMono(cam,170,y,z,value,o,5),{op:clamp((1-h)*3)})}).join('');
  const marks=flat<1?'':why.map(([label,row],k)=>{const p=ramp(t,b[k]+(k?0:.6),.4);if(!p)return'';const now=hot===k,last=k===1?2:row,y=rows[row][1];
    return rect(140,y-52,1480,rows[last][1]-y+76,{r:14,fill:C.tint,op:now?p:.35})+tag(1712,(y+rows[last][1])/2-12,label,{fill:now?C.blue:C.tint,ink:now?C.paper:C.ink,size:32,h:60})}).join('');
  return layRect(cam,90,210,1740,440,0,{r:26,fill:C.zone,stroke:C.line,sw:3})+layRect(cam,90,690,1740,190,0,{r:26,fill:C.zone,stroke:C.line,sw:3})+marks+lines+
    group(mono(170,248,'merge_sort()의 docstring',{size:26,fill:C.mute})+mono(170,732,'quick_sort()의 주석',{size:26,fill:C.mute}),{op:ramp(flat,.9,.1)});
};
