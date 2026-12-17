/** Analytic civilian first-arrival trade; not flight hardware. Run with Node.js. */
function runSweep(){
const out=[]; const vals={diam:[10,12,14,16,18],len:[56,70,80,90,100,110,120,140],nt:[4,6,8,10,12],lt:[10,15,20,25,30,35,40,50,60],ex:[.5,.65,.75],temp:[1200,1300,1400],density:[1000,1300],view:[.40,.54]};
const tan=Math.tan(Math.PI/180),th=Math.cos(35*Math.PI/180), g0=.980665,c=299792458;
for (const D of vals.diam)for(const L of vals.len)for(const n of vals.nt)for(const lt of vals.lt)for(const order of ["tank-first","radiator-first"]){
 const lr=L-31-lt;
 if(lr<20||lr>70)continue;
 const tx=26.2+(order==="tank-first"?0:lr),rx=26.2+(order==="radiator-first"?0:lt);
 const H=x=>D/2-.15-x*tan;
 const rOut=H(tx+lt), sn=Math.sin(Math.PI/n);
 const r=Math.min((rOut-2.05)/2,(rOut*sn-.05)/(1+sn))-.025;
 if(r<=.10)continue;
 const rIn=r-.05, LI=lt-.1;
 const cap=n*.9*Math.PI*rIn*rIn*(LI-2*rIn/3);
 const w=H(rx+lr/2)-2;
 if(w<=0)continue;
 const area=2*8*lr*w; 
 for(const b of vals.ex)for(const T of vals.temp)for(const rho of vals.density)for(const sky of vals.view)for(const fault of ["balanced","full"]){
 const g=1/Math.sqrt(1-b*b),k=(g-1)/.5,u=g*b/(1+k), eta=Math.atanh(.5), mb=Math.exp(eta/u/th), md=mb*Math.exp(eta/u), aB=(mb-1)/(1+k), aD=(md-1)/(1+k);
 const betaFG=fault==="balanced" ? aB/(n-1-aB) : aD/(n-1-aD);
 if(!Number.isFinite(betaFG)||betaFG<0)continue;
 const wm=betaFG+aD*(1+betaFG);
 const m0=112.45+.2*Math.PI*((D/2)**2-25)+.6*(L-56)+.01*(area-730);
 const ti=.05*1000/rho;
 if(wm*ti>=1)continue;
 const dry=m0/(1-wm*ti), wt=wm*dry, Ttrap=betaFG*dry, need=wt*1000/rho;
 const Mdep=md*(dry+Ttrap), Mbr=mb*(dry+Ttrap);
 const pw=(g-1)/(g*b)*g0*c/1e9;
 const jetD=Mdep*pw,jetB=Mbr*pw/th;
 const thermal=area*.989*.90*5.670374419e-8*T**4*sky/1e6*([0,1,2,3,4].map(i=>((T-50)/T)**i).reduce((a,b)=>a+b)/5);
 const dep=thermal-(5+.25*jetD),br=thermal*.475-(5+.25*jetB);
 out.push({D,L,n,lt,lr,order,b,T,rho,sky,fault,cap,need,area,dry,Ttrap,Mdep,Mbr,jetD,jetB,thermal,dep,br,room:cap-need, A:k*(wt-Ttrap)/2,brA:k*aB*(dry+Ttrap)/2});
 }}
 const ok=x=>x.dep>=0&&x.br>=0&&x.room>=0;
 
 const chosen = [
    ["narrow 0.65c", x=>x.D===14&&x.b===.65],
    ["compact 0.65c", x=>x.D===16&&x.b===.65],
    ["margin 0.65c", x=>x.D===16&&x.L===100&&x.b===.65&&x.n===12&&x.lt===40&&x.order==="tank-first"],
    ["slower exhaust reference", x=>x.b===.50],
    ["0.65c at 1200 K", x=>x.b===.65],
    ["0.65c at 1300 kg per m3", x=>x.b===.65],
    ["0.65c radiator first", x=>x.D===16&&x.b===.65&&x.order==="radiator-first"],
    ["full cell trapped", x=>x.D===16&&x.b===.75]
 ].map(([label, fn], i) => {
    const rows = out.filter(x=>ok(x)&&fn(x)&&x.sky===.4&&x.T===(i===4?1200:1300)&&x.rho===(i===5?1300:1000)&&x.fault===(i===7?"full":"balanced"));
    rows.sort((a,b)=>a.D-b.D||a.L-b.L||a.Mdep-b.Mdep);
    return {label,count:rows.length,case:rows[0]??null};
 });

 return {vals,chosen,count:out.length,passes:out.filter(ok).length,shortlist:["balanced","full"].flatMap(fault=>[1200,1300,1400].flatMap(T=>[.4,.54].map(sky=>{const rr=out.filter(x=>x.sky===sky&&x.fault===fault&&x.T===T);const ss=rr.filter(ok);return {fault,T,sky,count:ss.length,bestSize:ss.sort((a,b)=>a.D-b.D||a.L-b.L||a.Mdep-b.Mdep)[0],bestMass:ss.sort((a,b)=>a.Mdep-b.Mdep)[0],near:rr.filter(x=>x.room>=0).sort((a,b)=>Math.min(b.dep,b.br)-Math.min(a.dep,a.br))[0]}}))),byD:vals.diam.map(D=>{const a=out.filter(x=>x.D===D&&x.sky===.4&&x.rho===1000&&x.T<=1300&&x.fault==="balanced");const pass=a.filter(ok);return {D,count:pass.length,short:pass.sort((a,b)=>a.L-b.L||a.Mdep-b.Mdep)[0],near:a.filter(x=>x.room>=0).sort((a,b)=>Math.min(b.dep,b.br)-Math.min(a.dep,a.br))[0]}}),conditions:{eta:.5,workingMassOnly:true}};
}
console.log(JSON.stringify(runSweep(),null,2));
