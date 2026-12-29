function draw(name,i,n){
  const u=i/(n-1),t=i/24,e=smooth(u);
  ctx.save();
  if(['solve','hazard','update','clear'].includes(name))tracking(name,u);
  else if(['orbits','wind'].includes(name))chart(name,smooth(u,0,.91));
  else shoot(name,u,t,e);
  ctx.restore();
  return screen.toDataURL('image/jpeg',.965).split(',')[1]
}
function shoot(name,u,t,e){
  for(const node of [A,B,ship,earth,emitter,rock]){
    node.visible=false;node.position.set(0,0,0);node.rotation.set(0,0,0);node.scale.setScalar(1)
  }
  kicker.intensity=0;stars.rotation.set(.36,1.1,.07);
  sun.intensity=4.36;sky.intensity=.43;bounce.intensity=1.34;
  shadow([0,0,0],4);
  const post=[];
  const place=(ob,x,y,z)=>{ob.visible=true;ob.position.set(x,y,z)};
  const fly=(x=0,y=0,z=0)=>{place(ship,x,y,z);shadow([x+38,y,z],67);post.push(exhaust)};
  const pair=(x,r,deploying=1)=>{
    for(const [j,obj] of [A,B].entries()){
      const s=j?-1:1;
      place(obj,x,s*r*.35,s*r);
      deploy(obj,deploying,s*.136,0)
    }
  };
  ship.userData.station.visible=!['shutter','turret','quiet'].includes(name);
  const laser=emitter.userData;
  switch(name){
    case 'escort':
      view([-74,29,100],[35,0,0],23,-.087);
      fly(10-16*u);pair(8-16*u,8.48,0);planet(1196,397,59,.25-.07*u);
      post.push(()=>caption('MISSION DAY 01     /     OUTBOUND','Beyond the Moon',u));
      break;
    case 'unlock':
      view([-4.4,3.8,11.3],[-1.02,2.95,8.53],24,.12);
      fly();shadow([0,3,8.5],4);
      place(A,-1.34-.79*smooth(u,.51,1)**2,2.95,8.5);deploy(A,0,0,0);
      place(emitter,-1.31,2.95,8.5);emitter.scale.setScalar(.43);
      laser.frame.rotation.z=-1.52;
      laser.scope.rotation.y=0;
      laser.iris.children.forEach(b=>b.children[0].position.y=.78*smooth(u,.06,.47));
      post.push(()=>camera('BOW  /  03',t,'SCOUT 01    /    '+(u<.51?'STANDBY':'RELEASED')));
      break;
    case 'launch':
      view([-32,6,29],[-4,0,0],28,-.11);
      fly();pair(-2.13-12*u*u,8.48+4*e,0);shadow([0,0,0],24);
      break;
    case 'extend':
      view([-3.8,1.24,5.66],[0,0,0],44,.092);
      place(A,0,0,0);deploy(A,smooth(u,.08,.82),.19*smooth(u,.6,1),.065);
      A.rotation.y=-.12+.28*u;
      planet(1194,221,92,.31);
      break;
    case 'wing':
      view([-52,11,14],[-13,0,0],32,.093);
      fly(5*u);pair(-17-6*u,10.8+3*u);shadow([0,0,0],32);break;
    case 'sweep':
    case 'slew':{
      const second=name==='slew',who=second?B:A;
      view(second?[-3.76,-.55,1.47]:[-3.48,.67,1.86],[-1.31,.04,.06],32,second?-.16:.157);
      place(who,0,0,0);deploy(who,1,second?-.62+.94*smooth(u,.12,.65):.16+.56*sin(t*.99),second?.14*e:.23*cos(t*1.1));
      const [x,y]=project(who.userData.eye,V(-1,.11,.21));
      post.push(()=>glitter(x,y,81,exp(-(((u-(second?.467:.263))/.054)**2))));
      break
    }
    case 'speck':
    case 'second':{
      const b=name==='second';
      view([0,0,12],[0,0,0],20);
      stars.rotation.y=1.19+(b?.002:0)-.014*u;
      place(rock,lerp(b?1.6:-1.64,.04,e),lerp(b?-.77:.6,.03,e),0);
      rock.scale.setScalar((b?.17:.048)*(1+.22*u));
      rock.rotation.set(.12,t*.31,-.27);jet(-1);
      const [x,y]=project(rock);
      post.push(()=>{
        camera(b?'SCOUT 02   /   STARBOARD':'SCOUT 01   /   PORT',t,'OPTICAL   /   '+(u<.39?'SEARCH':'TRACK'));
        const r=138-95*smooth(u,.22,.71);
        reticle(lerp(720,x,smooth(u,0,.45)),lerp(300,y,smooth(u,0,.45)),r,u<.39?grey:golden);
        if(u>.39)text('M–17',x+r+16,y-r+8,18,golden);
        path([[625,300],[674,300]],grey);path([[766,300],[815,300]],grey)
      });break
    }
    case 'stone':
      view([.12,.25,4.2],[0,0,0],33,-.138);
      place(rock,-.75+1.25*u,.09-.19*u,0);rock.rotation.set(-.37+.53*u,-.86+1.01*u,.4*u);
      jet(-1);sky.intensity=.21;bounce.intensity=.51;break;
    case 'turret':
    case 'shutter':{
      const close=name==='shutter';
      view(close?[-4.34,6.42,5.95]:[-7.3,9.2,12.41],[-1.64,6,5.7],close?52:32,-.1);
      fly();shadow([-1,6,5.7],5);
      place(emitter,-1.25,6,5.7);
      laser.frame.rotation.z=close?.08:-.39+.47*e;
      laser.scope.rotation.y=close?.086:.79-.704*smooth(u,.04,.76);
      laser.iris.children.forEach(b=>b.children[0].position.y=close?.768*smooth(u,.06,.68):0);
      if(close){
        const [x,y]=project(laser.scope,V(-1.04,0,0));
        post.push(()=>glitter(x,y,61+217*exp(-(((u-.923)/.033)**2)),.45*smooth(u,.69,1)+.52*exp(-(((u-.923)/.033)**2)),true))
      }else post.push(()=>caption('FORWARD OPTICS     /     M–17','Laser deflection',u));
      break
    }
    case 'pulse':
    case 'plume':
    case 'crust':
    case 'recoil':{
      const shot=['pulse','plume','crust','recoil'].indexOf(name);
      const epoch=[t-1.10,t-.79,t-.55,t+2.45][shot];
      const at=[[-.42,-.33,4.6],[-2.25,-1.16,2.65],[-.79,-.56,1.79],[-1.42,-.32,6.69]][shot];
      const aim=[[0,-.29,0],[-.32,-.61,.39],[-.29,-.64,.51],[-.15,-.32,0]][shot];
      view(at,aim,[32,38,38,29][shot],[-.13,.14,-.17,.085][shot]);
      const lift=shot===3?.65*u:0;
      place(rock,shot===3?.49-.73*u:0,lift,0);
      rock.rotation.y=.013*([0,3,7,7][shot]+epoch);
      sky.intensity=.29;bounce.intensity=.71;
      post.push(jet(epoch));
      if(shot===3)post.push(()=>caption('SURFACE ABLATION     /     M–17','Recoil from escaping vapor',u));
      if(shot<3)post.push(()=>{camera('M–17   /   OPTICAL REPLAY',t,'SLOW MOTION   /   PULSE 0'+(shot+1))});
      break
    }
    case 'near':
      view([0,0,0],[0,0,-1],35);
      place(rock,-1.19+u*1.83,-.44+u*1.36,-28+23*u);
      rock.scale.setScalar(.36);rock.rotation.set(.17+t*.32,.23*t,.032*t);jet(-1);
      post.push(()=>{camera('ORION   /   BOW 02',t,'PASSAGE REPLAY');reticle(720,300,88,grey)});
      break;
    case 'miss':
      view([-27,8.2,39],[0,4.2,0],35,-.11);
      fly();shadow([0,0,0],25);
      place(rock,-38+83*u,12.08+.67*u,5.45);
      rock.scale.setScalar(.67);rock.rotation.set(t*1.56,t*.86,.31);jet(-1);
      const [rx,ry]=project(rock);
      post.push(()=>{if(rx>64&&rx<1376)reticle(rx,ry,30,golden)});
      post.push(()=>camera('SCOUT 02   /   TRACK M–17',t,'PASSAGE REPLAY   /   SLOW MOTION'));
      break;
    case 'quiet':
      view([-6.1,7.23,9.4],[-1.55,6,5.75],31,.05);
      fly();shadow([-1,6,5.7],6);place(emitter,-1.25,6,5.7);
      laser.frame.rotation.z=.08-.34*e;laser.scope.rotation.y=.086+.6*e;
      laser.iris.children.forEach(b=>b.children[0].position.y=.768*(1-smooth(u,0,.65)));
      post.push(()=>camera('BOW   /   01',t,'M–17    /    CLEAR'));break;
    case 'turn':
      view([-15,2.1,19],[-7,1.6,10],30,.067);
      fly(-27*u*u);place(A,-8+3*u,2.13,11.84);A.rotation.y=-.13-1.51*e;deploy(A,1,.23+.43*e,.19);
      shadow([-7,2,11],11);break;
    case 'astern':
      view([149,12,-30],[69,0,0],31,.1);
      fly(-17-18*u-86*u*u);
      place(A,88+30*u,-2.36,-29+3*u);
      place(B,86+32*u,6,-5-4*u);
      deploy(A,1,.1,.2);deploy(B,1,-.28,.2);
      A.rotation.y=-1.67;B.rotation.y=1.67;
      post.push(()=>camera('EXTERNAL   /   AFT',t,'SCOUTS   /   RELEASED'));break;
    case 'earth':
      view([0,0,0],[0,0,-1],32);
      planet(720,300,192*exp(-u*3.47),.46+.76*u);
      post.push(()=>camera('ORION   /   AFT 01',t,'EARTH   /   TIME LAPSE'));break;
    case 'alone':
      view([-57,23,112],[48,0,0],26,-.085);
      fly(-23*u);sun.position.copy(sun.target.position).add(V(68,17,53));sun.intensity=1.89;sky.intensity=.23;
      post.push(()=>{glitter(1210,390,64,.91);caption('MISSION DAY 72     /     BEYOND THE HELIOPAUSE','Interstellar space',u)});break;
    default:throw Error(name)
  }
  compose();
  post.forEach(fn=>fn())
}
window.film={setup,draw};
