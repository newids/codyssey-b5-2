/* Step 8 앞부분. integration-hub-map: 파서 페이지가 한 번에 뒤집혀 commands.py 허브가 되고,
   모듈 다섯 개가 동시에 나타난 뒤(1박) 동시에 연결된다(2박). 연결된 뒤에는 관 안으로 신호가 계속 흐른다. */
const HUB=[900,370,520,460],HUB_MID=[1160,600];
const HUB_SPOTS=[[640,380],[640,600],[640,820],[1680,470],[1680,730]];
const FLIP_AT=.5,FLIP_DUR=35*F,CHIP_AT=FLIP_AT+FLIP_DUR+3*F,PIPE_AT=CHIP_AT+10*F,HUB_END=5.4;
const CHIP=[310,124];

function hubPipe([x,y],t){
  const left=x<HUB_MID[0],from=[left?x+CHIP[0]/2:x-CHIP[0]/2,y],to=[left?HUB[0]:HUB[0]+HUB[2],mix(HUB_MID[1],y,.55)];
  const d=curve(from,to),length=Math.hypot(to[0]-from[0],to[1]-from[1]),p=ramp(t,PIPE_AT,9*F,linear);
  if(p<=0)return'';
  const phase=(x*7+y*3)%130,flow=ramp(t,PIPE_AT+9*F,.3);
  const pulse=`<path d="${d}" fill="none" stroke="${C.paper}" stroke-width="7" stroke-linecap="round" pathLength="${n(length)}" stroke-dasharray="26 104" stroke-dashoffset="${n(-(t*30*4.6+phase)%130)}" opacity="${n(flow*.95)}"/>`;
  return path(d,{stroke:C.tint,sw:30,p})+path(d,{stroke:C.blue,sw:15,p})+pulse;
}
function flipFace(t){
  const angle=180*ramp(t,FLIP_AT,FLIP_DUR,cubicOut),isBack=angle>90;
  const [x,y,w,h]=HUB,cam=camera({ry:isBack?angle-180:angle,cx:HUB_MID[0],cy:HUB_MID[1],f:1700});
  const beat=t>PIPE_AT+.4?1+.008*Math.sin((t-PIPE_AT-.4)*5):1;
  const line=(dy,value,o)=>layMono(cam,HUB_MID[0]-spanOf(value,o.size,true)/2,y+dy,0,value,o,1);
  const face=isBack?layRect(cam,x,y,w,h,0,{r:32,fill:C.blue})+line(170,'commands.py',{size:54,weight:700,fill:C.paper})+
      line(248,'execute()',{size:42,weight:600,fill:C.tint})+line(350,`모듈 ${DATA.hub.length}개를 한곳에서`,{size:30,fill:C.paper})
    :layRect(cam,x,y,w,h,0,{r:32,fill:C.zone,stroke:C.line,sw:3})+line(100,'parser.py',{size:42,weight:700,fill:C.ink})+
      [[DATA.parse[0].name,170],[DATA.parse[0].args[0],280]].map(([value,dy],i)=>layRect(cam,x+70,y+dy,w-140,88,0,{r:18,fill:i?C.paper:C.tint})+line(dy+58,value,{size:38,weight:600,fill:C.blue})).join('');
  /* 옆면이 되는 순간만 두 프레임 번쩍인다 */
  const edgeAt=FLIP_AT+FLIP_DUR*(1-Math.cbrt(.5)),flash=Math.max(0,1-Math.abs(t-edgeAt)/(2.5*F));
  return group(face,{cx:HUB_MID[0],cy:HUB_MID[1],s:beat})+
    (flash>0?group(blur(rect(HUB_MID[0]-14,y-20,28,h+40,{r:14,fill:C.sky}),16,6,250)+rect(HUB_MID[0]-4,y-10,8,h+20,{r:4,fill:C.blue}),{op:flash}):'');
}
function hubIntro(t){
  const go=ramp(t,HUB_END-.6,.6,io),gone=1-ramp(t,HUB_END-.6,.3,linear);
  const chips=DATA.hub.map(({file,role},i)=>{const [x,y]=HUB_SPOTS[i],[w,h]=CHIP;
    return pop(rect(x-w/2,y-h/2,w,h,{r:24,fill:C.paper,stroke:C.blue,sw:3})+mono(x,y-4,file,{size:30,weight:700,anchor:'middle'})+text(x,y+38,role,{size:28,anchor:'middle',fill:C.mute}),t,CHIP_AT,x,y)}).join('');
  /* 허브가 그대로 줄어 다음 장면의 execute() 기둥이 된다 */
  const pillar=[960,270,240,600],box=HUB.map((v,i)=>mix(v,pillar[i],go));
  return group(HUB_SPOTS.slice(0,DATA.hub.length).map(spot=>hubPipe(spot,t)).join('')+chips,{op:gone})+
    (go>0?rect(...box,{r:mix(32,24,go),fill:C.blue})+group(flipFace(t),{op:gone}):rise(flipFace(t),t,0));
}
