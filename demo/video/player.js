/* 장면 목록, 화면 합성, 재생기 */
const SCENES=[
  {name:'제목',dur:5.6,draw:sceneTitle},
  {name:'제약',dur:RULES_END,draw:sceneRules},
  {name:'Step 1',dur:6.4,draw:sceneCommit,slot:0,caps:[[0,'Step 1. 커밋 노드','누가, 언제, 무슨 메시지로, 어떤 부모 위에 만들었는지 담는다'],[4.3,'Step 1. 커밋 노드','한 번 만든 커밋은 바뀌지 않는다']]},
  {name:'Step 2',dur:9,draw:sceneHash,slot:0,lands:true,caps:[[0,'Step 2. 커밋 hash','순번, 작성자, 메시지를 섞어 SHA-1을 계산한다'],[4.7,'Step 2. 커밋 hash','메시지가 같아도 순번이 다르면 hash가 달라진다']]},
  {name:'Step 3',dur:12.6,draw:sceneRepo,slot:1,lands:true,caps:[[0,'Step 3. 저장소','HEAD는 브랜치를 가리키고, 브랜치는 커밋을 가리킨다'],[6.4,'Step 3. 저장소','커밋하면 새 커밋이 부모에 연결되고 현재 브랜치가 따라온다']]},
  {name:'Step 4',dur:12.6,draw:sceneSort,slot:2,lands:true,caps:[[0,'Step 4. 병합 정렬','하나가 될 때까지 나눈 뒤, 순서를 맞추며 다시 합친다'],[7.1,'Step 4. 병합 정렬','입력이 어떤 순서여도 O(n log n)']]},
  {name:'Step 5',dur:11.6,draw:sceneIndex,slot:3,lands:true,caps:[[0,'Step 5. 역색인','커밋할 때마다 단어를 소문자로 바꿔 색인에 넣는다'],[6.3,'Step 5. 역색인','검색은 색인 한 줄만 본다. 전체 커밋을 훑지 않는다']]},
  {name:'Step 6',dur:21,draw:sceneGraph,slot:4,lands:true,caps:[[0,'Step 6. 그래프 알고리즘','merge 커밋은 부모가 둘이다'],[LOG_AT,'Step 6. log: 위상 정렬','남은 부모가 0인 커밋부터 꺼내면 부모가 항상 먼저 나온다'],[PATH_AT,'Step 6. path: BFS 최단 경로','도착점에서 거리를 재고, 거리가 줄어드는 쪽으로 걷는다'],[PATH_AT+3.4,'Step 6. path: BFS 최단 경로','거리가 같으면 사전순으로 앞선 hash를 고른다'],[ANC_AT,'Step 6. ancestors: 조상 탐색','부모를 따라가며 방문한 커밋을 기억해 한 번만 센다']]},
  {name:'Step 7',dur:8.4,draw:sceneParser,slot:5,lands:true,caps:[[0,'Step 7. 파서','명령어는 소문자로, 따옴표 안은 인자 하나로 읽는다'],[4,'Step 7. 파서','따옴표가 없으면 인자가 둘이 되어 거절한다']]},
  {name:'Step 8',dur:HUB_END+8,draw:sceneCommands,slot:6,lands:true,caps:[[0,'Step 8. 명령 처리',`commands.py가 모듈 ${DATA.hub.length}개를 불러와 한곳에서 부른다`],[HUB_END,'Step 8. 명령 처리','결과를 문자열로 돌려준다. 잘못된 입력에는 정해 둔 문구로 답한다']]},
  {name:'Step 9',dur:8.6,draw:sceneRepl,slot:7,lands:true,caps:[[0,'Step 9. REPL','읽고, 실행하고, 출력하는 일을 exit까지 반복한다']]},
  {name:'실행',dur:PROMPT_END,draw:scenePrompt,stack:true},
  {name:'실행 결과',dur:RUN_END+.4,draw:sceneRun},
  {name:'출력 살펴보기',dur:TOUR_END,draw:sceneTour},
  {name:'diff',dur:6.4,draw:sceneDiff},
  {name:'정렬 비교',dur:7,draw:sceneBench},
  {name:'검증',dur:VERIFY_END,draw:sceneVerify},
  {name:'마무리',dur:8.4,draw:sceneEnd},
].reduce((list,s)=>[...list,{...s,start:list.length?list.at(-1).start+list.at(-1).dur:0}],[]);
const TOTAL=SCENES.at(-1).start+SCENES.at(-1).dur;
const LAND=.7;                        /* 무대가 부품 칸으로 들어가는 시간 */

function stack(T,slot){
  return SLOTS.map((name,i)=>{
    const [x,y,w,h]=slotBox(i),owner=SCENES.find(s=>s.slot===i&&s.lands),landed=owner.start+owner.dur-.18;
    const done=ramp(T,landed,.25),bounce=T>landed?1+.05*Math.exp(-6*(T-landed))*Math.cos(14*(T-landed)):1;
    const active=slot===i&&done<=0;
    return group(rect(x,y,w,h,{fill:C.paper,stroke:active?C.blue:C.line,sw:active?4:2})+(done?rect(x,y,w,h,{fill:C.blue,op:done}):'')+
      mono(x+24,y+52,name,{size:28,weight:600,fill:done>.5?C.paper:active?C.blue:C.mute}),{cx:x+w/2,cy:y+h/2,s:bounce})}).join('');
}
function caption(t,caps){
  const k=caps.filter(c=>t>=c[0]).length-1,[at,title,sub]=caps[k],same=k>0&&caps[k-1][1]===title;
  const line=(y,v,o,from)=>rise(text(480,y,v,o),t,from,14);
  return (same?text(480,130,title,{size:60,weight:700}):line(130,title,{size:60,weight:700},at))+line(192,sub,{size:34,fill:C.mute},at+(k?0:.12));
}
function frame(T){
  const time=Math.max(0,Math.min(TOTAL-.001,T)),scene=SCENES.filter(s=>time>=s.start).at(-1),t=time-scene.start;
  if(scene.stack)return rect(0,0,1920,1080,{r:0,fill:C.paper})+stack(time,-1)+scene.draw(t,scene.dur);
  if(scene.slot===undefined)return (scene.name==='제약'?rect(0,0,1920,1080,{r:0,fill:C.paper})+group(stack(time,0),{op:ramp(t,scene.dur-.5,.5)}):'')+scene.draw(t,scene.dur);
  const [x,y,w,h]=slotBox(scene.slot),p=scene.lands?ramp(t,scene.dur-LAND,LAND-.1,io):0;
  const body=group(scene.draw(t,scene.dur),{cx:MID,cy:620,x:(x+w/2-MID)*p,y:(y+h/2-620)*p,s:mix(1,.06,p),op:1-ramp(p,.8,.2)});
  return rect(0,0,1920,1080,{r:0,fill:C.paper})+stack(time,scene.slot)+group(caption(t,scene.caps),{op:1-p})+body;
}

const $=id=>document.getElementById(id),film=$('film'),capture=location.hash==='#capture';
const clock=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`;
const view={now:0,playing:false,last:0};
function show(T){view.now=Math.max(0,Math.min(TOTAL,T));film.innerHTML=frame(view.now);
  if(capture)return;
  $('seek').value=view.now;$('clock').textContent=`${clock(view.now)} / ${clock(TOTAL)}`;
  $('seek').setAttribute('aria-valuetext',`${SCENES.filter(s=>view.now>=s.start).at(-1).name}, ${clock(view.now)}`)}
function setPlaying(on){view.playing=on;view.last=performance.now();$('play').textContent=on?'일시 정지':'재생';if(on)requestAnimationFrame(tick)}
function tick(at){if(!view.playing)return;show(view.now+Math.max(0,at-view.last)/1000);view.last=at;view.now>=TOTAL?setPlaying(false):requestAnimationFrame(tick)}
const toggle=()=>{if(!view.playing&&view.now>=TOTAL)show(0);setPlaying(!view.playing)};
window.film={show,TOTAL,scenes:SCENES.map(({name,start,dur})=>({name,start,dur})),cues:soundCues};
if(capture){document.body.className='capture';show(0)}
else{
  $('seek').max=TOTAL;$('seek').oninput=e=>{setPlaying(false);show(+e.target.value)};
  $('play').onclick=toggle;film.onclick=toggle;
  addEventListener('keydown',e=>{if(e.target.closest('button,input,a'))return;
    if(e.key===' '){e.preventDefault();toggle()}
    if(e.key==='ArrowRight')show(view.now+3);if(e.key==='ArrowLeft')show(view.now-3)});
  /* 움직임 줄이기를 켠 사람에게는 자동 재생하지 않는다 */
  const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  show(calm?3.5:0);if(!calm)document.fonts.ready.then(()=>setPlaying(true));
}
