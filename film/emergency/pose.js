// Sample the existing rig in metres, with no viewport or raster capture.
window.capture = async () => {
  await loadSet();
  crew.forEach(clothing);
  fitMedicalBay();
}
function pack(numbers, type) {
  const b = new Uint8Array(new type(numbers).buffer);
  let s = '';
  for (let k=0;k<b.length;k+=16384) s+=String.fromCharCode(...b.subarray(k,k+16384));
  return btoa(s)
}
window.sample = ([name,i,actors,first]) => {
  const [index,count,a,level] = routes[name], u=i/(count-1), shot=cut[index];
  frame=shot.start+(portraitTakes.has(name)?u*(shot.length-1):Math.round(u*(shot.length-1)));
  const s=state(d,cut,frame);
  block(s,d);
  lens.position.fromArray(a);lens.position.y+=floorY(level??s.deck);
  incidentAction(name==='floor'?'reach':name,i,u,s);
  expression(s,name,i);
  world.updateMatrixWorld(true);
  const pts=[],colors=[],faces=[];
  for(const id of actors){
    for(const node of [skinMeshes[id],crew[id].body]){
      node.traverseVisible(o=>{
        if(!o.isMesh || o.material.transparent || o.material.map) return;
        const geom=o.geometry, attrs=geom.attributes, n=attrs.position.count;
        const base=pts.length/3, p=V();
        if(o.isSkinnedMesh)o.skeleton.update();
        for(let j=0;j<n;j++){
          o.getVertexPosition(j,p).applyMatrix4(o.matrixWorld);
          pts.push(p.x,-p.z,p.y);
          if(first){
            if(attrs.color) colors.push(attrs.color.getX(j),attrs.color.getY(j),attrs.color.getZ(j),1);
            else colors.push(...o.material.color.toArray(),1)
          }
        }
        if(first){
          const idx=geom.index?.array;
          for(let j=0;j<(idx?.length??n);j+=3)
            for(const k of [0,1,2])faces.push(base+(idx?idx[j+k]:j+k))
        }
      })
    }
  }
  return [pack(pts,Float32Array),pack(colors,Float32Array),pack(faces,Uint32Array)]
}
