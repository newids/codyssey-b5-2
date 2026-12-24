/* 움직임 도구: 원근 투영, 흐림, 글자 단위 배치. 여기도 모두 순수 함수다.
   장면 레시피는 github.com/Vincentwei1021/video-shotcraft(Apache-2.0)의 카드를 참고해 SVG로 새로 짰다. */
const F=1/30;                          /* 레시피의 프레임 단위 */
const cubicOut=x=>1-Math.pow(1-x,3),cubicIn=x=>x*x*x;
const linear=x=>x;
const fall=x=>x*x*(1.9-.9*x);          /* 가속하며 떨어져 부드럽게 닿는다 */

/* 방향별 가우시안 흐림. 같은 세기는 같은 필터 id를 쓴다. */
const blur=(body,sx,sy=sx,pad=40)=>{   /* pad: 좁은 도형은 번질 자리를 %로 더 준다 */
  const a=Math.round(sx*2)/2,b=Math.round(sy*2)/2;
  if(!body||(a<.5&&b<.5))return body;
  const id=`b${a*10}_${b*10}_${pad}`;
  return `<filter id="${id}" x="-${pad}%" y="-150%" width="${100+pad*2}%" height="400%"><feGaussianBlur stdDeviation="${a} ${b}"/></filter><g filter="url(#${id})">${body}</g>`;
};
const clipTo=(id,shape,body)=>`<clipPath id="${id}">${shape}</clipPath><g clip-path="url(#${id})">${body}</g>`;
const glow=(id,x,y,r,color,op)=>op<=0?'':
  `<radialGradient id="${id}"><stop offset="0" stop-color="${color}"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></radialGradient><circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="url(#${id})" opacity="${n(op)}"/>`;

/* 글자 너비(글자 크기 1 기준). 본문 글꼴은 자주 쓰는 글자만 실측값을 둔다. */
const HANGUL=.892,SANS={' ':.236,G:.719,M:.86,i:.286,n:.58,t:.383,',':.3};
const isHangul=c=>c>='가'&&c<='힣';
const advance=(c,isMono)=>isHangul(c)?HANGUL:isMono?MONO:SANS[c]??.58;
const spanOf=(value,size,isMono=false)=>sum([...value].map(c=>advance(c,isMono)))*size;

/* 평면 위의 점 (x, y, 높이 z)를 화면 [x, y, 배율]로 옮기는 카메라. 각도는 도 단위다. */
function camera({rx=0,ry=0,rz=0,cx=960,cy=540,tx=cx,ty=cy,s=1,f=1800}={}){
  const [a,b,c]=[rx,ry,rz].map(v=>v*Math.PI/180);
  return (px,py,pz=0)=>{
    const x0=(px-cx)*s,y0=(py-cy)*s,z0=pz*s;
    const x1=x0*Math.cos(c)-y0*Math.sin(c),y1=x0*Math.sin(c)+y0*Math.cos(c);
    const x2=x1*Math.cos(b)+z0*Math.sin(b),z2=-x1*Math.sin(b)+z0*Math.cos(b);
    const y3=y1*Math.cos(a)-z2*Math.sin(a),z3=y1*Math.sin(a)+z2*Math.cos(a);
    const k=f/Math.max(1,f-z3);
    return [tx+x2*k,ty+y3*k,k];
  };
}
/* 평면 위 한 점 둘레의 내용을 아핀 변환으로 눕힌다. 작은 조각일수록 원근에 가깝다. */
function lay(cam,x,y,z,body){
  const o=cam(x,y,z),u=cam(x+1,y,z),v=cam(x,y+1,z),r=q=>Math.round(q*1e4)/1e4;
  return `<g transform="matrix(${r(u[0]-o[0])} ${r(u[1]-o[1])} ${r(v[0]-o[0])} ${r(v[1]-o[1])} ${n(o[0])} ${n(o[1])})">${body}</g>`;
}
const isVisible=([x,y,k],pad=160)=>x>-pad&&x<1920+pad&&y>-pad&&y<1080+pad&&k<6;
/* 고정폭 글을 몇 글자씩 잘라 눕힌다 */
function layMono(cam,x,y,z,value,o={},chunk=3){
  const size=o.size||32,chars=[...value];
  let at=x;
  return range(Math.ceil(chars.length/chunk)).map(i=>{
    const part=chars.slice(i*chunk,(i+1)*chunk).join(''),here=at;
    at+=spanOf(part,size,true);
    return part.trim()&&isVisible(cam(here,y,z))?lay(cam,here,y,z,mono(0,0,part,o)):''}).join('');
}
const CORNER=range(5).map(i=>i*Math.PI/8);
function layRect(cam,x,y,w,h,z,{r=14,fill='none',stroke='none',sw=2,op=1}={}){
  const corner=(cx,cy,from)=>CORNER.map(a=>cam(cx+r*Math.cos(from+a),cy+r*Math.sin(from+a),z));
  const points=[...corner(x+w-r,y+r,-Math.PI/2),...corner(x+w-r,y+h-r,0),...corner(x+r,y+h-r,Math.PI/2),...corner(x+r,y+r,Math.PI)];
  return `<path d="M${points.map(p=>`${n(p[0])} ${n(p[1])}`).join('L')}Z" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round" opacity="${n(op)}"/>`;
}

/* 바닥에 남는 그림자 두 겹. 높이 lift(0~1)가 커질수록 크고 흐리고 옅어지며 오른쪽 아래로 밀린다. */
const groundShadow=(cam,[x,y,w,h],lift)=>lift<=.01?'':
  group(blur(layRect(cam,x+10*lift,y+26*lift,w+12*lift,h+8*lift,0,{r:18,fill:C.deep}),mix(10,26,lift)),{op:.32*Math.min(1,lift*3)})+
  group(blur(layRect(cam,x+8*lift,y+10*lift,w,h,0,{r:16,fill:C.ink}),mix(2,14,lift)),{op:mix(.36,.22,lift)*Math.min(1,lift*8)});

/* 한 글자씩 자기 자리에 놓는다. 앞 글자가 바뀌지 않으므로 줄이 떨리지 않는다. */
function glyphs(x,y,value,o={},each=()=>({})){
  const chars=[...value],size=o.size||32;
  return chars.map((c,i)=>c===' '?'':group(text(x+spanOf(chars.slice(0,i).join(''),size,o.mono),y,c,o),each(i))).join('');
}
