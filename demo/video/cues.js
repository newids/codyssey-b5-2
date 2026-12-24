/* 효과음 시각표. 장면이 쓰는 시각 상수를 그대로 읽으므로 장면을 고치면 소리도 따라 움직인다.
   한 줄은 [장면 안의 시각, 소리, 값]이고 값은 음 높이 순번이나 길이(초)다. 소리는 synth.py가 만든다. */
const KEY_GAP=.07;                     /* 글자가 더 빨리 찍혀도 타자 소리는 이 간격으로 낸다 */
const keyCues=(at,value,step=1/34)=>range(Math.max(1,Math.floor(value.length*step/KEY_GAP))).map(i=>[at+i*Math.max(step,KEY_GAP),'key',i]);
const commandCues=list=>list.flatMap(([at,line],i)=>[...keyCues(at-.5,line,1/52),[at,'pop',i]]);

const CUES={
  '제목'(){
    const erase=TYPE_AT+DRAFT.length*2*F+HESITATE,gone=DRAFT.length-KEEP;
    return [[.1,'whoosh',1.4],...[.5,1.1,1.4,2].map((at,i)=>[at,'pop',i]),...keyCues(TYPE_AT,DRAFT,2*F),
      ...keyCues(erase,'x'.repeat(gone),1.5*F),...keyCues(erase+gone*1.5*F,FINAL.slice(KEEP),1.5*F)];
  },
  '제약':()=>[...CUTS.slice(1).map(at=>[at,'whoosh',.6]),...CUTS.map((at,i)=>[at+(i?.75:.95),'strike']),[RULES_END-.9,'whoosh',.9]],
  'Step 1':()=>[...range(5).map(i=>[.35+i*.55,'tick',i]),[4.4,'lock']],
  'Step 2':()=>[0,3.7].flatMap(at=>[[1.1+at,'tick',0],[1.8+at,'shimmer',1.2],[3.2+at,'lock']]),
  'Step 3':()=>commandCues(REPO_STEPS),
  'Step 4':()=>[...SORT_AT.slice(1).map(at=>[at,'whoosh',.5]),[7.2,'chime',0],[DESK_AT,'whoosh',.9],...PICK_AT.map((at,i)=>[at,'pop',2+i]),[PICK_AT[0]+34*F,'tap']],
  'Step 5':()=>[...DATA.index.commits.map((_,i)=>[.9+i*.95,'whoosh',.5]),...DATA.index.commits.map((_,i)=>[1.5+i*.95,'tick',i]),
    ...keyCues(6.1,'search "LOGIN"',1/52),[8,'chime',2]],
  'Step 6'(){
    const steps=DATA.graph.path.split(' -> ').length,far=Math.max(...Object.values(DATA.graph.dist));
    return [[1.2,'pop',3],...DATA.graph.order.map((_,k)=>[LOG_AT+.9+k*GAP,'pop',k]),...range(far+1).map(d=>[PATH_AT+.6+d*.8,'tick',d]),
      ...range(steps).map(k=>[PATH_AT+3.4+k,'chime',k]),...DATA.graph.ancestors.map((_,k)=>[ANC_AT+1.2+k*.9,'pop',3-k]),[ANC_AT+3.9,'error']];
  },
  'Step 7':()=>DATA.parse.flatMap(({line,out:reply},i)=>[...keyCues(i*4+.1,line,1/40),[i*4+1.1,'whoosh',.6],[i*4+2.1,reply==='Invalid args'?'error':'chime',1]]),
  'Step 8':()=>[[FLIP_AT,'whoosh',1],[CHIP_AT,'pop',1],[CHIP_AT+.08,'pop',3],[PIPE_AT+9*F,'lock'],...DATA.errors.map((_,i)=>[HUB_END+1.6+i*.95,'error'])],
  'Step 9':()=>[...range(2).flatMap(k=>[0,.3,.6].map((part,i)=>[.9+(k+part)*2.2,'tick',i])),[5.3,'tick',0],[5.3+.15*2.2,'whoosh',.8]],
  '실행'(){const at=PILL_AT+8*F;return [[0,'whoosh',.9],...keyCues(at,PILL_LINE,3*F),[at+PILL_LINE.length*3*F+.35,'lock']]},
  '실행 결과':()=>RUN.flatMap(({line,at,show},i)=>[...keyCues(at,line),HOLD[line.split(' ')[0]]?[show,'chime',i%3]:[show,'pop',i%4]]),
  '출력 살펴보기':()=>[[0,'whoosh',1.6],...range(3).map(i=>[(.42+i*.17)*(TOUR_END-.5),'tap'])],
  'diff':()=>DATA.diff.out.map((line,i)=>[1.4+i*.5,line[0]===' '?'tick':'pop',i%4]),
  '정렬 비교':()=>[[1.2,'whoosh',2.4],[3.8,'lock']],
  '검증':()=>[...DATA.tests.map((_,i)=>[stackLand(i),'tap']),...DATA.checks.map((_,i)=>[CHECKS_AT+i*.24,'tick',i%5]),[CHECKS_AT+DATA.checks.length*.24+.1,'chime',2]],
  '마무리':()=>[[0,'whoosh',.9],...SLOTS.map((_,i)=>[.85+i*.1,'tick',i%5]),...ROLL_AT.map(at=>[at,'whoosh',.5]),[5.1,'chime',0],[5.4,'pop',1]],
};
/* 전체 영상 기준 시각으로 옮긴 표 */
const soundCues=()=>SCENES.flatMap(({name,start,dur,lands})=>[...(CUES[name]?.()??[]).map(([at,kind,value=0])=>[start+at,kind,value]),
  ...(lands?[[start+dur-LAND,'whoosh',.6],[start+dur-.18,'land',0]]:[])]).sort((a,b)=>a[0]-b[0]);
