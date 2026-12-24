const sphere=new T.SphereGeometry(1,20,14),cube=new T.BoxGeometry(),cylinder=new T.CylinderGeometry(1,1,1,20);
function group(parent,x=0,y=0,z=0){
  const node=new T.Group();node.position.set(x,y,z);parent.add(node);return node
}
function part(parent,geo,color,x,y,z,w=1,h=1,b=1){
  const m=new T.Mesh(geo,finish(color));m.scale.set(w,h,b);m.position.set(x,y,z);
  m.castShadow=true;m.receiveShadow=true;parent.add(m);return m
}
const round=(p,col,x,y,z,w,h,b)=>part(p,sphere,col,x,y,z,w,h,b);
const box=(p,col,x,y,z,w,h,b)=>part(p,cube,col,x,y,z,w,h,b);
const soft=(p,col,x,y,z,w,h,b,r=.025)=>part(p,new RoundedBoxGeometry(w,h,b,2,r),col,x,y,z);
const tube=(p,col,x,y,z,r,h)=>part(p,cylinder,col,x,y,z,r,h,r);
const ink=0x172334,pants=0x253447,sole=0x0d1521,alloy=0x8cabb7,led=finish(0x54ffcd,true);
function pin(m,a,b){
  m.position.lerpVectors(a,b,.5);m.scale.y=a.distanceTo(b);
  m.quaternion.setFromUnitVectors(up,b.clone().sub(a).normalize())
}
function person(id){
  const [,suit,cuff,skin,hair]=people[id],body=group(world),hip=group(body),spine=group(hip);
  const head=group(spine,0,.585,0),limbs=[];
  round(hip,pants,0,0,0,.186,.126,.126);
  soft(spine,suit,0,.274,0,.353,.474,.226,.083);
  round(spine,suit,0,.442,0,.224,.103,.119);
  soft(spine,ink,0,.083,0,.363,.067,.235,.025);
  box(spine,alloy,0,.083,-.123,.082,.046,.014);
  box(spine,cuff,0,.29,-.115,.016,.335,.01);
  soft(spine,ink,-.094,.365,-.12,.112,.061,.012,.005);
  box(spine,white,-.095,.378,-.128,.08,.008,.003);
  box(spine,led,-.12,.354,-.129,.026,.008,.004);
  for(const sign of [-1,1]){
    soft(spine,cuff,sign*.109,.19,-.103,.106,.088,.027,.009);
    box(spine,ink,sign*.109,.215,-.119,.09,.009,.005)
  }
  tube(spine,skin,0,.545,0,.064,.125);tube(spine,ink,0,.519,0,.098,.047);
  round(head,skin,0,.081,-.019,.111,.144,.123);
  round(head,skin,0,.024,-.047,.09,.078,.092);
  round(head,hair,0,.135,.002,.121,.113,.132);
  round(head,hair,0,.072,.062,.105,.108,.075);
  if(!id)round(head,hair,0,.199,.122,.075,.078,.083);
  if(id===3){
    soft(head,hair,0,.053,.061,.238,.272,.119,.06);
    const bronze=0x66442d, rim=new T.TorusGeometry(.035,.0026,8,36);
    box(head,bronze,0,.094,-.155,.017,.005,.005);
    for(const side of [-1,1]){
      part(head,rim,bronze,side*.042,.088,-.155);
      box(head,bronze,side*.083,.091,-.155,.015,.006,.006);
      const temple=group(head,side*.088,.092,-.155);
      temple.rotation.set(.08,side*.16,0,'YXZ');
      soft(temple,0x353639,0,0,.05,.011,.019,.106,.004);
      soft(temple,0x353639,0,0,.126,.008,.009,.062,.003);
      round(temple,bronze,side*.0055,0,.009,.001,.005,.005);
      round(temple,ink,side*.006,0,.009,.001,.0035,.0035);
    }
  }
  if(id===1)round(head,hair,0,-.013,-.058,.084,.043,.081);
  round(head,skin,0,.052,-.14,.017,.024,.021);
  round(head,0x743f37,0,.014,-.137,.026,.004,.003);
  const eyes=[];
  for(const sign of [-1,1]){
    round(head,skin,sign*.106,.061,0,.02,.031,.023);
    round(head,hair,sign*.04,.119,-.128,.031,.007,.006).rotation.z=sign*.12;
    const eye=group(head,sign*.042,.088,-.134);
    round(eye,0xf5dfcc,0,0,0,.018,.009,.005);
    round(eye,ink,0,0,-.004,.008,.009,.004);
    eyes.push(eye);
    const arm=group(spine,sign*.212,.448,0),fore=group(arm,0,-.296,0),palm=group(fore,0,-.287,0);
    const thigh=group(hip,sign*.103,-.012,0),shin=group(thigh,0,-.426,0),foot=group(shin,0,-.405,0);
    round(arm,suit,0,-.025,0,.084,.091,.089);
    soft(arm,suit,0,-.158,0,.146,.338,.155,.067);
    tube(arm,white,0,-.137,0,.079,.04);tube(arm,cuff,0,-.17,0,.078,.021);
    round(fore,cuff,0,0,0,.068,.071,.071);
    soft(fore,suit,0,-.132,0,.127,.289,.131,.058);
    tube(fore,ink,0,-.248,0,.065,.064);
    box(fore,led,sign*.065,-.246,0,.008,.016,.041);
    round(palm,skin,0,-.043,0,.036,.073,.053);
    for(let k=0;k<4;k++)round(palm,skin,0,-.108,(k-1.5)*.021,.014,.042-.003*k,.013).rotation.z=-sign*.24;
    round(palm,skin,-sign*.029,-.04,-.041,.019,.045,.02).rotation.x=.64;
    soft(thigh,pants,0,-.197,0,.159,.49,.16,.075);
    soft(thigh,ink,sign*.073,-.18,.007,.03,.176,.128,.016);
    box(thigh,cuff,sign*.103,-.128,0,.005,.028,.115);
    round(shin,pants,0,-.032,0,.083,.103,.088);soft(shin,pants,0,-.202,0,.14,.409,.166,.062);
    soft(shin,ink,0,-.02,-.066,.125,.129,.058);
    tube(shin,cuff,0,-.324,0,.082,.031);
    soft(foot,ink,0,-.032,-.049,.152,.135,.267,.048);
    soft(foot,sole,0,-.093,-.059,.155,.04,.283,.015);
    box(foot,alloy,0,-.04,.086,.084,.022,.005);
    limbs.push({sign,arm,fore,palm,thigh,shin,foot})
  }
  function articulate(a,t,open){
    hip.position.y=a[0];spine.rotation.set(a[1],a[2],a[3],'ZXY');
    head.rotation.set(a[4],a[5],a[6]);
    eyes.forEach(e=>e.scale.y=open?1:.13);
    limbs.forEach(({sign,arm,fore,palm,thigh,shin,foot},i)=>{
      const [l,k,r,f,out]=a[7+i];
      thigh.rotation.set(l,0,sign*.052);
      for(const node of [shin,foot,fore,palm])node.rotation.set(0,0,0);
      shin.rotation.x=k;foot.rotation.x=mix(clamp(-l-k,-.52,.62),-.55,smooth(-l,.71,1.33));
      arm.rotation.set(r,0,sign*out,'XZY');fore.rotation.x=f;
      palm.rotation.x=open?.14:-.31+.07*sin(6*t);
      palm.rotation.z=sign*.12
    })
  }
  const bones=[body,spine,head,...limbs.flatMap(l=>[l.arm,l.fore,l.palm,l.thigh,l.shin,l.foot])];
  return {body,hip,spine,head,limbs,bones,articulate}
}
const crew=people.map((_,i)=>person(i));
const spoons=crew.map(()=>{
  const p=group(world);
  soft(p,alloy,0,0,-.05,.017,.01,.198,.004);
  round(p,0xdbe7ed,0,0,-.163,.031,.009,.046);return p
});
const cartridge=group(world);
soft(cartridge,alloy,0,0,0,.128,.118,.145);tube(cartridge,ink,0,0,-.087,.053,.05).rotation.x=PI/2;
box(cartridge,amber,0,.052,0,.11,.022,.09);
function carrier(){
  // The head end is local +Z, the running surface is y=0.
  const base=group(world),bed=group(base,0,.42,0),wheels=[],arms=[],straps=[];
  soft(base,ink,0,.215,0,.607,.216,1.52,.079);
  soft(base,0xcedbdf,0,.265,0,.649,.164,1.48,.06);
  soft(base,ink,0,.353,0,.455,.153,1.23);
  soft(bed,alloy,0,0,0,.726,.074,2.025);
  soft(bed,0x2d6874,0,.046,0,.68,.038,1.99);
  for(const k of [-1,1]){
    soft(base,ink,0,.245,k*.741,.42,.114,.064);
    for(const j of [-1,1]){
      const wh=group(base,j*.296,.122,k*.559);wheels.push(wh);
      tube(wh,sole,0,0,0,.124,.103).rotation.z=PI/2;
      tube(wh,alloy,j*.055,0,0,.083,.021).rotation.z=PI/2;
      box(wh,ink,j*.067,0,0,.01,.127,.029);
      box(base,led,j*.103,.25,k*.778,.102,.038,.007);
      soft(bed,amber,j*.357,.089,k*.586,.018,.062,.5,.009)
    }
    const strap=group(bed,0,0,k*.335);
    soft(strap,ink,0,.371,0,.84,.025,.088);
    for(const side of [-1,1])box(strap,ink,side*.41,.217,0,.02,.314,.088);
    box(strap,alloy,0,.387,0,.107,.016,.074);straps.push(strap);
    const boom=group(base);
    const post=tube(boom,ink,0,0,0,.032,1);
    const beam=tube(boom,alloy,0,0,0,.029,1);
    const joint=round(boom,amber,0,0,0,.049,.049,.049);
    const drum=soft(boom,ink,0,0,0,.128,.081,.099);
    const line=tube(boom,0xffac44,0,0,0,.012,1);
    const shoe=tube(boom,alloy,0,0,0,.029,.035);
    const ring=tube(boom,led,0,0,0,.03,.008);
    arms.push({boom,post,beam,joint,drum,line,shoe,ring,k})
  }
  const jack=soft(base,alloy,0,0,0,.21,1,.62);
  return {base,bed,wheels,arms,straps,jack}
}
const med=carrier();
const ray=new T.Raycaster();
// The two magnetic shoes close on the suit before the hoist takes the load.
// Use the actual upper surface under each coupling, including the prone roll.
function rigLift(actor,deploy,travel,secure,room=0){
  med.wheels.forEach(w=>w.rotation.x=travel/.123);
  med.straps.forEach(x=>x.visible=secure);
  med.jack.scale.y=Math.max(.08,med.bed.position.y-.36);
  med.jack.position.y=.33+med.jack.scale.y/2;
  med.base.updateWorldMatrix(true,false);
  for(const {boom,post,beam,joint,drum,line,shoe,ring,k} of med.arms){
    boom.visible=deploy>0;
    if(!boom.visible)continue;
    const mount=V((room===2?1:-1)*.451,.27,k*.36);
    const anchor=k>0?actor.spine.localToWorld(V(room===1?.28:0,room===1?.414:room===2?.45:.32,0)):
      room===1?actor.spine.localToWorld(V(-.245,.414,0)):
      room===2?actor.limbs[1].thigh.localToWorld(V(0,-.16,0)):
      actor.limbs[0].thigh.localToWorld(V(0,-.09,0));
    actor.body.updateWorldMatrix(true,true);
    ray.set(V(anchor.x,anchor.y+1.6,anchor.z),V(0,-1,0));
    // Probe the entire contact disk, not just its centre on a curved sleeve.
    let top=-Infinity;
    for(let i=0;i<25;i++){
      const radius=i===0?0:i<9?.017:.033;
      const theta=(i-1)*Math.PI/(i<9?4:8);
      ray.ray.origin.set(anchor.x+radius*cos(theta),anchor.y+1.6,anchor.z+radius*sin(theta));
      const hit=ray.intersectObject(actor.body,true)[0];
      if(hit)top=Math.max(top,hit.point.y)
    }
    const pad=med.base.worldToLocal(V(anchor.x,Number.isFinite(top)?top:anchor.y,anchor.z));
    const high=V(mount.x, mix(.48,Math.max(1.33,pad.y+.46,actor.body.position.y-med.base.position.y+.72),smooth(deploy,0,.34)),mount.z);
    const tip=high.clone().lerp(V(pad.x,high.y,pad.z),smooth(deploy,.33,.68));
    const contact=tip.clone().lerp(V(pad.x,pad.y+(room===2?.027:.025),pad.z),smooth(deploy,.68,1));
    pin(post,mount,high);pin(beam,high,tip);pin(line,tip,contact);
    drum.position.copy(tip);joint.position.copy(high);shoe.position.copy(contact);ring.position.copy(contact).y+=.008;
    ring.material=deploy>.995?led:finish(amber)
  }
}
