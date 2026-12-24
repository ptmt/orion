Three.js 0.180.0, GLTFLoader and OrbitControls are bundled for offline use in Air.
See [three.LICENSE](three.LICENSE). To reproduce the bundle, copy
`three-entry.mjs` to an empty temporary directory and run there

```sh
npm install --ignore-scripts --no-audit --no-fund three@0.180.0 esbuild@0.25.11
node_modules/.bin/esbuild three-entry.mjs --global-name=Orion3D --format=iife --bundle --minify --legal-comments=inline --outfile=three.min.js
```

Copy only `three.min.js` back here. The app does not need npm or a network connection.
