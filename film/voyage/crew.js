// MPFB rest coordinates are Z-up with the face toward -Y. The simulation
// is Y-up with the face toward -Z. Preserve the solved joint world matrices.
const tail=JSON.parse($('wardrobe').textContent);
const rest=([x,y,z])=>V(x,z,y);
const paintColor=(hex)=>new T.Color(hex);
const skinMeshes=[], faces=[];
function clothing(actor,id){
  const {hip,spine,head,limbs}=actor;
  // Keep the original proxies for the contact queries in shots.js.
  actor.body.traverse(o=>{if(o.isMesh)o.visible=false});
  const bodyTone=[0xe9a579,0xb87c55,0x985e43,0xffc9a6][id];
  const hairColor=[0x271815,0x281e17,0x171314,0x532c20][id];
  const suitColor=[0xc45c28,0x2d8192,0xd1bb93,0x94425a][id];
  const joints=[], bind=[], slot={};
  const joint=(n)=>rest(tail.joints[n]);
  function attach(id,node,at,scale,rotation=new T.Quaternion(),offset=V()){
    const m=new T.Matrix4().compose(offset,rotation,scale);
    m.multiply(new T.Matrix4().makeTranslation(-at.x,-at.y,-at.z));
    slot[id]=joints.length;joints.push(node);bind.push(m)
  }
  const thick=[1,1.14,1.08,.97][id];
  attach('root',hip,V(0,0,-.018),V(1.11,1,1.06));
  attach('spine',spine,V(0,0,-.036),V(1.13*thick,.984,1.06));
  const skull=V(0,.60,-.028),shape=V([1.13,1.23,1.18,1.09][id],[1.04,1.1,1.06,1.04][id],1.03);
  attach('head',head,skull,shape);
  for(const {sign,arm,fore,palm,thigh,shin,foot} of limbs){
    const suffix=sign>0?'.L':'.R';
    for(const [bone,end,node,len,width] of [
      ['upperarm01','lowerarm01',arm,.296,1.14*thick],['lowerarm01','wrist',fore,.287,1.1*thick],
      ['wrist','tip3',palm,.164,1],['upperleg01','lowerleg01',thigh,.426,1.04],
      ['lowerleg01','foot',shin,.405,1.07]]){
      const p=joint(bone+suffix),dir=joint(end+suffix).sub(p);
      const q=new T.Quaternion().setFromUnitVectors(dir.clone().normalize(),V(0,-1,0));
      attach(bone+suffix,node,p,V(1,1,1),q);
      // Scale in the target frame, including the translation of the pivot.
      bind.at(-1).premultiply(new T.Matrix4().makeScale(width,len/dir.length(),width))
    }
    // Each phalanx has its own pivot in the existing wrist bind space.
    const wrist=bind[slot['wrist'+suffix]];
    const mapPoint=k=>joint(k+suffix).applyMatrix4(wrist);
    const across=mapPoint('finger2-1').sub(mapPoint('finger5-1')).normalize();
    const inward=V(0,-1,0).cross(across).normalize();
    if(inward.dot(mapPoint('finger1-2'))<0)inward.negate();
    const hand={sign,inward,digits:[]};
    actor.hands??=[];actor.hands.push(hand);
    for(let digit=1;digit<=5;digit++){
      let parent=palm,prev=V();
      const direction=mapPoint('tip'+digit).sub(mapPoint('finger'+digit+'-1')).normalize();
      const axis=direction.clone().cross(digit===1?across.clone().negate():inward).normalize();
      for(let section=1;section<=3;section++){
        const key='finger'+digit+'-'+section;
        const origin=mapPoint(key),node=group(parent,...origin.clone().sub(prev).toArray());
        slot[key+suffix]=joints.length;
        joints.push(node);
        bind.push(new T.Matrix4().makeTranslation(-origin.x,-origin.y,-origin.z).multiply(wrist));
        hand.digits.push({node,axis,digit,section});
        parent=node;prev=origin
      }
    }
    attach('foot'+suffix,foot,joint('foot'+suffix),V(1,1,1))
  }
  function index(b){
    if(b.startsWith('spine')||b==='neck01')return slot.spine;

    return slot[b]??slot.head
  }
  const skeleton=new T.Skeleton(joints,bind);
  const family=group(world);
  skinMeshes.push(family);
  for(const [name,part] of Object.entries(tail.parts)){
    if(name==='Bun'&&id!==0)continue;
    const cloth=name==='helper-tights',skin=name==='body',hair=!cloth&&!skin;
    const geo=new T.BufferGeometry(),pts=[],idx=[],weights=[],colors=[];
    const tint=paintColor(bodyTone),clothTone=paintColor(suitColor);
    for(let i=0;i<part.xyz.length;i+=3){
      const x=part.xyz[i],y=part.xyz[i+1],z=part.xyz[i+2];
      const map=new Map();
      for(const [key,value] of Object.entries(part.weights[i/3]??{head:1})){
        const k=index(key);map.set(k,(map.get(k)||0)+value)
      }
      const top=[...map].sort((a,b)=>b[1]-a[1]).slice(0,4);
      const sum=top.reduce((s,q)=>s+q[1],0);
      for(let j=0;j<4;j++){
        idx.push(top[j]?.[0]??0);weights.push((top[j]?.[1]??0)/sum)
      }
      let pos=V(x,z,y),color=paintColor(hairColor);
      if(skin){
        const face=z>.54;
        color=tint.clone().multiplyScalar(.77);
        if(face){
          const chin=(1-smooth(z,.6,.654))*smooth(z,.54,.595);
          pos.x*=1+chin*[.018,.205,.117,-.049][id];
          if(y<-.085){
            const nose=Math.exp(-((z-.656)**2+x*x)/.00037);
            pos.z+=[.0006,-.0017,.005,.0035][id]*nose;
            pos.x*=1+[0,.08,.19,-.05][id]*nose;
            pos.z-=.002*chin*smooth(-y,.1,.132);
          }
          color.multiplyScalar(1-.90*portrait.ao[i/3])
        }
      }else if(cloth){
        const sleeve=Math.abs(x)>.204;
        const t=sleeve?z+x*.26:z;
        const fold=sin(t*154+4*sin(27*y))+sin(t*92+2*sin(39*x));
        pos.z+=.00135*fold;
        color=(z<.113?paintColor(0x293443):clothTone.clone()).multiplyScalar(.94+.055*fold);
        if(!sleeve&&z>.1&&y<-.085){
          const sx=Math.abs(x);
          if(sx<.006||Math.abs(sx-.117)<.006)color.multiplyScalar(.25)
        }
        if(sleeve&&z>.32&&z<.362)color=paintColor(0x9a9282)
      }
      pts.push(...pos.toArray());colors.push(...color.toArray())
    }
    geo.setIndex(part.tris);
    geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));
    geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
    geo.setAttribute('skinIndex',new T.Uint16BufferAttribute(idx,4));
    geo.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));

    geo.computeVertexNormals();
    const material=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:hair?.51:skin?.63:.87});
    if(cloth)material.onBeforeCompile=shader=>{
      shader.vertexShader='varying vec3 localP;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalP=position;');
      shader.fragmentShader='varying vec3 localP;\n'+shader.fragmentShader.replace('#include <color_fragment>',
       '#include <color_fragment>\n diffuseColor.rgb *= 1.0 + .092*(fract(sin(dot(floor(localP*1050.),vec3(73.72,31.29,11.45)))*173.35)-.5);')
    };
    const mesh=new T.SkinnedMesh(geo,material);
    mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;
    mesh.bind(skeleton,new T.Matrix4());family.add(mesh);
    if(skin)faces[id]=new Portrait(mesh,id)
  }
  const face=group(head);face.scale.copy(shape);face.position.copy(skull).multiply(shape).negate();
  faces[id].fit(face,hairColor);
  for(const s of [-1,1]){
    if(id===3){
      const rim=new T.TorusGeometry(.026,.00115,10,64);
      part(face,rim,0x9e7042,s*.034,.681,-.154);
      round(face,new T.MeshPhongMaterial({transparent:true,opacity:.035,depthWrite:false,color:0x8be4fb,shininess:96}),
            s*.034,.681,-.154,.025,.025,.002);
      soft(face,0x22252c,s*.068,.683,-.094,.005,.007,.133,.003);
      box(face,0xbe8653,s*.062,.683,-.154,.009,.005,.005);
      round(face,led,s*.072,.683,-.149,.001,.0014,.0014);
    }
    if(id===1||id===2){
      round(face,hairColor,s*.059,.722,-.048,.023,.049,.066)
    }
  }
  if(id===3){
    box(face,0xa47a50,0,.682,-.154,.016,.004,.004);
    // Low folded ponytail, held clear of the collar by an elastic.
    const tied=group(face,0,.681,.046);
    tied.rotation.x=-.24;
    round(tied,hairColor,0,0,0,.069,.086,.036);
    round(tied,hairColor,0,-.021,.028,.049,.048,.029);
    tube(tied,ink,0,-.077,.003,.029,.012);
    const strands=[];
    for(let i=0;i<430;i++){
      const a=i*2.39996;
      const r=1.006+.012*sin(53*a);
      for(let j=0;j<20;j++){
        for(const k of [j,j+1]){
          const u=k*PI/20,b=a+.33*cos(u);
          strands.push(r*.069*sin(u)*cos(b),.086*cos(u),r*.036*sin(u)*sin(b))
        }
      }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(strands,3));
    tied.add(new T.LineSegments(g,new T.LineBasicMaterial({color:0x201011,transparent:true,opacity:.56})))
  }
  // Wearable equipment is kept separate from the collision proxies.
  soft(spine,ink,0,.098,0,.385,.055,.254,.026);
  soft(spine,0x60646a,0,.098,-.129,.087,.042,.011,.004);
  soft(spine,ink,-.085,.37,-.148,.109,.045,.009,.003);
  box(spine,led,-.12,.364,-.154,.021,.004,.003);
  tube(spine,ink,0,.511,0,.093,.069);
  tube(spine,ink,0,.532,0,.082,.043);
  tube(spine,0xbbac91,0,.546,0,.0825,.004);
  for(const {sign,foot,fore,thigh} of limbs){
    soft(foot,0x212a32,0,-.032,-.049,.135,.134,.261,.048);
    soft(foot,sole,0,-.093,-.059,.143,.04,.272,.015);
    for(let j=0;j<5;j++)box(foot,0x49525b,0,.022,-.067-.018*j,.079,.006,.006);
    tube(fore,ink,0,-.249,0,.053,.069);
    tube(fore,0xb8b4a1,0,-.228,0,.054,.005);
    soft(fore,sole,sign*.05,-.25,0,.021,.047,.07,.009);
    box(fore,led,sign*.061,-.249,0,.003,.008,.039);
    soft(thigh,ink,sign*.083,-.183,0,.037,.173,.136,.013);
    box(thigh,0x565c62,sign*.101,-.13,0,.006,.009,.12)
  }
}
