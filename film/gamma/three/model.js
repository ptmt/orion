
'use strict';
const fps=24, clamp=(n,lo=0,hi=1)=>Math.max(lo,Math.min(hi,n)), mix=(a,b,t)=>a+(b-a)*t;
function smooth(n,a=0,b=1){const t=clamp((n-a)/(b-a));return t*t*(3-2*t)}
const people=[
  ['Мара','#ff9146','#b55b29','#e8a171','#2b1e22'],
  ['Илья','#45cdd4','#167792','#c37c55','#211e27'],
  ['Борт 03','#f3dbac','#968065','#9c563c','#231b21'],
  ['Ли Янь','#f17596','#933555','#f1b58b','#693c33']
];
const rooms=[[6,'Мастерская'],[3,'Камбуз'],[5,'Тренажёрная'],[1,'У трапа']];
const falls=['Назад','На стол','Сбить шаг','Соскользнуть'];
const robots=['A','B','C','A'];
// Each shot has its own source action. The four falls share a time origin.
const shots=[];
function add(kind,id,frames){shots.push({kind,id,frames})}
add('before',1,34); add('before',2,16); add('before',3,17); add('before',0,24);
add('fall',1,48); add('fall',3,61); add('fall',2,61); add('fall',0,63);
for(let i=0;i<4;i++){
  if(i===3)add('return',i,23);
  add('pick',i,[121,145,145,121][i]); add('run',i,[30,25,20,28][i]); add('dock',i,81);
}
add('end',3,65);
function defaults(){
  return {room:[0,1,2,3],fall:[0,1,2,3],delay:[5,0,3,1],order:[0,1,2,3],
    durations:shots.map(s=>s.frames),cams:shots.map(()=>0),paths:shots.map(()=>[null,null])}
}
function validate(d){
  function list(k,size,max,min=0){
    if(!Array.isArray(d[k])||d[k].length!==size||!d[k].every(v=>Number.isInteger(v)&&v>=min&&v<=max))throw Error(k);
  }
  for(const key of ['room','order']){list(key,4,3);if(new Set(d[key]).size!==4)throw Error(key)}
  list('delay',4,18);list('fall',4,3);list('durations',shots.length,180,8);list('cams',shots.length,4);
  d.paths ??= defaults().paths;
  if(!Array.isArray(d.paths)||d.paths.length!==shots.length||!d.paths.every(pair=>
    Array.isArray(pair)&&pair.length===2&&pair.every(key=>key===null||
      (Array.isArray(key)&&key.length===8&&key.every(v=>Number.isFinite(v)&&Math.abs(v)<100)
       &&key[6]>=12&&key[6]<=85)))) throw Error('paths');
  return Object.fromEntries(Object.keys(defaults()).map(k=>[k,d[k]]))
}
function sequence(d){
  let start=0;
  return shots.map(({kind,id},index)=>{
    const who=['before','fall'].includes(kind)?id:d.order[id];
    const length=d.durations[index], shot={kind,id,index,who,start,length,end:start+length};
    start+=length;return shot
  })
}
function state(d,cut,frame){
  const shot=cut.find(s=>frame<s.end)||cut.at(-1), {kind,id,who,index,start,length}=shot;
  const u=clamp((frame-start)/(length-1));
  const delivered=kind==='end'?4:kind==='return'?3:['pick','run','dock'].includes(kind)?id:0;
  const deck=rooms[d.room[who]][0];
  const pos=kind==='dock'||kind==='end'?4:kind==='run'?mix(deck,4,u):kind==='return'?mix(4,deck,u):deck;
  const elapsed=(frame-start)/fps;
  return {...shot,u,delivered,deck,pos,cam:d.cams[index],room:d.room[who],style:d.room[who],elapsed,
    time:kind==='fall'?elapsed-d.delay[who]/fps:kind==='before'?-1.5+u*1.45:3}
}
