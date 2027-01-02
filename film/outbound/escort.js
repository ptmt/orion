
window.film.bracket = ([frame,count]) => {
  // Keep the apparent star size of the original 1440-wide plate.
  stars.material.size = 1.55*screen.width/1440;
  // Match the source depth range for the control. This wide shot can
  // safely use a 10 m near plane to separate the windings and habitat.
  lens.near=originalNear;
  sum.fill(0);
  expose(frame,count);
  const control=resolve(1);
  lens.near=10;
  sum.fill(0);
  expose(frame,count);
  const sharp=resolve(1);
  sum.fill(0);
  // Midpoints of eight equal intervals across half a frame. The inner
  // four samples also give a centered quarter-frame exposure.
  let short;
  for(const delta of [1,3,5,7]){
    expose(frame-delta/32,count);
    expose(frame+delta/32,count);
    if(delta===3)short=resolve(4);
  }
  return [control,sharp,short,resolve(8)];
};
