// Named beats in source frames at 24 fps. Cutaways of the same action use
// exactly the same controls. Gaze is in radians, jaw opening in mm.
const castShot={
  optics:0,stumble:0,wake:0,iris:0,
  mess:1,dizzy:1,ilya:1,spoon:1,brace:2,
  ladder:3,glasses:3,react:3,lower:3,pause:3,rungs:3,reach:3,call:3,floor:3
};
function acting(name,i,s,j){
  const t=s.kind==='before'?-1:s.kind==='fall'?s.elapsed-d.delay[j]/24:3;
  const p={close:smooth(t,-.06,.14),raise:0,frown:0,tilt:0,asym:0,flare:0,press:0,
    smile:0,jaw:.31+smooth(t,0,.32)*1.6,squint:0,lookX:0,lookY:0};
  if(j!==castShot[name])return p;
  const head=crew[j].head,spine=crew[j].spine;
  const S=(a,b)=>smooth(i,a,b);
  const beat=(a,b,c,d)=>S(a,b)*(1-S(c,d));
  const blink=f=>beat(f,f+2.2,f+3,f+6.6);
  const breath=.5-.5*cos(.081*i+j);
  p.asym=.019*sin(i*.13+j);
  p.flare=.26*breath;
  p.tilt=.23*sin(i*.081);
  p.jaw=.45+.77*breath;
  if(name==='optics'){
    p.lookY=-.225+.13*S(26,29)-.10*S(49,52);
    p.lookX=.11-.21*S(10,13)+.18*S(44,46);
    p.close=blink(41);
    p.squint=.19+.26*beat(3,14,24,32);
    p.smile=.53*beat(29,43,57,79);
    p.press=.48*(1-S(28,52));
    head.rotation.x+=.081*S(26,41)-.04*S(47,64);
    head.rotation.y-=.088*beat(14,32,49,66)
  }else if(name==='glasses'||name==='ladder'){
    p.lookY=.22-.15*S(52,55);p.lookX=.12-.18*S(44,47);
    p.close=blink(31);p.raise=.31*S(54,63)
  }else if(name==='react'){
    p.lookX=.07+.235*S(2,5)-.28*S(14,19)-.145*S(33,36);
    p.lookY=.09-.19*S(6,10)-.26*S(30,34);
    p.raise=beat(3,11,18,34);
    p.frown=.92*S(19,34);
    p.close=blink(26)-.094*beat(5,11,15,23);
    p.jaw=.4+4.4*beat(6,18,26,43);
    p.tilt=.64*beat(17,26,29,44);
    p.press=.68*S(33,45);
    p.flare=beat(7,18,24,39);
    head.rotation.y+=.31*S(8,21)-.39*S(30,47);
    head.rotation.x+=.037*beat(3,9,13,18)-.44*S(30,53);
    head.rotation.z-=.09*beat(6,24,28,47);
    spine.rotation.x-=.081*S(34,57)
  }else if(name==='dizzy'||name==='stumble'||name==='brace'){
    const k=j===0?0:j===1?6:-4;
    const hurt=beat(4+k,16+k,28+k,45+k);
    const struggle=beat(20+k,28+k,34+k,44+k);
    p.frown=.28+.64*hurt;p.raise=.38*S(33+k,47+k);
    p.squint=.79*hurt;p.flare=.91*struggle;
    p.close=.93*beat(12+k,18+k,25+k,37+k)+.47*S(42+k,53+k);
    p.asym=.095*hurt;p.tilt=1.09*hurt;
    p.press=.91*beat(1,11,16,24);p.jaw=.51+4.5*struggle+2.5*S(36,48);
    p.lookX=-.18+.32*S(5,9)-.26*S(31,35);
    p.lookY=.065-.27*hurt+.095*S(37,44);
    if(j===0){
      p.lookX=.11-.31*S(4,8)+.39*S(28,32);
      p.jaw=.54+2.35*struggle+1.23*S(38,48);
      p.press+=.33*S(41,49)
    }else if(j===2){
      p.lookY=-.16-.17*S(18,34);
      p.close=.86*beat(8,12,16,24)+.67*S(31,45);
      p.jaw=2.2+2.1*beat(0,7,9,15)+3.6*S(21,29)-2.4*S(33,43)
    }
    head.rotation.z+=.038*sin(.25*i)*hurt;
    head.rotation.x+=.05*struggle-.088*S(37,49)
  }else if(name==='pause'||name==='lower'||name==='rungs'){
    const wait=name==='pause';
    p.frown=.76;p.squint=.38;p.tilt=.72;
    p.close=wait?beat(17,24,35,46):blink(28);
    p.lookX=.19-.29*S(40,44);p.lookY=-.20;
    p.jaw=2.2+2.8*breath;p.flare=breath
  }else if(['reach','call','floor'].includes(name)){
    p.close=.62*beat(11,24,29,39)+S(46,55);
    p.lookY=.22-.44*S(40,54);p.lookX=.18;
    p.frown=.87*(1-S(38,62));p.jaw=1.6+3.1*beat(20,37,48,66);
    p.squint=.42*p.frown
  }else if(name==='wake'||name==='iris'){
    // A false start, a longer breath, then accommodation and a small turn.
    const stir=beat(21,36,37,49),awake=S(55,84);
    const inhale=beat(42,72,78,111);
    p.close=1-.37*stir-.95*awake+.73*blink(97)+.09*S(109,120);
    p.asym=.034*stir+.051*beat(55,67,71,82);
    p.raise=.47*stir+.83*beat(48,75,85,110);
    p.frown=.52*beat(22,39,48,69)+.36*S(101,121);
    p.tilt=.66*awake;p.squint=.16*S(91,117);
    p.lookX=-.084+.25*S(74,79)-.085*S(85,89)-.245*S(100,105);
    p.lookY=-.15+.145*S(63,73)+.08*S(79,83)-.16*S(102,110);
    p.flare=inhale;p.jaw=1.16+1.24*stir+3.31*inhale-.73*S(103,121);
    p.press=.53*S(101,121);
    p.smile=.36*S(116,142);
    p.jaw+=1.38*beat(122,138,140,155);
    p.lookY+=.095*S(126,131);
    head.rotation.z+=.046*stir-.054*S(80,115);
    head.rotation.y+=.019*stir+.082*S(82,99)-.165*S(105,125);
    head.rotation.x+=.035*inhale-.046*S(88,121);
    spine.rotation.x+=.011*inhale
  }
  return p
}
function gesture(actor,name,i,j){
  for(const {sign,digits} of actor.hands){
    for(const {node,axis,digit,section} of digits){
      let curl=.19;
      if(j===3){
        if(['call','floor','reach'].includes(name)){
          const press=sign<0?smooth(i,11,38)*(1-smooth(i,46,62)):1;
          curl=.21*(1-press)+.32*smooth(i,48+digit,66+digit);
          if(sign<0&&digit>2)curl+=.03*(digit-2)*press;
        }else if(['lower','rungs','pause'].includes(name)){
          const step=name==='pause'?0:i/24*(name==='lower'?1.27:.94);
          const phase=((step+(sign>0?1:0))/2)%1;
          curl=.83-.71*smooth(phase,.12,.33)*(1-smooth(phase,.57,.78))
        }else if(['ladder','glasses','react'].includes(name)){
          curl=.54+.29*smooth(i,24,44)
        }
      }else if(j===1&&sign<0&&name==='dizzy'){
        curl=.34-.29*smooth(i,3,14)+.13*smooth(i,18+digit,34+digit)
      }else if(j===0&&name==='optics')curl=.72;
      node.quaternion.setFromAxisAngle(axis,curl*[0,.79,1.21,.86][section]*(digit===1?.49:.83+digit*.053))
    }
  }
}
let actingSample=null;
function expression(s,name,i){
  actingSample=null;
  for(const [j,face] of faces.entries()){
    skinMeshes[j].visible=Math.abs(crew[j].body.position.y-lens.position.y)<4.4;
    if(skinMeshes[j].visible){
      gesture(crew[j],name,i,j);
      const controls=acting(name,i,s,j);
      face.act(controls);
      if(j===castShot[name])actingSample={...controls,head:crew[j].head.quaternion.toArray()}
    }
  }
}
