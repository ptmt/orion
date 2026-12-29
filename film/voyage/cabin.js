// Fixed heads are defined by eye, aim (deck-relative metres), vertical FOV.
// A second position is used only for the shaft move and Li Yan's POV.
const d=defaults(),cut=sequence(d),free=false;
let frame=0;
const wardView=[0,1.42,-1.424,0,1.435,-3.47,73];
const hall5=[-2.85,2.56,-1.11,-1.395,1.076,-2.1,74];
const hall6=[-2.86,2.51,-2.26,-1.97,.855,-1.04,73];
const monitorView=[0,1.51,-2.061,0,1.51,-2.61,21];
const security=new Set(['power','run','mara','lift']);
const routes={
  optics:[3,80,[-1.222,1.54,-2.11,-1.60,1.55,-1.18,26]],
  climb:[3,98,[-2.2,1.6,-.14,-2.2,4.29,-.45,64],6,[-2.2,4.38,-.14,-2.2,7.07,-.45,64]],
  gym:[1,68,[-2.45,.54,-1.46,-1.49,.47,-2.04,37]],
  ward:[0,78,wardView,4],
  mess:[0,86,[-3.13,1.36,-1.19,-.93,1.28,-2.03,39]],
  lake:[0,75,[-2.27,1.41,-1.2,-1.44,1.45,-3.22,46],2],
  memory:[0,52,[-1.954,1.426,-2.60,-1.709,1.422,-3.015,22],2],
  ladder:[2,64,[-3.78,1.36,2.36,-2.19,1.39,1.14,59]],
  glasses:[2,64,[-2.93,2.19,1.01,-2.185,1.902,1.259,21]],
  dose:[0,56,monitorView,4],
  power:[1,34,hall5,5],
  order:[0,62,monitorView,4],
  react:[2,59,[-2.207,1.981,.699,-2.175,1.89,1.249,28]],
  lower:[2,86,[-2.69,1.42,-1.95,-2.21,1.42,.34,56],2],
  brace:[1,48,[-1.855,1.75,-2.853,-1.52,1.843,-2.02,24],5],
  run:[6,81,hall5,5],
  pause:[2,66,[-2.305,1.693,1.217,-2.204,1.663,.438,23],3],
  dizzy:[0,58,[-1.26,1.36,-2.51,-.749,1.29,-1.79,26],3],
  ilya:[4,48,[-2.29,1.26,-2.74,-.64,1.139,-1.99,44],3],
  spoon:[4,48,[-1.16,1.09,-2.54,-.635,.955,-2.144,25],3],
  stumble:[3,53,[-1.96,1.47,-2.021,-1.708,1.564,-1.245,23],6],
  mara:[7,82,hall6,6],
  rungs:[2,73,[-1.76,2.63,-.635,-2.19,1.67,.33,74],4],
  entry:[0,63,[-2.2,1.53,.39,-2.2,1.5,-2.4,66],4,[-2.19,1.06,-.6,-2.15,1.16,-2.44,66]],
  reach:[2,108,[-1.784,1.064,-2.485,-2.245,.815,-1.53,71],4],
  floor:[2,108,[-1.776,.435,-2.486,-2.19,.54,-1.936,48],4],
  call:[2,108,[-2.613,1.148,-2.05,-2.589,1.122,-1.46,39],4],
  backup:[0,76,monitorView,4],
  lift:[8,121,hall6,6],
  haul:[9,30,[-2.51,2.45,-.58,-2.16,-1.134,.24,75],4],
  cot:[20,81,[2.52,2.31,-1.64,1.84,2.06,-3.16,46],4],
  refuge:[21,99,wardView,4],
  drip:[21,84,[-1.44,1.17,-2.206,-1.686,1.173,-2.663,31],4],
  therapy:[21,116,monitorView,4],
  iris:[21,156,[0,0,0,0,0,0,23],4],
  wake:[21,156,[0,0,0,0,0,0,37],4]
};
const emergencyTakes=new Set(['order','lower','pause','brace','dizzy','stumble','rungs','entry','reach','call','drip','therapy','wake']);

const archiveFrames=[];
let archiveMap,archive;
async function fitArchive(){
  for(const src of JSON.parse($('recording').textContent)){
    const img=new Image();
    img.src='data:image/jpeg;base64,'+src;
    await img.decode();archiveFrames.push(img)
  }
  archive=group(decks[2],-1.71,floorY(2)+1.42,-3.015);
  archive.rotation.y=-.19;
  soft(archive,ink,0,0,0,.333,.176,.025,.01);
  box(archive,alloy,0,-.076,-.049,.206,.014,.112);
  const surface=document.createElement('canvas');
  surface.width=480;surface.height=200;
  archiveMap=new T.CanvasTexture(surface);archiveMap.colorSpace=T.SRGBColorSpace;
  archive.add(new T.Mesh(new T.PlaneGeometry(.31,.129),new T.MeshBasicMaterial({map:archiveMap})));
  archive.children.at(-1).position.z=.013;
  round(archive,led,-.147,-.074,.013,.002,.002,.001);
}
function runArchive(name,i){
  archive.visible=name==='memory'||name==='lake';
  if(!archive.visible)return;
  const n=name==='lake'?Math.max(0,i-33):i;
  const c=archiveMap.image.getContext('2d');
  c.drawImage(archiveFrames[Math.max(0,n)%archiveFrames.length],0,0,480,200);
  c.fillStyle='#ffae74';c.fillRect(0,197,480*(n%52)/52,3);
  archiveMap.needsUpdate=true
}
function occupancy(i,full){
  const c=display.getContext('2d');
  c.fillStyle='#051320';c.fillRect(0,0,768,320);
  c.fillStyle='#88dadc';c.font='bold 62px monospace';
  c.fillText(full?'D4   /   04':'D4   /   00',63,98);
  for(let n=0;n<4;n++){
    const x=64+n*166;
    c.fillStyle='#264652';c.fillRect(x,154,136,68);
    c.fillStyle=full?'#83f5c8':'#57778b';c.fillRect(x+5,159,full?126:7,58)
  }
  c.fillStyle='#ebba7f';c.fillRect(64+(i*9)%615,264,31,9);
  tex.needsUpdate=true
}
const display=document.createElement('canvas');
display.width=768; display.height=320;
const tex=new T.CanvasTexture(display);
tex.colorSpace=T.SRGBColorSpace;
const monitor=group(world,0,1.51,-2.64);
soft(monitor,0x293d53,0,0,0,.371,.181,.045,.013);
soft(monitor,sole,0,0,.013,.356,.169,.034,.009);
const panel=new T.Mesh(new T.PlaneGeometry(.31,.129),new T.MeshBasicMaterial({map:tex}));
panel.position.z=.031;
monitor.add(panel);
for(const sign of [-1,1]){
  tube(monitor,alloy,sign*.15,-.165,0,.008,.18);
  for(const z of [-1,1]){
    tube(monitor,alloy,sign*.167,z*.068,.03,.004,.003).rotation.x=PI/2
  }
  for(let n=-4;n<=4;n++)box(monitor,0x495361,sign*.165,n*.01,.03,.013,.004,.002);
}
function bus(i){
  const c=display.getContext('2d');
  c.fillStyle='#061521';c.fillRect(0,0,768,320);
  c.fillStyle='#cfdfdd';c.font='bold 27px monospace';
  c.fillText('ORION   /   D4          EMERGENCY POWER',26,44);
  const rows=[['BUS A','OFFLINE'],['UNCONSCIOUS','4 OF 4'],['THRUST  •  0.10 g','AUTONOMOUS'],['MED BAY',i<20?'LOCATING CREW':'EVACUATING']];
  rows.forEach(([a,b],n)=>{
    const y=105+n*57;
    c.fillStyle='#8eadbe';c.font='32px sans-serif';c.fillText(a,29,y);
    c.fillStyle=n<2?'#ff8558':'#74edcb';c.font='bold 30px monospace';c.fillText(b,421,y,312);
    c.fillRect(30,y+14,694,1)
  });
  tex.needsUpdate=true
}
function scope(i){
  const c=display.getContext('2d'),fire=i>=21, col=fire?'#ff7850':'#81e8dc';
  c.fillStyle='#061521';c.fillRect(0,0,768,320);
  c.fillStyle='#becbd8';c.font='bold 24px monospace';
  c.fillText('ORION   /   D4                        1878',25,38);
  c.fillStyle=col;c.font='bold 46px sans-serif';
  c.fillText(fire?'GAMMA-RAY BURST':'RADIATION',25,106);
  c.font='bold 23px monospace';c.fillText(fire?'ALERT':'NORMAL',604,102);
  for(let j=0;j<90;j++){
    const t=j+i-110;
    const h=t<0?8+11*sin(t*4.9)**2:31+119*Math.exp(-t/8);
    c.fillStyle=t>=0?col:'#77b5c8';
    c.fillRect(25+8*j,283-h,5,h)
  }
  c.fillStyle=col;c.fillRect(25,295,718,3);tex.needsUpdate=true
}
async function prepare(width){
  await loadSet();
  // WebGL's sRGB internal format needs four components on some drivers.
  for(const mat of new Set(decks.flatMap(deck=>deck.children.map(m=>m.material)))){
    if(!mat.map)continue;
    const {data,width:w,height:h}=mat.map.image;
    const rgba=new Uint8Array(w*h*4).fill(255);
    for(let i=0;i<w*h;i++)rgba.set(data.subarray(i*3,i*3+3),4*i);
    mat.map=new T.DataTexture(rgba,w,h);
    mat.map.colorSpace=T.SRGBColorSpace;mat.map.magFilter=T.LinearFilter;
    mat.map.needsUpdate=true
  }
  renderer=new T.WebGLRenderer({canvas:scene,antialias:true,preserveDrawingBuffer:true});
  renderer.setSize(width,Math.round(width/2.4),false);
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
  const strip=finish(0xbde9ff,true);
  for(let deck=1;deck<=6;deck++){
    const landing=group(decks[deck],-2.2,floorY(deck),0);
    for(const side of [-1,1]){
      for(let j=0;j<5;j++){
        box(landing,strip,side*.585,.035,.23-j*.094,.017,.021,.062)
      }
    }
  }
  crew.forEach(clothing);
  rigLights(width);
  fitMedicalBay();
  await fitArchive()
}
// Three exposures within a 180 degree shutter. Re-evaluate the rig for each
// sample. Keep the centre pose last so the camera record is frame accurate.
const portraitTakes=new Set(['optics','glasses','react','brace','pause','dizzy','stumble','call','floor','iris','wake','reach','ladder']);
const exposure=document.createElement('canvas');
function render(name,i){
  if(!portraitTakes.has(name)){
    exposeAt(name,i);
    return scene.toDataURL('image/jpeg',.98).split(',')[1]
  }
  if(exposure.width!==scene.width){
    exposure.width=scene.width;exposure.height=scene.height
  }
  const ctx=exposure.getContext('2d',{alpha:false});
  for(const [n,dt] of [-1/6,1/6,0].entries()){
    exposeAt(name,clamp(i+dt,0,routes[name][1]-1));
    ctx.globalAlpha=1/(n+1);
    ctx.drawImage(scene,0,0)
  }
  return exposure.toDataURL('image/jpeg',.98).split(',')[1]
}
function exposeAt(name,i){
  const [index,count,a,level,b]=routes[name],u=i/(count-1);
  const shot=cut[index],before=shot.kind==='before';
  const holding=name==='run'||name==='mara';
  frame=shot.start+(holding?Math.min(i,shot.length-1):portraitTakes.has(name)?u*(shot.length-1):Math.round(u*(shot.length-1)));
  const s=state(d,cut,frame);
  if(holding){
    s.elapsed=i/24;
    s.time=s.elapsed-d.delay[s.who]/24;
    frame=shot.start+i
  }
  if(before)s.time=(i-count)/24;
  block(s,d);
  const path=b?interpolate(a,b,u):a;
  const h=floorY(level??s.deck);
  lens.position.fromArray(path);lens.position.y+=h;
  const aim=V(...path.slice(3,6));aim.y+=h;
  lens.up.copy(up);
  if(name==='wake'||name==='iris'){
    // Compose on the pillow. The head moves independently after waking.
    const head=crew[0].head;
    lens.position.copy(head.localToWorld(V(.05,.101,-.489+.057*smooth(i,25,109))));
    aim.copy(head.localToWorld(V(0,.071,-.125)));
    if(name==='iris'){
      lens.position.copy(head.localToWorld(V(-.072,.106,-.286)));
      aim.copy(head.localToWorld(V(-.014,.083,-.104)))
    }
    lens.up.copy(head.localToWorld(V(0,1,0)).sub(head.getWorldPosition(V())).normalize())
  }
  incidentAction(name==='floor'?'reach':name,i,u,s);
  runArchive(name,i);
  if(name==='entry')aim.x+=.056*sin(2*PI*u);
  lens.fov=path[6];lens.updateProjectionMatrix();lens.lookAt(aim);
  if(name==='entry')lens.rotateZ((u-.5)*.084);
  monitor.visible=['dose','order','backup','therapy','ward','refuge'].includes(name);
  monitor.scale.setScalar(name==='ward'||name==='refuge'?3.74:1);
  if(monitor.visible){
    if(name==='dose')scope(i);
    else if(name==='ward'||name==='refuge')occupancy(i,name==='refuge');
    else if(name==='backup')bus(i);
    else if(name==='order')evacuate(i);
    else treatmentScreen(name,i)
  }
  illuminate(s,aim);
  if(name==='dose'&&i>=21)beacon.intensity=4;
  if(name==='climb')decks.forEach(deck=>deck.visible=true);

  expression(s,name,i);
  expose(s,name,i,aim);
  grade.uniforms.watch.value=security.has(name)?1:0;
  grade.uniforms.tick.value=i;
  renderer.autoClear=false;renderer.render(finishScene,flat);renderer.autoClear=true;
}
window.cabin={performance:()=>actingSample,prepare,render,routes,pose:()=>[...lens.position.toArray(),...lens.quaternion.toArray(),lens.fov]};
