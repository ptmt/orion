// Tumbling fragment. Geometry, albedo and grain share a fixed local frame.
function stone(){
  const o=group(world);
  const raw=new T.IcosahedronGeometry(1,118);
  raw.deleteAttribute('uv');raw.deleteAttribute('normal');
  const g=mergeVertices(raw);
  const pts=g.attributes.position,tones=[],phase=[];
  for(let i=0;i<36;i++){
    const u=random()*tau,h=random()*2-1;
    phase.push([sqrt(1-h*h)*cos(u),sqrt(1-h*h)*sin(u),h,random()*tau,1.5*1.185**i])
  }
  for(let i=0;i<pts.count;i++){
    const {x,y,z}=V().fromBufferAttribute(pts,i);
    let r=1,tone=0;
    for(const [a,b,c,offset,f] of phase){
      const t=sin((x*a+y*b+z*c)*f+offset);
      r+=(Math.abs(t)-.58)*.147/f**.69;
      tone+=t*.039
    }
    const ridge=sin(21*(x+.48*y+.19*sin(z*3))+.74*tone);
    const pit=Math.hypot(x-.28,y-.27,z-.915);
    r-=.145*exp(-pit*pit/.034)-.038*exp(-((pit-.215)**2)/.0019);
    const a=clamp(.46+tone+.091*ridge);
    pts.setXYZ(i,1.29*x*r+.112*y,.78*y*r,.94*z*r);
    tones.push(.34*a,.303*a,.283*a)
  }
  g.setAttribute('color',new T.Float32BufferAttribute(tones,3));g.computeVertexNormals();
  const mat=new T.MeshStandardMaterial({roughness:.89,vertexColors:true,flatShading:false});
  const center={value:V()},thermal={value:0};
  mat.onBeforeCompile=sh=>{
    sh.uniforms.hotSpot=center;sh.uniforms.heat=thermal;
    sh.vertexShader='varying vec3 basalt;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n basalt=position;');
    sh.fragmentShader='varying vec3 basalt;uniform vec3 hotSpot;uniform float heat;\n'+sh.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 p=fract(floor(basalt*421.)*.1031);p+=dot(p,p.yzx+33.33);
      float grit=fract((p.x+p.y)*p.z);
      float seam=abs(sin(dot(basalt,vec3(13.4,31.7,4.2))+sin(basalt.x*10.)+.045*grit));
      diffuseColor.rgb*=(.73+.54*grit)*(.42+.58*smoothstep(.02,.069,seam));
      `).replace('#include <opaque_fragment>',`
      float d=distance(basalt,hotSpot);
      float light=heat*(.68+grit*.73)*exp(-d*d*269.);
      outgoingLight+=light*vec3(5.,1.89*light,.91*light*light);
      #include <opaque_fragment>
      `)
  };
  const boulder=mesh(o,g,mat);
  const n=V(-.38,-.79,.56).normalize();
  const hit=new T.Raycaster(n.clone().multiplyScalar(3),n.clone().negate()).intersectObject(boulder)[0];
  const spot=group(o,...hit.point.toArray());spot.quaternion.setFromUnitVectors(V(0,1,0),n);
  center.value.copy(hit.point);
  const count=1460,data=[];
  for(let i=0;i<count;i++){
    const phi=tau*random(),spread=random()**1.5*.57;
    data.push([Math.cos(phi)*spread,Math.sin(phi)*spread,.38+3.46*random()**2,random()*.217,random()**3])
  }
  const geo=new T.BufferGeometry();
  for(const name of ['position','color'])geo.setAttribute(name,new T.BufferAttribute(new Float32Array(count*3),3));
  const puff=add(spot,new T.Points(geo,new T.PointsMaterial({vertexColors:true,size:.013,transparent:true,opacity:.85,blending:T.AdditiveBlending,depthWrite:false})));
  puff.frustumCulled=false;
  o.userData={spot,puff,data,thermal};
  return o
}
function jet(time){
  const {spot,puff,data,thermal}=rock.userData;
  const {position,color}=puff.geometry.attributes;
  const heat=time<0?0:exp(-time*1.62);
  const flash=time<0?0:exp(-time*6.4);
  thermal.value=heat;
  puff.visible=time>0;
  if(time>0){
    for(let i=0;i<data.length;i++){
      const [x,z,v,lag,clump]=data[i],age=time-lag,h=age*v;
      position.setXYZ(i,x*h,h,z*h);
      const light=age<0?0:(.19+clump*2.4)*exp(-age*(clump>.6?1.39:3.64));
      color.setXYZ(i,light,light*(.28+flash*.48),light*(.12+flash*.5))
    }
    position.needsUpdate=color.needsUpdate=true
  }
  kicker.position.copy(spot.localToWorld(V(0,.27,0)));
  kicker.intensity=.12*heat+flash*3.3;
  return ()=>{
    if(time<0)return;
    const [x,y]=project(spot);
    const [a,b]=project(spot,V(0,1,0));
    const length=Math.hypot(x-a,y-b);
    glitter(x,y,length*(.119+flash*1.27),Math.min(1,heat*2.9));
    ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(b-y,a-x));ctx.scale(length,length);
    ctx.globalCompositeOperation='lighter';
    for(let i=1;i<75;i++){
      const k=i/75,h=(.012+time*2.98)*k,r=.023+.31*h;
      glow(h,.018*sin(i*3.9)*h,r,'248,188,128',Math.min(1,time*22)*.39*exp(-time*1.5-k*2.3))
    }
    ctx.restore()
  }
}
