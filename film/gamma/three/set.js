const world=new T.Scene(), lens=new T.PerspectiveCamera(42,2.4,.016,55);
const decks=Array.from({length:7},()=>new T.Group());
const palette={
  'Brushed alloy':0x8597a8,'Carbon':0x202c3b,'Deck':0x40536a,'Diffuser':0xffedc4,'Green':0x65943d,
  'Index':0xfd8842,'Indigo wool':0x253650,'Legend':0x91cfe3,'Lettering':0xcde1e7,'Marigold':0xf47626,
  'Peppers':0x991d18,'Porcelain':0xd2d8d1,'Rice':0xdec89e,'Saffron':0xf6af44,'Sand textile':0xb19982,
  'Spruce':0x147881,'Stone':0x778698,'Telemetry':0x57ddeb,'Vermilion':0xe33819,'Water jacket':0x226782,
  'Bamboo laminate':0xc89561
};
const materials=new Map(),luminous=new Set(['Telemetry','Diffuser','Legend','Index']);
function finish(color,lit=false){
  if(color?.isMaterial)return color;
  const key=String(color)+lit;
  if(!materials.has(key))materials.set(key,lit?new T.MeshBasicMaterial({color,side:T.DoubleSide}):
    new T.MeshPhongMaterial({color,shininess:24,specular:0x15191d,side:T.DoubleSide,flatShading:false}));
  return materials.get(key)
}
async function loadSet(){
  const raw=Uint8Array.from(atob($('ship').textContent),c=>c.charCodeAt(0));
  const buffer=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
  const view=new DataView(buffer),windows={};
  let offset=0;
  function stream(n){
    const ints=new Int16Array(buffer,offset,n);
    for(let i=1;i<n;i++)ints[i]+=ints[i-1];
    offset+=2*n;return ints
  }
  while(offset<buffer.byteLength){
    const name=new TextDecoder().decode(new Uint8Array(buffer,offset,32)).split('\0')[0];
    const n=view.getUint32(offset+32,true),m=view.getUint32(offset+36,true),mat=name.slice(1);
    offset+=40;
    if(name[0]==='@'){
      const tex=new T.DataTexture(new Uint8Array(buffer,offset,n*m*3),n,m,T.RGBFormat);
      tex.colorSpace=T.SRGBColorSpace;tex.magFilter=tex.minFilter=T.LinearFilter;tex.needsUpdate=true;
      windows[mat].map=tex;offset+=n*m*3;continue
    }
    const geo=new T.BufferGeometry(),pos=new Float32Array(3*n);
    for(let k=0;k<3;k++){
      const values=stream(n);
      for(let j=0;j<n;j++)pos[j*3+k]=values[j]/2000
    }
    geo.setAttribute('position',new T.BufferAttribute(pos,3));
    geo.setIndex(new T.BufferAttribute(new Uint16Array(stream(m)),1));
    geo.computeVertexNormals();
    let coating=finish(palette[mat]??0x8195a5,luminous.has(mat));
    if(mat.endsWith('archive')){
      geo.setAttribute('uv',new T.BufferAttribute(new Uint16Array(buffer,offset,2*n),2,true));
      offset+=4*n;
      coating=windows[mat]??=new T.MeshBasicMaterial({side:T.DoubleSide})
    }
    const mesh=new T.Mesh(geo,coating);
    mesh.name=name;mesh.receiveShadow=true;decks[+name[0]].add(mesh)
  }
  world.add(...decks)
}
const ambient=new T.HemisphereLight(0xd0e9ff,0xa7a1ab,1.22);
const rim=new T.PointLight(0x71dfff,6.8,4,1.65), key=new T.DirectionalLight(0xffdebc,2.05);
const beacon=new T.PointLight(0xff4924,0,4.2,1.4);
world.add(ambient,rim,key,key.target,beacon);
world.background=new T.Color(0x0a1422);
world.fog=new T.FogExp2(0x14283b,.085);
key.castShadow=true;
Object.assign(key.shadow.camera,{left:-2,right:2,top:2,bottom:-2,near:.1,far:10});
key.shadow.mapSize.set(1024,1024);key.shadow.normalBias=.008;key.shadow.bias=-.00015;
let renderer;
function illuminate(s,center){
  const alarm=s.kind!=='before'&&s.kind!=='end';
  const flash=s.index===4?(1-smooth(s.u,0,.17)):0;
  vignette.uniforms.pulse.value=flash;vignette.uniforms.at.value=frame;
  ambient.intensity=0.83+flash*18;
  key.target.position.copy(center);key.position.copy(center).add(V(1.7,3.8,-1.7));
  rim.position.copy(center).add(V(-1.25,1.05,.72));
  beacon.position.copy(center).add(V(1.35,.8,.86));
  beacon.intensity=alarm?1.1+4.4*(.5+.5*cos(frame*.28))**3:0;
  for(let k=1;k<=6;k++){
    const level=(4-k)*3+1.4;
    decks[k].visible=free||s.cam===4||Math.min(Math.abs(center.y-level),Math.abs(lens.position.y-level))<4.8
  }
}


// Subtle lens falloff and a single washed-out exposure on the gamma frame.
const flat=new T.OrthographicCamera(-1,1,1,-1,0,1),finishScene=new T.Scene();
const vignette=new T.ShaderMaterial({
  uniforms:{pulse:{value:0},at:{value:0}},
  transparent:true,depthWrite:false,depthTest:false,
  vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:`varying vec2 p;
    uniform float pulse,at;
    void main(){
      vec2 uv=p-.5;
      float n=fract(sin(dot(floor(gl_FragCoord.xy)+at,vec2(12.9898,78.233)))*43758.5453);
      float falloff=smoothstep(.03,.54,dot(uv,uv))*.58;
      gl_FragColor=vec4(mix(vec3(.015,.043,.09),vec3(.95,.994,1.),pulse),
                        mix(falloff+.03*n,1.,pulse)+pulse*.24*n);
    }`
});
finishScene.add(new T.Mesh(new T.PlaneGeometry(2,2),vignette));
