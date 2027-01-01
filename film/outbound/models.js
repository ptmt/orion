import * as T from 'three';
import {mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const {sin,cos,PI,exp,sqrt,pow}=Math, tau=2*PI,V=(...a)=>new T.Vector3(...a);
const clamp=x=>Math.min(1,Math.max(0,x)), lerp=(a,b,u)=>a+(b-a)*u;
function smooth(x,a=0,b=1){let u=clamp((x-a)/(b-a));return u*u*(3-2*u)}
let seed=92443;
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const world=new T.Scene(),lens=new T.PerspectiveCamera(26,2.4,.015,5000);
function add(p,o,x=0,y=0,z=0){p.add(o);o.position.set(x,y,z);return o}
const group=(p,...v)=>add(p,new T.Group(),...v);
const surface=(color,metalness=.48,roughness=.36)=>new T.MeshStandardMaterial({color,roughness,metalness,side:T.DoubleSide});
const lit=color=>new T.MeshBasicMaterial({color});
const nickel=surface(0xa6a7a5),ceramic=surface(0xdcd9c9,.26),carbon=surface(0x282f38,.35,.46),black=surface(0x090d12,.24),gold=surface(0xc67635,.62),orange=surface(0xef6723,.3),blue=surface(0x355673,.5),white=lit(0xffe6bc),cyan=lit(0x7affff);
function mesh(p,g,m,...v){const obj=add(p,new T.Mesh(g,m),...v);obj.castShadow=obj.receiveShadow=!m.isMeshBasicMaterial;return obj}
function box(p,m,x,y,z,w,h,d,r=0){return mesh(p,r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(p,m,x,y,z,r,h,axis='x',t=r,sides=48){
  const ob=mesh(p,new T.CylinderGeometry(t,r,h,sides),m,x,y,z);
  if(axis==='x')ob.rotation.z=-PI/2;
  if(axis==='z')ob.rotation.x=PI/2;
  return ob
}
function line(p,m,a,b,r){
  const q=V(...a),d=V(...b).sub(q);
  const ob=cyl(p,m,...q.addScaledVector(d,.5).toArray(),r,d.length(),'y',r,10);
  ob.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return ob
}
function cable(p,m,points,r){
  const path=new T.CatmullRomCurve3(points.map(q=>V(...q)));
  return mesh(p,new T.TubeGeometry(path,24,r,7,false),m)
}
function label(p,txt,x,y,z,w,h,side=1){
  const c=document.createElement('canvas');c.width=512;c.height=144;
  const g=c.getContext('2d');g.fillStyle='#19212a';g.fillRect(0,0,512,144);
  g.fillStyle='#f28a36';g.fillRect(6,7,18,130);
  g.fillStyle='#efeada';g.font='bold 92px monospace';g.fillText(txt,45,103,437);
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;
  const a=mesh(p,new T.PlaneGeometry(w,h),new T.MeshStandardMaterial({map:tex}),x,y,z);
  a.rotation.y=side<0?PI:0
}
async function hull(){
  const raw=await (await fetch('/hull.bin')).arrayBuffer(),data=new DataView(raw),o=group(world);
  const palette={'Screen':carbon,'Cell A':ceramic,'Cell B':nickel,'Source bays':black,'Structure':nickel,'Titanium':nickel,'Coolant blue':blue,'Copper':gold,'Heat rejection':carbon,'Ceramic':ceramic,'Thermal faces A':surface(0x462519),'Thermal faces B':surface(0x542a20)};
  if(CLEAN_BOW)Object.assign(palette, {
    'Graphite': carbon, 'Gasket': black, 'Ivory ceramic': ceramic, 'Thermal gold': gold,
    'Signal orange': orange, 'Polished alloy': nickel, 'Optical coating': blue, 'Indicator': white
  });
  let offset=0;
  while(offset<raw.byteLength){
    const count=data.getUint32(offset,true),size=data.getUint16(offset+4,true);offset+=6;
    const name=new TextDecoder().decode(new Uint8Array(raw,offset,size));offset+=size;
    const m=palette[name] ?? (CLEAN_BOW && palette[name.replace(/\.\d{3}$/, '')]);
    if(m){
      const xyz=new Float32Array(count*3);
      for(let j=0;j<count;j++){
        xyz[3*j]=57+data.getInt16(offset+6*j,true)/520;
        xyz[3*j+1]=data.getInt16(offset+6*j+4,true)/1000;
        xyz[3*j+2]=-data.getInt16(offset+6*j+2,true)/1000
      }
      const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(xyz,3));g.computeVertexNormals();
      mesh(o,g,m)
    }
    offset+=6*count
  }
  // Heat blankets, concentric panel seams and service strips on the shield.
  for(let j=0;j<12;j++){
    const ring=mesh(o,new T.TorusGeometry(1+j*.787,.026,5,120),j===10?gold:black,-.024,0,0);ring.rotation.y=PI/2
  }
  for(let j=0;j<48;j++){
    const arm=group(o);arm.rotation.x=j*PI/24;
    box(arm,black,-.032,5.08,0,.033,9.23,.049);
    if(j%3===0)box(arm,nickel,-.041,9.35,0,.05,.39,.148)
  }
  for(let j=0;j<8;j++){
    const axis=group(o);axis.rotation.x=j*PI/4;
    for(const x of [19,40.5,61,81]){
      box(axis,carbon,x,6.2,0,.4,.32,2.1);
      box(axis,white,x,6.38,0,.21,.03,.45)
    }
  }
  for(let i=0;i<20;i++){
    const a=group(o);a.rotation.x=i*tau/20;
    for(const x of [44,59.7,62.2,79.8]){
      box(a,carbon,x,7.88,0,.19,.09,1.32);
      box(a,nickel,x,7.93,0,.11,.016,.92)
    }
    for(const x of [107,110,113]){
      box(a,nickel,x,3.54,0,.67,.21,.97,.033)
    }
  }
  for(const x of [106,108,110,112,113.8]){
    const tor=mesh(o,new T.TorusGeometry(3.6,.145,7,60),gold,x,0,0);
    tor.rotation.y=PI/2
  }
  const stationBase=station();stationBase.position.set(-1.25,6,5.7);o.add(stationBase);o.userData.station=stationBase;
  o.userData.docks=[cradle(o,1),cradle(o,-1)];
  return o
}
// Ship coordinates, metres. Each scout approaches radially after clearing the rim.
const berthX=3.55,berthY=1.85,berthZ=8.36;
function cradle(hull,side){
  const base=group(hull,berthX,side*berthY,side*berthZ);
  base.scale.z=side;
  const jaws=[],lamps=[];
  box(base,carbon,0,0,-.87,2.38,1.66,.22,.07);
  box(base,nickel,0,0,-.743,2.22,1.54,.06,.025);
  box(base,black,0,0,-.702,2.07,1.39,.04);
  for(const s of [-1,1]){
    // Two trussed rails tied to the back of the shield.
    box(base,carbon,.25-berthX,.62*s,-1,.16,.47,1.21,.04);
    box(base,nickel,-1.69,.62*s,-.94,3.31,.14,.15,.025);
    line(base,gold,[.31-berthX,.62*s,-1.49],[-.28,.62*s,-1],.07);
    box(base,nickel,.49,.82*s,-.84,.52,.86,.24,.05);
    box(base,black,.49,.91*s,-.71,.32,.67,.05);
    for(const x of [-.8,.85]){
      box(base,gold,x,.62*s,-.655,.36,.078,.05);
      cyl(base,nickel,x,.46*s,-.65,.068,.07,'z',.068,6)
    }
    const jaw=group(base,.49,0,0);
    jaws.push(jaw);
    box(jaw,carbon,0,s*.14,-.27,.39,.23,.91,.05);
    box(jaw,orange,0,s*.14,.16,.41,.24,.23,.036);
    box(jaw,nickel,0,s*.04,0,.26,.08,.23,.014);
    lamps.push(box(jaw,white,0,s*.14,.28,.25,.048,.012));
    cyl(jaw,carbon,0,s*.27,-.18,.118,.074,'y');
    cyl(jaw,gold,0,s*.315,-.18,.07,.028,'y',.07,6)
  }
  return lock=>{
    jaws.forEach((jaw,i)=>jaw.position.y=(i?1:-1)*lerp(.96,.61,lock));
    for(const lamp of lamps)lamp.material=lock===1?cyan:white
  }
}
function optics(p,r){
  const eye=group(p);eye.scale.setScalar(r);
  cyl(eye,carbon,0,0,0,1,1.58);
  cyl(eye,nickel,.63,0,0,1.036,.19);
  cyl(eye,gold,-.53,0,0,1.02,.083);
  for(let j=0;j<5;j++)cyl(eye,carbon,-.44+j*.174,0,0,1.042,.059);
  cyl(eye,nickel,-.8,0,0,.994,.065);
  cyl(eye,black,-.842,0,0,.908,.05);
  for(let j=0;j<6;j++)cyl(eye,j===3?gold:carbon,-.873-.009*j,0,0,.848-.04*j,.011);
  const glass=mesh(eye,new T.SphereGeometry(1,64,32),surface(0x123859,.56,.14),-.91,0,0);
  glass.scale.set(.084,.652,.652);
  for(let j=0;j<18;j++){
    const q=group(eye);q.rotation.x=j*tau/18;
    cyl(q,nickel,-.87,.947,0,.031,.087,'x',.031,6)
  }
  const flare=group(eye,-1,.21,.17);
  for(let i=0;i<3;i++)box(flare,i===0?white:blue,0,i*.056,0,.003,.026,.186).rotation.x=.32;
  eye.userData.flare=flare;
  return eye
}
function scout(id){
  const body=group(world);
  box(body,carbon,0,0,0,1.67,.88,1.02,.106);
  const band=id===1?orange:blue;
  for(const s of [-1,1]){
    cyl(body,nickel,.49,.54*s,0,.103,.14,'y');
    box(body,ceramic,.05,.458*s,0,1.46,.06,.93,.018);
    box(body,band,-.455,.493*s,0,.19,.012,.91);
    box(body,ceramic,0,0,.508*s,1.45,.746,.052,.025);
    box(body,band,-.45,0,.54*s,.19,.728,.02);
    label(body,'SCOUT  0'+id,.115,.118,.54*s,.726,.195,s);
    for(let j=0;j<12;j++)box(body,carbon,-.176+.054*j,-.146,.538*s,.028,.147,.019);
    for(const v of [-1,1]){
      cyl(body,nickel,0,.391*v,s*.481,.049,1.72);
      for(const x of [-.61,.62])cyl(body,carbon,x,.391*v,s*.481,.061,.092);
      box(body,carbon,.759,.401*v,.48*s,.24,.187,.191,.02);
      cyl(body,black,.76,.53*v,.48*s,.06,.105,'y');
      cyl(body,nickel,.76,.402*v,.585*s,.057,.091,'z');
      cyl(body,s>0?cyan:white,-.771,.346*v,.511*s,.022,.035,'z')
    }
    cable(body,gold,[[-.36,-.26,.548*s],[.25,-.32,.587*s],[.69,-.27,.573*s],[.89,-.21,.38*s]],.014);
    cyl(body,carbon,.919,.208*s,0,.194,.241,'x',.168);
    cyl(body,nickel,1.114,.208*s,0,.116,.175,'x',.156);
    cyl(body,black,1.206,.208*s,0,.137,.018);
    for(let j=0;j<6;j++)box(body,nickel,.893,0,.202*s+j*.038*s,.175,.44,.012)
  }
  cyl(body,carbon,-.916,0,0,.386,.216);
  cyl(body,gold,-1.03,0,0,.315,.049);
  const neck=group(body,-1.045,0,0);
  cyl(neck,nickel,-.22,0,0,.175,.48);
  for(let i=0;i<6;i++)cyl(neck,black,-.089-.053*i,0,0,.206,.025);
  const eye=optics(neck,.387);eye.position.x=-.585;
  const panels=[];
  for(const s of [-1,1]){
    const a=group(body,.22,.46*s,0);panels.push(a);
    cyl(a,nickel,0,0,0,.091,.68,'z');
    for(const k of [-1,1])line(a,carbon,[0,0,k*.23],[0,.344*s,k*.31],.026);
    box(a,carbon,0,1.025*s,0,.055,1.63,.885);
    for(const v of [-1,1])for(let i=0;i<9;i++)for(let j=0;j<4;j++){
      box(a,(i+j)%3===0?surfacePanel:darkPanel,.033*v,(.307+.179*i)*s,-.321+.214*j,.009,.166,.201)
    }
    for(const k of [-1,1])box(a,nickel,0,1.02*s,k*.45,.072,1.67,.019);
    box(a,gold,0,1.84*s,0,.065,.037,.91)
  }
  body.userData={neck,eye,panels};
  return body
}
const darkPanel=surface(0x132331,.46,.31),surfacePanel=surface(0x1c3455,.52,.33);
function deploy(drone,open,yaw,tilt){
  const {eye,panels,neck}=drone.userData;
  neck.position.x=-.72-.374*open;
  eye.rotation.set(0,yaw,tilt,'ZYX');
  eye.userData.flare.position.z=.19+.26*sin(yaw*4);
  panels.forEach((p,i)=>p.rotation.z=(i?1:-1)*1.47*(1-open))
}
function station(){
  const turret=group(world);
  cyl(turret,carbon,1.12,0,0,1.38,.26);
  cyl(turret,nickel,.963,0,0,1.214,.111);
  const frame=group(turret);
  for(const s of [-1,1]){
    box(frame,ceramic,.49,.93*s,0,1.25,.25,.89,.06);
    cyl(frame,gold,0,1.05*s,0,.307,.19,'y');
    cyl(frame,carbon,0,1.17*s,0,.231,.11,'y');
    line(frame,nickel,[.91,.73*s,-.65],[.02,.891*s,-.31],.066);
    for(let j=0;j<5;j++)box(frame,black,.24+.12*j,1.06*s,0,.05,.025,.66)
  }
  const scope=optics(frame,.83),iris=group(scope,-1.013,0,0);
  for(let j=0;j<12;j++){
    const b=group(iris);b.rotation.x=j*PI/6;
    const blade=mesh(b,new T.CylinderGeometry(.715,.715,.012,12,1,false,-PI/12,PI/6),j%2?blue:carbon);
    blade.rotation.z=PI/2
  }
  const cover=mesh(scope,new T.RingGeometry(.69,1.62,80),carbon,-1.05,0,0);
  cover.rotation.y=PI/2;

  for(const [r,m] of [[.708,nickel],[.849,gold],[1.2,black],[1.56,nickel]]){
    const trim=mesh(scope,new T.TorusGeometry(r,.024,7,96),m,-1.085,0,0);
    trim.rotation.y=PI/2
  }
  for(let j=0;j<36;j++){
    const a=group(scope);a.rotation.x=j*PI/18;
    cyl(a,nickel,-1.089,1.4,0,.037,.061,'x',.037,6);
    box(a,black,-1.06,1.06,0,.045,.211,.074);
    box(a,carbon,-.93,1.53,0,.26,.18,.26)
  }
  turret.userData={frame,scope,iris};return turret
}
