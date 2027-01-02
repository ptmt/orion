// Evaluate the existing IK, facial controls, recovery rig and cameras only.
// All image formation (including the monitor) happens in Blender.
const angles={
  mess:[-2.806,1.614,-1.27,-.224,1.306,-2.682,46],
  lake:[-2.535,1.49,-1.455,-1.68,1.36,-3.546,46],
  gym:[-2.75,1.02,-1.185,-1.212,1.164,-2.65,53],
  optics:[-.927,1.536,-2.184,-1.595,1.416,-1.182,36],
  ward:[.32,1.49,-1.445,-.228,1.371,-3.42,71]
};
const performers={
  optics:[0],gym:[2],mess:[1],ladder:[3],glasses:[3],power:[2],react:[3],
  brace:[2],run:[2],pause:[3],dizzy:[1],ilya:[1],spoon:[1],stumble:[0],
  mara:[0],lift:[0],haul:[0],cot:[3],wake:[0]
};
let focus;
window.setupMotion=()=>{
  crew.forEach(clothing);
  rigLights(48);
  fitMedicalBay();
  for(const [name,path] of Object.entries(angles))routes[name][2]=path;
  renderer={render(){}};
  runArchive=()=>{};
  expose=(s,name,i,aim)=>{
    focus=aim;
    if(name in castShot)focus=crew[castShot[name]].head.localToWorld(V(0,.082,-.102))
  };
};
function binary(values,Type){
  const bytes=new Uint8Array(new Type(values).buffer);
  let str='';
  for(let j=0;j<bytes.length;j+=16384)str+=String.fromCharCode(...bytes.subarray(j,j+16384));
  return btoa(str)
}
window.motionFrame=([name,i,first,legacy])=>{
  exposeAt(name,i);
  world.updateMatrixWorld(true);
  lens.updateMatrixWorld(true);
  const pts=[],colors=[],tri=[],groups=[],heads=[];
  const point=V();
  function visit(o,id,kind,live=true){
    if(!o.isMesh||o.material.map||o.material.transparent)return;
    const g=o.geometry, attrs=g.attributes, n=attrs.position.count;
    const start=pts.length/3, index=g.index?.array;
    if(o.isSkinnedMesh)o.skeleton.update();
    if(o.material.userData.gaze)kind='eye';
    if(o.material.isMeshBasicMaterial && kind==='gear')kind='diode';
    if(first)groups.push([id,kind,start,n,tri.length/3,(index?.length??n)/3]);
    for(let j=0;j<n;j++){
      o.getVertexPosition(j,point).applyMatrix4(o.matrixWorld);
      if(!live)point.set(0,0,0);
      pts.push(point.x,-point.z,point.y);
      if(!first)continue;
      if(kind==='eye'){
        colors.push(attrs.position.getX(j),attrs.position.getY(j),attrs.position.getZ(j),1)
      }else if(attrs.color)colors.push(attrs.color.getX(j),attrs.color.getY(j),attrs.color.getZ(j),1);
      else colors.push(...o.material.color.toArray(),1)
    }
    if(first)for(let j=0;j<(index?.length??n);j++)tri.push(start+(index?index[j]:j))
  }
  for(const id of legacy?[0,1,2,3]:performers[name]??[]){
    const head=faces[id].eyes[0].globe.parent.parent;
    heads.push([id,head.matrixWorld.toArray()]);
    skinMeshes[id].children.forEach((o,j)=>visit(o,id,['skin','cloth','cap','bun'][j]));
    crew[id].body.traverseVisible(o=>visit(o,id,'gear'));
    if(!legacy){
      // Give each lash and brow fibre a triangular cross section in metres.
      const lines=faces[id].lines, start=pts.length/3;
      if(first)groups.push([id,'brows',start,lines.count*2,tri.length/3,lines.count*1.5]);
      for(let j=0;j<lines.count;j+=2){
        const r=j<2340?.000146:.000101;
        const base=pts.length/3;
        for(const [x,z,tip] of [[-r,0,0],[r,0,0],[0,r,0],[0,0,1]]){
          point.fromBufferAttribute(lines,j+tip);
          point.x+=x;point.z+=z;point.applyMatrix4(head.matrixWorld);
          pts.push(point.x,-point.z,point.y);
          if(first)colors.push(.035,.014,.006,1)
        }
        if(first)tri.push(base,base+1,base+3,base+1,base+2,base+3,base+2,base,base+3)
      }
    }
  }
  const props={optics:cartridge,mess:spoons[1],dizzy:spoons[1],ilya:spoons[1],spoon:spoons[1],
    lift:med.base,haul:med.base,cot:med.base};
  props[name]?.traverse(o=>{
    let visible=true;
    for(let k=o;k;k=k.parent)visible&&=k.visible;
    visit(o,-1,'prop',visible)
  });
  const pose={matrix:lens.matrixWorld.toArray(),fov:lens.fov,distance:focus.distanceTo(lens.position),heads};
  return [pose,binary(pts,Float32Array),groups,binary(colors,Float32Array),binary(tri,Uint32Array)]
}
