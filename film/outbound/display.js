const pale='#d8e6e9',grey='#819cae',golden='#ffb465',ice='#80dfda';
function text(s,x,y,size=19,color=pale,align='left',sans=false){
  ctx.fillStyle=color;ctx.font=(sans?'500 ':'normal ')+size+(sans?'px Helvetica Neue, Arial':'px Menlo, monospace');
  ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(s,x,y)
}
function path(coords,color,width=1,dash=[]){
  ctx.beginPath();for(const [x,y] of coords)ctx.lineTo(x,y);
  ctx.strokeStyle=color;ctx.lineWidth=width;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([])
}
function ring(x,y,r,color,width=1,fill=false){
  ctx.beginPath();ctx.arc(x,y,r,0,tau);
  if(fill){ctx.fillStyle=color;ctx.fill()}else{ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()}
}
function reticle(x,y,r,col){
  for(const s of [-1,1])for(const t of [-1,1])
    path([[x+s*r,y+t*r*.59],[x+s*r,y+t*r],[x+.59*s*r,y+t*r]],col,1.8)
}
function camera(id,t,tag){
  const n=Math.floor(t*24);
  text(id,61,49,18,pale);text(tag,1382,49,18,pale,'right');
  text('REC',80,553,17,pale);if(n%24<17)ring(65,553,5,'#ff754c',1,true);
  text('T + '+String(Math.floor(t)).padStart(2,'0')+'.'+String(n%24).padStart(2,'0'),1380,553,16,grey,'right');
  for(const s of [-1,1])for(const k of [-1,1]){
    let x=720+s*687,y=300+k*275;path([[x-28*s,y],[x,y],[x,y-28*k]],'#b2c8ce98',1.4)
  }
}
function caption(tag,line,u){
  if(typeof OMIT_TITLES !== 'undefined' && OMIT_TITLES)return;
  ctx.save();ctx.globalAlpha=smooth(u,0,.1)*(1-smooth(u,.82,1));
  const g=ctx.createRadialGradient(222,537,0,222,537,465);g.addColorStop(0,'#00030acd');g.addColorStop(1,'#00040b00');
  ctx.fillStyle=g;ctx.fillRect(0,0,740,600);
  path([[73,468],[100,468]],golden,3);text(tag,114,468,18,'#ffcd94');text(line,72,516,39,'#f8fbff','left',true);ctx.restore()
}
function grid(title,mode){
  const g=ctx.createRadialGradient(663,288,0,663,288,873);g.addColorStop(0,'#102437');g.addColorStop(1,'#030810');
  ctx.fillStyle=g;ctx.fillRect(0,0,1440,600);
  for(let i=0;i<38;i++)path([[i*40,90],[i*40,515]],'#85cbff0d');
  for(let i=0;i<11;i++)path([[35,102+40*i],[1405,102+40*i]],'#85cbff0d');
  text('ORION   /   '+title,64,52,22);text(mode,1376,52,19,ice,'right');
  for(const h of [88,516])path([[61,h],[1379,h]],'#779aac64')
}
function tracking(name,u){
  const solve=name==='solve',danger=name==='hazard',fresh=name==='update',safe=name==='clear';
  grid(solve?'OPTICAL NAVIGATION':'FLIGHT CORRIDOR','SCOUT 01   +   SCOUT 02');
  const x=805,y=300;
  if(solve){
    const focus=smooth(u,.11,.69);
    for(const s of [-1,1]){
      const sy=300+147*s;
      const end=300+s*94*(1-focus);
      ring(261,sy,7,ice,1,true);ring(261,sy,15,ice,1);
      text(s<0?'SCOUT 01':'SCOUT 02',226,sy,17,ice,'right');
      path([[275,sy],[x,end],[1080,end+(end-sy)*.504]],'#72cbcaa0',1.6);
      reticle(x,end,48-21*focus,ice)
    }
    const r=94-75*focus;
    ring(x,y,r,'#efa96385',1.4);ring(x,y,5,golden,1,true);
    text('M–17',852,258,23,golden);
    text(u<.69?'Resolving two bearings':'Single track confirmed',64,553,26,pale,'left',true);
    text(u<.69?'CORRELATING':'TRACK LOCKED',1376,553,18,ice,'right');
    return
  }
  const drift=safe?1:fresh?smooth(u,.16,.9):0;
  const risk=drift<.78;
  ctx.fillStyle='#478ca828';ctx.fillRect(115,256,1180,88);
  for(const h of [256,344])path([[115,h],[1295,h]],'#5399bbae',1.5);
  path([[115,300],[1295,300]],'#96bed48d',1,[11,7]);
  const px=danger?lerp(230,520,u):safe?lerp(595,815,u):lerp(520,595,u);
  ctx.save();ctx.translate(px,300);ctx.fillStyle=pale;ctx.beginPath();
  for(const [x,y] of [[-28,-9],[18,-9],[18,-17],[24,-17],[24,17],[18,17],[18,9],[-28,9]])ctx.lineTo(x,y);
  ctx.fill();ctx.restore();text('ORION',px,381,16,pale,'center');
  const fy=300-147*drift;
  path([[x,103],[x,489]],'#bae8ff33');
  path([[1032,474],[x,300],[564,116]],'#de865e8a',1.6,[8,6]);
  const m=1032+(805-1032)*(danger?.33*u:fresh?.33+.18*u:.51+.56*u);
  const k=fy+(m-x)*(474-fy)/227;
  path([[1032,474],[x,fy],[x-24,fy-24*(474-fy)/227]],risk?golden:ice,2.4);
  ring(m,k,7,golden,1,true);reticle(m,k,16,golden);text('M–17',m+25,k-12,18,golden);
  ring(x,fy,15+4*sin(11*u),risk?golden:ice,1.8);
  text(risk?'CROSSING':'CLEAR',x-39,fy-31,18,risk?golden:ice,'right');
  text(danger?'Object inside flight corridor':fresh?'Recalculating after three pulses':'Projected path clear',64,553,26,pale,'left',true);
  text('SCHEMATIC   /   M–17',1376,553,18,grey,'right')
}
function chart(name,u){
  const planets=name==='orbits';
  grid('OUTBOUND','NAVIGATION   /   TIME LAPSE');
  const day=planets?lerp(1,36,u):lerp(36,72,u);
  const au=.5*.980665*(day*86400)**2/149597870700;
  const s=planets?10.4:2.86;
  const cx=568,cy=212;
  for(const [r,label] of [[1,'EARTH'],[5.2,'JUPITER'],[9.58,'SATURN'],[19.2,'URANUS'],[30.1,'NEPTUNE']]){
    ctx.beginPath();ctx.ellipse(cx,cy,r*s,r*s*.241,0,0,tau);ctx.strokeStyle='#7798a774';ctx.lineWidth=1.1;ctx.stroke();
    if(planets&&r>8){
      const x=cx-r*s*.83,y=cy-r*s*.131;
      path([[x,y],[x-24,y-31],[x-63,y-31]],'#6c8998');text(label,x-71,y-31,15,grey,'right')
    }
  }
  if(!planets){
    ctx.save();ctx.translate(cx,cy);ctx.scale(1,.756);
    for(let i=0;i<10;i++)ring(0,0,(114+i)*s,'#6291b322',1.6);
    ctx.restore();text('HELIOPAUSE',cx+329,cy+151,16,grey)
  }
  glow(cx,cy,85,'255,168,65',.82);ring(cx,cy,6,'#fff5ce',1,true);
  text('SUN',cx+10,cy-33,15,pale);
  const px=cx+10.4+au*s*.713,py=cy+au*s*.67;
  path([[cx+10.4,cy],[px,py]],golden,2.5);
  glow(px,py,28,'255,175,63',1);ring(px,py,4,'#fff3cf',1,true);text('ORION',px+19,py-5,17,golden);
  text('MISSION DAY',1098,182,17,grey);text(String(Math.floor(day+.001)).padStart(3,'0'),1093,235,62,pale);
  text('DISTANCE FLOWN',1098,329,17,grey);text(au.toFixed(1)+' AU',1097,376,37,golden);
  text(planets?(au<30.1?'Leaving the orbital plane':'Past Neptune’s orbital radius'):(au<120?'Outer heliosphere':'Interstellar medium'),64,552,26,pale,'left',true);
  text('SCHEMATIC   /   0.10 g',1376,552,17,grey,'right')
}
