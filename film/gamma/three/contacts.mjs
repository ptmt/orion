// Run from the repository root after installing the build dependencies.
import fs from 'node:fs';
import {build} from '../../../renders/gamma/build/node_modules/esbuild/lib/main.js';
import {fileURLToPath} from 'node:url';
const src = new URL('./',import.meta.url);
const read = f=>fs.readFileSync(new URL(f,src),'utf8');
const exporting=process.argv.includes('--export');
const motion=exporting?'':`const motion=${read('../../../renders/gamma/build/motion.json')};`;
const model='const gravity='+JSON.parse(read('../../../ship_model.json')).mission.acceleration_g*9.80665+';'+read('model.js');
const code = [read('imports.js').replace("scene=$('scene'),",''), model, motion, read('set.js'),read('actors.js'),read('shots.js'),
  `import {MeshBVH} from 'three-mesh-bvh';
   import fs from 'node:fs';
   const document={getElementById:()=>({textContent:fs.readFileSync('renders/gamma/build/ascent.bin','base64')})};
   const take=process.argv.find(arg=>arg.startsWith('--take='));
   const d=take?validate(JSON.parse(fs.readFileSync(take.slice(7),'utf8'))):defaults();
   let frame=0;`,read(exporting?'colliders.js':'verify.js')].join('\n');
const dest=new URL('../../../renders/gamma/build/contacts.mjs',src);
await build({stdin:{contents:code,resolveDir:fileURLToPath(new URL('.',dest))},bundle:true,format:'esm',platform:'node',outfile:fileURLToPath(dest)});
await import(dest);
