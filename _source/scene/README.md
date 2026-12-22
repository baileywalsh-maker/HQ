# HQ scene source
`scene.js` here is the readable source. The app loads the minified `/scene.js` in the repo root.

Rebuild (from the repo root):
```
npm install --prefix /tmp/scene three@0.170 esbuild
ln -s /tmp/scene/node_modules _source/scene/node_modules
/tmp/scene/node_modules/.bin/esbuild _source/scene/scene.js --bundle --minify --format=esm --outfile=scene.js
```
`node_modules` is git-ignored. Bump HQ_VERSION and the sw.js CACHE so devices fetch the new file.
Font: Shippori Mincho (SIL Open Font Licence). three.js: MIT.
