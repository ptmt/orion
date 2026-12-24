// Metres, seconds, +Y up. The acceleration comes from ship_model.json at build time.
const floorY=deck=>(4-deck)*3;
const places=[[-1.71,-1.17],[-.75,-1.667],[-1.49,-1.94],[-2.2,1.386]];
const pickPoints=[[-2.29,-2.29,-PI/2],[-2.575,-1.79,0],[-2.58,-2.53,PI],[-3.14,1.83,0]];
const interpolate=(a,b,t)=>a.map((v,i)=>Array.isArray(v)?interpolate(v,b[i],t):mix(v,b[i],t));
const fallLengths=[1.57,1.33,1.64,1.85];
const unit=new T.Quaternion();
function sample(actor,room,action,progress){
  const clips=motion.stages[room];
  if(typeof clips[action]==='string'){
    const bytes=Uint8Array.from(atob(clips[action]),c=>c.charCodeAt(0));
    clips[action]=new Int16Array(bytes.buffer)
  }
  const data=clips[action],stride=3+actor.bones.length*4;
  const last=data.length/stride-1;
  const t=action==='fall'?clamp(progress*motion.rate,0,last):clamp(progress)*last;
  const f=Math.min(Math.floor(t),last-1),a=f*stride,b=a+stride;
  actor.articulate(poseAt(room,0),0,false);
  actor.hip.position.y=0;
  actor.spine.scale.z=1;
  actor.body.position.fromArray(data,a).lerp(V().fromArray(data,b),t-f).divideScalar(8000);
  actor.bones.forEach((bone,i)=>{
    const start=a+3+i*4;
    bone.quaternion.fromArray(data,start).normalize()
      .slerp(unit.fromArray(data,start+stride).normalize(),t-f)
  })
}
function poseAt(style,t){
  const r=Math.min(t,0),b=.016*sin(4*r),stride=sin(r*9),tap=Math.abs(sin(5*r));
  // Pelvis, spine, neck, then the two chains of limb angles.
  const start=[
    [.959,-.09+b,-.10,.01,-.31,-.17+b,-.05,[.08,-.14,.28,1.49,.2],[.2,-.31,.24,1.64,.21]],
    [.66,-.099+b,0,0,-.36,.1+.08*sin(r*4),-.09,[1.49,-1.49,.85,1.35,.27],[1.49,-1.5,.83,1.49+tap*.35,.22]],
    [.963+.026*cos(18*r),-.19,.063*stride,b,.11,-.14*stride,0,
      [.45+.79*stride,-.79+.49*stride,-.48*stride,1.34,.213],[.45-.79*stride,-.79-.49*stride,.48*stride,1.34,.213]],
    [1.209,-.06,.025,b,.34+.04*sin(4*r),.15,0,[1.608,-1.40,2.23,.22,.03],[.808,-.482,1.3,1.055,.04]]
  ][style];
  return start
}
// Floor constraint evaluated on the render mesh, including boot soles, hair and fingertips.
function bottom(node){
  node.updateWorldMatrix(true,true);
  let min=Infinity;
  node.traverse(obj=>{
    if(!obj.isMesh)return;
    const m=obj.matrixWorld.elements,xyz=obj.geometry.attributes.position.array;
    for(let i=0;i<xyz.length;i+=3){
      const y=m[1]*xyz[i]+m[5]*xyz[i+1]+m[9]*xyz[i+2]+m[13];
      if(y<min)min=y
    }
  });
  return min
}
function contact(actor,level){
  actor.body.position.y+=Math.max(0,level+.001-bottom(actor.body))
}
function collapse(i,d,t){
  const actor=crew[i],room=d.room[i],deck=rooms[room][0];
  const [x,z]=places[room], h=floorY(deck)+[.021,0,.296,.021][room];
  if(t>0){
    sample(actor,room,'fall',t);
    actor.body.position.y+=floorY(deck)
  }else{
    const p=poseAt(room,t);
    actor.body.position.set(x,h+p[0],z);actor.body.rotation.set(0,0,0);
    p[0]=0;actor.articulate(p,t,true);
    if(room!==1)contact(actor,h)
  }
  if(room===1){
    const spoon=spoons[i];
    spoon.visible=true;
    const hand=actor.limbs[1].palm;
    spoon.position.copy(hand.localToWorld(V(0,-.076,0)));
    if(t>0){
      const seconds=Math.min(.59,t);
      spoon.position.set(x+.115,h+Math.max(.845, .989-.5*gravity*seconds*seconds),z-.53-seconds*.21);
    }
    spoon.rotation.set(.16,-.25+smooth(t,0,.51)*2,.1)
  }
  if(room===0&&t<2.8){
    cartridge.visible=true;
    cartridge.position.copy(actor.limbs[0].palm.localToWorld(V(.03,-.084,-.02)));
    if(t>0)cartridge.position.set(x-.26-.36*t,h+Math.max(.083,1.03-.5*gravity*t*t),z-.26+.19*t);
    cartridge.rotation.set(.16+t*.87,t*1.1,-.28+t*1.92)
  }
}

function lift(s){
  const {room,u,who,deck}=s,actor=crew[who];
  const [x,z,yaw]=pickPoints[room],y=floorY(deck);
  med.base.position.set(x,y+.025,z);med.base.rotation.set(0,yaw,0);
  sample(actor,room,'lift',u);
  actor.body.position.y+=y;
  const deploy=smooth(u,0,.18)*(1-smooth(u,.85,.98));
  rigLift(actor,deploy,0,u>.975,room)
}
function dock(actor,id,u,room){
  const sign=id%2?1:-1,yaw=sign*PI/2;
  const slide=smooth(u,.09,.55),hoist=smooth(u,0,.15);
  const handover=clamp((u-.55)/.45);
  const level=id>1?1.16:0;
  const anchor=V(sign*1.889,level-.145*(1-hoist),-2.074-1.072*slide);
  sample(actor,room,'dock',handover);
  actor.body.position.applyAxisAngle(up,yaw).add(anchor);
  actor.body.quaternion.premultiply(unit.setFromAxisAngle(up,yaw));
  if(u<1){
    const withdraw=smooth(handover,.27,.87);
    med.base.position.set(anchor.x,.21,-2.074);med.base.rotation.set(0,yaw,0);
    med.bed.position.y=anchor.y+.838-.21-.42*smooth(handover,.03,.43);
    med.bed.position.x=sign*1.072*slide*(1-withdraw);
    rigLift(actor,0,0,false)
  }
}
function berth(id){
  return V((id%2?1:-1)*1.84,.911+(id>1?1.16:0),-3.18)
}
function shaft(s){
  const y=floorY(s.pos)+1.4;
  med.base.position.set(-2.2,y,.39);med.base.rotation.set(-PI/2,0,0);
  const actor=crew[s.who];
  if(s.kind==='run'){
    sample(actor,s.room,'lift',1);
    const [x,z,yaw]=pickPoints[s.room];
    const change=med.base.quaternion.clone().multiply(unit.setFromAxisAngle(up,-yaw));
    actor.body.position.sub(V(x,.025,z)).applyQuaternion(change).add(med.base.position);
    actor.body.quaternion.premultiply(change)
  }
  rigLift(actor,0,y,s.kind==='run')
}
function block(s,d){
  cartridge.visible=false;spoons.forEach(spoon=>spoon.visible=false);
  med.base.visible=['pick','run','dock','return'].includes(s.kind);
  med.bed.visible=true;med.bed.scale.y=1;med.bed.position.set(0,.42,0);
  for(let i=0;i<4;i++){
    const rank=d.order.indexOf(i),actor=crew[i];
    actor.spine.scale.z=1+.016*sin(frame*.076+i*1.7);
    if(rank<s.delivered)dock(actor,rank,1,d.room[i]);
    else collapse(i,d,s.kind==='before'?s.time:s.kind==='fall'?s.elapsed-d.delay[i]/fps:4)
  }
  if(s.kind==='pick')lift(s);
  if(s.kind==='dock'){
    dock(crew[s.who],s.id,s.u,s.room);
    med.base.visible=s.u<1
  }
  if(['run','return'].includes(s.kind))shaft(s);
  for(let i=0;i<4;i++){
    const actor=crew[i];
    if(s.kind==='before'){
      const blink=smooth(s.u,.37,.45)*(1-smooth(s.u,.45,.53));
      actor.head.rotation.y+=.13*sin(PI*s.u);
      actor.head.rotation.x+=.06*blink
    }
  }
  const a=crew[s.who];
  return s.kind==='end'?V(0,1.41,-3.18):s.kind==='return'?med.bed.getWorldPosition(V()):
    a.spine.localToWorld(V(0,.273,0))
}
