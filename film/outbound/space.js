const sun=add(world,new T.DirectionalLight(0xffedcf,4.36),-33,49,32);
const bounce=add(world,new T.DirectionalLight(0x719df4,1.34),14,-7,-12);
const sky=add(world,new T.HemisphereLight(0xb9ccea,0x806956,.43));
const kicker=add(world,new T.PointLight(0xffa45a,0,9));
const port=V(),screen=document.getElementById('output'),ctx=screen.getContext('2d',{alpha:false});
let renderer,stars,earth,ship,A,B,emitter,rock;
function dust(){
  const coords=[],col=[];
  for(let i=0;i<19000;i++){
    const u=tau*random(),v=2*random()-1,r=sqrt(1-v*v);
    coords.push(1200*r*cos(u),1200*v,1200*r*sin(u));
    const a=.016+.86*random()**13;
    col.push(a*(.75+.48*random()),a*.93,a*(.91+.45*random()))
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(coords,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(col,3));
  return add(world,new T.Points(geo,new T.PointsMaterial({vertexColors:true,size:1.55,sizeAttenuation:false})))
}
async function globe(){
  const [map,clouds]=await Promise.all(['daymap','clouds'].map(k=>new T.TextureLoader().loadAsync('/'+k+'.jpg')));
  map.colorSpace=T.SRGBColorSpace;
  const planet=group(world);
  const ball=new T.SphereGeometry(1,128,96);
  const sea=mesh(planet,ball,new T.MeshPhongMaterial({map,specular:0x274470,shininess:12}));
  const cloud=mesh(planet,ball,new T.MeshLambertMaterial({alphaMap:clouds,transparent:true,opacity:.94}));
  cloud.scale.setScalar(1.004);
  const atmosphere=mesh(planet,ball,new T.ShaderMaterial({
    transparent:true,blending:T.AdditiveBlending,depthWrite:false,
    vertexShader:'varying vec3 n; varying vec3 v; void main(){vec4 q=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-q.xyz;gl_Position=projectionMatrix*q;}',
    fragmentShader:'varying vec3 n; varying vec3 v;void main(){float a=pow(1.-abs(dot(normalize(n),normalize(v))),3.4);gl_FragColor=vec4(.18,.48,.96,a*.88);}'
  }));
  atmosphere.scale.setScalar(1.012);
  for(const node of [sea,cloud,atmosphere])node.castShadow=node.receiveShadow=false;
  return planet
}
function view(eye,at,fov,roll=0){
  lens.position.fromArray(eye);lens.up.set(0,1,0);lens.lookAt(...at);lens.rotateZ(roll);lens.fov=fov;lens.updateProjectionMatrix();lens.updateMatrixWorld();
  stars.position.copy(lens.position);
}
function position(x,y,distance){
  return V((x/720-1)*2.4,(1-y/300),-1/Math.tan(lens.fov*PI/360)).normalize().applyQuaternion(lens.quaternion).multiplyScalar(distance).add(lens.position)
}
function project(obj,local=V()){
  const p=obj.localToWorld(local).project(lens);
  return [(1+p.x)*720,(1-p.y)*300,p.z]
}
function planet(x,y,size,rot=.7){
  earth.visible=true;
  const d=564;
  earth.position.copy(position(x,y,d));
  earth.rotation.set(.22,rot,.4);
  earth.scale.setScalar(d*Math.sin(Math.atan(size/300*Math.tan(lens.fov*PI/360))))
}
function shadow(aim,span){
  const c=sun.shadow.camera;
  sun.target.position.fromArray(aim);
  sun.position.copy(sun.target.position).add(V(-52,64,43));
  Object.assign(c,{near:1,far:240,left:-span,right:span,top:span,bottom:-span});c.updateProjectionMatrix();
  sun.shadow.normalBias=span*.00093;
}
function glow(x,y,r,col,a){
  const g=ctx.createRadialGradient(x,y,0,x,y,r);
  g.addColorStop(0,'rgba('+col+','+a+')');
  g.addColorStop(.14,'rgba('+col+','+a*.36+')');
  g.addColorStop(.5,'rgba('+col+','+a*.083+')');
  g.addColorStop(1,'rgba('+col+',0)');
  ctx.save();ctx.globalCompositeOperation='lighter';ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r);ctx.restore()
}
function glitter(x,y,size,gain,blue=false){
  if(gain<=0)return;
  ctx.save();ctx.translate(x,y);ctx.rotate(-.08);ctx.globalAlpha=clamp(gain);
  const col=blue?'108,189,255':'255,181,99';
  glow(0,0,size,col,.92);glow(0,0,size*.29,'255,244,227',1);
  ctx.save();ctx.scale(1.8,.046);glow(0,0,size,col,.72);ctx.restore();
  ctx.restore()
}
function exhaust(){
  const [x,y,z]=project(ship,V(114.9,0,0));
  const [u,v]=project(ship,V(143,0,0));
  if(z>1||z<0)return;
  const width=Math.hypot(u-x,v-y);
  ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(v-y,u-x));ctx.scale(width/100,width/100);
  ctx.globalCompositeOperation='lighter';
  for(let i=0;i<58;i++){
    const g=ctx.createLinearGradient(0,0,640,0);
    g.addColorStop(0,'rgba(118,189,246,0.015)');g.addColorStop(.18,'rgba(44,118,211,.006)');g.addColorStop(1,'rgba(34,66,137,0)');
    const a=20*(i/58)**2;
    ctx.fillStyle=g;ctx.beginPath();ctx.moveTo(0,-a*.52);ctx.lineTo(640,-a*3.35);ctx.lineTo(640,a*3.35);ctx.lineTo(0,a*.52);ctx.fill()
  }
  glow(0,0,27,'88,164,255',.87);glow(0,0,9,'181,220,255',.8);
  ctx.restore()
}
async function setup(w){
  screen.width=w;screen.height=Math.round(w/2.4);ctx.setTransform(w/1440,0,0,w/1440,0,0);
  renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:false});
  renderer.setSize(w,screen.height,false);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.92;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
  sun.castShadow=true;sun.shadow.mapSize.set(1536,1536);sun.shadow.bias=-.000045;world.add(sun.target);
  stars=dust();earth=await globe();ship=await hull();A=scout(1);B=scout(2);emitter=station();rock=stone()
}
function compose(){
  renderer.render(world,lens);
  ctx.drawImage(renderer.domElement,0,0,1440,600);
  const grad=ctx.createRadialGradient(720,300,188,720,300,828);
  grad.addColorStop(0,'#00000000');grad.addColorStop(1,'#00000067');ctx.fillStyle=grad;ctx.fillRect(0,0,1440,600)
}
