// Port and starboard units with their arrays folded and jaws closed.
import {readFileSync,writeFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {buildSync} from "../../renders/gamma/build/node_modules/esbuild/lib/main.js";
const models=readFileSync(new URL("../outbound/models.js", import.meta.url),"utf8");
const {outputFiles}=buildSync({
  stdin:{resolveDir:fileURLToPath(new URL("../../renders/gamma/build",import.meta.url)),
    contents: models+`
    label=()=>{}; // Decals are subpixel in the flight views.
    const mounts=group(world);
    for(const side of [1,-1]){
      cradle(mounts,side)(1);
      const probe=scout(side==1?1:2);
      probe.position.set(berthX,side*berthY,side*berthZ);
      deploy(probe,0,0,0); mounts.add(probe);
    }
    mounts.updateMatrixWorld(true);
    export const meshes=Array.from({length:7},()=>[]);
    mounts.traverse(o=>{
      if(!o.isMesh)return;
      const m=[carbon,nickel,black,gold,orange,ceramic,blue].indexOf(o.material);
      const points=(o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone()).applyMatrix4(o.matrixWorld).attributes.position.array;
      const dst=meshes[m<0 ? 2 : m],flip=o.matrixWorld.determinant()<0;
      for(let i=0;i<points.length;i+=9)
        for(const j of flip?[6,3,0]:[0,3,6])dst.push(points[i+j],-points[i+j+2],points[i+j+1]);
    });
  `},bundle:true,format:"esm",platform:"node",write:false
});
const {meshes}=await import("data:text/javascript;base64,"+Buffer.from(outputFiles[0].contents).toString("base64"));
meshes.forEach((v,i)=>writeFileSync(new URL("../../renders/voyage21/berth"+i+".bin",import.meta.url),new Float32Array(v)));
