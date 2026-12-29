// Shade the actual depth buffer. Opposite pairs attenuate flat sloping surfaces.
// The blur radius comes from the distance to the operator's focus plane.
let plate,grade,softbox;
const practicals=[],windows=[],emergency=[];
function rigLights(width){
  const h=Math.round(width/2.4);
  plate=new T.WebGLRenderTarget(width,h,{type:T.HalfFloatType,samples:4,depthTexture:new T.DepthTexture(width,h)});
  grade=new T.ShaderMaterial({
    uniforms:{watch:{value:0},tick:{value:0},image:{value:plate.texture},zmap:{value:plate.depthTexture},
      pixel:{value:new T.Vector2(1/width,1/h)},focus:{value:1},aperture:{value:1}},
    vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`
    varying vec2 p;
    uniform sampler2D image,zmap;
    uniform vec2 pixel;
    uniform float focus,aperture,watch,tick;
    float depth(vec2 uv){return .88/(55.-54.984*texture2D(zmap,uv).r);}
    float blocker(float dz,float r){
      return smoothstep(.001,.009+r*.12,dz)*(1.-smoothstep(.06,.45,dz));
    }
    void main(){
      vec3 center=texture2D(image,p).rgb,col=center,glow=vec3(0.);
      float z=depth(p),shade=0.;
      float coc=min(.006,abs(1./focus-1./z)*aperture*.002);
      vec2 dir=vec2(1.,0.);
      for(int j=1;j<=16;j++){
        dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
        vec2 d=dir*vec2(1.,2.4);
        float a=float(j)/16.;
        vec2 offset=d*(.0015+.026*a*a)/max(1.,z);
        float za=z-depth(p+offset),zb=z-depth(p-offset);
        shade+=max(0.,blocker(za,.022*a)+blocker(zb,.022*a)-smoothstep(.0005,.002,min(abs(za),abs(zb)))*step(za*zb,0.));
        col+=texture2D(image,p+coc*d*sqrt(a)).rgb;
        glow+=max(vec3(0.),texture2D(image,p+d*.019*a*a).rgb-1.)*.012;
      }
      col=col/17.*exp(-shade*.069)+glow;
      col=1.27*col*mix(vec3(.81,.96,1.14),vec3(1.09,1.,.88),smoothstep(.05,.52,col.g));
      col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14);
      col=mix(vec3(dot(col,vec3(.21,.72,.07))),col,.84);
      col=pow(clamp(col,0.,1.),vec3(.47));
      if(watch>.5){
        float l=dot(col,vec3(.22,.69,.09));
        float n=fract(sin(dot(floor(gl_FragCoord.xy)+tick,vec2(12.9898,78.233)))*43758.5453)-.5;
        col=mix(col,vec3(.77,.98,1.)*pow(l,.814),.84);
        col=col*(1.-dot(p-.5,p-.5)*.52)+.034*n+.008*sin(gl_FragCoord.y*2.0944);
      }
      gl_FragColor=vec4(col,1.);
    }`
  });
  finishScene.add(new T.Mesh(new T.PlaneGeometry(2,2),grade));
  grade.depthWrite=false;grade.depthTest=false;
  key.shadow.normalBias=.003;key.shadow.bias=-.00008;
  key.shadow.mapSize.set(1536,1536);
  key.shadow.radius=3;
  softbox=new T.PointLight(0xffcc98,1,3);
  world.add(softbox);
  for(const [index,deck] of decks.entries()){
    if(!index)continue;
    for(const obj of deck.children){
      if(!obj.isMesh)continue;
      if(obj.material.map){windows.push(obj.material);continue}
      const name=obj.name.slice(1);
      if(obj.material.isMeshBasicMaterial){
        if(name==='Diffuser')practicals.push(obj.material);
        continue
      }
      const mat=obj.material.clone();
      const alloy=name==='Brushed alloy';
      mat.shininess=alloy?66:23;mat.specular.set(alloy?0x969da4:0x31383e);
      mat.onBeforeCompile=shader=>{
        shader.vertexShader='varying vec3 vSet;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSet=position;');
        shader.fragmentShader='varying vec3 vSet;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
          #include <color_fragment>
          vec3 q=vSet;
          float fine=fract(sin(dot(floor(q*550.),vec3(86.7,13.3,36.4)))*1337.);
          float wear=sin(23.*q.x+5.*sin(18.*q.z+3.*sin(11.*q.y)))*sin(67.*q.y+17.*q.z);
          diffuseColor.rgb*=.92+.135*fine+.039*wear;
          ${name==='Bamboo laminate'?'diffuseColor.rgb*=.88+.12*sin(890.*q.z+6.*sin(q.x*13.));':''}
          ${['Stone','Deck'].includes(name)?`
          vec3 grid=abs(fract(q*vec3(1.25,2.,1.25)+.07)-.5);
          float seam=max(grid.x,max(grid.y,grid.z));
          diffuseColor.rgb*=1.-.55*smoothstep(.494,.5,seam);
          `:''}
        `)
      };
      obj.material=mat
    }
    const landing=group(deck,-2.2,floorY(index),0);
    for(const sign of [-1,1]){
      const x=sign*.594;
      for(let j=0;j<10;j++){
        soft(landing,0x263344,x,.24+.27*j,-.665,.057,.082,.14,.012);
        box(landing,alloy,x-sign*.031,.24+.27*j,-.67,.008,.038,.07);
        round(landing,0x181d26,x-sign*.036,.24+.27*j,-.67,.007,.012,.012)
      }
      const glow=new T.MeshBasicMaterial({color:0x81dffa});
      emergency.push(glow);
      for(const z of [-.54,.56]){
        box(landing,0x1b2532,x,2.7,z,.066,.073,.22);
        box(landing,glow,x-sign*.035,2.7,z,.006,.043,.15)
      }
    }
  }
  for(const [j,actor] of crew.entries()){
    const patch=document.createElement('canvas');patch.width=384;patch.height=116;
    const c=patch.getContext('2d');c.fillStyle='#192027';c.fillRect(0,0,384,116);
    c.font='bold 54px monospace';c.fillStyle='#e2d4b8';c.fillText(['MARA','ILYA','03','LI YAN'][j],21,69);
    c.fillStyle='#d57c38';c.fillRect(247,24,104,11);c.fillRect(247,45,104,11);
    const map=new T.CanvasTexture(patch);map.colorSpace=T.SRGBColorSpace;
    const tag=new T.Mesh(new T.PlaneGeometry(.106,.032),new T.MeshPhongMaterial({map}));
    tag.rotation.y=PI;tag.position.set(-.085,.372,-.154);actor.spine.add(tag)
  }
  // Personal cabin. The open notebook, cards and watch sit on the console side.
  const bunk=group(decks[2],0,floorY(2),0);
  for(let i=0;i<5;i++){
    const book=soft(bunk,[0x433732,0xa57454,0x354858,0x9e7756,0x686153][i],-1.19+i*.045,1.17,-3.57,.043,.23+i*.009,.146,.006);
    box(book,0xecdcb2,0,.066,.074,.028,.009,.002)
  }
  for(const x of [-2.58,-1.93,-1.37]){
    const photo=group(bunk,x,1.84,-3.80);
    photo.rotation.z=x*.096;
    box(photo,0xe3d5b9,0,0,0,.175,.136,.004);
    box(photo,0x66869a,0,.008,.003,.151,.093,.002);
    round(photo,0xffd690,.031,.023,.005,.017,.017,.002);
    box(photo,0x405e56,0,-.013,.006,.15,.035,.002);
    box(photo,0xac724b,0,.064,.007,.048,.025,.002)
  }
  // Ribbed duct covers, gaskets and reading lights on both tiers.
  const bay=group(decks[4],0,0,0);
  for(const side of [-1,1])for(const y of [.84,2.0]){
    const bed=group(bay,side*1.86,y,-3.8);
    soft(bed,ink,0,.52,0,1.47,.128,.081,.013);
    for(let i=0;i<34;i++)box(bed,0x566268,-.666+i*.04,.52,.044,.014,.092,.012);
    for(const x of [-.79,.79]){
      soft(bed,0xb7bec0,x,.47,.02,.086,.2,.08,.019);
      box(bed,finish(0xffcb89,true),x,.455,.062,.047,.124,.012)
    }
  }
  // Clothing straps on the med sled and a pair of steel lens rings on the cartridge.
  for(const z of [-.109,-.096,-.085]){
    const ring=new T.TorusGeometry(.051,.003,8,36);
    part(cartridge,ring,alloy,0,0,z)
  }
  for(const sign of [-1,1]){
    for(let i=0;i<14;i++)box(med.base,sole,.323*sign,.28,-.427+i*.048,.01,.055,.029)
  }
}
function expose(s,name,i,aim){
  const shock=name==='power'?smooth(i,6,9):['backup','react','floor'].includes(name)||emergencyTakes.has(name)?1:name==='dose'?smooth(i,21,24):s.kind==='before'?0:1;
  const dark=shock*(s.kind==='end'?.4:1);
  const flash=name==='react'?Math.exp(-((i-12)**2)/16):0;
  vignette.uniforms.pulse.value=0;
  ambient.intensity=.56-.265*dark;
  key.color.set(0xffdeb6);key.intensity=2.15*(1-.83*dark);
  rim.color.set(0x84b9ee);rim.intensity=3.1-1.6*dark;
  softbox.position.copy(lens.position).add(V(-.25,.25,-.11));
  softbox.intensity=.31+.25*flash+.12*dark;
  if(name==='backup'||name==='dose')softbox.intensity=.04;
  softbox.color.set(shock>.4?0xf9b390:0xffe6c6);
  beacon.position.copy(aim).add(V(.66,1,-.38));
  beacon.intensity=shock*(1.9+3.1*(.5+.5*cos(frame*.17))**3);
  for(const m of new Set(practicals))m.color.set(0xffeacc).multiplyScalar(3.2*(1-dark*.991));
  for(const m of windows)m.color.setScalar(1.6*(1-shock*.999));
  for(const m of emergency)m.color.set(shock>.5?0xff532a:0x63cff0).multiplyScalar(2.2);
  if(name==='power'){
    const outage=1-.93*shock*(1-smooth(i,14,20));
    ambient.intensity*=outage;key.intensity*=outage;rim.intensity*=outage;
    softbox.intensity*=outage;beacon.intensity*=outage;
  }
  if(['therapy','wake','iris','refuge','cot','drip'].includes(name)){
    const dawn=name==='wake'||name==='iris'?smooth(i,0,96):0;
    beacon.intensity=0;
    ambient.intensity=.33+.22*dawn;
    rim.intensity=1.5+dawn;
    softbox.color.set(0xa6cfff);
    softbox.intensity=name==='wake'?.055+.064*dawn:name==='drip'?.102:.19;
    key.intensity=.45+.89*dawn;
    for(const m of practicals)m.color.set(0xbde2ff).multiplyScalar(1.3+dawn);
  }
  if(['order','therapy'].includes(name))softbox.intensity=.04;
  grade.uniforms.focus.value=aim.distanceTo(lens.position);
  grade.uniforms.aperture.value=['climb','gym','ward','lake','mess'].includes(name)?.5:1.55;
  if(name in castShot){
    const who=crew[castShot[name]];
    const eye=who.head.localToWorld(V(0,.082,-.102));
    const waking=name==='wake'||name==='iris';
    const side=V(-.49,.38,.43).applyQuaternion(lens.quaternion);
    softbox.position.copy(eye).add(side);
    softbox.color.set(waking?0xffdcbe:0xffdbc3);
    softbox.intensity=waking?.36+.29*smooth(i,3,96):['brace','dizzy'].includes(name)?.94:shock?.6:.48;
    grade.uniforms.focus.value=eye.distanceTo(lens.position);
    grade.uniforms.aperture.value=name==='iris'?.46:waking?.72:1.75;
  }
  renderer.setRenderTarget(plate);renderer.render(world,lens);renderer.setRenderTarget(null)
}
