import {mkdir,copyFile} from 'node:fs/promises';
const root=new URL('../',import.meta.url),dest=new URL('static/vendor/three/',root);
await mkdir(dest,{recursive:true});
for(const name of ['three.module.js','three.core.js'])await copyFile(new URL('node_modules/three/build/'+name,root),new URL(name,dest));
await copyFile(new URL('node_modules/three/LICENSE',root),new URL('LICENSE',dest));
console.log('Three.js r180 vendored to static/vendor/three');
