// Gather one hull per bone from the visible meshes, including all four haircuts.
// Keep each connected part of the static ship separate so doors and gaps remain open.
await loadSet();
function components(geo){
  const vertices=geo.attributes.position,groups=new Map();
  const parent=Array.from({length:vertices.count},(_,i)=>i);
  function root(i){return parent[i]===i?i:(parent[i]=root(parent[i]))}
  const index=geo.index.array;
  for(let i=0;i<index.length;i+=3){
    for(let k=1;k<=2;k++)parent[root(index[i+k])]=root(index[i])
  }
  for(let i=0;i<vertices.count;i++){
    const r=root(i);
    if(!groups.has(r))groups.set(r,[]);
    groups.get(r).push(V().fromBufferAttribute(vertices,i))
  }
  return [...groups.values()]
}
const hulls=crew[0].bones.map(()=>[]);
for(const actor of crew){
  actor.body.updateMatrixWorld(true);
  actor.bones.forEach((bone,i)=>{
    if(i!==2&&actor!==crew[0])return;
    const inv=bone.matrixWorld.clone().invert();
    function visit(node){
      if(node!==bone&&actor.bones.includes(node))return;
      if(node.isMesh){
        const m=inv.clone().multiply(node.matrixWorld),pos=node.geometry.attributes.position;
        for(let j=0;j<pos.count;j++)hulls[i].push(V().fromBufferAttribute(pos,j).applyMatrix4(m).toArray())
      }
      node.children.forEach(visit)
    }
    visit(bone)
  })
}
const stages=rooms.map(([deck],room)=>{
  const floor=floorY(deck),[x,z]=places[room],a=crew[room];
  collapse(room,d,0);
  const position=a.body.position.clone();position.y-=floor;
  const geometry=[];
  for(const mesh of decks[deck].children){
    for(const points of components(mesh.geometry)){
      if(points.length<4)continue;
      points.forEach(p=>p.y-=floor);
      const box=new T.Box3().setFromPoints(points),size=box.getSize(V());
      if(size.y<.002||size.x>5||size.z>5||box.min.y>2.65||box.max.y<.001)continue;
      if(box.distanceToPoint(V(x,.9,z))>2.22)continue;
      geometry.push(points.map(p=>p.toArray()))
    }
  }
  return {position:position.toArray(),quats:a.bones.map(b=>b.quaternion.toArray()),geometry,
    pickup:pickPoints[room]}
});
const offsets=crew[0].bones.map(b=>b.position.toArray());
fs.writeFileSync('renders/gamma/build/rig.json',JSON.stringify({gravity,hulls,offsets,stages},
  (_,v)=>typeof v==='number'?Math.round(v*1e6)/1e6:v));
