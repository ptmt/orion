const iconPath={
  begin:'M3 4v12 M16 5l-6 5 6 5M10 5l-6 5 6 5',
  prev:'M5 4v12M15 5l-7 5 7 5z',next:'M15 4v12M5 5l7 5-7 5z',
  back:'M13 5l-6 5 6 5',forward:'M7 5l6 5-6 5',
  play:'M5 3l12 7-12 7z',pause:'M5 3h4v14H5zM12 3h4v14h-4z'
};
function icon(id,key){
  const button=$(id);
  if(button.dataset.icon===key)return;
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  const path=document.createElementNS(svg.namespaceURI,'path');
  svg.setAttribute('viewBox','0 0 20 20');path.setAttribute('d',iconPath[key]);svg.append(path);
  button.replaceChildren(svg);button.dataset.icon=key
}
for(const id of ['begin','prev','next','back','forward'])icon(id,id);
$('back').onclick=()=>{playing=false;seek(frame-1)};
$('forward').onclick=()=>{playing=false;seek(frame+1)};
const tabs=[...document.querySelectorAll('[data-pane]')];
for(const tab of tabs)tab.onclick=()=>{
  for(const other of tabs){
    other.setAttribute('aria-selected',String(other===tab));$(other.dataset.pane).hidden=other!==tab
  }
  if(tab.dataset.pane==='actorsPane'){$('choose').selectedIndex=current().who;selectCrew()}
  draw()
};
document.addEventListener('pointerdown',e=>{if(!$('takes').contains(e.target))$('takes').open=false});
let zoom=1;
function scaleTimeline(v){
  zoom=clamp(v,1,6);
  $('zoomFit').textContent=zoom*100+'%';$('ruler').style.width=zoom*100+'%';
  $('scroll').scrollLeft=$('ruler').clientWidth*frame/total()-$('scroll').clientWidth/2;
  ruler(current())
}
$('zoomIn').onclick=()=>scaleTimeline(zoom+1);
$('zoomOut').onclick=()=>scaleTimeline(zoom-1);
$('zoomFit').onclick=()=>scaleTimeline(1);
const kinds={before:'Быт',fall:'Обморок',pick:'Подхват',run:'Шахта',dock:'Перенос',return:'Возврат',end:'D4'};
const two=n=>String(n).padStart(2,'0');
function ruler(s){
  const [g,w,h]=fit($('ruler'));if(!w||!h)return;
  const scale=w/total(),head=frame*scale,scroll=$('scroll');
  if(playing&&!drag&&(head<scroll.scrollLeft||head>=scroll.scrollLeft+scroll.clientWidth-4))
    scroll.scrollLeft=head-30;
  g.fillStyle='#141517';g.fillRect(0,0,w,h);
  const step=[.5,1,2,5,10,20,60].find(t=>t*fps*scale>=58)||120;
  g.font='10px ui-monospace,monospace';g.textAlign='left';
  for(let n=0;n<total();n+=step*fps/4){
    const x=Math.round(n*scale),major=n%(step*fps)===0;
    g.fillStyle='#56606b';g.fillRect(x,major?14:19,1,major?8:3);
    if(major){g.fillStyle='#a2aab4';g.fillText(timecode(n).slice(step>=1?0:3,step>=1?5:8),x+3,12)}
  }
  const trackHeight=h-51;
  for(const a of cut){
    const x=Math.round(a.start*scale),width=Math.round(a.end*scale)-x-1,selected=a.index===s.index;
    if(width<1)continue;
    g.fillStyle=selected?'#475f78':'#343e4a';g.fillRect(x,24,width,trackHeight);
    g.fillStyle=selected?'#b8d7f6':'#667786';g.fillRect(x,24,width,2);
    if(selected){g.strokeStyle='#b8d7f6';g.strokeRect(x+.5,24.5,width-1,trackHeight-1)}
    g.fillStyle=selected?'#f5f8fc':'#c6cfd8';
    g.textAlign='center';g.font='11px ui-monospace,monospace';
    if(width>=16)g.fillText((width>=28?'G':'')+two(a.index+1),x+width/2,24+trackHeight/2+(width>=54&&trackHeight>48?-4:4));
    if(width>=54&&trackHeight>48){
      g.font='10px system-ui';g.fillStyle=selected?'#dfebf7':'#a3afbf';
      g.fillText(kinds[a.kind],x+width/2,24+trackHeight/2+12)
    }
    const keys=d.paths[a.index];
    g.fillStyle=selected?'#343e4a':'#24272b';g.fillRect(x,h-25,width,21);
    g.fillStyle='#7b838d';g.fillRect(x+4,h-15,Math.max(0,width-8),1);
    for(let k=0;k<2;k++)if(keys[k]){
      g.save();g.translate(x+(k?width-5:5),h-15);g.rotate(PI/4);g.fillStyle='#cae3ff';g.fillRect(-3,-3,6,6);g.restore()
    }
  }
  g.fillStyle='#e2ebf5';g.fillRect(Math.floor(head),2,1,h);
  g.beginPath();g.moveTo(head-5,0);g.lineTo(head+5,0);g.lineTo(head+5,9);g.lineTo(head,14);g.lineTo(head-5,9);g.fill()
}
function draw(){
  const s=current();
  film(s,d);if(!$('mapPane').hidden)map(s);ruler(s);
  $('clock').textContent=timecode(frame);
  element($('clock'),'small',' / '+timecode(total()));
  $('caption').textContent='G'+two(s.index+1)+'   /   '+title(s);
  $('shotLabel').textContent='План G'+two(s.index+1);
  $('phase').textContent='D'+Math.round(s.pos)+'    ·    0,10 g    ·    '+kinds[s.kind];
  $('length').textContent=timecode(s.length).slice(3);
  $('camera').selectedIndex=s.cam;
  $('shorter').disabled=s.length===8;$('longer').disabled=s.length===180;
  $('play').setAttribute('aria-label',playing?'Пауза':'Старт');icon('play',playing?'pause':'play');
  $('alt').textContent=active?'Дубль B ⇄':'Дубль A ⇄';
  $('repeat').setAttribute('aria-pressed',String(locked));
}
function selectCrew(){
  [...$('crew').children].forEach((el,i)=>el.hidden=i!==$('choose').selectedIndex)
}
for(const [name] of people)element($('choose'),'option',name);
$('choose').onchange=selectCrew;
function editors(){
  $('crew').replaceChildren();
  people.forEach(([name],i)=>{
    const card=element($('crew'),'div');card.className='person';
    const head=element(card,'div');head.className='keys';
    for(const [text,kind] of [['Падение','fall'],['Подхват','pick']]){
      const button=element(head,'button',text);button.className='field';
      button.onclick=()=>{setFree(false);jump(cut.findIndex(s=>s.who===i&&s.kind===kind))}
    }
    choice(card,'Палуба',rooms.map(([deck,room])=>'D'+deck+' · '+room),d.room[i],r=>{
      const j=d.room.indexOf(r);
      [d.room[i],d.room[j]]=[r,d.room[i]];
      [d.fall[i],d.fall[j]]=[d.fall[j],d.fall[i]];refresh()
    });
    const rank=d.order.indexOf(i);
    choice(card,'Очередь',robots.map((v,j)=>String(j+1)+' · Робот '+v),rank,j=>{
      [d.order[rank],d.order[j]]=[d.order[j],i];refresh()
    });
    const row=element(card,'label','Задержка'),val=element(row,'span'),input=element(row,'input');
    input.type='range';input.min=0;input.max=18;input.step=1;input.value=d.delay[i];
    const update=()=>{val.textContent='+'+(d.delay[i]/fps).toFixed(2)+' с'};
    input.oninput=()=>{d.delay[i]=Number(input.value);update();draw()};update()
  });
  selectCrew()
}
