await loadSet();
const local=new T.Matrix4(),hits=new Map();
const boxA=new T.Box3();
function prepare(node){
  if(!node.isMesh)return;
  const g=node.geometry;
  if(!g.boundsTree){
    g.computeBoundingBox();
    g.boundsTree=new MeshBVH(g,{maxLeafTris:6})
  }
}
world.traverse(prepare);
const objects=decks.flatMap(deck=>deck.children);
function volumes(group,cb){
  group.traverseVisible(obj=>{if(obj.isMesh)cb(obj)})
}
function obstacle(obj){
  const box=obj.geometry.boundingBox.clone().applyMatrix4(obj.matrixWorld);
  const inverse=obj.matrixWorld.clone().invert();
  return {obj,box,inverse}
}
const setObstacles=objects.map(obstacle);
function mark(label,point){
  const item=hits.get(label)??{start:frame,end:frame,count:0,point};
  item.end=frame;item.count++;hits.set(label,item)
}
function inspect(actor,shot,obstacles){
  const bodyParts=[];
  volumes(actor.body,o=>bodyParts.push(o));
  for(const [index,o] of bodyParts.entries()){
    boxA.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
    for(const {obj,box,inverse} of obstacles){
      if(!boxA.intersectsBox(box))continue;
      local.multiplyMatrices(inverse,o.matrixWorld);
      if(obj.geometry.boundsTree.intersectsGeometry(o.geometry,local)){
        const key='rooms+'+shift+' '+shot.index+" "+crew.indexOf(actor)+' '+shot.kind+' / '+index+' · '+(obj.name||'robot'+med.base.getObjectsByProperty('isMesh',true).indexOf(obj));
        mark(key,boxA.getCenter(V()).toArray().map(n=>n.toFixed(2)).join(' '))
      }
    }
  }
}
const args=process.argv.slice(2);
const only=args.filter(a=>!a.startsWith('--')).map(Number);
const step=args.includes('--half') ? .5 : 1;
const shifts=args.includes('--rotate')?[0,1,2,3]:[0];
// Crew already delivered or waiting on the deck use one frozen transform.
// Recheck the moving robot on every sample, even for stationary actors.
const tested=new Set();
const lastGrab=new Map();
const assignment=d.room;
let shift,frames=0;
for(shift of shifts){
  d.room=assignment.map(r=>(r+shift)%4);
  const cut=sequence(d);
  for(frame=0;frame<cut.at(-1).end;frame+=step){
    const s=state(d,cut,frame);
    if(only.length&&!only.includes(s.index))continue;
    block(s,d);world.updateMatrixWorld(true);
    if(s.kind==='pick'&&s.u>=.18&&s.u<=.85){
      for(const {shoe,k} of med.arms){
        const key=shift+' '+s.index+' '+k,prev=lastGrab.get(key);
        const point=shoe.getWorldPosition(V());
        const samples=motion.stages[s.room].lift.length/(3+crew[s.who].bones.length*4);
        const seconds=step*(samples-1)/(motion.rate*(s.length-1));
        if(prev && point.distanceTo(prev)>2.88*seconds)
          mark('gripper discontinuity '+key,point.toArray());
        lastGrab.set(key,point)
      }
    }
    const robot=[];
    volumes(med.base,o=>robot.push(obstacle(o)));
    const all=setObstacles.concat(robot);
    for(const [i,actor] of crew.entries()){
      const rank=d.order.indexOf(i);
      const frozen=rank<s.delivered?'dock'+rank:
        s.kind!=='before'&&s.kind!=='fall'&&i!==s.who?'fall':null;
      const key=[shift,i,frozen].join('/');
      const obstacles=frozen&&tested.has(key)?robot:all;
      if(obstacles.length)inspect(actor,s,obstacles);
      if(frozen)tested.add(key)
    }
    frames++
  }
}
for(const [key,a] of hits)console.log(key,a.start+'–'+a.end,a.point);
console.log(frames,'samples,',hits.size,'intersection groups');
if(hits.size)process.exitCode=1;
