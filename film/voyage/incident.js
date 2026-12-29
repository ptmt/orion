// Coordinates relative to the deck in the last column. The descent reuses
// the port trunk. Crew 03, Ilya, Mara and Li Yan lose consciousness in turn.
function sign(parent,text,x,y,z,w,h,color,size=55){
  const canvas=document.createElement('canvas');
  canvas.width=512;canvas.height=112;
  const c=canvas.getContext('2d');
  c.fillStyle='#061320';c.fillRect(0,0,512,112);
  c.fillStyle=color;c.fillRect(6,8,7,96);c.font='bold '+size+'px sans-serif';
  c.textAlign='center';c.textBaseline='middle';c.fillText(text,265,59,465);
  const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;
  const panel=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map}));
  panel.position.set(x,y,z);parent.add(panel);return panel
}
let infusion,fluid,dripper,medSigns,helpLight;
function fitMedicalBay(){
  medSigns=group(world);
  soft(medSigns,ink,-2.2,2.33,-1.13,.89,.208,.052,.014);
  sign(medSigns,'✚   D4   MED BAY',-2.2,2.33,-1.102,.85,.18,'#8effdc',48);
  for(const [x,y] of [[-2.72,1.24],[-1.68,1.24]]){
    box(medSigns,ink,x,y,-1.121,.072,1.54,.065);
    box(medSigns,finish(0x56cec3,true),x,y,-1.084,.018,1.42,.012)
  }
  soft(medSigns,ink,-2.64,1.14,-1.4,.136,.37,.11,.015);
  helpLight=round(medSigns,new T.MeshBasicMaterial(),-2.63,1.15,-1.462,.045,.045,.019);
  helpLight.scale.x=.041;
  const badge=sign(medSigns,'CALL',-2.64,1.276,-1.457,.113,.044,'#ffb074',85);
  badge.rotation.y=PI;
  round(medSigns,finish(0xff7133,true),-2.63,1.15,-1.339,.042,.042,.021);
  infusion=group(world,-1.71,1.3,-2.64);
  tube(infusion,alloy,-.144,0,-.076,.012,.92);
  for(const y of [-.252,.255]){
    soft(infusion,ink,-.067,y,-.066,.19,.041,.045,.009);
    tube(infusion,alloy,0,y,0,.068,.038)
  }
  const glass=new T.MeshPhongMaterial({transparent:true,opacity:.22,shininess:102,color:0x9deaff,depthWrite:false});
  tube(infusion,glass,0,.09,0,.059,.298);
  fluid=tube(infusion,finish(0xb05932,true),0,.044,0,.054,.21);
  for(let j=0;j<13;j++)box(infusion,0xd1dadc,0,-.038+j*.02,.06,j%4?.013:.036,.002,.001);
  for(const y of [-.07,.23])tube(infusion,ink,0,y,0,.064,.03);
  tube(infusion,glass,0,-.153,0,.022,.122);
  dripper=round(infusion,finish(0xffac69,true),0,-.1,0,.008,.013,.008);
  for(const y of [-.103,-.211])tube(infusion,0xc1bba8,0,y,0,.028,.021);
  const hose=new T.CatmullRomCurve3([V(0,-.25,0),V(.018,-.43,0),V(-.27,-.54,-.27),V(-.31,-.42,-.49)]);
  part(infusion,new T.TubeGeometry(hose,32,.005,8,false),0xe2c4ac,0,0,0);
  soft(infusion,ink,.194,.04,-.029,.23,.17,.082,.01);
  sign(infusion,'D4    /    A1',.194,.082,.014,.206,.047,'#a8cdde');
  sign(infusion,'CELLS',.194,.018,.014,.206,.058,'#8cffe1');
  for(let j=0;j<5;j++)box(infusion,led,.129+.032*j,-.021,.014,.018,.005,.004)
}

function evacuate(i){
  const c=display.getContext('2d');
  c.fillStyle='#07121f';c.fillRect(0,0,768,320);
  c.fillStyle='#ff9569';c.font='bold 34px monospace';c.fillText('RADIATION ALERT',37,56);
  c.fillRect(36,79,696,3);
  c.fillStyle='#e2f5fc';c.font='bold 54px sans-serif';c.fillText('ALL CREW TO MED BAY',35,166);
  c.fillStyle='#77f3d9';c.font='bold 68px monospace';c.fillText('D4',34,277);
  for(let j=0;j<6;j++){
    c.fillStyle=(j+Math.floor(i/6))%6===5?'#5cffe3':'#286e6a';
    c.fillRect(192+j*87,236,68,23)
  }
  tex.needsUpdate=true
}
function treatmentScreen(name,i){
  const day=name==='wake'?21:name==='therapy'?1+Math.floor(19*smooth(i,23,101)):1;
  const c=display.getContext('2d');
  c.fillStyle='#061421';c.fillRect(0,0,768,320);
  c.fillStyle='#89efd3';c.font='bold 26px monospace';c.fillText('D4    /    INTENSIVE CARE',32,46);
  c.fillStyle='#eef7ff';c.font='bold 49px sans-serif';c.fillText('CELL THERAPY',29,123);
  c.font='bold 38px monospace';c.fillStyle='#ffb26a';c.fillText('DAY   '+String(day).padStart(2,'0'),32,197);
  c.fillStyle='#a8c9da';c.font='30px monospace';c.fillText('PATIENTS   04',435,195);
  for(let j=0;j<21;j++){
    c.fillStyle=j<day?'#70e1c4':'#203d49';c.fillRect(34+j*33.6,244,27,36)
  }
  tex.needsUpdate=true
}

// Solve a two-bone chain in world coordinates with the bend on the selected
// side. Each target stays on the rail until the opposite leg takes the weight.
function limbIK(a,b,tip,goal,pole){
  const origin=a.getWorldPosition(V()),axis=goal.clone().sub(origin);
  const l=b.position.length(),m=tip.position.length(),r=clamp(axis.length(),Math.abs(l-m)+.001,l+m-.0002);
  axis.normalize();
  const along=(l*l+r*r-m*m)/(2*r);
  const bend=pole.addScaledVector(axis,-pole.dot(axis)).normalize();
  const elbow=origin.clone().addScaledVector(axis,along).addScaledVector(bend,Math.sqrt(Math.max(0,l*l-along*along)));
  function point(node,base,aim){
    const inverse=node.parent.getWorldQuaternion(new T.Quaternion()).invert();
    node.quaternion.setFromUnitVectors(V(0,-1,0),aim.clone().sub(base).normalize().applyQuaternion(inverse))
  }
  point(a,origin,elbow);
  point(b,elbow,origin.addScaledVector(axis,r))
}
function descend(name,i,u,actor){
  const wait=name==='pause',deck=name==='lower'?2:wait?3:4;
  const h=floorY(deck),stride=wait?.05*smooth(u):i/24*(deck===4?.94:1.27);
  const cue=wait?smooth(i,3,33)*(1-smooth(i,34,65)):0;
  const y=h+(wait?1.12:1.72)-.28*stride;
  actor.body.rotation.set(0,PI,0);
  actor.body.position.set(-2.2+.034*sin(stride*PI),y-.038*cue,.304);
  actor.spine.rotation.set(-.14-.096*cue,.13*sin(stride*PI),-.04*cos(stride*PI));
  actor.head.rotation.set(-.48-.32*cue,.19+.42*smooth(u),-.1*cue);
  for(const [j,l] of actor.limbs.entries()){
    const x=-2.2-l.sign*.29;
    const hand=(stride+j)/2,step=(stride+1-j)/2;
    const phase=hand%1,leg=step%1;
    const palmY=y+.43+.56*(phase-smooth(phase,.18,.81));
    limbIK(l.arm,l.fore,l.palm,V(x,palmY,.66-.097*sin(PI*phase)**4),V(-l.sign*.59,-1,-.28));
    l.palm.quaternion.copy(l.fore.getWorldQuaternion(new T.Quaternion()).invert()).multiply(unit.setFromAxisAngle(V(1,0,0),-2.46));
    const k=3-(Math.floor(step)*2-(1-j));
    const rung=h+(.14+.28*k)-(k<0?.2:0);
    const next=rung-.56-(k===0||k===1?.2:0);
    const footY=wait?h+.56+(j?.28:0):mix(rung,next,smooth(leg,.18,.86))+.13;
    limbIK(l.thigh,l.shin,l.foot,V(-2.2-l.sign*.14,footY,.526-.114*sin(leg*PI)**4),V(-l.sign*.4,0,1));
    l.foot.quaternion.copy(l.shin.getWorldQuaternion(new T.Quaternion()).invert()).multiply(unit.setFromAxisAngle(up,PI))
  }

}
function reach(i,a){
  // At the raised water-jacket threshold she braces on one arm. The reach
  // stalls, her hand slides down, and her weight settles on the other arm.
  const forward=smooth(i,0,42),fail=smooth(i,44,100),slip=smooth(i,44,78);
  const y=.77-.12*forward-.206*fail;
  a.body.position.set(-2.18,y,-1.12-.245*forward-.14*fail);
  a.body.rotation.set(0,0,0);
  a.spine.rotation.set(-.49-.12*forward-.84*fail,.18*(1-fail),.18*fail);
  a.head.rotation.set(.19+.11*forward-.88*slip,.26-.68*slip,-.25*fail);
  for(const l of a.limbs){
    const left=l.sign<0;
    const target=left?V(-2.596,1.055-.70*slip,-1.514-.49*slip-.04*(1-forward)):V(-1.966,.29,-1.68-.45*fail);
    if(left)target.y-=.292*(1-forward)+.005*sin(i*.54);
    limbIK(l.arm,l.fore,l.palm,target,V(l.sign,-.4,.74));
    if(left){
      const offset=V(-.038,.108,.021).normalize();
      const rot=new T.Quaternion().setFromUnitVectors(V(0,-1,0),offset);
      const n=a.hands.find(hand=>hand.sign===l.sign).inward.clone().applyQuaternion(rot);
      const wall=V(0,0,1).projectOnPlane(offset).normalize();
      const twist=Math.atan2(offset.dot(n.clone().cross(wall)),n.dot(wall));
      rot.premultiply(unit.setFromAxisAngle(offset,twist));
      // Pivot around the palm after loss of contact.
      rot.premultiply(unit.setFromAxisAngle(V(1,0,0),-1.66*slip+.56*(1-smooth(i,19,35))));
      l.palm.quaternion.copy(l.fore.getWorldQuaternion(new T.Quaternion()).invert()).multiply(rot)
    }
    limbIK(l.thigh,l.shin,l.foot,V(-2.18+l.sign*.144,.333,left?-1.018:-1.19),V(l.sign*.084,-1,-1));
    l.foot.rotation.x=-.76
  }

}
function incidentAction(name,i,u,s){
  medSigns.visible=['lower','pause','entry','reach','call','rungs'].includes(name);
  infusion.visible=['drip','refuge','wake','therapy'].includes(name);
  dripper.position.y=-.115-.082*((i%24)/24)**2;
  dripper.visible=i%24<22;
  const height=.18-.043*u;
  fluid.scale.y=height;fluid.position.y=-.052+height/2;
  if(['lower','pause','rungs'].includes(name)){
    descend(name,i,u,crew[3]);
    if(name==='pause')collapse(1,d,-.1)
  }
  if(name==='dizzy'){
    const a=crew[1],sway=sin(u*PI);
    a.spine.rotation.z+=.14*sway;a.head.rotation.x+=(.28-.24*sway)*(1-smooth(i,39,57));
    a.head.rotation.y+=.21*sway;

    spoons[1].visible=false
  }
  helpLight.material.color.set(i<43?0xff6632:0x5effde);
  if(name==='reach'||name==='call'){
    reach(i,crew[3]);
  }
  if(name==='brace'||name==='stumble'){
    const a=crew[s.who];
    const sway=name==='brace'?smooth(i,2,17)-.49*smooth(i,18,31)+.39*smooth(i,32,47)
      :smooth(i,9,31)-.61*smooth(i,34,48);
    a.body.position.y=name==='brace'?-1.736:-5.02;
    a.head.rotation.x+=.136-.39*sway;
    a.spine.rotation.x-=.2*sway;
    a.head.rotation.z+=.22*sway;
    if(name==='brace'){
      for(const l of a.limbs){
        limbIK(l.arm,l.fore,l.palm,V(-1.49+l.sign*.342,-1.64,-2.41),V(l.sign,-1,.19))
      }
    }else{
      a.head.rotation.y+=.19*sway-.32*smooth(i,26,48);
      a.head.rotation.z-=.21*smooth(i,28,47);
      cartridge.visible=false
    }
  }
  if(['dizzy','ilya','spoon'].includes(name)){
    const a=crew[1];
    const blend=name==='dizzy'?1:1-smooth(i,0,13);
    const restArm=a.limbs[1];
    restArm.arm.quaternion.slerp(unit.setFromAxisAngle(V(1,0,0),.24),blend);
    restArm.fore.quaternion.slerp(unit.setFromAxisAngle(V(1,0,0),1.49),blend);
    const held=blend;
    const arm=a.limbs[0];
    const qa=arm.arm.quaternion.clone(),qf=arm.fore.quaternion.clone();
    const temple=a.head.localToWorld(V(-.111,.003,-.097));
    if(name==='dizzy'){
      const lift=smooth(i,0,19);
      temple.addScaledVector(V(-.033,-.348,-.195),1-lift);
      temple.x-=.065*sin(lift*PI)
    }
    limbIK(arm.arm,arm.fore,arm.palm,temple,V(-.5,-1,-.28));
    arm.arm.quaternion.slerp(qa,1-held);
    arm.fore.quaternion.slerp(qf,1-held);
    const fingers=V(.25,1,-.13).normalize();
    const orientation=a.head.getWorldQuaternion(new T.Quaternion()).multiply(
      new T.Quaternion().setFromUnitVectors(V(0,-1,0),fingers));
    const local=arm.fore.getWorldQuaternion(new T.Quaternion()).invert().multiply(orientation);
    arm.palm.quaternion.slerp(local,held*(name==='dizzy'?.64+.36*smooth(i,0,14):1));
    spoons[1].position.set(-.65,3.876,-2.35);
    spoons[1].rotation.set(.08,-1.13,0);spoons[1].visible=true
  }
  if(['mara','drop'].includes(name))cartridge.visible=false;

}
