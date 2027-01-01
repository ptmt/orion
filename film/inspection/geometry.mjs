// Reuse the tracked object, stars' random sequence and empty scout berths.
import {readFileSync, writeFileSync} from "node:fs";
import {buildSync} from "../../renders/gamma/build/node_modules/esbuild/lib/main.js";
import {fileURLToPath} from "node:url";
const src = ["models", "rock"].map(k =>
  readFileSync(new URL("../outbound/" + k + ".js", import.meta.url), "utf8")
).join("\n");
const {outputFiles} = buildSync({
  stdin: {contents: src + `
    // dust() in space.js takes five samples for each star.
    for(let i=0;i<19000*5;i++) random();
    const g = stone().children[0].geometry;
    export const arrays = [g.attributes.position.array, g.attributes.color.array, g.index.array];
    const mounts = group(world);
    for(const side of [-1,1]) cradle(mounts,side)(0);
    mounts.updateMatrixWorld(true);
    export const hardware = [];
    mounts.traverse(o=>{
      if(!o.isMesh)return;
      const m = [carbon, nickel, black, gold, orange, white].indexOf(o.material);
      const geom = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
      const p = geom.applyMatrix4(o.matrixWorld).attributes.position.array;
      hardware.push([m, o.matrixWorld.determinant()<0, Array.from(p)]);
    });
  `,resolveDir:fileURLToPath(new URL("../../renders/gamma/build",import.meta.url))},
  bundle:true, write:false, format:"esm", platform:"node"
});
const data = await import("data:text/javascript;base64,"+Buffer.from(outputFiles[0].contents).toString("base64"));
const save = (name, value) => writeFileSync(new URL("../../renders/voyage19/"+name,import.meta.url),value);
data.arrays.forEach((v,i)=>save(["stone.xyz","stone.rgb","stone.tri"][i], v));
save("berths.json",JSON.stringify(data.hardware));
