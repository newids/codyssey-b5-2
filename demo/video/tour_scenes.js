/* 결과 화면을 다루는 장면: 유리 입력창, 출력 위 저공 비행, 테스트 카드 쌓기 */
const night=rect(0,0,1920,1080,{r:0,fill:C.night});

/* glass-pill-dictation-typing: 빛나며 기다리던 입력창이 글자를 받는 만큼 빛을 거둔다. */
const PILL=[340,474,1240,132],PILL_AT=.75,PILL_LINE='python main.py';
function scenePrompt(t){
  /* 완성된 부품 더미의 맨 위 main.py가 화면 전체로 커진다 */
  const p=ramp(t,0,.8,io),full=[0,0,1920,1080];
  const cover=rect(...slotBox(7).map((v,i)=>mix(v,full[i],p)),{r:14*(1-p),fill:C.blue});
  const dim=ramp(t,.35,.4,linear);
  if(t<PILL_AT)return cover+group(night,{op:dim});
  const at=PILL_AT+8*F,step=3*F,end=at+PILL_LINE.length*step,k=t-PILL_AT;
  const light=1-ramp(t,at,end-at+.3,x=>x*x*(3-2*x)),shown=PILL_LINE.slice(0,Math.max(0,Math.floor((t-at)/step+1e-6)));
  const [x,y,w,h]=PILL,mid=[960,540],hit=ramp(t,end+.35,.12)*(1-ramp(t,end+.5,.2));
  const leave=ramp(t,end+.6,.35,linear);      /* 빛과 버튼을 거두고 터미널 판의 색으로 바뀐다 */
  const lamps=glow('lampA',1330,600,430,C.blue,.25+.75*light)+glow('lampB',1500,520,230,C.sky,.12+.6*light);
  const inner=`<linearGradient id="inner"><stop offset="0" stop-color="${C.sky}" stop-opacity="0"/><stop offset=".38" stop-color="${C.sky}" stop-opacity=".14"/><stop offset=".78" stop-color="${C.sky}" stop-opacity=".55"/><stop offset="1" stop-color="${C.tint}" stop-opacity=".95"/></linearGradient>`;
  const button=[x+w-66,540],on=light>.5;
  const body=clipTo('pill',rect(x,y,w,h,{r:66,fill:'#000'}),blur(lamps,26))+inner+
    rect(x,y,w,h,{r:66,fill:'#ffffff',op:.09})+rect(x,y,w,h,{r:66,fill:'url(#inner)',op:light})+rect(x,y,w,h,{r:66,fill:C.panel,op:leave})+rect(x,y,w,h,{r:66,stroke:C.fog,sw:2,op:mix(.55,1,leave)})+
    mono(x+58,560,shown,{size:56,weight:600,fill:C.snow})+
    (t<end+.3?rect(x+62+wide(shown,56),510,5,62,{r:2,fill:C.snow}):'')+
    group(dot(...button,46*(1-.1*hit),C.tint,light)+`<circle cx="${button[0]}" cy="540" r="${n(45*(1-.1*hit))}" fill="${C.sky}" fill-opacity="${n(hit*.6)}" stroke="${C.fog}" stroke-width="2"/>`+
    path(`M${button[0]+16} 522v20h-32m11-11l-11 11 11 11`,{stroke:on?C.night:C.snow,sw:5}),{op:1-leave});
  return cover+night+group(lamps,{op:ramp(t,PILL_AT,.35)*(1-leave)})+
    blur(group(body,{cx:mid[0],cy:mid[1],s:mix(1.25,1,ramp(k,0,20*F)),op:clamp(k/(2*F))}),6*(1-clamp(k/(14*F))));
}
const PROMPT_END=PILL_AT+8*F+PILL_LINE.length*3*F+1;

/* graze-face-tour: 실제 출력이 인쇄된 면 위를 낮게 지나간다.
   글은 떠 있다가 카메라가 다가오는 순서대로 겹치며 떨어지고, 같은 모양의 그림자가 함께 모인다. */
const TOUR_END=6.6,PAGE=[2560,1500],PAGE_LINE=82;
const TOUR_ROWS=DATA.terminal.slice(-3).flatMap(({line,out:reply})=>[{cmd:line},...reply.split('\n').map(v=>({v})),{gap:true}]);
const tourLift=(u,land)=>1-fall(clamp((u-(land-.34))/.34));
function tourCamera(u){
  const e=u*u*(3-2*u),go=mix(u,e,.6);
  return camera({rx:mix(54,34,go),rz:mix(-17,-4,go),cx:mix(560,1270,go),cy:mix(120,800,go),tx:960,ty:mix(600,620,go),s:mix(1.55,.72,go),f:1500});
}
function tourRow(cam,row,y,h){
  const o={size:44,weight:row.cmd?700:500,fill:row.cmd?C.blue:C.ink},value=row.cmd?`mini-git> ${row.cmd}`:row.v,x=130,H=110*h;
  const spot=cam(x+500,y),soft=Math.min(5,Math.max(0,(Math.abs(spot[1]-590)-230)/90));
  if(spot[1]<-200||spot[1]>1500)return'';
  const shade=h>.01?group(blur(layMono(cam,x+H*.28,y+H*.5,0,value,{...o,fill:C.deep},5),2+13*h),{op:.16+.3*(1-h)}):'';
  return shade+blur(layMono(cam,x,y,H,value,o),soft);
}
function tourCard(cam,i,h){
  const c=COMMITS[i],x=1990,y=150+i*330,w=470,H=170*h,lines=[[c.hash,54,700,C.blue,90],[c.message,30,500,C.ink,150],[`${c.author}  [${c.branch}]`,30,500,C.mute,205]];
  return (h>.01?group(blur(layRect(cam,x+H*.3,y+H*.5,w,250,0,{r:26,fill:C.deep}),4+20*h),{op:.14+.2*(1-h)}):'')+
    layRect(cam,x,y,w,250,H,{r:26,fill:C.paper,stroke:C.line,sw:3})+
    lines.map(([value,size,weight,fill,dy])=>layMono(cam,x+36,y+dy,H,value,{size,weight,fill})).join('');
}
function sceneTour(t){
  const u=clamp(t/(TOUR_END-.5)),cam=tourCamera(u),[w,h]=PAGE;
  const body=TOUR_ROWS.map((row,i)=>row.gap?'':tourRow(cam,row,130+i*PAGE_LINE,tourLift(u,.2+.62*i/TOUR_ROWS.length))).join('');
  const cards=range(3).map(i=>tourCard(cam,i,tourLift(u,.42+i*.17))).join('');
  const label=text(80,130,'출력 살펴보기',{size:64,weight:700,fill:C.snow})+text(80,188,'방금 실행한 log, path, search의 결과',{size:32,fill:C.fog});
  return night+group(blur(layRect(cam,-40,-40,w+80,h+80,-30,{r:60,fill:C.blue,op:.8}),26)+layRect(cam,0,0,w,h,0,{r:44,fill:C.zone})+
    layRect(cam,60,50,1830,h-100,0,{r:30,fill:C.paper,stroke:C.line})+body+cards+rise(label,t,.2),{op:ramp(t,0,.35)*(1-ramp(t,TOUR_END-.35,.35))});
}

/* list-stack-press: 테스트 파일 카드가 아래에서 날아와 쌓이고, 닿을 때마다 먼저 쌓인 카드가 눌렸다 돌아온다. */
const STACK_CUE=i=>.45+i*.4,STACK_FLY=22*F,STACK_FROM=720,stackLand=i=>STACK_CUE(i)+STACK_FLY*.86;
const STACK_AT=[80,390,840,84],STACK_STEP=88;
const flyEase=x=>{const p=1-Math.pow(1-x,3);return p+Math.sin(Math.PI*x)*.045*x};
const press=(t,at)=>{const k=(t-at)/(8*F);return k<=0||k>=1?0:Math.sin(Math.PI*k)};
/* 자릿수마다 0~9 띠가 이어서 돈다 */
function odometer(t,x,y,size){
  const totals=DATA.tests.reduce((list,{count})=>[...list,list.at(-1)+count],[0]);
  const row=size*1.02,digitW=size*.6;
  const at=(time,unit)=>sum(DATA.tests.map((_,i)=>(Math.floor(totals[i+1]/unit)-Math.floor(totals[i]/unit))*ramp(time,stackLand(i),8*F)));
  return clipTo('count',rect(x-6,y-size*.86,digitW*2+12,size*1.02,{r:0,fill:'#000'}),[10,1].map((unit,col)=>{
    const pos=at(t,unit),speed=Math.abs(at(t+F/2,unit)-at(t-F/2,unit));
    return blur([0,1].map(k=>{const digit=Math.floor(pos)+k;
      return mono(x+col*digitW,y+(digit-pos)*row,digit%10,{size,weight:700,fill:C.snow})}).join(''),0,Math.min(12,speed*7))}).join(''));
}
function testCard(t,{file,count},i){
  const [x,y0,w,h]=STACK_AT,p=clamp((t-STACK_CUE(i))/STACK_FLY);if(p<=0)return'';
  const e=flyEase(p),air=1-Math.min(1,e),push=Math.max(0,...DATA.tests.map((_,j)=>j>i?press(t,stackLand(j)):0));
  const y=y0+i*STACK_STEP+STACK_FROM*(1-e)+9*push,tilt=(i%2?-2:2)*air,mark=ramp(t,stackLand(i)+3*F,7*F),fade=mix(1,.55,ramp(t,stackLand(i)+12*F,.4));
  const speed=STACK_FROM*Math.abs(flyEase(clamp(p+.02))-flyEase(clamp(p-.02)))/(.04*22);
  const card=rect(x,y,w,h,{r:16,fill:C.panel,stroke:C.nline})+rect(x+18,y+20,(wide(file,28)+20)*mark,44,{r:10,fill:C.skyT,op:fade})+
    mono(x+28,y+52,file,{size:28,weight:600,fill:C.snow})+range(count).map(k=>dot(x+400+k*25,y+42,7,C.sky,ramp(t,stackLand(i)+k*F,.2))).join('')+
    mono(x+w-28,y+52,count,{size:30,weight:700,anchor:'end',fill:C.snow});
  return `<g transform="rotate(${n(tilt)} ${x+w/2} ${n(y+h/2)})">${blur(rect(x+4,y+8+30*air,w-8,h,{r:18,fill:'#000',op:mix(.5,.25,air)}),mix(4,22,air))}${blur(group(card,{cx:x+w/2,cy:y+h/2,s:mix(1,1.06,air)}),0,Math.min(7,speed*.16))}</g>`;
}
function stackGlaze(t){
  const at=stackLand(DATA.tests.length-1)+.2,p=ramp(t,at,.7,io);if(p<=0||p>=1)return'';
  const [x,y,w,h]=STACK_AT,gx=mix(x-420,x+w+120,p);
  return clipTo('glaze',DATA.tests.map((_,i)=>rect(x,y+i*STACK_STEP,w,h,{r:16,fill:'#000'})).join(''),
    `<linearGradient id="shine"><stop offset="0" stop-color="${C.snow}" stop-opacity="0"/><stop offset=".5" stop-color="${C.snow}" stop-opacity=".22"/><stop offset="1" stop-color="${C.snow}" stop-opacity="0"/></linearGradient><g transform="rotate(14 ${n(gx)} 700)">${rect(gx,200,300,1000,{r:0,fill:'url(#shine)'})}</g>`);
}
const CHECKS_AT=stackLand(DATA.tests.length-1)+.5,VERIFY_END=CHECKS_AT+DATA.checks.length*.24+1.7;
function sceneVerify(t){
  const ready=ramp(t,.15,6*F);
  const checks=DATA.checks.filter(c=>c.ok).map(({label},i)=>{const y=290+i*62,at=CHECKS_AT+i*.24,p=ramp(t,at,.35);
    return text(1090,y+11,label,{size:32,weight:500,fill:C.snow,op:mix(.35,1,p)})+rect(1020,y-20,40,40,{r:10,stroke:p>.5?C.sky:C.nline,sw:3,fill:p>.5?C.sky:'none'})+
      path(`M1030 ${y}l8 9 14-17`,{stroke:C.night,sw:5,p})}).join('');
  return night+heading(t,'테스트와 체크리스트','가이드 5장의 테스트와 7장의 최종 점검')+
    group(odometer(t,74,350,140)+text(262,346,'개 테스트 통과',{size:44,weight:600,fill:C.snow}),{cx:80,cy:330,s:mix(.96,1,ready),op:mix(.3,1,ready)})+
    DATA.tests.map((row,i)=>testCard(t,row,i)).join('')+stackGlaze(t)+group(checks,{op:ramp(t,.5,.5)});
}
