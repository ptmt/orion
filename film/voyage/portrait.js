// Face coordinates are in millimetres, X right, Y up, looking along -Z.
// The rest attribute keeps colour, pores and stubble attached as the skin moves.
const portrait=JSON.parse($('portrait').textContent);
function skinShader(mesh,id,effort){
  const mat=mesh.material;
  mat.roughness=.54;
  mat.customProgramCacheKey=()=>'complexion'+id;
  mat.onBeforeCompile=shader=>{
    shader.uniforms.effort=effort;
    shader.vertexShader='attribute vec3 neutral; varying vec3 bindP;\n'+
      shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbindP=neutral*1000.;');
    shader.fragmentShader='const float subject='+id+'.;\n'+skinFunctions+shader.fragmentShader
      .replace('#include <color_fragment>','#include <color_fragment>\n'+complexion)
      .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor-=.09*oil+.132*lip;')
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+relief)
      .replace('#include <opaque_fragment>',skinBounce+'\n#include <opaque_fragment>');
  }
}
const skinFunctions=[
  'varying vec3 bindP; uniform float effort;',
  'float speck(vec3 v){v=fract(v*vec3(.1031,.103,.0973)); v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);}',
  'float fleck(vec3 p){',
  'vec3 v=floor(p),f=fract(p); f=f*f*(3.-2.*f);',
  'return mix(mix(mix(speck(v),speck(v+vec3(1,0,0)),f.x),mix(speck(v+vec3(0,1,0)),speck(v+vec3(1,1,0)),f.x),f.y),',
  'mix(mix(speck(v+vec3(0,0,1)),speck(v+vec3(1,0,1)),f.x),mix(speck(v+vec3(0,1,1)),speck(v+1.),f.x),f.y),f.z);}',
  'float bell(vec2 p){return exp(-dot(p,p));}'
].join('\n')+'\n';
const complexion=[
  'vec3 q=bindP; float x=abs(q.x),y=q.y,front=smoothstep(82.,120.,-q.z)*smoothstep(545.,583.,y);',
  'float cheek=bell((vec2(x,y)-vec2(42.,652.))/vec2(22.,20.))*front;',
  'float nose=bell((vec2(x,y)-vec2(0.,652.))/vec2(17.,14.))*front;',
  'float bag=bell((vec2(x,y)-vec2(31.,669.+.009*(x-27.)*(x-27.)))/vec2(18.,5.6))*front;',
  'float socket=bell((vec2(x,y)-vec2(30.,682.))/vec2(19.,10.8))*front;',
  'float oil=max(nose,front*bell((vec2(x,y)-vec2(2.,709.))/vec2(36.,24.)));',
  'vec3 seeded=q+subject*73.87;',
  'float fine=fleck(seeded*2.7), grain=fleck(seeded*.94),patchy=fleck(seeded*.28);',
  'float lipTop=628.5+1.6*sin(min(3.14,x*.25))-.023*x*x;',
  'float lipBase=611.+.019*x*x;',
  'float lip=smoothstep(lipBase-1.,lipBase+1.7,y)*(1.-smoothstep(lipTop-.8,lipTop+1.2,y))*smoothstep(125.,134.,-q.z)*(1.-smoothstep(17.,23.,x));',
  'float blood=(patchy-.5)*.24+(fleck(seeded*.109)-.5)*.19+.23*cheek+.17*nose;',
  'vec3 dye=vec3(1.+blood*.25,1.-blood*.54,1.-blood*.23);',
  'dye*=1.+.139*(fine-.5)+.099*(grain-.5);',
  'dye*=1.-vec3(.21,.34,.29)*socket-vec3(.17,.28,.195)*bag;',
  'float freckles=(1.-.9*bag)*smoothstep(.775,.97,fleck(seeded*1.22))*smoothstep(.42,.78,patchy);',
  'dye*=1.-freckles*(.23+cheek*.51+nose*.35)*vec3(.64,.97,1.);',
  'if(subject==1. || subject==2.){',
  'float beard=(1.-smoothstep(618.+.46*x,625.+.46*x,y))*smoothstep(3.,21.,x)+bell(vec2(x/24.,(y-629.)/6.));',
  'dye*=1.-front*clamp(beard,0.,1.)*(subject==1.?.98:.37)*(.29+.47*smoothstep(.37,.84,fine))*vec3(1.,.86,.73);}',
  'dye=mix(dye,vec3(.86,.43,.54)*(1.+.12*sin(5.3*x+4.*grain)),lip*(subject==1.?.65:.93));',
  'float wrinkle=sin(1.48*y+.008*x*x+patchy*.91);',
  'float tension=effort*bell(vec2(x/38.,(y-711.)/9.))*front;',
  'float furrow=effort*bell(vec2((x-5.+.14*(y-698.))/1.18,(y-698.)/7.))*front;',
  'float crease=bell(vec2((x-15.+.59*(y-640.)-.23*patchy)/1.8,(y-636.)/11.))*front;',
  'float topFold=bell(vec2((x-30.)/12.,(y-686.3+.021*(x-30.)*(x-30.))/.59))*front;',
  'float lash=bell(vec2((x-30.)/12.,(y-683.15+.026*(x-30.)*(x-30.))/.94))*front;',
  'float lid=bell(vec2((x-29.)/13.,(y-674.35-.020*(x-29.)*(x-29.))/.72))*front;',
  'dye*=1.-.34*topFold-.65*lash-vec3(.14,.41,.35)*lid;',
  'dye*=1.-.24*furrow-.14*tension*pow(max(0.,wrinkle),4.)-(.12+.09*effort)*crease;',
  'diffuseColor.rgb*=dye;'
].join('\n');
const relief=[
  'float micro=.044*grain+.044*fine+.032*patchy-.21*topFold-.19*furrow-.12*crease-.09*tension*wrinkle;',
  'vec3 dx=dFdx(-vViewPosition)*1000.,dy=dFdy(-vViewPosition)*1000.;',
  'vec3 tx=cross(dy,normal),ty=cross(normal,dx); float detB=dot(dx,tx);',
  'vec3 gradient=(tx*dFdx(micro)+ty*dFdy(micro))*sign(detB)/max(.055,abs(detB));',
  'normal=normalize(normal-clamp(gradient,vec3(-.18),vec3(.18)));'
].join('\n')+'\n';
const skinBounce=[
  'float edge=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);',
  'outgoingLight+=diffuseColor.rgb*(vec3(.034,.017,.013)+edge*vec3(.102,.063,.051));'
].join('\n');

// A single rotating globe. Iris pigment follows the eye, reflected strip lights
// remain in view space and vanish naturally behind the eyelid.
function eyeball(parent,id,sign){
  const m=new T.MeshStandardMaterial({roughness:.36,color:0xffffff});
  m.customProgramCacheKey=()=>'iris'+id;
  const gaze={value:new T.Vector3()};
  m.userData.gaze=gaze;
  m.onBeforeCompile=sh=>{
    sh.uniforms.gaze=gaze;
    sh.vertexShader='varying vec3 pole;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npole=position;');
    sh.fragmentShader='uniform vec3 gaze;varying vec3 pole;\n'+sh.fragmentShader.replace('#include <color_fragment>',[
      'vec2 irisP=pole.xy;float radius=length(irisP);float az=atan(irisP.y,irisP.x);',
      'float lines=sin(az*71.+3.*sin(az*24.+radius*12.))+sin(az*139.+radius*34.)+sin(az*39.-radius*24.);',
      'vec3 pigment='+['vec3(.142,.069,.028)','vec3(.146,.073,.028)','vec3(.087,.032,.019)','vec3(.082,.154,.126)'][id]+';',
      'pigment*=.91+.105*lines+.21*sin(11.*az+radius*7.);',
      'pigment*=1.-.88*smoothstep(.297,.359,radius);',
      'pigment=mix(vec3(.006,.003,.004),pigment,smoothstep(.137,.151,radius));',
      'vec3 white=vec3(.41,.354,.322)*(1.-.61*smoothstep(.29,.69,radius));',
      'vec2 socket=irisP+gaze.xy;',
      'float shade=smoothstep(-.18,.27,socket.y+.41*socket.x*socket.x+gaze.z*.34);',
      'float canthus=smoothstep(.43,.76,abs(socket.x));',
      'white=mix(white,vec3(.32,.132,.093),canthus);',
      'diffuseColor.rgb=mix(pigment,white,smoothstep(.35,.38,radius))*(1.-.72*shade)*(1.-.67*canthus);'
    ].join('\n')).replace('#include <opaque_fragment>',[
      'vec3 reflected=reflect(-normalize(vViewPosition),normal);',
      'vec2 delta=(reflected.xy-vec2(-.23,.153))/vec2(.12,.059);',
      'outgoingLight+=vec3(.95,.91,.85)*(.59*exp(-dot(delta,delta))+.22*exp(-190.*dot(reflected.xy-vec2(.51,.21),reflected.xy-vec2(.51,.21))));',
      '#include <opaque_fragment>'
    ].join('\n'))
  };
  return part(parent,new T.SphereGeometry(1,56,40),m,0,0,0,.01673,.01673,.01673)
}

function groom(parent,id,color,random){
  const pos=[],rgb=[];
  for(const key of id===0?['Comb','Coil']:['Comb']){
    for(const strand of tail[key]){
      const variation=.29+1.23*random()**3;
      const tint=new T.Color(color).multiplyScalar(variation*.46);
      const fly=random()<.09, offset=fly?random()*.006:0;
      const curve=strand.map(rest);
      const root=curve[0],dir=curve[1].clone().sub(root);
      if(key==='Comb'){
        const v=root.clone().addScaledVector(dir,-.03-random()*.18);
        v.z+=.0032;
        curve.unshift(v)
      }
      for(let j=1;j<curve.length;j++){
        curve[j].z-=offset*sin(j*.44)**2;
        curve[j].x+=offset*.53*sin(j*.72);
        pos.push(...curve[j-1].toArray(),...curve[j].toArray());
        rgb.push(...tint.toArray(),...tint.toArray())
      }
    }
  }
  // Short irregular wisps soften the boundary between the scalp and the cap.
  for(let k=0;k<2600;k++){
    const a=tail.Comb[Math.floor(random()*tail.Comb.length)];
    const p=rest(a[0]);
    const male=id===1||id===2;
    const spread=male?.012:.006;
    const t=random();
    const v=p.clone().sub(rest(a[1])).normalize();
    const root=p.clone().addScaledVector(v,spread*t*t);
    root.x+=(random()-.5)*.002;
    const tint=new T.Color(color).multiplyScalar(.34+.68*random());
    root.z-=.001;
    const arc=(random()-.5)*(male?.013:.006);
    let last=root;
    for(let i=1;i<=5;i++){
      const u=i/5, b=root.clone().lerp(rest(a[2]),u);
      b.x+=arc*sin(PI*u);
      b.z-=(.003+random()*.00075)*sin(u*PI);
      pos.push(...last.toArray(),...b.toArray());
      rgb.push(...tint.toArray(),...tint.toArray());last=b
    }
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  parent.add(new T.LineSegments(geo,new T.LineBasicMaterial({vertexColors:true,transparent:true,opacity:.61})))
}
const gauss=x=>Math.exp(-x*x);
class Portrait{
  constructor(mesh,id){
    this.id=id;
    this.geo=mesh.geometry;
    this.base=this.geo.attributes.position.clone();
    this.geo.setAttribute('neutral',this.base);
    this.effort={value:0};
    skinShader(mesh,id,this.effort);
    this.points=[];
    for(let i=0;i<this.base.count;i++){
      const x=this.base.getX(i)*1000,y=this.base.getY(i)*1000,z=this.base.getZ(i)*1000;
      if(y<555||z>-55)continue;
      const sign=Math.sign(x),a=Math.abs(x),front=smooth(-z,65,123);
      const weight=(h,w,l,r)=>gauss((a-h)/w)*gauss((y-l)/r)*front;
      const jaw=portrait.lower[i]??(1-smooth(y,602,636));
      const open=mix(1-smooth(y,601,636),jaw,1-smooth(a,15,20))*front*smooth(y,553,586);
      const lip=weight(0,20,620,10);
      const corner=weight(21,10,619,9);
      const brow=weight(28,26,699,10);
      const lid=(1-smooth(Math.abs(y-679),5,12))*(1-smooth(Math.abs(a-29),10,16))*smooth(-z,115,124);
      const cheek=weight(36,21,655,15);
      const wing=weight(12,6,647,6);
      this.points.push({i,x,y,z,sign,a,lid,jaw,open,lip,corner,brow,cheek,wing})
    }
  }
  fit(parent,color){
    this.eyes=[];this.hairs=[];
    let seed=812+this.id*171;
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    groom(parent,this.id,color,random);
    // Shadowed mouth cavity and separate upper incisors behind the lip seam.
    round(parent,new T.MeshBasicMaterial({color:0x260d12}),0,.615,-.114,.022,.012,.014);
    for(const sign of [-1,1]){
      const root=group(parent,sign*.02885,.67949,-.111485);
      this.eyes.push({sign,globe:eyeball(root,this.id,sign)});
      for(const [x,w] of [[4,7.88],[11.3,6.42],[17,5.1]]){
        const tooth=soft(parent,0x80695f,sign*x*.001,.6215+1e-6*x*x,-.133+.000022*x*x,w*.001,.012,.003,.0011);
        tooth.rotation.y=-sign*x*.032
      }
      const guide=tail.Brow[6].map(rest);
      // Independent brow hairs follow the muscle, with a sparse inner edge and taper.
      for(let j=0;j<390;j++){
        const u=random(),v=(random()+random()-1)*4.5;
        const arc=(this.id===1?-.0025:this.id===3?.0011:0);
        const length=.074+random()*.064;
        const path=[];
        for(let k=0;k<4;k++){
          const t=k/3, f=clamp(u*.935+t*length);
          const n=Math.min(19,Math.floor(f*20));
          const p=guide[n].clone().lerp(guide[n+1],f*20-n).multiplyScalar(1000);
          p.x=sign*(Math.abs(p.x)-1.4*(1-u)**5);
          p.y+=arc*1000+(.91-u*u*.87)*(v+3.1*(t-.46)+1.2*sin(PI*t))+.45*sign;
          p.z-=.36+.32*sin(PI*t);
          path.push(p)
        }
        for(let k=1;k<path.length;k++)this.hairs.push({a:path[k-1],b:path[k],sign})
      }
      for(let j=0;j<85;j++){
        const u=(j+.45*random())/85;
        const [x,lo,lz,hi,hz]=portrait.rim[Math.floor(u*portrait.rim.length)];
        const h=sin(PI*u)**.52;
        const length=(2.7+2.6*random())*h;
        this.hairs.push({sign,x,hi,lo,length,tilt:(u-.41)*2.1+random()*.46})
      }
    }
    const geo=new T.BufferGeometry();
    this.lines=new T.BufferAttribute(new Float32Array(this.hairs.length*6),3);
    geo.setAttribute('position',this.lines);
    const strands=new T.LineSegments(geo,new T.LineBasicMaterial({color:this.id===3?0x3c211a:0x1f1211,transparent:true,opacity:.57}));
    strands.frustumCulled=false;parent.add(strands)
  }
  act(p){
    this.effort.value=Math.max(p.frown,p.raise*.75);
    const blink=s=>clamp(p.close+s*p.asym,-.23,1);
    const arch=(x,s)=>p.raise*(5-2*smooth(x,20,43))-p.frown*(4.9-4.4*smooth(x,15,43))+s*p.tilt;
    const seam=x=>676.3+.012*(x-26)**2;
    const skin=this.geo.attributes.position;
    for(const {i,x,y,z,sign,a,lid,jaw,open,lip,corner,brow,cheek,wing} of this.points){
      let X=x+sign*(wing*1.18*p.flare+corner*1.72*p.press-brow*1.54*p.frown);
      let Y=y+arch(a,sign)*brow-p.jaw*open+lip*(jaw?1:-1)*.52*p.press
        +corner*(p.smile*3.1-p.frown*1.34+.42*sign*p.flare)+cheek*1.69*p.squint+wing*.88*p.flare;
      let Z=z+p.jaw*.26*open-.91*lip*p.press-1.42*cheek*p.squint-.64*wing*p.flare;
      if(lid>0){
        const dy=(seam(a)-y)*1.012-.19;
        const close=blink(sign);
        Y+=lid*(dy*close+((dy<0?-.95:1.55)*p.squint+4.4*p.lookY)*(1-close));
        const radius=17.36**2-(a-28.85)**2-(Y-679.49)**2;
        if(radius>0&&z<-116.5)Z=Math.min(Z,-111.485-Math.sqrt(radius)-.33);
      }
      skin.setXYZ(i,X*.001,Y*.001,Z*.001)
    }
    skin.needsUpdate=true;
    this.geo.computeVertexNormals();
    for(const {sign,globe} of this.eyes){
      globe.material.userData.gaze.value.set(-p.lookX-sign*.032,p.lookY,blink(sign));
      globe.rotation.set(p.lookY,p.lookX+sign*.032,0,'YXZ');
    }
    let j=0;
    for(const {a,b,sign,x,hi,tilt,length} of this.hairs){
      if(a){
        for(const v of [a,b]){
          const h=arch(Math.abs(v.x),sign);
          this.lines.setXYZ(j++,(v.x-sign*p.frown*1.54)*.001,(v.y+h)*.001,(v.z-.16*h)*.001)
        }
      }else{
        const close=blink(sign),y=mix(hi+4.4*p.lookY-.95*p.squint,seam(x),close);
        const z=-111.485-Math.sqrt(Math.max(0,17.47**2-(x-28.85)**2-(y-679.49)**2))-1.17;
        this.lines.setXYZ(j++,sign*x*.001,y*.001,z*.001);
        this.lines.setXYZ(j++,sign*(x+tilt)*.001,(y+length*(.45-close*1.14))*.001,(z-length*.89)*.001)
      }
    }
    this.lines.needsUpdate=true
  }
}
