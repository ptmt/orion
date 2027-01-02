// Gamma coordinates. The tenable light on D4 survives the trip of bus A.
Object.assign(palette, {
  'Ash print': 0xc99460, 'Smoked vertical grain': 0x895032, 'Juniper': 0x38786b,
  'Deep petrol': 0x142d35, 'Denim': 0x365679, 'Madder': 0xb85134,
  'Turmeric': 0xe7a342, 'Flax': 0xcdb58b, 'Shell white': 0xdcd4c3,
  'Sea glass': 0x79a69d, 'Putty': 0xa39b91, 'Champagne anodised': 0xc99562,
  'Satin nickel': 0x919599, 'Basil': 0x67963c, 'Shielded light': 0xffc688,
  'Daylight strip': 0xd8efff
});
luminous.add('Daylight strip');
luminous.add('Shielded light');
const fixtures=[], lamps=[];
const originalPrepare=cabin.prepare;
cabin.prepare=async width=>{
  await originalPrepare(width);
  for(const deck of decks)for(const obj of deck.children){
    if(!obj.isMesh)continue;
    const finishName=obj.name.slice(1);
    if(finishName==='Grow cover'){
      obj.material.transparent=true;obj.material.opacity=.09;
      obj.material.depthWrite=false;obj.castShadow=false;
    }
    if(['Shielded light','Daylight strip'].includes(finishName)){
      fixtures.push([obj.material,obj.material.color.clone()]);
    }
    if(['Ash print','Smoked vertical grain'].includes(finishName)){
      const shader=obj.material.onBeforeCompile;
      obj.material.onBeforeCompile=program=>{
        shader(program);
        program.fragmentShader=program.fragmentShader.replace('#include <normal_fragment_begin>',`
          float grain=sin(233.*(vSet.z+vSet.y)+2.*sin(4.*vSet.x)+sin(14.*vSet.x));
          diffuseColor.rgb*=.94+.08*grain+.027*sin(59.*vSet.z);
          #include <normal_fragment_begin>`);
      };
    }
  }
  // Real fixture positions persist across reverse angles. Use the same
  // lights at different decks to keep the shader's light count constant.
  for(let i=0;i<3;i++){
    const source=new T.PointLight(0xffffff,0,3.8,2);
    lamps.push(source);world.add(source)
  }
  // Open the field of view enough to establish the stations before the alarm.
  routes.mess[2]=[-2.806,1.614,-1.27,-.224,1.306,-2.682,46];
  routes.lake[2]=[-2.535,1.49,-1.455,-1.68,1.36,-3.546,46];
  routes.gym[2]=[-2.75,1.02,-1.185,-1.212,1.164,-2.65,53];
  routes.optics[2]=[-.927,1.536,-2.184,-1.595,1.416,-1.182,36];
  routes.ward[2]=[.32,1.49,-1.445,-.228,1.371,-3.42,71];
  // The headboard player follows the new track. Preserve the insert eyeline.
  box(archive,alloy,0,-.309,-.09,.038,.47,.03);
  // The refit includes its own photos and shelf. Clear the old prop group.
  for(const item of decks[2].children){
    if(item.isGroup && item.children.some(c=>c.isGroup && c.position.y===1.84))
      item.visible=false;
  }
};
const setLighting=expose;
expose=(s,name,i,aim)=>{
  const alarm=name==='power'?smooth(i,6,9):s.kind==='before'&&name!=='brace'&&name!=='stumble'&&name!=='pause'&&name!=='dizzy'?0:1;
  const night=['wake','cot'].includes(name);
  const deck=routes[name][3]??s.deck;
  const h=floorY(deck);
  const active=night?.6:1-alarm;
  for(const [mat,color] of fixtures)mat.color.copy(color).multiplyScalar(active*2.15+.01);
  function pool(index,x,y,z,color,watts){
    const bulb=lamps[index];
    bulb.position.set(x,y+h,z);bulb.color.set(color);bulb.intensity=watts;
  }
  for(const l of lamps)l.intensity=0;
  if(deck===2){
    pool(0,-1.82,1.775,-3.72,0xffbb73,.49*active);
    pool(1,-1.8,2.32,-3.72,0x92beff,.85*active);
    pool(2,-.37,1.64,-2.31,0xffcd86,.47*active);
  }else if(deck===3){
    pool(0,0,2.39,-2.55,0xffc17b,2.1*active);
    pool(1,0,2.09,-3.86,0xffe6ac,.52*active);
    pool(2,-1.03,1.86,-3.954,0xffd69a,1.31*active);
  }else if(deck===4){
    pool(0,-1.96,1.23,-3.49,0xffc796,night?.19:.37);
    pool(1,.05,2.18,-2.16,0x92d9ff,night?.48:1.04);
    pool(2,1.96,2.42,-3.43,0xffcb96,.32);
  }else if(deck===5){
    pool(0,-1.48,2.37,-3.44,0xa4dfff,2.08*active);
    pool(1,1.48,2.37,-3.44,0xa4dfff,1.62*active);
  }else if(deck===6){
    pool(0,.82,1.92,-1.95,0xffe6ba,1.39*active);
    pool(1,-.93,2.38,-1.76,0xffce8e,1.04*active);
  }
  setLighting(s,name,i,aim);
};
