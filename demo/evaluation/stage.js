/* 장면 순서, 효과음 시각표, 녹화용 창구. render_film.py가 window.film을 읽는다. */
const SCENES=DATA.scenes,TOTAL=SCENES.at(-1).start+SCENES.at(-1).dur,SLIDE=.5;
const DRAW={intro:sceneIntro,outro:sceneOutro},drawScene=(scene,t)=>(DRAW[scene.id]??sceneItem)(scene,t);
function frame(T){
  const time=Math.max(0,Math.min(TOTAL-.001,T)),i=SCENES.findLastIndex(s=>time>=s.start),scene=SCENES[i],t=time-scene.start,p=i?ramp(t,0,SLIDE,io):1;
  return p<1?drawScene(SCENES[i-1],SCENES[i-1].dur-.001)+group(drawScene(scene,t),{y:1080*(1-p)}):drawScene(scene,t);
}
/* [답변 차례, 답변 시작부터의 시각, 소리, 값]. 장면 코드의 시각과 맞춘다 */
const HITS={
  '1-1':[[0,.8,'lock'],[1,.8,'lock'],[2,.8,'lock']],
  '1-2':[[0,.1,'pop',0],[0,1.7,'pop',1],[1,.45,'whoosh',.5],[2,.45,'chime',1],[3,.1,'tick',3]],
  '1-3':[...range(6).map(i=>[0,i*.22,'tick',i]),...range(6).map(i=>[1,i*.3+.5,'pop',i]),[2,.2,'chime',2]],
  '1-4':[[0,.5,'pop',0],[0,.75,'pop',1],[0,1,'pop',2],[0,1.5,'chime',1],[1,.5,'pop',0],[1,1.9,'chime',2],[2,.5,'pop',1],[2,1.3,'error']],
  '1-5':[...range(2).map(i=>[0,1+i*1.1+LANDING,'tap']),...range(3).map(i=>[1,-.2+i*.75+LANDING,'tap']),[2,.2,'chime',2]],
  '1-6':DATA.queries.flatMap(({line,hits},k)=>[...range(Math.floor(line.length/2)).map(i=>[k,.1+i/12,'key',i]),[k,.3+line.length/24,hits?'chime':'whoosh',hits?k:.7]]),
  '2-1':[[0,.2,'pop',2],[0,.6,'whoosh',.5],[1,.2,'tick',0],[1,1.1,'tick',2],[1,2,'tick',4],[2,0,'pop',3],[2,.5,'whoosh',.5],[3,.1,'chime',1]],
  '2-2':[[0,1.3,'chime',1],[1,1,'shimmer',1.2],[1,2.5,'lock'],[2,.6,'error'],[2,1.8,'lock'],[3,.5,'chime',2]],
  '2-3':[...[.2,1.1,1.9,2.6].map((at,i)=>[0,at,'tick',i]),...range(3).map(i=>[1,1.6+i*.45,'pop',i]),[2,.7,'pop',3],[3,.7,'pop',1],[3,1.7,'lock']],
  '2-4':[[0,0,'pop',1],[0,1.2,'tick',2],...[1,2,3].map(i=>[i,0,'whoosh',.4]),[2,-.05,'tap'],[3,-.05,'tap']],
  '2-5':[...range(5).map(i=>[0,.1+i*.22,'tap']),[1,.1,'tick',1],[2,.1,'tick',2],[3,.1,'tick',4]],
  '3-1':[[0,.4,'pop',1],[0,1.4,'chime',1],[1,1,'whoosh',.6],...range(4).map(i=>[1,1.6+i*.625,'tick',i]),[2,.7,'error'],[3,.4,'lock']],
  '3-2':[[0,.6,'pop',1],[1,.5,'lock'],[1,.8,'tick',2],[2,.1,'tick',4],[2,2,'lock'],...range(4).map(i=>[2,2.7+i*.7,'pop',i+1]),[3,.5,'chime',2]],
  '3-3':[...range(3).map(d=>[0,.6+d*1.1,'tick',d]),[1,.2,'chime',0],[2,.6,'whoosh',.4],[2,1.4,'error'],[3,.7,'whoosh',.4],[3,1.4,'chime',2]],
  '3-4':[[0,.1,'pop',1],[0,.9,'tick',1],[0,1.2,'tick',2],[1,1.9,'lock'],[1,2.6,'lock'],[2,.1,'error'],[3,.4,'whoosh',1.4],[3,2,'lock']],
  '3-5':[...range(12).map(i=>[0,.3+i*.28,'tick',i%5]),[1,.5,'whoosh',.3],[1,.9,'chime',2],[2,.1,'pop',1],[3,.1,'tick',0]],
  '4-1':[[0,1.2,'whoosh',1.4],[0,2.7,'error'],[1,.1,'pop',1],[2,.1,'pop',2],[3,.1,'pop',3]],
  '4-2':[[0,.4,'pop',1],[0,.9,'chime',1],[1,.8,'error'],[1,2,'error'],[2,.1,'tick',1],[2,2.6,'tick',3],[3,.5,'chime',2]],
  '4-3':[[0,.8,'whoosh',.7],[0,2.1,'error'],[1,.8,'whoosh',.7],[2,.1,'chime',2],[3,.1,'lock']],
  '4-4':[[0,.1,'pop',0],...[1,2,3].flatMap(i=>[[i,-.1,'whoosh',.5],[i,.5,'lock']])],
};
function soundCues(){
  const typing=(from,count,step)=>range(count).map(i=>[from+i*step,'key',i]),intro=[...typing(TYPE.start,FIRST.length,4*F),...typing(TYPE.wipe,FIRST.length,3*F),...typing(TYPE.again,SECOND.length,3*F),...GROUP_IDS.map((_,g)=>[TYPE.end+.1+g*.15,'pop',g])];
  const outro=SCENES.at(-1),last=[...PROOF_AT.map(at=>[at,'whoosh',.5]),[PROOF_AT.at(-1)+PROOF_LEN,'chime',0],...range(3).map(i=>[outro.lines[1][0]+.2+i*.2,'pop',i+1])].map(([at,...rest])=>[outro.start+at,...rest]);
  return [...intro,...QUESTIONS.flatMap(s=>[[s.start,'whoosh',.6],[s.start+.3,'pop',+s.id[0]],[s.start+s.q-SWAP,'whoosh',.6],
    ...HITS[s.id].map(([line,at,kind,value=0])=>[s.start+s.lines[line][0]+at,kind,value])]),[outro.start,'whoosh',.6],...last].sort((a,z)=>a[0]-z[0]);
}
const film=document.getElementById('film'),show=T=>{film.innerHTML=frame(T)};
window.film={show,TOTAL,scenes:SCENES.map(({id,start,dur})=>({name:id,start,dur})),cues:soundCues};
show(+new URLSearchParams(location.search).get('t')||0);
