// Orion R1 parking: generic Lambertian spherical Earth, panel plane contains Sun and nadir.
function earth(psi,N=360,M=720) {
  const R=6371,D=6771,A=9.30,S=1361,reflectance=.30,alpha=.15,eps=.90,LW=240;
  const sun=[Math.sin(psi),Math.cos(psi)],lim=Math.sqrt(1-(R/D)**2);
  let ir=0,sw=0;
  for(let i=0;i<N;i++){
    let ca=lim+(1-lim)*(i+.5)/N,sa=Math.sqrt(1-ca*ca);
    let t=D*ca-Math.sqrt(R*R-D*D*sa*sa);
    for(let j=0;j<M;j++){
      let p=(j+.5)*Math.PI*2/M,x=sa*Math.cos(p),z=sa*Math.sin(p),f=Math.abs(z);
      let nX=t*x/R,nY=(t*ca-D)/R;
      ir+=f;
      sw+=f*Math.max(0,nX*sun[0]+nY*sun[1]);
    }
  }
  let g=2*A*(1-lim)/(N*M);
  return {infrared_W:g*LW*eps*ir,reflected_W:g*alpha*S*reflectance*sw};
}
const rows=[0,60,90,120,150,180].map(d=>({d,...earth(d*Math.PI/180)}));
const fine=earth(Math.PI,720,1440);
const headwind=Math.atan((4.3-.1-Math.hypot(.75,3.2001))/18.2)*180/Math.PI-.27;
console.log(JSON.stringify({rows,fine,full_sun_one_face_W:9.3*.15*1361,clear_area_break_even_m2:220.71879/(.15*1361),shadow_axis_offset_deg:headwind},null,2));
