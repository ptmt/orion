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
  const scouts=[A,B],docks=ship.userData.docks;
  const pair=(x,r,open=1,y=r*.35)=>{
    scouts.forEach((obj,j)=>{
      const s=j?-1:1;
      place(obj,x,s*y,s*r);
      deploy(obj,open,s*.136*open,0)
    })
  };
  const rimLight=()=>{
    bounce.intensity=3.5;sky.intensity=1.09;
    kicker.position.copy(B.position).add(V(0,3,-2));kicker.intensity=29
  };
  // Explicit state also for a single frame rendered out of sequence.
  const stowed=['escort','alone'].includes(name);
  for(const setLock of docks)setLock(stowed?1:0);
  ship.userData.station.visible=!CLEAN_BOW && !['shutter','turret','quiet'].includes(name);
  const laser=emitter.userData;
  switch(name){
    case 'escort':
      view([-74,29,100],[35,0,0],23,-.087);
      fly(10-16*u);pair(ship.position.x+berthX,berthZ,0,berthY);planet(1196,397,59,.25-.07*u);
      post.push(()=>caption('MISSION DAY 01     /     OUTBOUND','Beyond the Moon',u));
      break;
    case 'unlock':
      view([1.61,4.41,12.85],[3.34,1.85,8.99],34,.08);
      fly();shadow([3.5,2,8.5],4);
      for(const setLock of docks)setLock(1-smooth(u,.06,.47));
      pair(berthX,berthZ+1.4*smooth(u,.51,1),0,berthY);
      post.push(()=>camera('BOW  /  03',t,'SCOUT 01    /    '+(u<.51?'STANDBY':'RELEASED')));
      break;
    case 'launch':
      view([-5-24*e,35-21*e,1+27*e],[-4*e,0,0],32,-.11);
      fly();pair(berthX-17.68*smooth(u,.25,1),lerp(berthZ+1.4,12.48,smooth(u,0,.49)),0,lerp(berthY,4.37,e));
      shadow([0,0,0],24);rimLight();break;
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
    case 'recall':
      view([4,34,0],[-3.4+3.1*e,0,0],31);
      fly();shadow([1,0,0],18);
      pair(lerp(-8,berthX,smooth(u,0,.83)),lerp(11.84,berthZ+1.4,smooth(u,.75,1)),
           1-smooth(u,.12,.84),lerp(4.14,berthY,smooth(u,0,.72)));
      rimLight();
      post.push(()=>camera('ORION   /   BOW',t,'SCOUTS   /   RETURN TO SHIP'));break;
    case 'dock':{
      place(ship,0,0,0);
      // Synchronized port and starboard cameras. Set both poses before either exposure.
      const locks=scouts.map((obj,j)=>{
        const side=j?-1:1,clock=t-.66*j;
        const gap=1.4*(1-smooth(clock,0,2.52)),lock=smooth(clock,2.55,3.32);
        place(obj,berthX,side*berthY,side*(berthZ+gap));deploy(obj,0,0,0);
        docks[j](lock);
        return lock
      });
      for(const [j,lock] of locks.entries()){
        const side=j?-1:1,mid=360+720*j;
        view([2.92,side*berthY+2.35,side*14.25],[3.3,side*berthY,side*8.93],33);
        bounce.intensity=3.7;sky.intensity=.93;
        kicker.position.set(3.1,side*berthY+1.9,side*11.74);kicker.intensity=j?18:6;
        shadow([berthX,side*berthY,side*berthZ],4);
        ctx.save();ctx.beginPath();ctx.rect(mid-360,0,720,600);ctx.clip();
        ctx.translate(mid-720,0);compose();ctx.restore();
        const status=lock===1?'LOCKED':lock>0?'CAPTURING':'APPROACH';
        ctx.fillStyle='#06101cdc';ctx.fillRect(mid-302,483,604,61);
        text(j?'SCOUT 02   /   STARBOARD':'SCOUT 01   /   PORT',mid-278,514,18);
        text(status,mid+278,514,19,lock===1?ice:golden,'right')
      }
      path([[720,0],[720,600]],'#07111b',6);
      camera('BOW   /   DOCKING',t,locks.every(v=>v===1)?'BOTH SECURE':'CAPTURE SEQUENCE');
      return
    }
    case 'earth':
      view([0,0,0],[0,0,-1],32);
      planet(720,300,192*exp(-u*3.47),.46+.76*u);
      post.push(()=>camera('ORION   /   AFT 01',t,'EARTH   /   TIME LAPSE'));break;
    case 'alone':
      view([-57,23,112],[48,0,0],26,-.085);
      fly(-23*u);pair(ship.position.x+berthX,berthZ,0,berthY);sun.position.copy(sun.target.position).add(V(68,17,53));sun.intensity=1.89;sky.intensity=.23;
      post.push(()=>{glitter(1210,390,64,.91);caption('MISSION DAY 72     /     BEYOND THE HELIOPAUSE','Interstellar space',u)});break;
    default:throw Error(name)
  }
  compose();
  post.forEach(fn=>fn())
}
window.film={setup,draw};
