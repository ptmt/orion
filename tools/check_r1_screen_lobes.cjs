// Usage: node tools/check_r1_screen_lobes.cjs docs/evidence/r1-cargo-pods/summary.json
const J=JSON.parse(require("node:fs").readFileSync(process.argv[2],"utf8"));
const RAD=Math.PI/180,R=4.3,A=(-R+Math.sqrt(1.15)*R)/.75;
const radius=t=>R+A*Math.sin(2*(t-30*RAD))**2;
function rim(n){
  return Array.from({length:n},(_,i)=>{let t=2*Math.PI*i/n,r=radius(t);return [r*Math.cos(t),r*Math.sin(t)];});
}
const h=35*RAD,ph=30*RAD, db=Math.tan(10*RAD);
const d=[-Math.cos(h),Math.sin(h)*Math.cos(ph),Math.sin(h)*Math.sin(ph)];
const u=[0,-Math.sin(ph),Math.cos(ph)],v=[Math.sin(h),Math.cos(h)*Math.cos(ph),Math.cos(h)*Math.sin(ph)];
function clearance(n,nplane,ncone){
  let P=rim(n),X=Float64Array.from(P,q=>q[0]),Y=Float64Array.from(P,q=>q[1]);
  let circular=Infinity,lobed=Infinity;
  // All four outlets follow by exact quarter-turn symmetry.
  for(let k=0;k<ncone;k++){
    let t=k*2*Math.PI/ncone,w=u.map((p,j)=>p*Math.cos(t)+v[j]*Math.sin(t));
    for(let i=0;i<nplane;i++){
      let x=-.2+.4*i/(nplane-1),s=(x-2.25-.25*w[0])/(d[0]+db*w[0]), rr=.25+s*db;
      let y=3.7*Math.cos(ph)+s*d[1]+rr*w[1],z=3.7*Math.sin(ph)+s*d[2]+rr*w[2];
      let r=Math.hypot(y,z),theta=Math.atan2(z,y),inside=r<radius(theta);
      circular=Math.min(circular,r-R);
      if(!inside && r>R+A+lobed)continue;
      let g=Infinity;
      for(let j=0;j<n;j++){
        let k=(j+1)%n,dy=X[k]-X[j],dz=Y[k]-Y[j];
        let f=Math.max(0,Math.min(1,((y-X[j])*dy+(z-Y[j])*dz)/(dy*dy+dz*dz)));
        let py=y-X[j]-f*dy,pz=z-Y[j]-f*dz;
        g=Math.min(g,py*py+pz*pz);
      }
      lobed=Math.min(lobed,(inside?-1:1)*Math.sqrt(g));
    }
  }
  return {circular,lobed};
}
function cargo(n,nang,nax){
  let P=rim(n),dtheta=60*RAD/nang,total=0;
  let cells=J.representative_stepped_cells.filter(x=>x.gap_m!==null);
  for(let i=0;i<nang;i++){
    let th=20*RAD+dtheta*(i+.5), C=Math.cos(th), S=Math.sin(th);
    let verts=P.map(([x,y])=>[x*C+y*S,-x*S+y*C]).filter(([a,b])=>a>0&&Math.abs(b)<.56);
    for(let q of cells)for(let k=0;k<nax;k++){
      let dx=(q.x1-q.x0)/nax,x=q.x0+(k+.5)*dx,d=.10+x*Math.tan(RAD), lim=Infinity;
      for(let m=0;m<verts.length;m++){let a=verts[m][0],b=verts[m][1];if(Math.abs(b)<=d)lim=Math.min(lim,a-Math.sqrt(d*d-b*b));}
      total+=1.6*dtheta*dx*(lim**2-(R-d)**2);
    }
  }
  return J.stepped.clear_effective_m3+total;
}
let len=J.representative_stepped_cells.filter(q=>q.gap_m!==null).reduce((s,q)=>s+q.x1-q.x0,0);
console.log(JSON.stringify({bump_m:A,area_m2:1.1*Math.PI*R*R,span_m:2*(R+A),
  gap41:clearance(1440,41,384),cargoCoarse:cargo(1440,140,2),cargoFine:cargo(2880,280,4),live_span_m:len,
  upper_m3:J.stepped.clear_effective_m3+.8*len*.1*Math.PI*R*R},null,2));
