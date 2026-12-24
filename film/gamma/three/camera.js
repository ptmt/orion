// Camera keys: eye xyz, aim xyz in metres, vertical field of view and roll in degrees.
// Position is relative to the deck floor. Shaft shots follow the carriage.
const establishing=[
  [[-2.37,1.49,-1.89,-1.07,1.41,-1.27,38,-3],[-2.18,1.68,-2.29,-1.51,1.54,-1.21,33,1]],
  [[-1.08,1.12,-2.49,-.65,.91,-2.23,26,0],[-1.37,1.19,-2.61,-.74,1.21,-1.8,32,-1]],
  [[-2.19,.47,-3.15,-1.53,.61,-2.56,39,-6],[-2.25,.78,-2.67,-1.49,.89,-2.63,44,2]],
  [[-2.76,2.51,1.12,-2.26,2.06,.78,43,7],[-3.23,2.07,1.1,-2.21,1.91,.99,41,2]]
];
const falling=[
  [[-2.23,1.62,-2.14,-1.2,1.4,-1.14,41,0],[-2.83,.41,-2.41,-1.72,.23,-1.25,36,-8]],
  [[-1.45,1.41,-2.68,-.75,1.22,-1.85,39,2],[-1.73,1.17,-2.77,-.66,1.04,-2.15,32,-4]],
  [[-.64,1.97,-3.36,-1.49,1.64,-2.59,48,7],[-.19,.67,-3.25,-1.48,.55,-2.83,42,-5]],
  [[-3.48,2.29,1.65,-2.19,1.83,1.07,46,-7],[-3.63,.43,1.47,-2.18,.44,1.58,46,6]]
];
const retrieval=[
  [[-1.6,2.57,-1.1,-1.88,.26,-1.3,49,-4],[-3.13,2.26,-2.85,-2.21,.56,-1.76,55,1]],
  [[-2.74,2.13,-2.81,-.84,.92,-1.97,47,4],[-3.72,2.43,-2.36,-2.21,.93,-1.91,53,-2]],
  [[-.82,1.36,-2.22,-1.68,.78,-2.56,65,6],[-1.09,2.46,-2.34,-2.5,.87,-2.53,57,-4]],
  [[-1.15,1.23,1.67,-2.31,.33,1.94,58,3],[-1.58,2.05,2.18,-3.1,.64,1.78,46,-2]]
];
function shotPath(s,center){
  const {kind,room,id,u}=s;
  const h=floorY(s.deck);
  let keys;
  if(kind==='before')keys=establishing[room];
  if(kind==='fall')keys=falling[room];
  if(kind==='pick')keys=retrieval[room];
  if(keys){
    const from=keys[0].slice(),to=keys[1].slice();
    if(kind==='fall'){
      const f=clamp(s.time/fallLengths[s.style]);
      const phase=smooth(f*.78+u*.22);
      const head=crew[s.who].head.localToWorld(V(0,.068,0));
      const target=center.clone().lerp(head,.57);
      const path=interpolate(from,to,phase);
      for(const i of [1,4])path[i]+=h;
      const aim=V(...path.slice(3,6)).lerp(target,.64);
      path.splice(3,3,...aim.toArray());
      path[1]+=.044*sin(PI*u*7)*sin(PI*u);
      return path
    }
    const path=interpolate(from,to,smooth(u));
    path[1]+=h;path[4]+=h;
    // Low insert on the third carrier, then cut to the roll.
    if(kind==='pick'&&room===2&&u<.36){
      return [-2.69-.2*u,.29+h,-.93,-2.53,h+.29,-1.78-.9*(1-smooth(u,0,.29)),31+u*27,1]
    }
    if(kind==='pick'){
      const hip=crew[s.who].body.position;
      const look=V(...path.slice(3,6)).lerp(hip,.58).lerp(center,.21);
      look.y+=.16;
      path.splice(3,3,...look.toArray())
    }
    return path
  }
  if(kind==='run'||kind==='return'){
    const y=floorY(s.pos)+1.4;
    const offsets=[
      [-.49,.58,-.54,.03,.61,-.09,71,-10],
      [.41,.69,-.47,.04,.48,-.01,52,7],
      [.46,.14,-.38,-.1,-.28,-.04,65,10],
      [-.48,.73,-.55,.05,.62,-.09,67,0]
    ][id].slice();
    if(kind==='return'){
      return [-2.12,1.11,-1.97,-2.2,Math.min(y,2.28),-.08,56,4-9*u]
    }
    offsets[0]+=-2.2+.11*sin(PI*u);offsets[3]-=2.2;
    offsets[1]+=y-.17*u;offsets[4]+=y;offsets[7]+=12*u;
    return offsets
  }
  if(kind==='dock'){
    const sign=id%2?1:-1,b=berth(id),f=smooth(u);
    const eye=V(sign*[.64,2.62,.48,2.51][id],b.y+[.75,.41,.42,.36][id],-1.54-.25*f);
    const aim=center.clone().add(V(sign*.2,.04,0));
    return [...eye.toArray(),...aim.toArray(),[38,53,36,49][id]+6*f,sign*4*(1-f)]
  }
  return interpolate([-.09,1.48,-1.76,0,1.45,-3.44,77,0],[.01,1.45,-1.383,0,1.43,-3.4,82,0],smooth(u))
}
function frameView(s,center){
  const path=shotPath(s,center);
  if(s.cam===4){
    const [a,b]=d.paths[s.index];
    if(a||b)return interpolate(a||b,b||a,smooth(s.u))
  }
  if(s.cam>0&&s.cam<4){
    const target=s.cam===3&&s.kind!=='end'&&s.kind!=='return'?
      crew[s.who].head.localToWorld(V(0,.07,0)):center;
    path.splice(3,3,...target.toArray());
    path[6]=[0,73,44,21][s.cam];path[7]=0
  }
  // A small recoil at contact and a damped hand-held drift around the shaft.
  const impact=s.kind==='fall'?s.time-fallLengths[s.style]:-1;
  if(impact>=0){
    const kick=Math.exp(-9*impact)*Math.sin(39*impact);
    path[4]-=.042*kick;path[7]+=1.7*kick
  }
  if(s.kind==='run')path[3]+=.012*sin(31*s.u);
  return path
}
let free=false,orbit,bank=0,subject=V();
const held=new Set();
function setFree(on){
  free=on;orbit.enabled=on;
  $('free').setAttribute('aria-pressed',String(on));
  $('free').textContent=on?'Вернуть монтаж':'Свободная камера';
  if(on){orbit.update();paint()}
}
function saveKey(k){
  const i=current().index;
  d.paths[i][k]=[...lens.position.toArray(),...orbit.target.toArray(),lens.fov,bank];
  d.cams[i]=4;draw()
}
function ui(){
  const s=current();
  $('angle').textContent=Math.round(lens.fov)+'°';$('fov').value=lens.fov;
  $('roll').textContent=Math.round(bank)+'°';$('bank').value=bank;
  $('hud').textContent=$('info').checked?'G'+String(s.index+1).padStart(2,'0')+'     /     D'+Math.round(s.pos)+'    '+(free?'СВОБОДНАЯ':title(s)):'';
  for(let k=0;k<2;k++)$('key'+k).setAttribute('aria-pressed',String(!!d.paths[s.index][k]));
}
function paint(){
  lens.updateProjectionMatrix();lens.lookAt(orbit.target);
  lens.rotateZ(bank*PI/180);
  renderer.render(world,lens);
  renderer.autoClear=false;renderer.render(finishScene,flat);renderer.autoClear=true;
  ui()
}
function film(s,d){
  subject=block(s,d);
  if(!free){
    const key=frameView(s,subject);
    lens.position.fromArray(key);orbit.target.fromArray(key,3);
    lens.fov=key[6];bank=key[7]
  }
  illuminate(s,subject);paint()
}
function controls(){
  orbit=new OrbitControls(lens,scene);orbit.enabled=false;
  orbit.minDistance=.052;orbit.maxDistance=30;orbit.zoomSpeed=.72;orbit.rotateSpeed=.55;
  orbit.addEventListener('change',()=>{if(free)paint()});
  for(const name of ['pointerdown','wheel'])scene.addEventListener(name,()=>{
    if(!free){playing=false;setFree(true);draw()}
  },{capture:true,passive:true});
  $('free').onclick=()=>{setFree(!free);draw()};
  $('focus').onclick=()=>{setFree(true);orbit.target.copy(subject);orbit.update();paint()};
  $('key0').onclick=()=>saveKey(0);$('key1').onclick=()=>saveKey(1);
  $('clear').onclick=()=>{
    const i=current().index;d.paths[i]=[null,null];d.cams[i]=0;setFree(false);draw()
  };
  $('fov').oninput=e=>{const v=+e.target.value;setFree(true);lens.fov=v;paint()};
  $('bank').oninput=e=>{const v=+e.target.value;setFree(true);bank=v;paint()};
  document.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,textarea,select'))return;
    if(['KeyW','KeyS','KeyA','KeyD','KeyQ','KeyE'].includes(e.code)){
      e.preventDefault();held.add(e.code);if(!free)setFree(true)
    }
    if(e.code==='Escape'&&free){setFree(false);draw()}
  });
  document.addEventListener('keyup',e=>held.delete(e.code));window.addEventListener('blur',()=>held.clear());
  let prev=0;
  function fly(now){
    if(free&&held.size){
      const axis=(a,b)=>Number(held.has('Key'+a))-Number(held.has('Key'+b));
      const delta=V(axis('D','A'),axis('E','Q'),axis('S','W')).applyQuaternion(lens.quaternion);
      delta.multiplyScalar(Math.min((now-prev)/1000,.08)*1.6);
      lens.position.add(delta);orbit.target.add(delta);paint()
    }
    prev=now;requestAnimationFrame(fly)
  }
  requestAnimationFrame(fly)
}
async function boot(){
  await loadSet();
  renderer=new T.WebGLRenderer({canvas:scene,antialias:true,preserveDrawingBuffer:true});
  renderer.setSize(1200,500,false);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
  controls();refresh();$('wait').hidden=true;
  // Offline film output uses exactly the same shot evaluation as the editor.
  window.orion={seek,cut:()=>cut,frame:()=>frame,view:()=>[...lens.position.toArray(),...orbit.target.toArray(),lens.fov,bank],
    output(width){renderer.setSize(width,Math.round(width/2.4),false);draw()}};
  requestAnimationFrame(tick)
}
boot().catch(err=>{$('wait').textContent='Для просмотра нужен WebGL 2. '+err.message;console.error(err)});
